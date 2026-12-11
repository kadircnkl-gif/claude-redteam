# Attack surfaces — how a real adversary moves

This is the playbook behind redteam's **full-sweep ("carnage") mode**. It maps the route a
motivated attacker actually takes through a target — recon → foothold → escalation → lateral
movement → maximum impact — surface by surface, each step tied to the technique IDs in
[`CATALOG.md`](CATALOG.md) and the agent's §4 catalog.

> **One rule above all (see `agents/redteam.md` §0, §1, §10):** prove the break, don't cause
> it. Demonstrate that you *could* drop the database, read every user, or take over the host —
> by reading one row, writing one marker, counting what you could reach — and never actually
> destroy, exfiltrate, or DoS anything outside a lab the user told you to stress. "Yık ki
> inşa etsin" = expose every way it breaks with a safe PoC, never leave rubble.

Run every surface that applies. One unprobed surface is where the breach comes from.

---

## Phase 0 — Scope & authorization
Settle what you own and what is in bounds (§0). Loopback and the user's named lab/host only;
public or third-party targets need explicit authorization. Everything below assumes you are
inside that scope.

## Phase 1 — Recon & mapping (know the ground before you touch it)
*Families: RECON, NET-1/5/6, API-5, SUP*

A real attacker spends most of the time here. Enumerate until nothing is hidden.

- **Fingerprint the stack** — headers, banners, error pages, cookies, JS bundles, favicon
  hash, framework tells. Version → known CVEs (NET-8). (REC-1)
- **Map every entry point** — routes, sitemap, `robots.txt`, OpenAPI/Swagger, GraphQL
  introspection, WebSocket channels, gRPC reflection, webhooks, file uploads, CLI args/env,
  deep links, IPC, message queues. (REC-2, API-5)
- **Force-browse the hidden** — `/admin`, `/.git`, `/.env`, `/debug`, `/actuator`, `/metrics`,
  backup/`.bak`/`.old`, source maps, swap files, directory listings. (REC-3/4/6)
- **Network view** — open ports and service versions (NET-1), exposed data/admin services
  (NET-2), TLS posture per port (NET-3), SMB/SNMP/NetBIOS leaks (NET-4).
- **Name & DNS** — zone transfer, wildcards, **dangling records → subdomain takeover** (NET-5);
  SPF/DKIM/DMARC gaps = spoofable domain (NET-6, report only, never send mail).
- **Supply & secrets, passively** — public repo, committed `.env`, keys in bundles, leaked
  tokens, old endpoints still live. (SUP-2, REC-4)

Output: a surface map + a scope note naming every input and the asset behind it.

## Phase 2 — Foothold (get your first grip)
Try the cheap breaks first; they work more often than anyone admits.

- **Authentication** — default/leftover creds (AUTHN-9), weak/no lockout → password spray
  (AUTHN-1/2, AD-1), user enumeration (AUTHN-3), reset-flow flaws (AUTHN-4), OAuth/OIDC
  `redirect_uri`/`state` abuse (AUTHN-7), SAML/JWT forgery — `alg:none`, HS/RS confusion,
  weak secret (AUTHN-8). MFA step-skip / OTP brute / remember-device forgery (AUTHN-5).
- **Injection at the edge** — SQL/NoSQL (INJ-1/2), command (INJ-3), SSTI `{{7*7}}` → RCE
  (INJ-4), XXE (INJ-6), deserialization gadgets & JS prototype pollution (INJ-8), GraphQL
  (INJ-9), eval sinks (INJ-12). One injection is often the whole game.
- **Client-side execution** — reflected/stored/DOM XSS (XSS-1/2/3), `javascript:`/`data:`
  URLs (XSS-6), SVG/markdown/mXSS (XSS-7), missing/bypassable CSP (XSS-5).
- **Request-level breaks** — HTTP request smuggling / desync (SMUG-1/2), cache poisoning &
  deception (SMUG-3/4), CRLF/header injection (INJ-7), host-header injection (CFG-7).
- **File handling** — path traversal/LFI (FILE-1), unrestricted upload → upload-then-execute
  (FILE-2/3), zip-slip/XXE in archives (FILE-4), stored-file XSS (FILE-7).
- **Server-side forgery** — SSRF on any server-fetched URL (FRG-3), to cloud metadata
  (FRG-4), via redirect/alternate schemes/DNS rebinding (FRG-5).

## Phase 3 — Privilege & impact escalation (turn a crack into a breach)
*Families: AUTHZ, LOGIC, API, CRY, SES*

This is where "one small issue" becomes a headline. Chain relentlessly (§1).

- **Break authorization** — IDOR/BOLA: change an id → read another user's object, then
  **enumerate to dump the set** (AUTHZ-1); missing function-level auth → call admin endpoints
  (AUTHZ-2); mass assignment of `role`/`isAdmin`/`ownerId` (AUTHZ-5); vertical/horizontal
  priv-esc (AUTHZ-3/4); multi-tenant cross-id leakage (AUTHZ-8).
- **Abuse business logic** — price/amount/negative/overflow tampering (LOGIC-1), coupon/quota
  stacking & reset (LOGIC-2/7), **race conditions / TOCTOU → double-spend** (LOGIC-3),
  workflow step-skipping past payment/verify (LOGIC-4), replay of a completed action (LOGIC-5).
- **Drain the API** — excessive data exposure (API-1), missing rate limits on expensive
  endpoints (API-2), GraphQL nested-query DoS & batching (API-3), pagination/`limit=all` data
  dump (API-8), forged/replayed webhooks (API-10).
- **Session & crypto** — steal/replay tokens (SES-5, CRY-8), sessions that survive logout/
  password change (SES-2), predictable tokens (SES-3/CRY-4), weak password hashing (CRY-3),
  secrets in source/bundle/logs (CRY-2), non-constant-time secret comparison (CRY-7).
- **Reach the host** — SSRF → `169.254.169.254` → **cloud IAM credentials** (FRG-4, INF-1);
  exposed Docker socket / privileged container (INF-2); unauth internal services (INF-3);
  k8s/kubelet/service-account token (INF-4); secrets in env/layers/CI/Terraform state (INF-6).

State the ceiling for each chain in numbers: "one request → N users' records", "one endpoint
→ full table", "one SSRF → role credentials → M buckets". Prove it by reaching, not wrecking.

## Phase 4 — Lateral movement & internal (LAB ONLY)
*Family: AD — only against a lab/infrastructure the user owns and named (§0)*

Outside an owned lab, **map and report** this surface; do not fire it.

- Credential capture on an isolated network: LLMNR/NBT-NS/mDNS poisoning (AD-2), SMB/NTLM
  relay where signing isn't required (AD-3).
- Kerberos: Kerberoasting / AS-REP roasting, offline-crack lab hashes (AD-4).
- Reuse: pass-the-hash / pass-the-ticket / over-pass-the-hash (AD-5).
- Path mapping: who can reach Domain Admin and how (BloodHound-style, AD-6).
- Cloud pivot: a leaked key/token → role assumption → lateral, in the owned tenant (AD-7).
- Persistence surface (scheduled tasks, services, SSH keys): **report it, never plant it** (AD-8).

## Phase 5 — Availability (prove, don't take down)
*Family: DOS — demonstrate the vector; only stress a lab the user told you to*

Identify the amplifier — ReDoS in a validator (DOS-4), unbounded query/export (DOS-5/9),
decompression bomb (DOS-6), large/nested body parser blowup (DOS-3), missing rate limit
(DOS-1), missing timeouts/slowloris (DOS-2). Show the cost of **one** crafted request
(timing, memory) and compute what a flood would do — do not actually flood a shared system.

## Phase 6 — Supply chain & configuration (the quiet front door)
*Families: SUP, CFG*

- Vulnerable prod dependencies (SUP-1, via `osv-scanner`/`npm audit`/`pip-audit`/…), committed
  secrets & history (SUP-2), typosquat/unpinned/dependency-confusion (SUP-3/5), injectable
  CI/CD & unpinned actions (SUP-4), stray debug code (SUP-6).
- Missing security headers (CFG-1), version leaks (CFG-2), exposed debug/admin/metrics (CFG-3),
  default creds (CFG-4), unsafe methods (CFG-5), open redirect (CFG-6), host-header/cache
  poisoning (CFG-7/8), verbose errors (CFG-9), public storage buckets (CFG-11).

## Phase 7 — Prove, score, report
For every confirmed break: write a minimal re-runnable **PoC** (`redteam-repro`), confirm it
reproduces **twice** (`scripts/verify_poc.py`), score it with **CVSS 3.1** (`scripts/cvss.py`),
cite the fix from [`FIXES.md`](FIXES.md), and roll it all into `findings.json` → SARIF + HTML +
Markdown. Grow the knowledge base with the sanitized class (`redteam-knowledge`). Lead the
report with the deepest chain and its blast radius — then the fixes that close it.

---

### The attacker's checklist (nothing left unprobed)
Every input is hostile · every id is enumerable · every limit is bypassable · every redirect
is off-site · every fetch is an SSRF · every upload is a webshell · every token is forgeable ·
every race is a double-spend · every error leaks · every dependency is a backdoor · every
header is unkeyed · every default is still set. Assume all of it, then prove which are true.
