# redteam — Technique Catalog (150+)

Stable IDs across 16 universal families. The agent (`agents/redteam.md`) is the source of
truth for behaviour; this file is the human-readable reference. Each family maps to the
OWASP Web Top 10 and/or API Top 10 where it fits. IDs are stable — reuse them in reports,
scripts and regression tests.

> Legend: every attack targets an authorized system only (see the authorization gate in
> the agent, §0). An ID marked with a module/engine name is a hint for where to look.

---

## RECON — Discovery & fingerprinting
- **REC-1** tech/version fingerprint from headers, banners, error pages, JS bundles
- **REC-2** endpoint enumeration (routes, sitemap, robots, OpenAPI/Swagger, GraphQL introspection)
- **REC-3** hidden/forced-browsing paths (`/admin`, `/.git`, `/.env`, backups, `/debug`)
- **REC-4** source-map / bundle leakage (readable `.map`, inlined comments, API URLs)
- **REC-5** verbose errors / stack traces / debug mode on
- **REC-6** directory listing, exposed `.git`/`.svn`, editor swap files
- **REC-7** subdomain / vhost enumeration (authorized scope only)

## AUTHN — Authentication — OWASP A07
- **AUTHN-1** credential stuffing / brute force (throttling + lockout?)
- **AUTHN-2** weak password policy / no rate limit on login or OTP
- **AUTHN-3** username/email enumeration via login, reset or signup (response/timing)
- **AUTHN-4** password reset flaws: host-header poisoning, token reuse/guessable/no-expiry
- **AUTHN-5** MFA bypass: skip step, brute OTP, remember-device forgery, backup-code abuse
- **AUTHN-6** session fixation: pre-auth session id survives login
- **AUTHN-7** OAuth/OIDC: `redirect_uri` open redirect, missing `state`, code reuse, mix-up
- **AUTHN-8** JWT: `alg:none`, HS/RS confusion, weak secret, no `exp`, `kid` injection
- **AUTHN-9** default / hardcoded / leftover credentials
- **AUTHN-10** remember-me / persistent token predictability or non-revocation
- **AUTHN-11** account lockout used as a DoS against a victim
- **AUTHN-12** registration abuse: homoglyph/unicode/duplicate identity, reserved names
- **AUTHN-13** OAuth device-code / consent phishing; PKCE missing or downgradable (`plain`)
- **AUTHN-14** WebAuthn/passkey downgrade to password, or fallback-flow abuse
- **AUTHN-15** magic-link / passwordless token reuse, no single-use, long TTL, host-header swap

## AUTHZ — Authorization — OWASP A01 / API1, API5
- **AUTHZ-1** IDOR / BOLA: swap an object id to another user's (sequential, UUID leak, enumerate)
- **AUTHZ-2** missing function-level auth: call a privileged endpoint as a normal user
- **AUTHZ-3** vertical priv-esc: role tamper, forced browse to admin UI/API
- **AUTHZ-4** horizontal priv-esc: act on a peer user's resource
- **AUTHZ-5** mass assignment: set `role`/`isAdmin`/`verified`/`ownerId` via extra fields
- **AUTHZ-6** path-based authz bypass: `//`, `..`, trailing slash, case, encoding
- **AUTHZ-7** JWT/claim tamper to elevate scope
- **AUTHZ-8** multi-tenant leakage: cross-tenant id, missing tenant scoping
- **AUTHZ-9** insecure direct access to internal/admin APIs (no gateway auth)
- **AUTHZ-10** HTTP verb bypass (`GET` where `POST` is guarded, `X-HTTP-Method-Override`)

## INJ — Injection — OWASP A03
- **INJ-1** SQL injection (error/boolean/time-based/union; unsafe ORM use)
- **INJ-2** NoSQL injection (`$ne`, `$gt`, operator injection, JS `where`)
- **INJ-3** OS command injection (`;`, `|`, `$()`, backticks into a shell)
- **INJ-4** SSTI: server-side template injection (`{{7*7}}`, engine-specific payloads)
- **INJ-5** LDAP / XPath / XML injection
- **INJ-6** XXE: external entity, billion-laughs, SSRF-via-XXE, file read
- **INJ-7** header/CRLF injection (response splitting, log injection)
- **INJ-8** deserialization: unsafe pickle/`unserialize`/Java/.NET gadget, JS proto-pollution
- **INJ-9** GraphQL injection / nested query abuse / alias batching
- **INJ-10** ORM/raw-query concatenation with user input
- **INJ-11** email-header / SMTP injection in contact/reset flows
- **INJ-12** expression-language / code-eval sinks (`eval`, `new Function`, `exec`)

## XSS — Client-side injection — OWASP A03
- **XSS-1** reflected XSS (query/path/fragment/header reflected unescaped)
- **XSS-2** stored XSS (profile, note, comment, filename — any field that round-trips)
- **XSS-3** DOM XSS (`innerHTML`, `document.write`, `location`, `postMessage` sink)
- **XSS-4** `dangerouslySetInnerHTML` / `v-html` / unescaped template interpolation
- **XSS-5** CSP missing / `unsafe-inline` / `unsafe-eval` / bypassable allowlist
- **XSS-6** `javascript:` / `data:` URL in `href`/`src`/iframe/redirect
- **XSS-7** SVG / markdown / rich-text / mXSS vectors
- **XSS-8** clickjacking: missing `X-Frame-Options` / `frame-ancestors`
- **XSS-9** DOM clobbering: injected `id`/`name` attributes shadow globals the app relies on
- **XSS-10** client-side prototype pollution -> gadget -> DOM XSS / logic bypass
- **XSS-11** CSS injection for data exfil (attribute selectors, font-face, `@import`)

## FRG — CSRF & SSRF — OWASP A10
- **FRG-1** CSRF on state-changing requests (no token / not validated / GET mutates)
- **FRG-2** SameSite / cookie-flag gaps enabling CSRF
- **FRG-3** SSRF: server-side fetch of a user URL/host (webhook, image proxy, import)
- **FRG-4** SSRF to cloud metadata (`169.254.169.254`, AWS/GCP/Azure IMDS) → credential theft
- **FRG-5** SSRF via redirect, DNS rebinding, alternate schemes (`file:`, `gopher:`, `dict:`)
- **FRG-6** blind SSRF via out-of-band callback (authorized collaborator only)
- **FRG-7** CORS misconfig: reflected/`null` origin, `*` with credentials, weak allowlist

## CRY — Cryptography & TLS — OWASP A02
- **CRY-1** TLS config: weak ciphers, old TLS, missing HSTS, cert validation disabled
- **CRY-2** secrets in source / repo / client bundle / logs
- **CRY-3** weak password hashing (MD5/SHA1/unsalted vs bcrypt/argon2/scrypt)
- **CRY-4** predictable randomness (`Math.random`, time-seeded) for tokens/ids/nonces
- **CRY-5** static/zero IV, ECB mode, nonce reuse
- **CRY-6** missing integrity/AEAD (encrypt-without-MAC, padding oracle)
- **CRY-7** non-constant-time comparison of secrets/MACs/tokens (`==`/`===`)
- **CRY-8** replay: captured signed request accepted again (no nonce/timestamp binding)
- **CRY-9** signature/MAC tamper, bit-flip, length-extension (raw SHA MAC)
- **CRY-10** JWT/crypto downgrade / algorithm confusion (see AUTHN-8)
- **CRY-11** hardcoded/weak encryption keys, key reuse across environments

## SES — Session & token management — OWASP A07
- **SES-1** cookie flags: `HttpOnly`, `Secure`, `SameSite`, scope/path
- **SES-2** session not invalidated on logout / password change
- **SES-3** token/session-id predictability, insufficient entropy
- **SES-4** long-lived / non-expiring tokens; no idle/absolute timeout
- **SES-5** token leakage in URL / referrer / logs / browser history
- **SES-6** concurrent-session / revocation gaps; stolen token stays valid

## API — REST & GraphQL — OWASP API Top 10
- **API-1** excessive data exposure: endpoint returns more fields than the UI shows
- **API-2** no / weak rate limiting on expensive or sensitive endpoints
- **API-3** GraphQL introspection in prod; deeply nested query DoS; batching abuse
- **API-4** BOLA/BFLA at the API layer (see AUTHZ)
- **API-5** improper inventory: old/undocumented `/v1` endpoints still live
- **API-6** verb/content-type confusion, JSON vs form, charset tricks
- **API-7** parameter pollution (duplicate params, array vs scalar)
- **API-8** pagination/limit abuse (negative, huge, `limit=all`) → dump or DoS
- **API-9** unauthenticated / CORS-open internal API
- **API-10** webhooks: forged signature, replay, amount/field tamper, no IP allowlist

## DOS — Resource exhaustion & availability
- **DOS-1** no rate limit → request flood
- **DOS-2** slowloris / missing request+headers timeout
- **DOS-3** large body / deeply nested JSON/XML (parser blowup)
- **DOS-4** ReDoS: catastrophic-backtracking regex in a validator
- **DOS-5** amplification: one request → heavy DB/CPU/memory (unbounded query, N+1)
- **DOS-6** zip/decompression bomb in a decoded field or upload
- **DOS-7** connection/socket/FD exhaustion, reconnect storm
- **DOS-8** unbounded in-memory growth keyed by attacker input (cache, map, session)
- **DOS-9** application-layer amplification (expensive export/report/search, no cap)

## CFG — Security misconfiguration — OWASP A05
- **CFG-1** missing security headers (CSP, HSTS, X-Content-Type-Options, Referrer-Policy, Permissions-Policy)
- **CFG-2** `X-Powered-By` / `Server` version leak
- **CFG-3** exposed debug/admin endpoints, actuator, `/metrics`, `/phpinfo`, profilers
- **CFG-4** default credentials on admin panels, DBs, dashboards
- **CFG-5** unsafe HTTP methods (TRACE/PUT/DELETE/OPTIONS) enabled
- **CFG-6** open redirect (`//evil`, `/\evil`, encoded, `?next=`, `?url=`)
- **CFG-7** host-header injection into absolute URLs / links / cache keys
- **CFG-8** cache poisoning via unkeyed header; sensitive data cached
- **CFG-9** verbose error pages leaking paths, versions, SQL, stack traces
- **CFG-10** permissive CORS / clickjacking (cross-ref XSS-5/8, FRG-7)
- **CFG-11** exposed storage buckets / public blobs / listable uploads

## FILE — File handling — OWASP A01/A03
- **FILE-1** path traversal / LFI (`../`, encoded, null byte, absolute path)
- **FILE-2** unrestricted upload (type, extension, content, size, double-extension, polyglot)
- **FILE-3** RFI / remote include; upload-then-execute
- **FILE-4** XXE / zip-slip in archive/document upload
- **FILE-5** image/metadata processing exploits (SSRF/RCE via converters)
- **FILE-6** IDOR on download endpoints (fetch any file by id/path)
- **FILE-7** stored-file XSS (SVG/HTML served inline, wrong content-type)

## LOGIC — Business logic
- **LOGIC-1** price/amount tampering, negative/zero/overflow/float-precision
- **LOGIC-2** quantity/coupon/discount stacking, reuse, or bypass
- **LOGIC-3** race / TOCTOU: double-spend, double-redeem, concurrent requests
- **LOGIC-4** workflow step-skipping (reach step N without N-1; bypass payment/verify)
- **LOGIC-5** replay of a completed transaction/action
- **LOGIC-6** currency/unit confusion (cents vs units, rounding)
- **LOGIC-7** quota/limit reset abuse (re-register, re-connect to reset throttle)
- **LOGIC-8** parameter tampering of server-trusted values sent from the client

## INF — Infrastructure & cloud — OWASP A05
- **INF-1** cloud metadata reachable (see FRG-4) → IAM credential theft → escalation
- **INF-2** container escape surface: exposed Docker socket, privileged flags, host network
- **INF-3** exposed internal services (DB, Redis, Elastic, admin ports) without auth
- **INF-4** k8s API server / kubelet exposure, service-account token mount
- **INF-5** overbroad IAM / cloud permissions (static review of policies/IaC)
- **INF-6** secrets in environment, container layers, CI logs, Terraform state
- **INF-7** missing network segmentation / firewall (authorized infra only)

## SUP — Supply chain & secrets — OWASP A06
- **SUP-1** dependency audit: known-vulnerable prod deps (`npm/pnpm audit`, `pip-audit`, `govulncheck`, `cargo audit`, OSV)
- **SUP-2** secrets committed to the repo / history / `.env` tracked by git
- **SUP-3** typosquatted / renamed / unpinned dependency; lockfile integrity
- **SUP-4** CI/CD: injectable pipeline, unpinned actions, secret exposure in build logs
- **SUP-5** malicious/abandoned package, dependency-confusion (internal name on public registry)
- **SUP-6** stray debug code (`console.log`, `print`, `TODO password`) in shipping code

## CLI — Client-side (SPA / mobile / desktop)
- **CLI-1** secrets/API keys hardcoded in the JS bundle / mobile binary / `app.json`
- **CLI-2** sensitive data in `localStorage`/`sessionStorage`/AsyncStorage vs secure keystore
- **CLI-3** mobile: keychain/keystore usage, encrypted DB (e.g. SQLCipher), screenshot exposure
- **CLI-4** deep-link / URL-scheme / intent params used without validation (auto-trust)
- **CLI-5** insecure WebView (JS bridge, `file://`, mixed content, `allowFileAccess`)
- **CLI-6** client-enforced-only authorization (server trusts client-sent role/price/flag)
- **CLI-7** certificate pinning absent where the threat model needs it
- **CLI-8** PII/secrets in client logs, crash reports, analytics, notification text

## NET — Network & host — authorized scope only
- **NET-1** port/service scan: open ports, service+version fingerprint, unexpected listeners
- **NET-2** exposed admin/data services without auth (SSH, RDP, DB, Redis, Elastic, Mongo, SMB, VNC)
- **NET-3** per-service TLS/SSL posture (weak ciphers, expired/self-signed, SSLv3/TLS1.0, Heartbleed-class)
- **NET-4** SNMP/SMB/NetBIOS info leak (public community string, null session, share enumeration)
- **NET-5** DNS: zone transfer (AXFR), wildcard, dangling record → subdomain takeover
- **NET-6** mail auth records: missing/weak SPF, DKIM, DMARC (spoofability — report, don't send)
- **NET-7** UDP/edge services (NTP, memcached, DNS) usable for amplification (identify, never fire)
- **NET-8** default/known-CVE network appliances & service banners (map to CVE, verify safely)

## AD — Identity, internal & lateral movement — LAB ONLY
> Run only against a lab/infrastructure the user owns and names. Outside it: map & report, don't fire.
- **AD-1** password spray / low-and-slow across accounts (respect lockout; lab creds only)
- **AD-2** LLMNR / NBT-NS / mDNS poisoning for credential capture (isolated lab network only)
- **AD-3** SMB/NTLM relay, signing-not-required
- **AD-4** Kerberoasting / AS-REP roasting (offline-crack lab hashes)
- **AD-5** pass-the-hash / pass-the-ticket / over-pass-the-hash
- **AD-6** attack-path mapping (BloodHound-style: who can reach Domain Admin)
- **AD-7** cloud identity pivot: leaked key/token → role assumption → lateral (owned tenant only)
- **AD-8** persistence surface review (scheduled tasks, services, SSH keys) — report, never plant

## SMUG — Request smuggling, desync & cache — OWASP A05/A06
- **SMUG-1** HTTP request smuggling: CL.TE / TE.CL / TE.TE desync (front-end vs back-end)
- **SMUG-2** HTTP/2 → HTTP/1.1 downgrade smuggling (H2.CL / H2.TE)
- **SMUG-3** web cache poisoning via unkeyed input served to others
- **SMUG-4** web cache deception (cache stores a victim's authenticated response)
- **SMUG-5** connection/response queue poisoning, client-side desync

## LLM — AI / LLM application attacks — OWASP LLM Top 10
- **LLM-1** direct prompt injection / jailbreak (override system prompt, unlock restricted behavior)
- **LLM-2** indirect prompt injection (hostile instructions in a fetched page/doc/email/RAG chunk)
- **LLM-3** system-prompt / instruction leak (extract hidden prompt, tool list, keys)
- **LLM-4** sensitive-info disclosure (other users' data, secrets, training data)
- **LLM-5** insecure output handling (model output → unescaped HTML/SQL/shell downstream)
- **LLM-6** excessive agency / insecure tool use (unauthorized email/payment/file/shell action)
- **LLM-7** model DoS / cost blowup (unbounded context, recursive prompts, token flooding)
- **LLM-8** RAG / vector-store poisoning (plant content that steers retrieval)
- **LLM-9** supply chain (untrusted model/adapter/plugin, unsigned weights, poisoned dataset)
- **LLM-10** guardrail bypass (encoding, multilingual, payload-splitting, obfuscation)

## CICD — CI/CD & pipeline — OWASP CICD Top 10 / A08
- **CICD-1** poisoned pipeline execution (PPE): inject build steps via a PR/config the pipeline runs
- **CICD-2** GitHub Actions `pull_request_target` / untrusted checkout running with secrets
- **CICD-3** self-hosted runner takeover / persistence across jobs
- **CICD-4** unpinned actions/images (tag not SHA) → upstream compromise runs in your pipeline
- **CICD-5** secret exfiltration via build logs, forked-PR workflows, `env` dumping
- **CICD-6** OIDC trust misconfig: over-broad cloud role assumable from any repo/branch
- **CICD-7** artifact/cache poisoning; dependency-confusion in the build
- **CICD-8** branch-protection / required-check bypass; injectable deployment triggers

> **Out of scope** (people-targeting or purely destructive — redteam models the exposure and
> reports it, but never performs these): live phishing / AiTM against real users, MFA-fatigue
> spam, ransomware or real data destruction, DDoS/botnets against third parties.

---

**This is a floor, not a ceiling.** When a target suggests an attack not listed here,
invent it, give it a `<FAMILY>-N` id, automate it as a repeatable probe, and add it to
this catalog and the agent.
