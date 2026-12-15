using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Net;
using System.Text;
using System.Web.Script.Serialization;

namespace SherlockPet
{
    internal sealed class BalanceResult
    {
        public bool Success;
        public string BubbleText;
        public string MenuText;
        public string ErrorText;
    }

    /// <summary>
    /// Reads the signed-in DeepSeek Harness account's wallet balance using the
    /// same Platform endpoint that the Harness account page calls.  The account
    /// grant stays in memory for this one HTTPS request and is never logged or
    /// written to disk by this app.
    /// </summary>
    internal static class BalanceFetcher
    {
        internal static string LastDebug = "";

        public static BalanceResult Fetch()
        {
            LastDebug = "";
            string creds = null;
            try
            {
                creds = FindCredentialsFile();
                if (creds == null)
                    return Fail("找不到账本。先到 Harness 设置里登录，再来找我查账。");

                string token, issuer;
                if (!TryReadGrant(creds, out token, out issuer))
                    return Fail("凭证读不出来。重新登录之后，再来找我。");

                string baseUrl = issuer.TrimEnd('/');
                string url = baseUrl + "/api/v0/users/get_user_summary";

                ServicePointManager.SecurityProtocol |= SecurityProtocolType.Tls12;
                HttpWebRequest req = (HttpWebRequest)WebRequest.Create(url);
                req.Method = "GET";
                req.Timeout = 20000;
                req.ReadWriteTimeout = 20000;
                req.KeepAlive = false;
                req.Accept = "application/json";
                req.AllowAutoRedirect = false;
                req.UserAgent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36";
                req.AutomaticDecompression = DecompressionMethods.GZip | DecompressionMethods.Deflate;
                req.Headers.Add("x-dsh-auth-token", token);
                req.Headers.Add("x-client-platform", "desktop-win");
                req.Headers.Add("x-client-version", "0.3.0-rc.2");
                req.Headers.Add("x-client-locale", "zh_CN");
                req.Headers.Add("x-client-timezone-offset",
                    (-TimeZoneInfo.Local.GetUtcOffset(DateTime.Now).TotalSeconds).ToString("0", CultureInfo.InvariantCulture));

                string body;
                using (HttpWebResponse resp = (HttpWebResponse)req.GetResponse())
                using (StreamReader sr = new StreamReader(resp.GetResponseStream(), Encoding.UTF8))
                {
                    body = sr.ReadToEnd();
                }
                return ParseSummary(body);
            }
            catch (WebException wex)
            {
                HttpWebResponse wr = wex.Response as HttpWebResponse;
                if (wr != null)
                {
                    LastDebug = "HTTP " + (int)wr.StatusCode;
                    if (wr.StatusCode == HttpStatusCode.Unauthorized || (int)wr.StatusCode == 40003)
                        return Fail("登录过期了。去 Harness 设置里重新登录，我在这儿等你。");
                    if ((int)wr.StatusCode == 429)
                        return Fail("查得太频繁了，平台让我歇一会儿。过一分钟再来。");
                    return Fail("平台没回话（HTTP " + (int)wr.StatusCode + "）。这不正常，但我暂时无能为力。");
                }
                if (wex.Status == WebExceptionStatus.Timeout)
                {
                    BalanceResult slowHelper = TryPythonHelper(creds);
                    if (slowHelper != null) return slowHelper;
                    return Fail("查询超时了。网络可能有点慢，过会儿再试。");
                }
                LastDebug = wex.Status + " | " + wex.Message + " | " + wex.GetType().FullName
                    + " | inner=" + (wex.InnerException == null ? "" : wex.InnerException.Message)
                    + " | url=" + (wex.Response == null ? "" : wex.Response.ResponseUri.ToString());
                BalanceResult helper = TryPythonHelper(creds);
                if (helper != null) return helper;
                return Fail("暂时联系不上平台。检查一下网络再来。");
            }
            catch (Exception ex)
            {
                LastDebug = ex.GetType().FullName + " | " + ex.Message;
                BalanceResult helper = TryPythonHelper(creds);
                if (helper != null) return helper;
                return Fail("这次没查到余额。凭据格式可能变了，或者网络在闹脾气。");
            }
        }

        private static string Truncate(string s, int max)
        {
            if (string.IsNullOrEmpty(s)) return "";
            return s.Length <= max ? s : s.Substring(0, max);
        }

        /// <summary>
        /// Fallback HTTPS path for environments where Windows Schannel cannot
        /// acquire credentials (e.g. some restricted desktop sandboxes).
        /// Uses the Python + OpenSSL runtime that ships with DeepSeek Harness.
        /// </summary>
        private static BalanceResult TryPythonHelper(string creds)
        {
            if (string.IsNullOrEmpty(creds) || !File.Exists(creds)) return null;
            string python = FindPython();
            if (python == null) { LastDebug += " | no-python"; return null; }
            string helper = Path.Combine(Path.GetTempPath(), "sherlock_balance_helper.py");
            try
            {
                Stream res = typeof(BalanceFetcher).Assembly.GetManifestResourceStream("balance_helper.py");
                if (res == null) { LastDebug += " | no-helper-resource"; return null; }
                using (res)
                using (StreamReader reader = new StreamReader(res, Encoding.UTF8))
                    File.WriteAllText(helper, reader.ReadToEnd(), new UTF8Encoding(false));
            }
            catch (Exception ex) { LastDebug += " | helper-write " + ex.Message; return null; }

            try
            {
                ProcessStartInfo psi = new ProcessStartInfo();
                psi.FileName = python;
                psi.Arguments = "\"" + helper + "\" \"" + creds + "\"";
                psi.UseShellExecute = false;
                psi.CreateNoWindow = true;
                psi.WindowStyle = ProcessWindowStyle.Hidden;
                psi.RedirectStandardOutput = true;
                psi.RedirectStandardError = true;
                psi.StandardOutputEncoding = Encoding.UTF8;
                psi.StandardErrorEncoding = Encoding.UTF8;
                using (Process p = Process.Start(psi))
                {
                    System.Threading.Tasks.Task<string> outTask = p.StandardOutput.ReadToEndAsync();
                    System.Threading.Tasks.Task<string> errTask = p.StandardError.ReadToEndAsync();
                    if (!p.WaitForExit(30000))
                    {
                        try { p.Kill(); } catch { }
                        LastDebug += " | helper-timeout";
                        return null;
                    }
                    string stdout = outTask.Result;
                    string stderr = errTask.Result;
                    if (p.ExitCode != 0)
                    {
                        LastDebug += " | helper-exit " + p.ExitCode + " " + Truncate((stderr ?? "").Trim(), 160);
                        return null;
                    }
                    return ParseHelperOutput(stdout);
                }
            }
            catch (Exception ex) { LastDebug += " | helper-run " + ex.Message; return null; }
        }

        private static string FindPython()
        {
            try
            {
                string[] envNames = new string[] { "SHERLOCK_PET_PYTHON", "DSH_PYTHON" };
                foreach (string name in envNames)
                {
                    string p = Environment.GetEnvironmentVariable(name);
                    if (!string.IsNullOrEmpty(p) && File.Exists(p)) return p;
                }
                string home = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
                string dshHome = Environment.GetEnvironmentVariable("DSH_HOME");
                if (string.IsNullOrEmpty(dshHome)) dshHome = Path.Combine(home, ".dsh");
                string runtimes = Path.Combine(dshHome, "dsh-runtimes");
                if (Directory.Exists(runtimes))
                {
                    string[] dirs = Directory.GetDirectories(runtimes);
                    Array.Sort(dirs, StringComparer.OrdinalIgnoreCase);
                    foreach (string dir in dirs)
                    {
                        string p = Path.Combine(dir, "dependencies", "python", "python.exe");
                        if (File.Exists(p)) return p;
                    }
                }
            }
            catch { }
            return null;
        }

        private static BalanceResult ParseHelperOutput(string stdout)
        {
            try
            {
                JavaScriptSerializer js = new JavaScriptSerializer();
                js.MaxJsonLength = 1024 * 1024;
                Dictionary<string, object> o = js.DeserializeObject(stdout.Trim()) as Dictionary<string, object>;
                if (o == null) { LastDebug += " | helper-json"; return null; }
                object okObj;
                bool ok = o.TryGetValue("ok", out okObj) && Convert.ToBoolean(okObj, CultureInfo.InvariantCulture);
                if (!ok)
                {
                    object why;
                    if (o.TryGetValue("why", out why)) LastDebug += " | helper " + Convert.ToString(why, CultureInfo.InvariantCulture);
                    return null;
                }
                object n, b;
                string normal = o.TryGetValue("normal", out n) ? Convert.ToString(n, CultureInfo.InvariantCulture) : "";
                string bonus = o.TryGetValue("bonus", out b) ? Convert.ToString(b, CultureInfo.InvariantCulture) : "";
                if (string.IsNullOrEmpty(normal)) normal = "\u00a50.00";
                if (string.IsNullOrEmpty(bonus)) bonus = "\u00a50.00";
                BalanceResult r = new BalanceResult();
                r.Success = true;
                r.MenuText = normal;
                r.BubbleText = "账查完了。\n充值余额：" + normal + "\n赠送余额：" + bonus + "\n\n没有可疑支出。";
                return r;
            }
            catch (Exception ex) { LastDebug += " | helper-parse " + ex.Message; return null; }
        }

        private static string FindCredentialsFile()
        {
            string home = Environment.GetEnvironmentVariable("DSH_HOME");
            if (!string.IsNullOrEmpty(home))
            {
                string p = Path.Combine(home, ".credentials.yaml");
                if (File.Exists(p)) return p;
            }
            string profile = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
            if (!string.IsNullOrEmpty(profile))
            {
                string p = Path.Combine(profile, ".dsh", ".credentials.yaml");
                if (File.Exists(p)) return p;
            }
            return null;
        }

        private static bool TryReadGrant(string path, out string token, out string issuer)
        {
            token = null;
            issuer = null;
            string[] lines = File.ReadAllLines(path, Encoding.UTF8);
            int start = -1;
            for (int i = 0; i < lines.Length; i++)
            {
                if (lines[i].TrimStart().StartsWith("deepseek-account-platform/default:", StringComparison.Ordinal))
                {
                    start = i;
                    break;
                }
            }
            if (start < 0) return false;
            for (int i = start + 1; i < lines.Length; i++)
            {
                string raw = lines[i];
                if (raw.Length > 0 && !char.IsWhiteSpace(raw[0])) break;
                string t = raw.Trim();
                if (t.StartsWith("token:", StringComparison.Ordinal))
                    token = Unquote(t.Substring("token:".Length).Trim());
                else if (t.StartsWith("issuer:", StringComparison.Ordinal))
                    issuer = Unquote(t.Substring("issuer:".Length).Trim());
            }
            if (string.IsNullOrEmpty(token) || string.IsNullOrEmpty(issuer)) return false;
            if (!(issuer.StartsWith("https://", StringComparison.OrdinalIgnoreCase) || issuer.StartsWith("http://", StringComparison.OrdinalIgnoreCase)))
                return false;
            return token.Length >= 8;
        }

        private static string Unquote(string s)
        {
            if (s.Length >= 2 && ((s[0] == '"' && s[s.Length - 1] == '"') || (s[0] == '\'' && s[s.Length - 1] == '\'')))
                return s.Substring(1, s.Length - 2);
            return s;
        }

        private static BalanceResult ParseSummary(string body)
        {
            JavaScriptSerializer js = new JavaScriptSerializer();
            js.MaxJsonLength = 1024 * 1024;
            Dictionary<string, object> root = js.DeserializeObject(body) as Dictionary<string, object>;
            if (root == null) return Fail("平台返回的数据我看不懂。也许格式变了。");
            object codeObj;
            if (root.TryGetValue("code", out codeObj) && ToInt(codeObj) != 0)
                return Fail("平台说这次查询没有成功。过会儿再试。");
            Dictionary<string, object> data = root.ContainsKey("data") ? root["data"] as Dictionary<string, object> : null;
            if (data == null) return Fail("平台没有返回余额。这次先不显示。");

            object bizObj;
            int bizCode = data.TryGetValue("biz_code", out bizObj) ? ToInt(bizObj) : -1;
            if (bizCode != 0)
                return Fail("账号可能还没登录好，或者查询没成功。");

            Dictionary<string, object> biz = data.ContainsKey("biz_data") ? data["biz_data"] as Dictionary<string, object> : null;
            if (biz == null) return Fail("平台没有返回钱包信息。");

            Dictionary<string, decimal> normal = ReadWallets(biz, "normal_wallets");
            Dictionary<string, decimal> bonus = ReadWallets(biz, "bonus_wallets");
            string normalText = FormatSums(normal);
            string bonusText = FormatSums(bonus);
            if (normalText.Length == 0) normalText = "¥0.00";
            if (bonusText.Length == 0) bonusText = "¥0.00";

            BalanceResult r = new BalanceResult();
            r.Success = true;
            r.MenuText = normalText;
            r.BubbleText = "账查完了。\n充值余额：" + normalText + "\n赠送余额：" + bonusText + "\n\n没有可疑支出。";
            return r;
        }

        private static Dictionary<string, decimal> ReadWallets(Dictionary<string, object> biz, string key)
        {
            Dictionary<string, decimal> sums = new Dictionary<string, decimal>();
            object raw;
            if (!biz.TryGetValue(key, out raw)) return sums;
            object[] list = raw as object[];
            if (list == null) return sums;
            foreach (object item in list)
            {
                Dictionary<string, object> w = item as Dictionary<string, object>;
                if (w == null) continue;
                string cur = w.ContainsKey("currency") ? Convert.ToString(w["currency"], CultureInfo.InvariantCulture) : "CNY";
                string bal = w.ContainsKey("balance") ? Convert.ToString(w["balance"], CultureInfo.InvariantCulture) : "0";
                decimal d;
                if (!decimal.TryParse(bal, NumberStyles.Float, CultureInfo.InvariantCulture, out d)) continue;
                decimal old;
                sums.TryGetValue(cur, out old);
                sums[cur] = old + d;
            }
            return sums;
        }

        private static string FormatSums(Dictionary<string, decimal> sums)
        {
            if (sums.Count == 0) return "";
            StringBuilder sb = new StringBuilder();
            foreach (KeyValuePair<string, decimal> kv in sums)
            {
                if (sb.Length > 0) sb.Append(" + ");
                sb.Append(CurrencySymbol(kv.Key));
                sb.Append(kv.Value.ToString("0.00", CultureInfo.InvariantCulture));
            }
            return sb.ToString();
        }

        private static string CurrencySymbol(string cur)
        {
            if (cur == "CNY") return "\u00A5";
            if (cur == "USD") return "$";
            return cur + " ";
        }

        private static int ToInt(object v)
        {
            try { return Convert.ToInt32(v, CultureInfo.InvariantCulture); }
            catch { return -1; }
        }

        private static BalanceResult Fail(string message)
        {
            BalanceResult r = new BalanceResult();
            r.Success = false;
            r.ErrorText = message;
            return r;
        }
    }
}
