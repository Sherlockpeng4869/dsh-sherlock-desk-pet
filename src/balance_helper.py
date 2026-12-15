# -*- coding: utf-8 -*-
"""OpenSSL-based wallet lookup used only as a fallback by SherlockPet.

Some Windows sandboxes break Schannel's AcquireCredentialsHandle, which makes
.NET/WinHTTP/curl HTTPS fail with SEC_E_NO_CREDENTIALS even though the network
is fine.  The DSH Python runtime ships its own OpenSSL, so when the normal .NET
request fails we run this tiny helper with the signed-in credentials file.
It prints one JSON object and never prints the token.
"""
import json
import ssl
import sys
import time
import urllib.error
import urllib.request
from decimal import Decimal

ACCOUNT = "deepseek-account-platform/default:"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/140.0 Safari/537.36")


def emit(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=True))
    sys.stdout.flush()


def read_grant(path):
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    start = -1
    for i, line in enumerate(lines):
        if line.lstrip().startswith(ACCOUNT):
            start = i
            break
    if start < 0:
        return None, None
    token = None
    issuer = None
    for raw in lines[start + 1:]:
        if raw and not raw[0].isspace():
            break
        t = raw.strip()
        if t.startswith("token:"):
            token = t[6:].strip().strip("\"'")
        elif t.startswith("issuer:"):
            issuer = t[7:].strip().strip("\"'")
    if not token or not issuer:
        return None, None
    if not issuer.lower().startswith(("http://", "https://")):
        return None, None
    return token, issuer


def wallet_sums(biz, key):
    out = {}
    for w in biz.get(key) or []:
        if not isinstance(w, dict):
            continue
        cur = str(w.get("currency") or "CNY")
        try:
            val = Decimal(str(w.get("balance") if w.get("balance") is not None else "0"))
        except Exception:
            continue
        out[cur] = out.get(cur, Decimal(0)) + val
    return out


def fmt(sums):
    if not sums:
        return ""
    sym = {"CNY": "\u00a5", "USD": "$"}
    return " + ".join(sym.get(c, c + " ") + format(v, ".2f") for c, v in sums.items())


def main():
    try:
        token, issuer = read_grant(sys.argv[1])
    except Exception as e:
        emit({"ok": False, "why": "read:" + type(e).__name__})
        return
    if not token:
        emit({"ok": False, "why": "no-account"})
        return
    base = issuer.rstrip("/")
    url = base + "/api/v0/users/get_user_summary"
    headers = {
        "accept": "application/json",
        "x-dsh-auth-token": token,
        "x-client-platform": "desktop-win",
        "x-client-version": "0.3.0-rc.2",
        "x-client-locale": "zh_CN",
        "x-client-timezone-offset": str(-time.localtime().tm_gmtoff),
        "origin": base,
        "referer": base + "/",
        "user-agent": UA,
    }
    try:
        req = urllib.request.Request(url, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=20, context=ssl.create_default_context()) as r:
            body = r.read(1024 * 1024)
    except urllib.error.HTTPError as e:
        emit({"ok": False, "why": "http:" + str(e.code)})
        return
    except Exception as e:
        emit({"ok": False, "why": type(e).__name__ + ":" + str(e)[:160]})
        return
    try:
        j = json.loads(body.decode("utf-8", "replace"))
        if int(j.get("code", -1)) != 0:
            emit({"ok": False, "why": "code"})
            return
        data = j.get("data") or {}
        if int(data.get("biz_code", -1)) != 0:
            emit({"ok": False, "why": "biz_code"})
            return
        biz = data.get("biz_data") or {}
        normal = fmt(wallet_sums(biz, "normal_wallets")) or "\u00a50.00"
        bonus = fmt(wallet_sums(biz, "bonus_wallets")) or "\u00a50.00"
        emit({"ok": True, "normal": normal, "bonus": bonus})
    except Exception as e:
        emit({"ok": False, "why": "parse:" + type(e).__name__})


if __name__ == "__main__":
    main()
