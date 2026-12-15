using System;
using System.IO;
using System.Threading;
using System.Windows;
using System.Windows.Threading;

namespace SherlockPet
{
    internal static class Program
    {
        private static bool _traceChecked;
        private static bool _traceEnabled;

        internal static void Trace(string message)
        {
            try
            {
                if (!_traceChecked)
                {
                    _traceChecked = true;
                    _traceEnabled = File.Exists(Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "debug.flag"));
                }
                if (_traceEnabled)
                {
                    File.AppendAllText(Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "startup.log"),
                        DateTime.Now.ToString("HH:mm:ss.fff") + "  " + message + "\r\n");
                }
            }
            catch { }
        }

        [STAThread]
        private static void Main()
        {
            Trace("Main start");
            bool createdNew = true;
            Mutex mutex = null;
            try
            {
                mutex = new Mutex(true, "Local\\SherlockDeskPet.SingleInstance", out createdNew);
            }
            catch
            {
                createdNew = true;
            }

            if (!createdNew)
            {
                MessageBox.Show("夏洛克已经在你的桌面上等你了。\n找找屏幕角落，或者右键他打开菜单。",
                    "夏洛克桌宠", MessageBoxButton.OK, MessageBoxImage.Information);
                return;
            }
            Trace("mutex acquired");

            AppDomain.CurrentDomain.UnhandledException += delegate(object s, UnhandledExceptionEventArgs ev)
            {
                WriteError(ev.ExceptionObject);
            };

            try
            {
                Trace("before Application");
                Application app = new Application();
                Trace("after Application");
                app.ShutdownMode = ShutdownMode.OnMainWindowClose;
                app.DispatcherUnhandledException += delegate(object s, DispatcherUnhandledExceptionEventArgs ev)
                {
                    WriteError(ev.Exception);
                    ev.Handled = true;
                    try
                    {
                        MessageBox.Show("夏洛克遇到了一点小意外：\n" + ev.Exception.Message,
                            "夏洛克桌宠", MessageBoxButton.OK, MessageBoxImage.Warning);
                    }
                    catch { }
                };

                Trace("before Settings.Load");
                Settings settings = Settings.Load();
                Trace("before PetWindow");
                PetWindow window = new PetWindow(settings);
                Trace("after PetWindow");
                app.MainWindow = window;
                Trace("before app.Run");
                app.Run(window);
                Trace("after app.Run");
            }
            catch (Exception ex)
            {
                Trace("exception in Main: " + ex);
                WriteError(ex);
                try
                {
                    MessageBox.Show("夏洛克没能成功出场：\n" + ex.Message,
                        "夏洛克桌宠", MessageBoxButton.OK, MessageBoxImage.Error);
                }
                catch { }
            }
            finally
            {
                if (mutex != null)
                {
                    try { mutex.ReleaseMutex(); } catch { }
                    try { mutex.Close(); } catch { }
                }
            }
        }

        private static void WriteError(object ex)
        {
            try
            {
                string p = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "error.log");
                File.AppendAllText(p, DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + "  " + ex + "\r\n\r\n");
            }
            catch { }
        }
    }
}
