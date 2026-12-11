# redteam — Remediation Library

Concrete, copy-oriented fixes per family. The agent cites these in each finding's
**Fix** line (and SARIF `helpUri` anchors here by family). Fixes are stack-neutral in
principle with language notes where it matters. Prefer the framework's built-in control
over a hand-rolled one.

> This turns redteam from "finds bugs" into "helps you close them".

---

## AUTHN — Authentication
- **Brute force / stuffing:** rate-limit login + OTP per account *and* per IP; exponential
  backoff; lockout with a safe reset; monitor failed-login spikes.
- **Enumeration:** identical response + timing for "unknown user" and "wrong password";
  generic reset message ("if an account exists, we sent a link").
- **Password reset:** single-use, short-TTL, high-entropy tokens bound to the user; never
  trust the `Host` header to build the reset link (use a configured base URL).
- **MFA:** enforce on every sensitive action; rate-limit OTP; invalidate codes on use.
- **JWT:** pin the algorithm (`alg` allowlist, reject `none`); verify `exp`/`aud`/`iss`;
  rotate signing keys; never accept HS when you issue RS.
- **Passwords at rest:** `argon2id` (or `bcrypt`/`scrypt`) with a per-user salt — never
  MD5/SHA1/unsalted.

## AUTHZ — Authorization
- **IDOR / BOLA:** check ownership/tenant on **every** object access, server-side — never
  trust an id from the client. Scope queries by the authenticated user
  (`WHERE owner_id = :me`). Prefer unguessable ids *in addition to* (not instead of) checks.
- **Function-level (BFLA):** deny-by-default; require a role/permission check on every
  privileged route, enforced in middleware, not in the UI.
- **Mass assignment:** allowlist the fields a request may set; never bind the raw body to a
  model (no `role`, `isAdmin`, `ownerId`, `verified` from the client).

## INJ — Injection
- **SQL/NoSQL:** parameterized queries / prepared statements / an ORM used safely; never
  string-concatenate input. For Mongo, reject operator objects (`$ne`, `$where`) in input.
- **OS command:** avoid shelling out; if unavoidable, use an args array (`execFile`,
  `subprocess.run([...], shell=False)`), never a string with user input.
- **SSTI:** never render user input as a template; pass it as data to a pre-compiled template.
- **XXE:** disable external entities and DTDs in the XML parser.
- **Deserialization:** never deserialize untrusted data with pickle/`unserialize`/Java
  native; use JSON with a schema.

## XSS — Cross-site scripting
- Rely on the framework's auto-escaping; avoid `innerHTML`/`dangerouslySetInnerHTML`/`v-html`.
- Sanitize rich text with a vetted library (DOMPurify) server- and client-side.
- Ship a strict **CSP** with nonces (`script-src 'self' 'nonce-…'`), no `unsafe-inline`/`unsafe-eval`.
- Reject `javascript:`/`data:` in any URL that becomes an `href`/`src`.
- Set `X-Frame-Options: DENY` or CSP `frame-ancestors 'none'` against clickjacking.

## FRG — CSRF & SSRF
- **CSRF:** anti-CSRF token (or `SameSite=Lax/Strict` cookies + origin check); never mutate on `GET`.
- **SSRF:** allowlist destinations; resolve + validate the host; block private/link-local
  ranges (`127.0.0.0/8`, `10/8`, `169.254.0.0/16`, `::1`); disable redirects on server fetches;
  for cloud, require IMDSv2 and block metadata IPs at the network layer.
- **CORS:** explicit origin allowlist; never reflect arbitrary `Origin`; never `*` with credentials.

## CRY — Cryptography & TLS
- TLS 1.2+ only, strong ciphers, HSTS with preload; never disable cert verification.
- Keep secrets in a secret manager / env, never in source, client bundles, or logs.
- CSPRNG for tokens/ids/nonces (`crypto`/`secrets`), never `Math.random`/time seeds.
- AEAD (AES-GCM/ChaCha20-Poly1305) with a unique nonce per message; never ECB/static IV.
- Constant-time compare for secrets/MACs (`crypto.timingSafeEqual`, `hmac.compare_digest`).

## SES — Sessions & tokens
- Cookies: `HttpOnly`, `Secure`, `SameSite`; scope `Path`/`Domain` tightly.
- Rotate the session id on login; invalidate on logout and on password change.
- High-entropy ids; idle + absolute timeouts; server-side revocation for stolen tokens.
- Never put tokens in URLs (they leak via referrer/logs/history).

## API — REST & GraphQL
- Return only the fields the client needs (no "excessive data exposure").
- Rate-limit expensive/sensitive endpoints; paginate with sane caps (reject `limit=all`).
- GraphQL: disable introspection in prod, cap query depth/complexity, limit aliasing/batching.
- Webhooks: verify the signature (constant-time), bind to amount/id, reject replays
  (nonce/timestamp), optionally IP-allowlist the provider.

## DOS — Resource exhaustion
- Rate limits + request/headers timeouts; body-size and JSON-depth limits.
- Avoid catastrophic-backtracking regex (test validators); cap work per request.
- Bound every in-memory structure keyed by input (cache/session) with a size + TTL.

## CFG — Misconfiguration
- Security headers: CSP, HSTS, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy`.
- Hide stack/version (`Server`, `X-Powered-By`); disable debug and directory listing in prod.
- Disable unsafe HTTP methods; remove exposed admin/metrics/actuator endpoints or auth them.
- Open redirect: allowlist redirect targets; never redirect to a raw user-supplied URL.

## FILE — File handling
- Validate upload type by content (magic bytes), extension allowlist, and size cap; store
  outside the web root; serve with a fixed, safe `Content-Type` and `Content-Disposition`.
- Canonicalize + confine paths to a base dir; reject `../`, null bytes, absolute paths.
- Extract archives with path-traversal protection (no zip-slip).

## LOGIC — Business logic
- Validate amounts/quantities server-side (no negatives/overflow/float drift; use integer minor units).
- Make critical actions idempotent; use DB transactions + row locks / unique constraints
  against races (double-spend, double-redeem).
- Enforce workflow order server-side; never trust a "step done" flag from the client.

## INF — Infrastructure & cloud
- Block egress to metadata IPs; enforce IMDSv2; least-privilege IAM; rotate credentials.
- Don't expose Docker socket / privileged containers; segment networks; auth internal services.
- Keep secrets out of image layers, env dumps, CI logs, and Terraform state.

## SUP — Supply chain & secrets
- Pin and audit dependencies (`npm/pnpm audit`, `pip-audit`, `osv-scanner`, `cargo audit`);
  enable automated updates (Dependabot/Renovate).
- Scan for committed secrets (gitleaks/trufflehog); if found, **rotate** them, then purge history.
- Pin CI actions by SHA; least-privilege CI tokens; guard against dependency confusion
  (scope internal packages).

## CLI — Client-side (SPA / mobile / desktop)
- No secrets in the JS bundle / mobile binary / `app.json`; fetch short-lived tokens at runtime.
- Secrets in the OS keystore (Keychain/Keystore/`expo-secure-store`), bulk data in an
  encrypted store (SQLCipher) — never plain `localStorage`/AsyncStorage.
- Validate deep-link / QR / intent params before acting; don't auto-trust them.
- Re-check every authorization server-side; never trust a client-sent role/price/flag.
