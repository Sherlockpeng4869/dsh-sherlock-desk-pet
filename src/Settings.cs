using System;
using System.Globalization;
using System.IO;
using System.Text;

namespace SherlockPet
{
    /// <summary>Tiny hand-editable settings file stored next to the executable.</summary>
    public sealed class Settings
    {
        public double Left = double.NaN;
        public double Top = double.NaN;
        public bool Topmost = true;
        public bool Chatter = true;
        public double Scale = 0.55;
        public string BalanceSummary = "";

        private static string FilePath
        {
            get
            {
                string dir = AppDomain.CurrentDomain.BaseDirectory;
                return Path.Combine(dir, "settings.ini");
            }
        }

        public static Settings Load()
        {
            Settings s = new Settings();
            try
            {
                if (!File.Exists(FilePath)) return s;
                foreach (string raw in File.ReadAllLines(FilePath))
                {
                    string line = raw.Trim();
                    if (line.Length == 0 || line.StartsWith("#")) continue;
                    int eq = line.IndexOf('=');
                    if (eq <= 0) continue;
                    string k = line.Substring(0, eq).Trim();
                    string v = line.Substring(eq + 1).Trim();
                    double d;
                    switch (k.ToLowerInvariant())
                    {
                        case "left":
                            if (double.TryParse(v, NumberStyles.Float, CultureInfo.InvariantCulture, out d)) s.Left = d;
                            break;
                        case "top":
                            if (double.TryParse(v, NumberStyles.Float, CultureInfo.InvariantCulture, out d)) s.Top = d;
                            break;
                        case "topmost":
                            s.Topmost = v == "1" || v.ToLowerInvariant() == "true";
                            break;
                        case "chatter":
                            s.Chatter = v == "1" || v.ToLowerInvariant() == "true";
                            break;
                        case "scale":
                            if (double.TryParse(v, NumberStyles.Float, CultureInfo.InvariantCulture, out d)
                                && d >= 0.35 && d <= 1.25)
                                s.Scale = d;
                            break;
                        case "balance_summary":
                            s.BalanceSummary = v;
                            break;
                    }
                }
            }
            catch
            {
                // A broken settings file must never stop the pet from starting.
            }
            return s;
        }

        public void Save()
        {
            try
            {
                StringBuilder sb = new StringBuilder();
                sb.AppendLine("# Sherlock desktop pet settings");
                sb.AppendLine("left=" + Left.ToString("R", CultureInfo.InvariantCulture));
                sb.AppendLine("top=" + Top.ToString("R", CultureInfo.InvariantCulture));
                sb.AppendLine("topmost=" + (Topmost ? "1" : "0"));
                sb.AppendLine("chatter=" + (Chatter ? "1" : "0"));
                sb.AppendLine("scale=" + Scale.ToString("R", CultureInfo.InvariantCulture));
                sb.AppendLine("balance_summary=" + (BalanceSummary ?? ""));
                File.WriteAllText(FilePath, sb.ToString(), new UTF8Encoding(false));
            }
            catch
            {
                // Settings are a convenience; ignore write errors (e.g. read-only folder).
            }
        }
    }
}
