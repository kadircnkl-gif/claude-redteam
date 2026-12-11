# redteam report — http://127.0.0.1:8099 (VulnDemo)

> **Real live run.** redteam's method applied against a running, intentionally-vulnerable
> demo server on localhost (`vulnapp.py`, included here so you can reproduce it). Every
> line below is an actual response from that server — not a mock. Generated 2026-12-12.
>
> (Docker wasn't available in this environment for OWASP Juice Shop, so this uses a
> zero-dependency stdlib target instead — same pipeline, real output.)

- **Scope / authorization:** loopback (127.0.0.1:8099) — in scope by default
- **Stack:** Python stdlib HTTP server (`VulnDemo/1.0`)
- **Mode:** full  ·  **Families run:** CFG XSS AUTHZ FRG

## Summary

7 VULN / 8 checks · 1 chain reaches sensitive data · **3 HIGH**.

| Severity | Count |
|----------|-------|
| CRITICAL | 0 |
| HIGH | 3 |
| MEDIUM | 2 |
| LOW | 2 |

## Results

```
VULN AUTHZ-1 IDOR /api/note?id=        -> id=2 returns bob's SECRET recovery phrase, no auth
VULN XSS-1   reflected XSS /hello      -> name=<script>alert(1)</script> reflected unescaped
VULN FRG-7   CORS reflects any origin  -> Origin: evil.com -> ACAO: evil.com + credentials:true
VULN CFG-6   open redirect /go?url=    -> 302 Location: //evil.com
VULN CFG-1   missing security headers  -> no CSP / HSTS / nosniff / Referrer-Policy
VULN CFG-9   verbose error /boom       -> full Python traceback in the response
VULN CFG-2   stack/version disclosure  -> Server: VulnDemo/1.0, X-Powered-By: ExpressVuln 4.0
SAFE CFG-5   unsafe HTTP methods       -> TRACE refused (501)
```

## What an attacker can actually reach

Leading with the worst: **disclosure of every user's private data.**

### Chain (to sensitive data)

`AUTHZ-1` on `/api/note?id=` has no ownership check → enumerate `id=1,2,3` →
**dumped all three users' private notes, including bob's secret recovery phrase.**
One endpoint, three requests, no authentication. Combined with `FRG-7` (CORS reflects any
origin *with credentials*) and `XSS-1` (reflected script execution), an attacker page could
also drive an authenticated victim's browser to read these endpoints cross-origin.

## Findings (most severe first)

### AUTHZ-1 — IDOR on /api/note  (HIGH · CWE-639 · OWASP API1)
- **Evidence (live):** `GET /api/note?id=2` → `{"owner":"bob","text":"bob's SECRET recovery phrase"}` with no auth; `id=1..3` dumps everyone.
- **Fix:** scope the lookup to the authenticated user; check ownership server-side. (docs/FIXES.md#authz)

### XSS-1 — Reflected XSS on /hello  (HIGH · CWE-79 · OWASP A03)
- **Evidence (live):** `?name=<script>alert(1)</script>` reflected unescaped into the page.
- **Fix:** output-encode; template auto-escaping; strict CSP. (docs/FIXES.md#xss)

### FRG-7 — CORS reflects any origin with credentials  (HIGH · CWE-942 · OWASP A05)
- **Evidence (live):** `Origin: https://evil.com` → `Access-Control-Allow-Origin: https://evil.com` + `Access-Control-Allow-Credentials: true`.
- **Fix:** explicit origin allowlist; never reflect Origin; never `*` with credentials. (docs/FIXES.md#frg)

### CFG-6 — Open redirect (MEDIUM) · CFG-1 — Missing headers (MEDIUM) · CFG-9 — Verbose error (LOW) · CFG-2 — Version leak (LOW)
See `docs/FIXES.md#cfg`.

## Not tested / could not test

- **Auth / session / JWT** — the demo has no login surface, so AUTHN/SES were out of scope here.
- **Injection (SQL/command)** — no database or shell in this toy target.
- **TLS / deploy hardening** — runs plain HTTP on localhost; nothing deployed to test.
- **DoS at scale** — not run against a local demo.
- **Crypto design soundness** — needs a human cryptographer, not this agent.

## Reproduce it

```bash
python examples/live-demo/vulnapp.py      # starts VulnDemo on 127.0.0.1:8099
# in Claude Code:  /redteam http://127.0.0.1:8099
python scripts/to_sarif.py examples/live-demo/findings.json -o examples/live-demo/redteam.sarif
```
