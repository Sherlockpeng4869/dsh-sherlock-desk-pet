# Read-only probe of the DeepSeek Harness / Platform wallet endpoint.
# Never prints the token.
import json, os, re, ssl, sys, time, urllib.request, urllib.error

_home = os.environ.get("DSH_HOME") or os.path.join(os.path.expanduser("~"), ".dsh")
creds_path = os.path.join(_home, ".credentials.yaml")
text = open(creds_path, "r", encoding="utf-8").read()
m = re.search(r"(?m)^  deepseek-account-platform/default:\s*\n((?:    .*\n?)+)", text)
if not m:
    print("NO_ACCOUNT_BLOCK")
    sys.exit(1)
block = m.group(1)
tokm = re.search(r"(?m)^\s+token:\s*(\S+)\s*$", block)
issm = re.search(r"(?m)^\s+issuer:\s*(\S+)\s*$", block)
if not tokm or not issm:
    print("NO_TOKEN_OR_ISSUER")
    sys.exit(1)
token = tokm.group(1).strip('"\'')
issuer = issm.group(1).strip('"\'')
print("issuer host:", issuer.split("//")[-1].split("/")[0], "token length:", len(token))

url = issuer.rstrip("/") + "/api/v0/users/get_user_summary"
headers = {
    "accept": "application/json",
    "x-dsh-auth-token": token,
    "x-client-bundle-id": "",
    "x-client-platform": "desktop-win",
    "x-client-version": "0.3.0-rc.2",
    "x-client-locale": "zh_CN",
    "x-client-timezone-offset": "-28800",
    "origin": issuer.rstrip("/"),
    "referer": issuer.rstrip("/") + "/",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36",
}
req = urllib.request.Request(url, headers=headers, method="GET")
try:
    with urllib.request.urlopen(req, timeout=25, context=ssl.create_default_context()) as r:
        body = r.read(65536).decode("utf-8", "replace")
        print("HTTP", r.status, "len", len(body))
        try:
            j = json.loads(body)
            print("top keys:", list(j.keys()))
            print("code", j.get("code"))
            data = j.get("data")
            if isinstance(data, dict):
                print("biz_code", data.get("biz_code"))
                biz = data.get("biz_data")
                if isinstance(biz, dict):
                    print("biz keys:", list(biz.keys()))
                    print("normal_wallets:", biz.get("normal_wallets"))
                    print("bonus_wallets:", biz.get("bonus_wallets"))
                else:
                    print("biz type:", type(biz).__name__)
            else:
                print("message:", j.get("message") or j.get("msg"))
        except Exception as e:
            print("JSON parse failed:", type(e).__name__)
except urllib.error.HTTPError as e:
    print("HTTPError", e.code)
    try:
        print(e.read(500).decode("utf-8", "replace")[:300])
    except Exception:
        pass
except Exception as e:
    print("ERROR", type(e).__name__, str(e)[:200])
