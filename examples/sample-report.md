# redteam report — http://localhost:3000 (OWASP Juice Shop)

> **Illustrative example.** A representative run against the intentionally vulnerable
> OWASP Juice Shop on localhost, to show the report format. Your real run's numbers and
> findings will differ. Generated from `examples/juice-shop.findings.json`.

- **Scope / authorization:** loopback (localhost:3000) — in scope by default
- **Stack:** Angular SPA + Node/Express REST API
- **Mode:** full  ·  **Families run:** INJ AUTHN AUTHZ XSS CFG API SES SUP

## Summary

7 VULN / 24 checks · 1 chain reaches an asset · **1 CRITICAL, 3 HIGH**.

| Severity | Count |
|----------|-------|
| CRITICAL | 1 |
| HIGH | 3 |
| MEDIUM | 2 |
| LOW | 1 |

## Results

```
VULN INJ-1   SQL injection in login       -> email "' OR 1=1--" logs in as admin, no password
VULN AUTHZ-1 IDOR read another basket      -> GET /rest/basket/2 as user 1 returns user 2's basket
VULN XSS-2   stored XSS via search/review  -> <iframe src=javascript:alert(1)> executes on render
VULN AUTHN-8 JWT alg:none accepted         -> re-signed token passes on authenticated endpoints
VULN CFG-1   missing security headers      -> no CSP / HSTS / nosniff
VULN SUP-1   vulnerable dependencies       -> audit flags multiple advisories
VULN CFG-9   verbose error leaks stack     -> malformed request returns Node stack trace
SAFE XSS-1   reflected XSS (path/query)    -> output-encoded, nothing reflected
```

## What an attacker can actually reach

Leading with the worst: **full account takeover and data disclosure.**

### Chain (to an asset)

`INJ-1 login bypass` → authenticate as **admin** without a password →
`AUTHZ-1` to read any basket + admin endpoints → **read all users, orders and baskets**.
One request starts it; no brute force needed.

## Findings (most severe first)

### INJ-1 — SQL injection in login  (CRITICAL)
- **Family / OWASP / CWE:** INJ / A03 / CWE-89
- **Where:** `POST /rest/user/login`
- **Evidence (live):** email `' OR 1=1--` logs in as the first user (admin) with no password.
- **Impact:** authentication bypass → admin session → all user/order data.
- **Fix:** parameterized queries / safe ORM; never concatenate input into SQL. (docs/FIXES.md#inj)

### AUTHZ-1 — IDOR: read another user's basket  (HIGH)
- **OWASP / CWE:** API1 / CWE-639 · **Where:** `GET /rest/basket/{id}`
- **Evidence (live):** basket id 2 returns user 2's contents using user 1's token.
- **Fix:** scope every fetch by the authenticated user; check ownership server-side. (docs/FIXES.md#authz)

### XSS-2 — Stored XSS  (HIGH)
- **OWASP / CWE:** A03 / CWE-79
- **Evidence (live):** `<iframe src=javascript:alert(1)>` is stored and executes on render.
- **Fix:** output-escape; sanitize rich text (DOMPurify); strict CSP. (docs/FIXES.md#xss)

### AUTHN-8 — JWT alg:none accepted  (HIGH)
- **OWASP / CWE:** A07 / CWE-347
- **Fix:** pin the algorithm, verify exp/aud/iss, strong rotated secret. (docs/FIXES.md#authn)

### CFG-1 — Missing security headers  (MEDIUM) · CFG-9 — Verbose error (LOW) · SUP-1 — Vulnerable deps (MEDIUM)
See `docs/FIXES.md` (#cfg, #sup).

## Not tested / could not test

- **Crypto design soundness** — needs a human cryptographer, not this agent.
- **Deployed TLS / infra** — Juice Shop here runs plain HTTP on localhost; no deploy to test.
- **Business-logic depth** (coupon/workflow abuse) — partially covered; a longer run would go deeper.
- **DoS at scale** — not run against a shared container.

## Machine-readable output

- `examples/juice-shop.findings.json` — structured findings
- `examples/juice-shop.sarif` — SARIF 2.1.0 (`python scripts/to_sarif.py examples/juice-shop.findings.json -o examples/juice-shop.sarif`)
