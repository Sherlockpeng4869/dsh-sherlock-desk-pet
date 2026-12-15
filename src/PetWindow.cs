using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Controls.Primitives;
using System.Windows.Input;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;

namespace SherlockPet
{
    /// <summary>
    /// The transparent, always-on-top desktop pet window.
    /// Owns the animation loop, pose state machine, speech bubble and context menu.
    /// </summary>
    public sealed class PetWindow : Window
    {
        private const double BaseSize = 420.0;
        private const int SourceSize = 1024;
        private const int WalkFrameCount = 12;
        private const double WalkFps = 12.0;

        private readonly Settings _settings;
        private readonly Random _rng = new Random();
        private readonly Stopwatch _clock = new Stopwatch();
        private readonly Dictionary<string, BitmapImage> _poseImages = new Dictionary<string, BitmapImage>();
        private readonly Dictionary<string, byte[]> _poseAlpha = new Dictionary<string, byte[]>();

        private readonly string[] _poseKeys = new string[] {
            "idle", "idle2", "blink", "talk", "talk2", "think", "magnify", "sleep", "happy",
            "walk1", "walk2", "walk3", "walk4", "walk5", "walk6",
            "walk7", "walk8", "walk9", "walk10", "walk11", "walk12"
        };
        private double _systemScale = 1.0;
        private double _scale = 0.55;
        private double _idleLeftFrac = 0.19;
        private double _idleRightFrac = 0.81;
        private double _idleTopFrac = 0.07;
        private double _idleBottomFrac = 0.95;

        // Visual tree
        private Grid _root;
        private Image _imgBack;
        private Image _imgFront;
        private ScaleTransform _flipScale;
        private ScaleTransform _bossScale;
        private RotateTransform _swayRotate;
        private TranslateTransform _bobTranslate;

        // Windows and timers
        private BubbleWindow _bubble;
        private DispatcherTimer _tickTimer;
        private DispatcherTimer _singleClickTimer;
        private DispatcherTimer _greetTimer;
        private HwndSource _hwndSource;
        private bool _hasGreeted;

        // Pose fading
        private string _shownPose = "";
        private string _pendingPose = "";
        private double _fadeStartMs;
        private double _fadeDurationMs = 180;

        // State
        private bool _sleeping;
        private int _deduceStage;                 // 0 none, 1 thinking, 2 magnifying
        private DateTime _deduceAt = DateTime.MinValue;
        private DateTime _happyUntil = DateTime.MinValue;
        private DateTime _talkPoseUntil = DateTime.MinValue;
        private DateTime _blinkUntil = DateTime.MinValue;
        private DateTime _nextBlink = DateTime.MaxValue;
        private DateTime _ponderUntil = DateTime.MinValue;
        private DateTime _nextPonder = DateTime.MaxValue;
        private DateTime _nextChatter = DateTime.MaxValue;
        private bool _walking;
        private int _walkDir = -1;
        private DateTime _walkEndsAt = DateTime.MinValue;
        private double _walkStartedMs;
        private DateTime _lastTick = DateTime.MinValue;
        private readonly bool _debugEnabled;
        private DateTime _lastCommandCheck = DateTime.MinValue;
        private DateTime _nextIdleShift = DateTime.MaxValue;
        private DateTime _idleShiftUntil = DateTime.MinValue;
        private bool _balanceQuerying;
        private BalanceResult _lastBalance;
        private DateTime _lastBalanceAt = DateTime.MinValue;
        private readonly List<KeyValuePair<MenuItem, double>> _sizeItems = new List<KeyValuePair<MenuItem, double>>();
        private MenuItem _sizeMenu;

        // Mouse
        private bool _mouseDown;
        private Point _pressPoint;

        // Menu items whose state is dynamic
        private MenuItem _miSleep;
        private MenuItem _miWalk;
        private MenuItem _miChatter;
        private MenuItem _miTopmost;
        private MenuItem _miStartup;
        private MenuItem _miBalance;

        public PetWindow(Settings settings)
        {
            _settings = settings;
            _debugEnabled = File.Exists(Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "debug.flag"));
            _systemScale = ComputeSystemScale();
            _scale = _settings.Scale;
            if (double.IsNaN(_scale) || _scale < 0.35 || _scale > 1.25) _scale = 0.55;
            if (!string.IsNullOrEmpty(_settings.BalanceSummary))
            {
                _lastBalance = new BalanceResult();
                _lastBalance.Success = true;
                _lastBalance.MenuText = _settings.BalanceSummary;
            }

            Program.Trace("PetWindow: InitializeWindow");
            InitializeWindow();
            Program.Trace("PetWindow: LoadArt");
            LoadArt();
            Program.Trace("PetWindow: BuildVisualTree");
            BuildVisualTree();
            Program.Trace("PetWindow: BuildMenu");
            BuildMenu();

            Program.Trace("PetWindow: BubbleWindow");
            _bubble = new BubbleWindow();
            _bubble.Topmost = _settings.Topmost;
            _bubble.SizeChanged += delegate { PositionBubble(); };

            _tickTimer = new DispatcherTimer(DispatcherPriority.Render);
            _tickTimer.Interval = TimeSpan.FromMilliseconds(33);
            _tickTimer.Tick += Tick;

            _singleClickTimer = new DispatcherTimer();
            _singleClickTimer.Interval = TimeSpan.FromMilliseconds(260);
            _singleClickTimer.Tick += SingleClickTimer_Tick;

            this.PreviewMouseLeftButtonDown += OnPreviewMouseLeftButtonDown;
            this.PreviewMouseMove += OnPreviewMouseMove;
            this.PreviewMouseLeftButtonUp += OnPreviewMouseLeftButtonUp;
            this.PreviewMouseRightButtonDown += OnPreviewMouseRightButtonDown;
            this.PreviewMouseWheel += OnPreviewMouseWheel;

            this.Loaded += OnLoaded;
            this.Closed += OnClosed;
            this.LocationChanged += delegate { PositionBubble(); };
            this.SizeChanged += delegate { PositionBubble(); };

            _clock.Start();
            RestorePosition();
            Program.Trace("PetWindow: ctor done Left=" + Left + " Top=" + Top);
        }

        // -----------------------------------------------------------------
        // Construction helpers
        // -----------------------------------------------------------------
        private void InitializeWindow()
        {
            Title = "夏洛克桌宠";
            WindowStyle = WindowStyle.None;
            AllowsTransparency = true;
            Background = Brushes.Transparent;
            ShowInTaskbar = false;
            ShowActivated = false;
            ResizeMode = ResizeMode.NoResize;
            WindowStartupLocation = WindowStartupLocation.Manual;
            Width = BaseSize * _scale;
            Height = BaseSize * _scale;
            Topmost = _settings.Topmost;
            UseLayoutRounding = true;
            SnapsToDevicePixels = true;
        }

        private void LoadArt()
        {
            Assembly asm = Assembly.GetExecutingAssembly();
            foreach (string key in _poseKeys)
            {
                BitmapImage bmp = new BitmapImage();
                Stream s = asm.GetManifestResourceStream("pose_" + key + ".png");
                bool ownStream = false;
                if (s == null)
                {
                    string disk = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "assets", "raw", key + ".png");
                    if (File.Exists(disk))
                    {
                        s = File.OpenRead(disk);
                        ownStream = true;
                    }
                }
                if (s == null)
                    throw new FileNotFoundException("找不到桌宠素材：pose_" + key + ".png");
                try
                {
                    bmp.BeginInit();
                    bmp.CacheOption = BitmapCacheOption.OnLoad;
                    bmp.StreamSource = s;
                    bmp.EndInit();
                    bmp.Freeze();
                }
                finally
                {
                    if (ownStream) s.Dispose();
                    else s.Dispose();
                }
                _poseImages[key] = bmp;

                FormatConvertedBitmap fb = new FormatConvertedBitmap(bmp, PixelFormats.Bgra32, null, 0);
                fb.Freeze();
                int w = fb.PixelWidth;
                int h = fb.PixelHeight;
                if (w != SourceSize || h != SourceSize)
                    throw new InvalidOperationException("素材尺寸不正确：" + key);
                byte[] pixels = new byte[w * h * 4];
                fb.CopyPixels(pixels, w * 4, 0);
                _poseAlpha[key] = pixels;
            }
            MeasureIdleBounds();
        }

        private void MeasureIdleBounds()
        {
            byte[] px = _poseAlpha["idle"];
            int minX = SourceSize, minY = SourceSize, maxX = -1, maxY = -1;
            for (int y = 0; y < SourceSize; y++)
            {
                int row = y * SourceSize * 4;
                for (int x = 0; x < SourceSize; x++)
                {
                    if (px[row + x * 4 + 3] > 24)
                    {
                        if (x < minX) minX = x;
                        if (x > maxX) maxX = x;
                        if (y < minY) minY = y;
                        if (y > maxY) maxY = y;
                    }
                }
            }
            if (maxX >= 0)
            {
                _idleLeftFrac = minX / (double)SourceSize;
                _idleRightFrac = (maxX + 1) / (double)SourceSize;
                _idleTopFrac = minY / (double)SourceSize;
                _idleBottomFrac = (maxY + 1) / (double)SourceSize;
            }
            Program.Trace("idle bounds " + _idleLeftFrac + "," + _idleTopFrac + "," + _idleRightFrac + "," + _idleBottomFrac);
        }

        private void BuildVisualTree()
        {
            _root = new Grid();
            _root.Width = Width;
            _root.Height = Height;
            _root.Background = Brushes.Transparent;
            _root.RenderTransformOrigin = new Point(0.5, 0.97);

            _flipScale = new ScaleTransform(1, 1);
            _bossScale = new ScaleTransform(1, 1);
            _swayRotate = new RotateTransform(0);
            _bobTranslate = new TranslateTransform(0, 0);
            TransformGroup group = new TransformGroup();
            group.Children.Add(_flipScale);
            group.Children.Add(_bossScale);
            group.Children.Add(_swayRotate);
            group.Children.Add(_bobTranslate);
            _root.RenderTransform = group;

            _imgBack = new Image();
            ConfigureImage(_imgBack);
            _imgBack.Source = _poseImages["idle"];
            _imgBack.Opacity = 1.0;
            _root.Children.Add(_imgBack);

            _imgFront = new Image();
            ConfigureImage(_imgFront);
            _imgFront.Opacity = 0.0;
            _root.Children.Add(_imgFront);

            _shownPose = "idle";
            _pendingPose = "";
            Content = _root;
        }

        private void ConfigureImage(Image img)
        {
            img.Width = Width;
            img.Height = Height;
            img.Stretch = Stretch.Fill;
            img.IsHitTestVisible = false;
            img.HorizontalAlignment = HorizontalAlignment.Center;
            img.VerticalAlignment = VerticalAlignment.Center;
            RenderOptions.SetBitmapScalingMode(img, BitmapScalingMode.HighQuality);
        }

        private void BuildMenu()
        {
            ContextMenu menu = new ContextMenu();
            menu.Background = new SolidColorBrush(Color.FromRgb(0xFE, 0xFA, 0xF0));
            menu.BorderBrush = new SolidColorBrush(Color.FromRgb(0x37, 0x2F, 0x33));
            menu.BorderThickness = new Thickness(1.2);
            menu.Padding = new Thickness(4);
            menu.FontFamily = new FontFamily("Microsoft YaHei UI");
            menu.FontSize = 14;

            MenuItem mi;

            mi = MakeItem("聊两句");
            mi.Click += delegate { HandleSingleClick(); };
            menu.Items.Add(mi);

            mi = MakeItem("来一段推理");
            mi.Click += delegate { StartDeduction(); };
            menu.Items.Add(mi);

            _miBalance = MakeItem("Harness 余额（点击查询）");
            _miBalance.Click += delegate { StartBalanceQuery(); };
            menu.Items.Add(_miBalance);

            _sizeMenu = MakeItem("大小");
            double[] sizeValues = new double[] { 0.45, 0.55, 0.70, 0.85, 1.00 };
            foreach (double sv in sizeValues)
            {
                MenuItem sm = MakeItem(SizeLabel(sv));
                sm.Tag = sv;
                sm.Click += delegate(object sender, RoutedEventArgs e)
                {
                    MenuItem clicked = sender as MenuItem;
                    if (clicked != null && clicked.Tag is double) ApplyScale((double)clicked.Tag);
                };
                _sizeItems.Add(new KeyValuePair<MenuItem, double>(sm, sv));
                _sizeMenu.Items.Add(sm);
            }
            menu.Items.Add(_sizeMenu);

            menu.Items.Add(new Separator());

            _miSleep = MakeItem("闭目养神");
            _miSleep.Click += delegate
            {
                if (_sleeping) WakeUp();
                else EnterSleep();
            };
            menu.Items.Add(_miSleep);

            _miWalk = MakeItem("去散散步");
            _miWalk.Click += delegate
            {
                if (_walking) StopWalking(true);
                else StartWalking();
            };
            menu.Items.Add(_miWalk);

            _miChatter = MakeItem("偶尔自言自语");
            _miChatter.Click += delegate
            {
                _settings.Chatter = !_settings.Chatter;
                if (_settings.Chatter) _nextChatter = DateTime.Now.AddSeconds(RandomBetween(18, 40));
                UpdateMenuChecks();
                _settings.Save();
            };
            menu.Items.Add(_miChatter);

            _miTopmost = MakeItem("始终置顶");
            _miTopmost.Click += delegate
            {
                _settings.Topmost = !_settings.Topmost;
                Topmost = _settings.Topmost;
                _bubble.Topmost = _settings.Topmost;
                UpdateMenuChecks();
                _settings.Save();
            };
            menu.Items.Add(_miTopmost);

            _miStartup = MakeItem("开机自动启动");
            _miStartup.Click += OnStartupToggle;
            menu.Items.Add(_miStartup);

            menu.Items.Add(new Separator());

            mi = MakeItem("回到屏幕右下角");
            mi.Click += delegate
            {
                if (_walking) StopWalking(false);
                MoveHome();
                SaveSettings();
                Say("收到。回到最佳观察位置。");
            };
            menu.Items.Add(mi);

            mi = MakeItem("关于夏洛克");
            mi.Click += delegate
            {
                MessageBox.Show(this, Speech.AboutText, "关于夏洛克桌宠", MessageBoxButton.OK, MessageBoxImage.Information);
            };
            menu.Items.Add(mi);

            menu.Items.Add(new Separator());

            mi = MakeItem("退出");
            mi.Click += delegate { Close(); };
            menu.Items.Add(mi);

            menu.Opened += delegate
            {
                _miSleep.Header = _sleeping ? "叫醒夏洛克" : "闭目养神";
                _miWalk.Header = _walking ? "停下脚步" : "去散散步";
                UpdateMenuChecks();
            };

            ContextMenu = menu;
            UpdateMenuChecks();
        }

        private void UpdateMenuChecks()
        {
            _miChatter.Header = (_settings.Chatter ? "✓  " : "    ") + "偶尔自言自语";
            _miTopmost.Header = (_settings.Topmost ? "✓  " : "    ") + "始终置顶";
            bool startup = false;
            try { startup = StartupHelper.IsEnabled(); } catch { }
            _miStartup.Header = (startup ? "✓  " : "    ") + "开机自动启动";
            foreach (KeyValuePair<MenuItem, double> kv in _sizeItems)
            {
                kv.Key.Header = (Math.Abs(kv.Value - _scale) < 0.001 ? "✓  " : "    ") + SizeLabel(kv.Value);
            }
            if (_sizeMenu != null)
                _sizeMenu.Header = "大小（当前 " + ((int)Math.Round(_scale * 100.0)).ToString(CultureInfo.InvariantCulture) + "%）";
            if (_miBalance != null)
            {
                if (_lastBalance != null && _lastBalance.Success)
                    _miBalance.Header = "Harness 余额：" + _lastBalance.MenuText + " · 点击刷新";
                else
                    _miBalance.Header = "Harness 余额（点击查询）";
            }
        }

        private static string SizeLabel(double value)
        {
            string name;
            if (value <= 0.50) name = "迷你";
            else if (value <= 0.60) name = "小";
            else if (value <= 0.78) name = "中";
            else if (value <= 0.94) name = "大";
            else name = "原始";
            return name + " · " + ((int)Math.Round(value * 100)).ToString(CultureInfo.InvariantCulture) + "%";
        }

        private static MenuItem MakeItem(string header)
        {
            MenuItem mi = new MenuItem();
            mi.Header = header;
            mi.FontFamily = new FontFamily("Microsoft YaHei UI");
            mi.FontSize = 14;
            mi.Padding = new Thickness(8, 5, 20, 5);
            mi.Foreground = new SolidColorBrush(Color.FromRgb(0x2C, 0x24, 0x2E));
            return mi;
        }

        // -----------------------------------------------------------------
        // Lifecycle
        // -----------------------------------------------------------------
        protected override void OnSourceInitialized(EventArgs e)
        {
            base.OnSourceInitialized(e);
            Program.Trace("OnSourceInitialized");
            IntPtr hwnd = new WindowInteropHelper(this).Handle;
            Native.AddExStyle(hwnd, Native.WS_EX_TOOLWINDOW);
            _hwndSource = HwndSource.FromHwnd(hwnd);
            if (_hwndSource != null) _hwndSource.AddHook(WndProc);
        }

        private void OnLoaded(object sender, RoutedEventArgs e)
        {
            Program.Trace("OnLoaded");
            try
            {
                File.WriteAllText(PidFile, Process.GetCurrentProcess().Id.ToString(CultureInfo.InvariantCulture));
                string instanceText = "pid=" + Process.GetCurrentProcess().Id.ToString(CultureInfo.InvariantCulture)
                    + "\nexe=" + Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "SherlockPet.exe") + "\n";
                foreach (string instanceFile in InstanceFiles())
                {
                    try { File.WriteAllText(instanceFile, instanceText, new System.Text.UTF8Encoding(false)); }
                    catch { }
                }
            }
            catch { }
            DateTime now = DateTime.Now;
            _clock.Restart();
            _lastTick = DateTime.MinValue;
            _nextBlink = now.AddMilliseconds(RandomBetween(1200, 2800));
            _nextPonder = now.AddSeconds(RandomBetween(24, 42));
            _nextChatter = now.AddSeconds(RandomBetween(55, 95));
            _nextIdleShift = now.AddSeconds(RandomBetween(8, 14));
            _tickTimer.Start();

            _greetTimer = new DispatcherTimer();
            _greetTimer.Interval = TimeSpan.FromMilliseconds(700);
            _greetTimer.Tick += delegate
            {
                _greetTimer.Stop();
                if (_hasGreeted) return;
                _hasGreeted = true;
                Say(Speech.Greeting(DateTime.Now));
            };
            _greetTimer.Start();
        }

        private void OnClosed(object sender, EventArgs e)
        {
            try
            {
                // Only remove the shared instance file if it still describes
                // this process; a newly launched instance may already have
                // written its own pid while we were shutting down.
                string ownLine = "pid=" + Process.GetCurrentProcess().Id.ToString(CultureInfo.InvariantCulture) + "\n";
                foreach (string instanceFile in InstanceFiles())
                {
                    try
                    {
                        if (File.Exists(instanceFile) && File.ReadAllText(instanceFile).StartsWith(ownLine, StringComparison.Ordinal))
                            File.Delete(instanceFile);
                    }
                    catch { }
                }
            }
            catch { }
            try { File.Delete(PidFile); } catch { }
            try { _tickTimer.Stop(); } catch { }
            try { if (_greetTimer != null) _greetTimer.Stop(); } catch { }
            try { if (_singleClickTimer != null) _singleClickTimer.Stop(); } catch { }
            try { _bubble.HideNow(); _bubble.Close(); } catch { }
            if (_hwndSource != null)
            {
                _hwndSource.RemoveHook(WndProc);
                _hwndSource = null;
            }
            SaveSettings();
        }

        private void SaveSettings()
        {
            _settings.Left = Left;
            _settings.Top = Top;
            _settings.Save();
        }

        private static string PidFile
        {
            get { return Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "petpid.txt"); }
        }

        private static string[] InstanceFiles()
        {
            // A plugin may pass SHERLOCK_PET_INSTANCE_FILE so both sides agree
            // on a concrete location inside the plugin's own directory.  The
            // temp-directory path also lets independently started copies find
            // each other.
            var files = new List<string>();
            string fromEnv = Environment.GetEnvironmentVariable("SHERLOCK_PET_INSTANCE_FILE");
            if (!string.IsNullOrEmpty(fromEnv)) files.Add(fromEnv);
            string tempFile = Path.Combine(Path.GetTempPath(), "SherlockDeskPet_instance.txt");
            if (!files.Contains(tempFile)) files.Add(tempFile);
            return files.ToArray();
        }

        // -----------------------------------------------------------------
        // Position helpers
        // -----------------------------------------------------------------
        private void MoveHome()
        {
            Rect wa = SystemParameters.WorkArea;
            Left = wa.Right - _idleRightFrac * Width - 26.0;
            Top = wa.Bottom - _idleBottomFrac * Height - 12.0;
        }

        private void RestorePosition()
        {
            // Saved positions are restored only when they were on the primary
            // monitor. (WPF's per-monitor DPI initialisation when starting on a
            // secondary display of a different scale can resize layered windows
            // unexpectedly, so a fresh start falls back to the primary corner.)
            Rect wa = SystemParameters.WorkArea;
            bool ok = !double.IsNaN(_settings.Left) && !double.IsNaN(_settings.Top)
                      && _settings.Left + _idleRightFrac * Width > wa.Left + 20
                      && _settings.Left + _idleLeftFrac * Width < wa.Right - 20
                      && _settings.Top + _idleBottomFrac * Height > wa.Top + 20
                      && _settings.Top + _idleTopFrac * Height < wa.Bottom - 20;
            if (ok)
            {
                Left = _settings.Left;
                Top = _settings.Top;
                double minL = wa.Left - _idleLeftFrac * Width + 4;
                double maxL = wa.Right - _idleRightFrac * Width - 4;
                double minT = wa.Top - _idleTopFrac * Height + 4;
                double maxT = wa.Bottom - _idleBottomFrac * Height - 4;
                if (Left < minL) Left = minL;
                if (Left > maxL) Left = maxL;
                if (Top < minT) Top = minT;
                if (Top > maxT) Top = maxT;
            }
            else
            {
                MoveHome();
            }
        }

        private void PositionBubble()
        {
            if (_bubble == null) return;
            double w = _bubble.ActualWidth;
            double h = _bubble.ActualHeight;
            if (w <= 0 || h <= 0) return;

            Rect wa = GetWorkAreaForCurrentWindow();
            double center = Left + Width / 2.0;
            double tipY = Top + _idleTopFrac * Height - 3.0;

            double left = center - w / 2.0;
            if (left < wa.Left + 4) left = wa.Left + 4;
            if (left + w > wa.Right - 4) left = wa.Right - 4 - w;

            double top = tipY - h + BubbleWindow.TipBottomInset;
            if (top < wa.Top + 4) top = wa.Top + 4;

            _bubble.Left = left;
            _bubble.Top = top;
        }

        private double RandomBetween(double a, double b)
        {
            return a + _rng.NextDouble() * (b - a);
        }

        private void ApplyScale(double newScale)
        {
            if (newScale < 0.35) newScale = 0.35;
            if (newScale > 1.25) newScale = 1.25;
            if (Math.Abs(newScale - _scale) < 0.001) return;

            double centerX = Left + Width / 2.0;
            double bottom = Top + Height;
            _scale = newScale;
            Width = BaseSize * _scale;
            Height = BaseSize * _scale;
            _root.Width = Width;
            _root.Height = Height;
            _imgBack.Width = Width;
            _imgBack.Height = Height;
            _imgFront.Width = Width;
            _imgFront.Height = Height;
            Left = centerX - Width / 2.0;
            Top = bottom - Height;

            Rect wa = GetWorkAreaForCurrentWindow();
            double minL = wa.Left - _idleLeftFrac * Width + 6;
            double maxL = wa.Right - _idleRightFrac * Width - 6;
            double minT = wa.Top - _idleTopFrac * Height + 4;
            double maxT = wa.Bottom - _idleBottomFrac * Height - 4;
            if (Left < minL) Left = minL;
            if (Left > maxL) Left = maxL;
            if (Top < minT) Top = minT;
            if (Top > maxT) Top = maxT;

            _settings.Scale = _scale;
            SaveSettings();
            UpdateMenuChecks();
            PositionBubble();
            Program.Trace("scale changed to " + _scale);
        }

        /// <summary>
        /// WPF Window.Left/Top in this app are DPI-scaled by the primary/system
        /// DPI. Convert a physical-pixel Win32 monitor work area into that unit.
        /// </summary>
        private static double ComputeSystemScale()
        {
            try
            {
                double dipWidth = SystemParameters.WorkArea.Width;
                int pixelWidth = Native.GetSystemMetrics(0);
                if (dipWidth > 0 && pixelWidth > 0) return pixelWidth / dipWidth;
            }
            catch { }
            return 1.0;
        }

        private Rect WorkAreaFromMonitor(IntPtr monitor)
        {
            if (monitor != IntPtr.Zero)
            {
                Native.MONITORINFO mi = new Native.MONITORINFO();
                mi.cbSize = Marshal.SizeOf(typeof(Native.MONITORINFO));
                if (Native.GetMonitorInfo(monitor, ref mi))
                {
                    double s = _systemScale;
                    return new Rect(mi.rcWork.Left / s, mi.rcWork.Top / s,
                        (mi.rcWork.Right - mi.rcWork.Left) / s, (mi.rcWork.Bottom - mi.rcWork.Top) / s);
                }
            }
            return SystemParameters.WorkArea;
        }

        private Rect GetWorkAreaForCurrentWindow()
        {
            IntPtr hwnd = new WindowInteropHelper(this).Handle;
            if (hwnd == IntPtr.Zero) return SystemParameters.WorkArea;
            return WorkAreaFromMonitor(Native.MonitorFromWindow(hwnd, Native.MONITOR_DEFAULTTONEAREST));
        }

        // -----------------------------------------------------------------
        // Input
        // -----------------------------------------------------------------
        private void OnPreviewMouseLeftButtonDown(object sender, MouseButtonEventArgs e)
        {
            Program.Trace("MouseLeftDown timerEnabled=" + _singleClickTimer.IsEnabled + " pos=" + e.GetPosition(this));
            if (_singleClickTimer.IsEnabled)
            {
                // second quick press: double click
                _singleClickTimer.Stop();
                _mouseDown = true;
                _pressPoint = e.GetPosition(this);
                HandleDoubleClick();
            }
            else
            {
                _mouseDown = true;
                _pressPoint = e.GetPosition(this);
                _singleClickTimer.Interval = TimeSpan.FromMilliseconds(260);
                _singleClickTimer.Start();
            }
        }

        private void OnPreviewMouseMove(object sender, MouseEventArgs e)
        {
            if (!_mouseDown) return;
            if (e.LeftButton != MouseButtonState.Pressed)
            {
                _mouseDown = false;
                return;
            }
            Point p = e.GetPosition(this);
            if (Math.Abs(p.X - _pressPoint.X) > 5 || Math.Abs(p.Y - _pressPoint.Y) > 5)
            {
                _mouseDown = false;
                _singleClickTimer.Stop();
                try { DragMove(); } catch { }
                OnDragged();
            }
        }

        private void OnPreviewMouseLeftButtonUp(object sender, MouseButtonEventArgs e)
        {
            _mouseDown = false;
        }

        private void OnPreviewMouseRightButtonDown(object sender, MouseButtonEventArgs e)
        {
            if (_singleClickTimer.IsEnabled) _singleClickTimer.Stop();
            _mouseDown = false;
        }

        private void OnPreviewMouseWheel(object sender, MouseWheelEventArgs e)
        {
            if ((Keyboard.Modifiers & ModifierKeys.Control) != ModifierKeys.Control) return;
            double step = e.Delta > 0 ? 0.05 : -0.05;
            double next = Math.Round((_scale + step) * 100.0) / 100.0;
            ApplyScale(next);
            e.Handled = true;
        }

        private void SingleClickTimer_Tick(object sender, EventArgs e)
        {
            _singleClickTimer.Stop();
            HandleSingleClick();
        }

        private void OnDragged()
        {
            if (_walking) StopWalking(false);
            if (_sleeping)
            {
                _sleeping = false;
                _nextBlink = DateTime.Now.AddSeconds(RandomBetween(2, 4));
            }
            _singleClickTimer.Stop();
            SaveSettings();
            DateTime now = DateTime.Now;
            _idleShiftUntil = DateTime.MinValue;
            _nextChatter = now.AddSeconds(RandomBetween(45, 90));
            if (_rng.Next(0, 100) < 55)
            {
                Say(Speech.Pick(Speech.DropLines, _rng));
            }
        }

        // -----------------------------------------------------------------
        // Behaviour actions
        // -----------------------------------------------------------------
        private void HandleSingleClick()
        {
            Program.Trace("HandleSingleClick sleeping=" + _sleeping + " deduce=" + _deduceStage + " walking=" + _walking);
            if (_sleeping)
            {
                WakeUp();
                return;
            }
            if (_deduceStage != 0)
            {
                _deduceStage = 0;
                _deduceAt = DateTime.MinValue;
            }
            if (_walking) StopWalking(false);
            _ponderUntil = DateTime.MinValue;
            _idleShiftUntil = DateTime.MinValue;
            DateTime now = DateTime.Now;
            _happyUntil = _rng.Next(0, 100) < 35 ? now.AddMilliseconds(520) : DateTime.MinValue;
            Say(Speech.Pick(Speech.PokeLines, _rng));
        }

        private void HandleDoubleClick()
        {
            if (_sleeping) WakeUp();
            StartDeduction();
        }

        private void EnterSleep()
        {
            if (_walking) StopWalking(false);
            _deduceStage = 0;
            _deduceAt = DateTime.MinValue;
            _ponderUntil = DateTime.MinValue;
            _happyUntil = DateTime.MinValue;
            _idleShiftUntil = DateTime.MinValue;
            _sleeping = true;
            Say(Speech.Pick(Speech.SleepLines, _rng));
        }

        private void WakeUp()
        {
            _sleeping = false;
            _ponderUntil = DateTime.MinValue;
            _idleShiftUntil = DateTime.MinValue;
            DateTime now = DateTime.Now;
            _happyUntil = now.AddMilliseconds(820);
            _nextBlink = now.AddSeconds(RandomBetween(2.0, 4.0));
            Say(Speech.Pick(Speech.WakeLines, _rng));
        }

        private void StartDeduction()
        {
            if (_sleeping) _sleeping = false;
            if (_walking) StopWalking(false);
            _ponderUntil = DateTime.MinValue;
            _happyUntil = DateTime.MinValue;
            _idleShiftUntil = DateTime.MinValue;
            _deduceStage = 1;
            DateTime now = DateTime.Now;
            Say(Speech.Pick(Speech.DeduceOpeners, _rng));
            _deduceAt = now.AddMilliseconds(1750);
        }

        private void StartWalking()
        {
            if (_deduceStage != 0)
            {
                _deduceStage = 0;
                _deduceAt = DateTime.MinValue;
            }
            _sleeping = false;
            _ponderUntil = DateTime.MinValue;
            _happyUntil = DateTime.MinValue;
            _idleShiftUntil = DateTime.MinValue;
            Rect wa = GetWorkAreaForCurrentWindow();
            _walkDir = (Left + Width / 2.0 > wa.Left + wa.Width / 2.0) ? -1 : 1;
            _walking = true;
            _walkStartedMs = _clock.Elapsed.TotalMilliseconds;
            _flipScale.ScaleX = _walkDir;
            _walkEndsAt = DateTime.Now.AddSeconds(8.5);
            Say(Speech.Pick(Speech.WalkLines, _rng));
        }

        private void StopWalking(bool withLine)
        {
            if (!_walking) return;
            _walking = false;
            _flipScale.ScaleX = 1;
            SaveSettings();
            if (withLine) Say(Speech.Pick(Speech.WalkStopLines, _rng));
        }

        // -----------------------------------------------------------------
        // Harness wallet balance
        // -----------------------------------------------------------------
        private void StartBalanceQuery()
        {
            if (_balanceQuerying) return;
            if (_walking) StopWalking(false);
            if (_deduceStage != 0)
            {
                _deduceStage = 0;
                _deduceAt = DateTime.MinValue;
            }
            _sleeping = false;
            _ponderUntil = DateTime.MinValue;
            _happyUntil = DateTime.MinValue;
            _idleShiftUntil = DateTime.MinValue;
            _balanceQuerying = true;
            Say(Speech.BalanceQuerying);
            System.Threading.ThreadPool.QueueUserWorkItem(delegate
            {
                BalanceResult result = BalanceFetcher.Fetch();
                try
                {
                    Dispatcher.BeginInvoke(new Action(delegate { OnBalanceFetched(result); }));
                }
                catch { }
            });
        }

        private void OnBalanceFetched(BalanceResult result)
        {
            _balanceQuerying = false;
            if (!IsLoaded) return;
            _lastBalance = result;
            _lastBalanceAt = DateTime.Now;
            Program.Trace("balance result success=" + result.Success);
            if (result.Success)
            {
                UpdateMenuChecks();
                _settings.BalanceSummary = result.MenuText;
                SaveSettings();
                Say(result.BubbleText);
            }
            else
            {
                Say(result.ErrorText);
            }
        }

        private double Say(string text)
        {
            double sec = 2.0 + text.Length * 0.105;
            if (sec < 3.6) sec = 3.6;
            if (sec > 8.0) sec = 8.0;
            DateTime now = DateTime.Now;
            _talkPoseUntil = now.AddSeconds(sec);
            _bubble.Topmost = _settings.Topmost;
            _bubble.ShowMessage(text, sec);
            PositionBubble();
            if (_settings.Chatter) _nextChatter = now.AddSeconds(RandomBetween(50, 95));
            return sec;
        }

        private string ComputePose(DateTime now)
        {
            if (_sleeping) return "sleep";
            if (_balanceQuerying) return "magnify";
            if (_deduceStage == 1) return "think";
            if (_deduceStage == 2) return "magnify";
            if (now < _happyUntil) return "happy";
            if (_walking)
            {
                double walkSec = (_clock.Elapsed.TotalMilliseconds - _walkStartedMs) / 1000.0;
                int frame = ((int)(walkSec * WalkFps)) % WalkFrameCount;
                if (frame < 0) frame = 0;
                return "walk" + (frame + 1).ToString(CultureInfo.InvariantCulture);
            }
            if (now < _blinkUntil) return "blink";
            if (now < _talkPoseUntil) return ((int)(_clock.Elapsed.TotalSeconds * 7.2) % 2 == 0) ? "talk" : "talk2";
            if (now < _ponderUntil) return "think";
            if (now < _idleShiftUntil) return "idle2";
            return "idle";
        }

        // -----------------------------------------------------------------
        // Pose cross-fading
        // -----------------------------------------------------------------
        private void SetTargetPose(string key)
        {
            if (_pendingPose.Length > 0)
            {
                if (_pendingPose == key) return;
                CommitPending();
            }
            if (_shownPose == key) return;

            if (key == "blink" || _shownPose == "blink"
                || (key.StartsWith("talk") && _shownPose.StartsWith("talk"))
                || (key.StartsWith("walk") && _shownPose.StartsWith("walk")))
            {
                _shownPose = key;
                _imgBack.Source = _poseImages[key];
                _imgBack.Opacity = 1;
                _imgFront.Source = null;
                _imgFront.Opacity = 0;
                return;
            }

            _pendingPose = key;
            _imgFront.Source = _poseImages[key];
            _imgFront.Opacity = 0;
            _fadeStartMs = _clock.Elapsed.TotalMilliseconds;
            _fadeDurationMs = 180.0;
        }

        private void CommitPending()
        {
            _shownPose = _pendingPose;
            _imgBack.Source = _imgFront.Source;
            _imgBack.Opacity = 1;
            _imgFront.Source = null;
            _imgFront.Opacity = 0;
            _pendingPose = "";
        }

        // -----------------------------------------------------------------
        // Main animation / state tick
        // -----------------------------------------------------------------
        private void Tick(object sender, EventArgs e)
        {
            DateTime now = DateTime.Now;
            PollDebugCommand(now);
            double t = _clock.Elapsed.TotalSeconds;
            double dt = 0;
            if (_lastTick != DateTime.MinValue)
            {
                dt = (now - _lastTick).TotalSeconds;
                if (dt < 0) dt = 0;
                if (dt > 0.2) dt = 0.2;
            }
            _lastTick = now;

            // --- deduction sequence ---
            if (_deduceStage == 1 && now >= _deduceAt)
            {
                _deduceStage = 2;
                double sec = Say(Speech.Pick(Speech.DeduceConclusions, _rng));
                _deduceAt = now.AddSeconds(sec);
            }
            else if (_deduceStage == 2 && now >= _deduceAt)
            {
                _deduceStage = 0;
                _happyUntil = now.AddMilliseconds(520);
            }

            // --- walking ---
            if (_walking)
            {
                if (now >= _walkEndsAt)
                {
                    _walking = false;
                    _flipScale.ScaleX = 1;
                    Say(Speech.Pick(Speech.WalkDoneLines, _rng));
                    SaveSettings();
                }
                else
                {
                    Rect wa = GetWorkAreaForCurrentWindow();
                    double w = Width;
                    double minLeft = wa.Left + 8 - _idleLeftFrac * w;
                    double maxLeft = wa.Right - 8 - _idleRightFrac * w;
                    double nl = Left + _walkDir * 70.0 * dt;
                    if (nl <= minLeft) { nl = minLeft; _walkDir = 1; }
                    else if (nl >= maxLeft) { nl = maxLeft; _walkDir = -1; }
                    Left = nl;
                    _flipScale.ScaleX = _walkDir;
                }
            }

            // --- blink scheduling (now and then a quick double blink) ---
            if (now >= _nextBlink)
            {
                _nextBlink = now.AddSeconds(RandomBetween(2.4, 6.0));
                if (!_sleeping && _deduceStage == 0 && !_walking && !_balanceQuerying
                    && now >= _talkPoseUntil && now >= _happyUntil && now >= _ponderUntil)
                {
                    _blinkUntil = now.AddMilliseconds(125);
                    if (_rng.Next(0, 100) < 22)
                        _nextBlink = now.AddMilliseconds(RandomBetween(210, 290));
                }
            }

            // --- occasionally stare into space ---
            if (now >= _nextPonder)
            {
                if (!_sleeping && _deduceStage == 0 && !_walking && !_balanceQuerying
                    && now >= _talkPoseUntil && now >= _happyUntil && now >= _idleShiftUntil)
                {
                    _nextPonder = now.AddSeconds(RandomBetween(28, 65));
                    _ponderUntil = now.AddMilliseconds(2400);
                }
                else
                {
                    _nextPonder = now.AddSeconds(4);
                }
            }

            // --- subtle weight/head shift while idling ---
            if (now >= _nextIdleShift)
            {
                if (!_sleeping && _deduceStage == 0 && !_walking && !_balanceQuerying
                    && now >= _talkPoseUntil && now >= _happyUntil && now >= _ponderUntil
                    && now >= _blinkUntil)
                {
                    _nextIdleShift = now.AddSeconds(RandomBetween(7.5, 15));
                    _idleShiftUntil = now.AddMilliseconds(RandomBetween(1700, 3000));
                }
                else
                {
                    _nextIdleShift = now.AddSeconds(2.5);
                }
            }

            // --- rare idle chatter ---
            if (_settings.Chatter && now >= _nextChatter)
            {
                if (!_sleeping && _deduceStage == 0 && !_walking && !_balanceQuerying
                    && now >= _talkPoseUntil && now >= _happyUntil && now >= _ponderUntil
                    && now >= _idleShiftUntil)
                {
                    Say(Speech.Pick(Speech.IdleChatter, _rng));
                }
                else
                {
                    _nextChatter = now.AddSeconds(4);
                }
            }

            // --- pose selection and fade ---
            string target = ComputePose(now);
            SetTargetPose(target);
            if (_pendingPose.Length > 0)
            {
                double p = (_clock.Elapsed.TotalMilliseconds - _fadeStartMs) / _fadeDurationMs;
                if (p >= 1.0) CommitPending();
                else if (p > 0) _imgFront.Opacity = p * p * (3 - 2 * p);
            }

            // --- procedural body motion ---
            double sx = 1, sy = 1, rot = 0, ty = 0, tx = 0;
            if (_sleeping)
            {
                double sl = Math.Sin(t * Math.PI * 2.0 / 5.2);
                sy = 1 + 0.016 * sl;
                sx = 1 - 0.007 * sl;
                rot = 0.45 * sl;
                ty = -1.2 * sl;
                tx = 0.5 * sl;
            }
            else if (_walking)
            {
                // Twelve-frame step cycle at 12 fps (one full cycle per second).
                double wp = ((t - _walkStartedMs / 1000.0) * WalkFps / WalkFrameCount) % 1.0;
                if (wp < 0) wp += 1.0;
                double cyc = wp * Math.PI * 2.0;
                double s = Math.Sin(cyc);
                // Rise as the swing leg comes up, sink on each contact; lean
                // into the direction of travel and shift weight onto the stance leg.
                ty = -3.4 * Math.Abs(s) - 0.6;
                rot = 1.15 + 1.35 * s;
                tx = 1.8 * s;
            }
            else
            {
                // Layered slow oscillations: breathing, a slow postural sway and a
                // tiny weight shift.  Different periods keep it from looking mechanical.
                double b1 = Math.Sin(t * Math.PI * 2.0 / 4.2);
                double b2 = Math.Sin(t * Math.PI * 2.0 / 6.9 + 1.1);
                sy = 1 + 0.011 * b1 + 0.003 * b2;
                sx = 1 - 0.005 * b1 - 0.002 * b2;
                rot = 0.34 * Math.Sin(t * Math.PI * 2.0 / 7.1) + 0.14 * Math.Sin(t * Math.PI * 2.0 / 3.7 + 0.6);
                ty = -1.5 * b1 - 0.6 * b2;
                tx = 0.8 * Math.Sin(t * Math.PI * 2.0 / 8.3 + 0.4);
                if (target == "talk" || target == "talk2")
                {
                    ty -= 0.6 + 0.6 * Math.Abs(Math.Sin(t * Math.PI * 2.0 / 0.58));
                    rot += 0.35 * Math.Sin(t * Math.PI * 2.0 / 0.84);
                }
                if (target == "happy") ty -= Math.Abs(Math.Sin(t * Math.PI * 2.0 / 0.36)) * 7.0;
                if (target == "think") rot += 0.8;
                if (target == "magnify") rot += 0.8 * Math.Sin(t * Math.PI * 2.0 / 2.4);
                if (target == "idle2") rot += 0.5;
            }
            _bossScale.ScaleX = sx;
            _bossScale.ScaleY = sy;
            _swayRotate.Angle = rot;
            _bobTranslate.X = tx;
            _bobTranslate.Y = ty;
            if (!_walking && _flipScale.ScaleX != 1) _flipScale.ScaleX = 1;
        }

        // -----------------------------------------------------------------
        // Hit testing: transparent pixels should not block the desktop
        // -----------------------------------------------------------------
        private int AlphaAt(string key, int x, int y)
        {
            byte[] px;
            if (!_poseAlpha.TryGetValue(key, out px)) return 255;
            return px[(y * SourceSize + x) * 4 + 3];
        }

        private bool IsOpaqueAt(Point p)
        {
            if (p.X < 0 || p.Y < 0 || p.X >= Width || p.Y >= Height) return false;
            double fx = p.X / Width;
            double fy = p.Y / Height;
            if (_flipScale.ScaleX < 0) fx = 1.0 - fx;
            int ix = (int)(fx * SourceSize);
            int iy = (int)(fy * SourceSize);
            if (ix < 0) ix = 0;
            if (ix >= SourceSize) ix = SourceSize - 1;
            if (iy < 0) iy = 0;
            if (iy >= SourceSize) iy = SourceSize - 1;
            if (_shownPose.Length > 0 && AlphaAt(_shownPose, ix, iy) > 24) return true;
            if (_pendingPose.Length > 0 && _imgFront.Opacity > 0.05 && AlphaAt(_pendingPose, ix, iy) > 24) return true;
            return false;
        }

        private IntPtr WndProc(IntPtr hwnd, int msg, IntPtr wParam, IntPtr lParam, ref bool handled)
        {
            if (msg == Native.WM_NCHITTEST)
            {
                try
                {
                    long lp = lParam.ToInt64();
                    int sx = (short)(lp & 0xFFFF);
                    int sy = (short)((lp >> 16) & 0xFFFF);
                    Point p = PointFromScreen(new Point(sx, sy));
                    if (!IsOpaqueAt(p))
                    {
                        handled = true;
                        return Native.HTTRANSPARENT;
                    }
                }
                catch
                {
                }
            }
            return IntPtr.Zero;
        }

        // -----------------------------------------------------------------
        // Startup shortcut toggle
        // -----------------------------------------------------------------
        private void OnStartupToggle(object sender, RoutedEventArgs e)
        {
            try
            {
                if (StartupHelper.IsEnabled()) StartupHelper.Disable();
                else StartupHelper.Enable();
            }
            catch (Exception ex)
            {
                MessageBox.Show(this, "设置开机启动失败：\n" + ex.Message, "夏洛克桌宠", MessageBoxButton.OK, MessageBoxImage.Warning);
            }
            UpdateMenuChecks();
        }

        // -----------------------------------------------------------------
        // Local control channel. The Harness plugin and the developer test
        // hook both write one command at a time to petcmd.txt beside the exe.
        // (startup.log tracing is still gated by debug.flag.)
        // -----------------------------------------------------------------
        private void PollDebugCommand(DateTime now)
        {
            if ((now - _lastCommandCheck).TotalMilliseconds < 150) return;
            _lastCommandCheck = now;
            string path = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "petcmd.txt");
            if (!File.Exists(path)) return;
            string cmd = "";
            try
            {
                cmd = File.ReadAllText(path).Trim();
                File.Delete(path);
            }
            catch
            {
                return;
            }
            Program.Trace("debug command: " + cmd);
            if (cmd.Length == 0) return;
            string lower = cmd.ToLowerInvariant();
            if (lower == "click") HandleSingleClick();
            else if (lower == "double") HandleDoubleClick();
            else if (lower == "sleep") EnterSleep();
            else if (lower == "wake") WakeUp();
            else if (lower == "walk") StartWalking();
            else if (lower == "stopwalk") StopWalking(true);
            else if (lower == "balance") StartBalanceQuery();
            else if (lower == "quit") Close();
            else if (lower == "home")
            {
                if (_walking) StopWalking(false);
                MoveHome();
                SaveSettings();
                Say("收到。回到最佳观察位置。");
            }
            else if (lower == "menu" || lower == "openmenu")
            {
                if (ContextMenu != null)
                {
                    ContextMenu.PlacementTarget = this;
                    ContextMenu.Placement = PlacementMode.AbsolutePoint;
                    ContextMenu.HorizontalOffset = Left + Width * 0.5;
                    ContextMenu.VerticalOffset = Top + Height * 0.35;
                    ContextMenu.IsOpen = true;
                }
            }
            else if (lower == "closemenu")
            {
                if (ContextMenu != null) ContextMenu.IsOpen = false;
            }
            else if (cmd.StartsWith("echo:"))
            {
                Say(cmd.Substring(5));
            }
            else if (cmd.StartsWith("size:"))
            {
                double d;
                if (double.TryParse(cmd.Substring(5), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out d))
                    ApplyScale(d);
            }
            else if (cmd.StartsWith("pos:"))
            {
                string[] parts = cmd.Substring(4).Split(',');
                double x, y;
                if (parts.Length == 2
                    && double.TryParse(parts[0], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out x)
                    && double.TryParse(parts[1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out y))
                {
                    Left = x;
                    Top = y;
                    SaveSettings();
                }
            }
        }
    }
}
