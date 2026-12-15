using System;
using System.IO;
using System.Reflection;

namespace SherlockPet
{
    /// <summary>创建/删除“开机自启”快捷方式（当前用户的 Startup 文件夹）。</summary>
    internal static class StartupHelper
    {
        public static string ShortcutPath
        {
            get
            {
                string startup = Environment.GetFolderPath(Environment.SpecialFolder.Startup);
                return Path.Combine(startup, "SherlockDeskPet.lnk");
            }
        }

        public static bool IsEnabled()
        {
            try { return File.Exists(ShortcutPath); }
            catch { return false; }
        }

        public static void Enable()
        {
            string exe = Assembly.GetExecutingAssembly().Location;
            Type shellType = Type.GetTypeFromProgID("WScript.Shell");
            if (shellType == null) throw new InvalidOperationException("WScript.Shell 不可用");
            dynamic shell = Activator.CreateInstance(shellType);
            dynamic link = shell.CreateShortcut(ShortcutPath);
            link.TargetPath = exe;
            link.WorkingDirectory = AppDomain.CurrentDomain.BaseDirectory;
            link.Description = "夏洛克桌宠";
            link.IconLocation = exe + ",0";
            link.Save();
        }

        public static void Disable()
        {
            if (File.Exists(ShortcutPath)) File.Delete(ShortcutPath);
        }
    }
}
