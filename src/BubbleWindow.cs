using System;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Media.Effects;
using System.Windows.Shapes;
using System.Windows.Threading;

namespace SherlockPet
{
    /// <summary>A click-through, always-on-top speech bubble that floats above the pet.</summary>
    public sealed class BubbleWindow : Window
    {
        /// <summary>How far the tail tip sits above the bottom edge of this window (for positioning).</summary>
        public const double TipBottomInset = 20.0;

        private readonly TextBlock _text;
        private readonly DispatcherTimer _hideTimer;
        private readonly BubbleShape _shape;

        public BubbleWindow()
        {
            WindowStyle = WindowStyle.None;
            AllowsTransparency = true;
            Background = Brushes.Transparent;
            ShowInTaskbar = false;
            ShowActivated = false;
            Focusable = false;
            IsHitTestVisible = false;
            Topmost = true;
            ResizeMode = ResizeMode.NoResize;
            SizeToContent = SizeToContent.WidthAndHeight;
            WindowStartupLocation = WindowStartupLocation.Manual;
            Left = -10000;
            Top = -10000;

            _hideTimer = new DispatcherTimer();
            _hideTimer.Tick += HideTimer_Tick;

            Grid root = new Grid();
            root.Margin = new Thickness(22, 16, 22, TipBottomInset);

            Grid card = new Grid();
            LinearGradientBrush paper = new LinearGradientBrush();
            paper.StartPoint = new Point(0, 0);
            paper.EndPoint = new Point(0, 1);
            paper.GradientStops.Add(new GradientStop(Color.FromRgb(0xFF, 0xFD, 0xF6), 0));
            paper.GradientStops.Add(new GradientStop(Color.FromRgb(0xFA, 0xF0, 0xD9), 1));
            paper.Freeze();

            _shape = new BubbleShape();
            _shape.Fill = paper;
            _shape.Stroke = new SolidColorBrush(Color.FromRgb(0x37, 0x2F, 0x33));
            _shape.StrokeThickness = 2.3;
            _shape.TailHeight = 15;
            _shape.TailWidth = 26;
            _shape.CornerRadius = 19;
            DropShadowEffect shadow = new DropShadowEffect();
            shadow.Color = Color.FromRgb(0x1C, 0x18, 0x24);
            shadow.BlurRadius = 20;
            shadow.ShadowDepth = 4;
            shadow.Direction = 270;
            shadow.Opacity = 0.36;
            _shape.Effect = shadow;
            card.Children.Add(_shape);

            StackPanel panel = new StackPanel();
            panel.Margin = new Thickness(21, 10, 21, 11 + _shape.TailHeight);
            panel.MinWidth = 180;

            TextBlock header = new TextBlock();
            header.Text = "S H E R L O C K   H O L M E S";
            header.FontFamily = new FontFamily("Georgia");
            header.FontSize = 10.5;
            header.FontWeight = FontWeights.Bold;
            header.Foreground = new SolidColorBrush(Color.FromRgb(0xA0, 0x79, 0x36));
            panel.Children.Add(header);

            Border rule = new Border();
            rule.Height = 1;
            rule.Margin = new Thickness(0, 4, 0, 7);
            rule.Background = new SolidColorBrush(Color.FromArgb(120, 0xB8, 0x9A, 0x5B));
            panel.Children.Add(rule);

            _text = new TextBlock();
            _text.FontFamily = new FontFamily("Microsoft YaHei UI");
            _text.FontSize = 16.5;
            _text.Foreground = new SolidColorBrush(Color.FromRgb(0x2C, 0x24, 0x2E));
            _text.TextWrapping = TextWrapping.Wrap;
            _text.MaxWidth = 300;
            _text.LineHeight = 26;
            _text.LineStackingStrategy = LineStackingStrategy.BlockLineHeight;
            _text.Text = "";
            panel.Children.Add(_text);

            card.Children.Add(panel);
            root.Children.Add(card);
            Content = root;
        }

        protected override void OnSourceInitialized(EventArgs e)
        {
            base.OnSourceInitialized(e);
            IntPtr hwnd = new WindowInteropHelper(this).Handle;
            Native.AddExStyle(hwnd, Native.WS_EX_TRANSPARENT | Native.WS_EX_NOACTIVATE | Native.WS_EX_TOOLWINDOW);
        }

        public void ShowMessage(string text, double seconds)
        {
            _hideTimer.Stop();
            if (string.IsNullOrEmpty(text)) return;
            _text.Text = text;
            bool wasVisible = IsVisible;
            BeginAnimation(OpacityProperty, null);
            Opacity = wasVisible ? 1.0 : 0.0;
            if (!wasVisible)
            {
                Show();
            }
            UpdateLayout();
            DoubleAnimation fade = new DoubleAnimation(Opacity, 1.0, TimeSpan.FromMilliseconds(140));
            fade.EasingFunction = new QuadraticEase { EasingMode = EasingMode.EaseOut };
            BeginAnimation(OpacityProperty, fade);
            _hideTimer.Interval = TimeSpan.FromSeconds(Math.Max(1.0, seconds));
            _hideTimer.Start();
        }

        public void HideNow()
        {
            _hideTimer.Stop();
            BeginAnimation(OpacityProperty, null);
            Opacity = 0;
            Hide();
        }

        private void HideTimer_Tick(object sender, EventArgs e)
        {
            _hideTimer.Stop();
            double from = Opacity;
            DoubleAnimation fade = new DoubleAnimation(from, 0.0, TimeSpan.FromMilliseconds(210));
            fade.Completed += delegate
            {
                if (!_hideTimer.IsEnabled)
                {
                    BeginAnimation(OpacityProperty, null);
                    Opacity = 0;
                    Hide();
                }
            };
            BeginAnimation(OpacityProperty, fade);
        }
    }

    /// <summary>Custom drawn rounded speech bubble with a little pointer tail.</summary>
    public sealed class BubbleShape : FrameworkElement
    {
        public Brush Fill { get; set; }
        public Brush Stroke { get; set; }
        public double StrokeThickness { get; set; }
        public double TailHeight { get; set; }
        public double TailWidth { get; set; }
        public double CornerRadius { get; set; }

        protected override Size MeasureOverride(Size availableSize)
        {
            return new Size(0, 0);
        }

        protected override void OnRender(DrawingContext dc)
        {
            double w = ActualWidth;
            double hAll = ActualHeight;
            if (w <= 2 || hAll <= 2 || Fill == null) return;
            double tail = TailHeight;
            double h = hAll - tail;
            double r = Math.Min(CornerRadius, h / 2.0);
            double c = w / 2.0;
            double tw = TailWidth / 2.0;

            StreamGeometry g = new StreamGeometry();
            using (StreamGeometryContext ctx = g.Open())
            {
                ctx.BeginFigure(new Point(r, 0), true, true);
                ctx.LineTo(new Point(w - r, 0), true, false);
                ctx.ArcTo(new Point(w, r), new Size(r, r), 0, false, SweepDirection.Clockwise, true, false);
                ctx.LineTo(new Point(w, h - r), true, false);
                ctx.ArcTo(new Point(w - r, h), new Size(r, r), 0, false, SweepDirection.Clockwise, true, false);
                ctx.LineTo(new Point(c + tw, h), true, false);
                ctx.LineTo(new Point(c, hAll), true, false);
                ctx.LineTo(new Point(c - tw, h), true, false);
                ctx.LineTo(new Point(r, h), true, false);
                ctx.ArcTo(new Point(0, h - r), new Size(r, r), 0, false, SweepDirection.Clockwise, true, false);
                ctx.LineTo(new Point(0, r), true, false);
                ctx.ArcTo(new Point(r, 0), new Size(r, r), 0, false, SweepDirection.Clockwise, true, false);
            }
            g.Freeze();

            Pen pen = null;
            if (Stroke != null && StrokeThickness > 0)
            {
                pen = new Pen(Stroke, StrokeThickness);
                pen.LineJoin = PenLineJoin.Round;
            }
            dc.DrawGeometry(Fill, pen, g);
        }
    }
}
