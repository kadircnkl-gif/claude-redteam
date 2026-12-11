# 🔴 claude-redteam

**A universal, authorized-only penetration-testing subagent for [Claude Code](https://claude.com/claude-code).**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-8A2BE2)
![techniques: 150+](https://img.shields.io/badge/techniques-150%2B-f85149)
![families: 16](https://img.shields.io/badge/families-16-orange)
![mapped to OWASP Top 10](https://img.shields.io/badge/mapped%20to-OWASP%20Top%2010-1f6feb)
![authorized-only](https://img.shields.io/badge/scope-authorized--only-d29922)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-3fb950.svg)](CONTRIBUTING.md)
![GitHub stars](https://img.shields.io/github/stars/kadircnkl-gif/claude-redteam?style=social)

![redteam demo](docs/demo.gif)

> _Illustrative run against a local test target — the agent's real report format
> (`STATUS ID name -> evidence`, chained impact, and an honest "not tested" list)._

`redteam` is an AI pentest agent you install into Claude Code. Point it at any system
**you own or are authorized to test** — a web app, API, backend, mobile/desktop client,
CLI, library or service, in any language or stack — and it will fingerprint the target,
map the attack surface, and attack the things **every system has in common** using a
**150+ technique catalog** across 16 families. When it finds a hole it chains and
escalates to prove the real impact, then reports each result as `VULN / SAFE / RESIDUAL /
UNTESTED` with evidence and a concrete fix.

It is model-driven: there is no binary to compile and no fixed script. The agent
*reasons* about your specific target — reads your code, discovers your endpoints, writes
repeatable probes — instead of running the same canned scan everywhere.

---

> ## ⚠️ Authorization is mandatory
>
> Offensive testing of a system you are **not** authorized to test is an attack, not a
> pentest — and in most jurisdictions, a crime. `redteam` enforces an authorization gate
> before any active probe:
>
> - **In scope by default:** `localhost` / loopback, and private RFC-1918 lab hosts.
> - **Requires your explicit confirmation:** any public domain or IP. The agent will ask
>   you to confirm you own it or are permitted to test it, and refuses otherwise.
> - **Never:** third-party systems, real credentials/money/customer data, data
>   exfiltration, destructive actions, or broad internet scanning.
>
> You are responsible for having written permission for anything that is not your own
> localhost/lab. This tool helps you test **your** security; it is not for attacking
> others.

![authorization gate demo](docs/auth-gate.gif)

> _The gate in action: an unauthorized public target is refused; a staging host the
> operator authorizes proceeds._

---

## Features

- **16 universal attack families, 150+ stable technique IDs** — mapped to the OWASP Web
  Top 10 and API Top 10. See [`docs/CATALOG.md`](docs/CATALOG.md).
- **Stack-agnostic recon** — detects the framework/language from manifests, enumerates
  routes/GraphQL/OpenAPI, finds trust boundaries and dangerous sinks.
- **Attacker mindset** — doesn't stop at one bug; chains footholds (reflected value →
  stored XSS → session theft → account takeover; IDOR → enumerate → dump; SSRF → cloud
  metadata → credentials) to prove worst-case impact, within your authorized scope.
- **Honest reporting** — never says "100% secure", never marks SAFE for a check that did
  not run, and always lists what it could *not* test (things needing a real deploy, a
  device, an external service, or a human cryptographer).
- **Repeatable** — turns each new attack into a script/test with a stable ID so a fixed
  bug can't silently come back.

### The 16 families

| Family | Focus | OWASP |
|--------|-------|-------|
| `RECON` | Fingerprinting, endpoint & secret discovery | — |
| `AUTHN` | Authentication, MFA, OAuth, JWT | A07 |
| `AUTHZ` | IDOR/BOLA, privilege escalation, mass assignment | A01 / API1,5 |
| `INJ` | SQL/NoSQL/command/SSTI/XXE/deserialization | A03 |
| `XSS` | Reflected/stored/DOM XSS, CSP, clickjacking | A03 |
| `FRG` | CSRF & SSRF (incl. cloud metadata), CORS | A10 |
| `CRY` | TLS config, weak crypto, secrets, randomness | A02 |
| `SES` | Session & token management | A07 |
| `API` | REST/GraphQL specifics, rate limits, webhooks | API Top 10 |
| `DOS` | Resource exhaustion, ReDoS, amplification | — |
| `CFG` | Security misconfiguration, headers, open redirect | A05 |
| `FILE` | Path traversal, upload, LFI/RFI, zip-slip | A01/A03 |
| `LOGIC` | Business logic, races, price/workflow tampering | — |
| `INF` | Cloud metadata, containers, exposed services | A05 |
| `SUP` | Dependency audit, leaked secrets, CI/CD | A06 |
| `CLI` | Client-side storage, mobile keystore, deep links | — |

## Install

### As a Claude Code plugin (recommended)

```bash
# From your own fork/clone, add it as a local plugin marketplace:
/plugin marketplace add kadircnkl-gif/claude-redteam
/plugin install redteam@claude-redteam
```

### Manual (drop-in)

Copy the agent into your user- or project-level agents directory:

```bash
# user-level (available in every project)
cp agents/redteam.md ~/.claude/agents/redteam.md

# or project-level (this repo only)
mkdir -p .claude/agents && cp agents/redteam.md .claude/agents/redteam.md
```

## Usage

Once installed, use it in any Claude Code session:

```
/redteam http://localhost:3000
/redteam audit this repo's API before release
/redteam https://staging.myapp.com   ← the agent will ask you to confirm authorization
```

Or let Claude dispatch it automatically — Claude Code will reach for the `redteam`
subagent after you build or change a user-facing or networked surface, or when you ask
to "security test", "find vulnerabilities", or "pentest" something.

You can also invoke it directly as a subagent (`subagent_type: "redteam"`).

## How it works

1. **Authorization gate** — confirms the target is in scope (§0 of the agent).
2. **Recon** — fingerprints the stack, enumerates entry points and trust boundaries.
3. **Static audit** — reads the code around dangerous sinks.
4. **Live attack** — runs the applicable families, writing repeatable probes.
5. **Escalate & chain** — pushes each finding to its real impact and pivots across surfaces.
6. **Confirm** — a VULN must reproduce twice.
7. **Report** — `STATUS ID title -> evidence`, then plain-language impact, fixes, and an
   explicit "not / could not test" list.

The full behaviour lives in [`agents/redteam.md`](agents/redteam.md); the full technique
catalog in [`docs/CATALOG.md`](docs/CATALOG.md).

## Learns as it works

redteam keeps a **knowledge base** of generalized vulnerability patterns. It **recalls**
what it has seen before a scan and **saves** (sanitized) what it learns after one — so the
same class of bug is fixed instantly next time, in any project, without re-deriving it.

![learning demo](docs/learning.gif)

> _It never stores secrets, real target names, or PII — only the generalized
> class → proven fix → escalation. See [`knowledge/`](knowledge/)._

## What's in the box

More than a single agent — a set of capabilities Claude loads on demand so it analyzes and
scans more efficiently:

| Capability | What it gives you |
|------------|-------------------|
| **Quick repo scan** (`skills/redteam-repo-scan`) | Fast, no-running-target pass: committed secrets, vulnerable deps, static sinks. The highest-value check for most repos — ask Claude to "scan this repo". |
| **Standard reports** (`skills/redteam-report`) | `findings.json` (schema in `templates/`) → **SARIF** for GitHub's Security tab (`scripts/to_sarif.py`) → a Markdown report (`templates/report.md`). |
| **Remediation library** ([`docs/FIXES.md`](docs/FIXES.md)) | A concrete, stack-aware fix for every family — each finding links to it. Finds *and* helps close bugs. |
| **Knowledge base** ([`knowledge/`](knowledge/)) | Generalized vuln patterns (class → proven fix → escalation) the agent **recalls before** a scan and **grows after** one — so it gets smarter the more it's used. Sanitized only: never stores secrets, real targets, or PII. |
| **Safe lab** ([`examples/`](examples/)) | One-command OWASP Juice Shop target + a sample report, to try redteam in 2 minutes. |
| **CI workflow** (`.github/workflows/redteam-scan.yml`) | Runs the secret + dependency layers on every PR and uploads SARIF automatically. |

### Scan your own repo (no target needed)

```
/redteam scan this repo for secrets, vulnerable dependencies and risky code
```

Then turn the results into SARIF for the Security tab:

```bash
python scripts/to_sarif.py findings.json -o redteam.sarif
```

## Contributing

New techniques are welcome — give each a stable `<FAMILY>-N` id, map it to OWASP where it
fits, and add it to the agent catalog and `docs/CATALOG.md`. See
[`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

[MIT](LICENSE). Use responsibly and legally.

## Disclaimer

`claude-redteam` is for authorized security testing and education only. The authors are
not responsible for misuse. Testing systems without explicit permission is illegal — only
point it at targets you own or have written authorization to assess.
