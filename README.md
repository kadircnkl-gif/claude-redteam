# 🔴 claude-redteam

**A universal, authorized-only penetration-testing subagent for [Claude Code](https://claude.com/claude-code).**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-8A2BE2)
![techniques: 180+](https://img.shields.io/badge/techniques-180%2B-f85149)
![families: 16](https://img.shields.io/badge/families-16-orange)
![mapped to OWASP Top 10](https://img.shields.io/badge/mapped%20to-OWASP%20Top%2010-1f6feb)
![authorized-only](https://img.shields.io/badge/scope-authorized--only-d29922)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-3fb950.svg)](CONTRIBUTING.md)
![GitHub stars](https://img.shields.io/github/stars/kadircnkl-gif/claude-redteam?style=social)

![redteam demo](docs/demo.gif)

> _Illustrative run against a local test target — the agent's real report format
> (`STATUS ID name -> evidence`, chained impact, and an honest "not tested" list)._

## ⚡ Quick start (30 seconds)

```bash
# 1. Install inside Claude Code
/plugin marketplace add kadircnkl-gif/claude-redteam
/plugin install redteam@claude-redteam

# 2. Point it at something you own
/redteam http://localhost:3000
```

No binary to build, no config file. Want a safe target to try it on? Spin up OWASP Juice
Shop with one command from [`examples/`](examples/), or just run
`/redteam scan this repo for secrets, vulnerable dependencies and risky code`.

## Why redteam?

| Typical scanner | `redteam` |
|-----------------|-----------|
| Runs the same canned checks everywhere | **Reasons about your target** — reads your code, finds your endpoints, picks the next move from each result |
| Dumps hundreds of unverified alerts | **A VULN must reproduce twice** with a re-runnable PoC, so false positives stay out |
| Stops at one bug | **Chains findings** to show real impact (IDOR → enumerate → dump) without ever detonating |
| Opaque score | **CVSS 3.1 + SARIF + HTML report**, with a concrete fix for every finding |

`redteam` is an AI pentest agent you install into Claude Code. Point it at any system
**you own or are authorized to test** — a web app, API, backend, mobile/desktop client,
CLI, library or service, in any language or stack — and it will fingerprint the target,
map the attack surface, and attack the things **every system has in common** using a
**180+ technique catalog** across 21 families. When it finds a hole it chains and
escalates to prove the real impact, then reports each result as `VULN / SAFE / RESIDUAL /
UNTESTED` with evidence, a CVSS score, a re-runnable PoC and a concrete fix.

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

- **21 universal attack families, 180+ stable technique IDs** — mapped to the OWASP Web,
  API, LLM and CI/CD Top 10s. See [`docs/CATALOG.md`](docs/CATALOG.md) and the full
  attacker playbook in [`docs/ATTACK-SURFACES.md`](docs/ATTACK-SURFACES.md).
- **Autonomous adversary** — charts its own attack path like a real attacker: forms a
  hypothesis, tests it, lets each result pick the next target. Full-sweep ("carnage") mode
  runs every applicable family **and** every installed tool in one pass.
- **Drives real scanners** — nmap, nuclei, sqlmap, semgrep, trivy, gitleaks, osv-scanner,
  nikto, testssl — with safe, target-scoped flags (`redteam-toolbox` + `scripts/tool_scan.py`).
- **Proof, not guesses** — writes a re-runnable PoC per finding and confirms it reproduces
  twice (`redteam-repro` + `scripts/verify_poc.py`), then scores it with CVSS 3.1
  (`scripts/cvss.py`). This keeps false-positives out, validator-style.
- **Stack-agnostic recon** — detects the framework/language from manifests, enumerates
  routes/GraphQL/OpenAPI, finds trust boundaries and dangerous sinks.
- **Attacker mindset** — doesn't stop at one bug; chains footholds (reflected value →
  stored XSS → session theft → account takeover; IDOR → enumerate → dump; SSRF → cloud
  metadata → credentials) to prove worst-case impact, within your authorized scope.
- **Demonstrate, don't detonate** — proves it *could* read every record, wipe the DB or
  own the host (reads one row, writes one marker, assumes one role); never actually steals,
  destroys or DoSes, and only ever inside the authorized scope.
- **Honest reporting** — never says "100% secure", never marks SAFE for a check that did
  not run, and always lists what it could *not* test (things needing a real deploy, a
  device, an external service, or a human cryptographer).
- **Repeatable** — turns each new attack into a script/test with a stable ID so a fixed
  bug can't silently come back.

### The 21 families

| Family | Focus | OWASP |
|--------|-------|-------|
| `RECON` | Fingerprinting, endpoint & secret discovery | — |
| `AUTHN` | Authentication, MFA, OAuth/OIDC, JWT, passkeys | A07 |
| `AUTHZ` | IDOR/BOLA, privilege escalation, mass assignment | A01 / API1,5 |
| `INJ` | SQL/NoSQL/command/SSTI/XXE/deserialization | A03 |
| `XSS` | Reflected/stored/DOM XSS, DOM clobbering, CSP | A03 |
| `FRG` | CSRF & SSRF (incl. cloud metadata), CORS | A10 |
| `CRY` | TLS config, weak crypto, secrets, randomness | A02 |
| `SES` | Session & token management | A07 |
| `API` | REST/GraphQL specifics, rate limits, webhooks | API Top 10 |
| `DOS` | Resource exhaustion, ReDoS, amplification | — |
| `CFG` | Security misconfiguration, headers, open redirect | A05 |
| `FILE` | Path traversal, upload, LFI/RFI, zip-slip | A01/A03 |
| `LOGIC` | Business logic, races, price/workflow tampering | — |
| `INF` | Cloud metadata, containers, exposed services | A05 |
| `SUP` | Dependency audit, leaked secrets | A06 |
| `CLI` | Client-side storage, mobile keystore, deep links | — |
| `NET` | Ports/services, TLS, DNS, subdomain takeover | A05 |
| `AD` | Identity, internal & lateral movement (lab only) | — |
| `SMUG` | Request smuggling, desync, cache poisoning | A05/A06 |
| `LLM` | AI/LLM apps: prompt injection, insecure tool use | LLM Top 10 |
| `CICD` | Pipeline attacks: PPE, OIDC trust, runner takeover | CICD Top 10 |

## Install

### As a Claude Code plugin (recommended)

```bash
# Add this repo as a plugin marketplace, then install:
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

## Full-sweep ("carnage") mode

Point it at an authorized target and it runs autonomously — charting its own attack path,
driving every installed scanner, chaining each hole, verifying it with a PoC and scoring it
with CVSS, across all 21 families in one pass.

![full-sweep demo](docs/full-sweep.gif)

> It proves it *could* dump every record or own the host — by reading one row, writing one
> marker, assuming one role — and never actually steals, destroys or DoSes anything. Full
> force up to the point of harm, only inside your authorized scope.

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
| **Full-sweep ("carnage") mode** | Autonomous: runs every applicable family **and** every installed tool against the authorized target in one pass, chains each hole, PoC-verifies and CVSS-scores it. |
| **Real-scanner adapters** (`skills/redteam-toolbox`, `scripts/tool_scan.py`) | Drives nmap, nuclei, sqlmap, semgrep, trivy, gitleaks, osv-scanner, nikto, testssl with safe, target-scoped flags; folds output into `findings.json`. |
| **PoC + reproduce gate** (`skills/redteam-repro`, `scripts/verify_poc.py`) | A minimal re-runnable PoC per finding, confirmed twice before it's a VULN — keeps false-positives out. |
| **CVSS + HTML report** (`scripts/cvss.py`, `scripts/to_html.py`) | Every finding scored (CVSS 3.1) and rolled into a styled, shareable HTML report. |
| **Quick repo scan** (`skills/redteam-repo-scan`) | Fast, no-running-target pass: committed secrets, vulnerable deps, static sinks. Ask Claude to "scan this repo". |
| **Standard reports** (`skills/redteam-report`) | `findings.json` (schema in `templates/`) → **SARIF** for GitHub's Security tab (`scripts/to_sarif.py`) → HTML → Markdown. |
| **Remediation library** ([`docs/FIXES.md`](docs/FIXES.md)) | A concrete, stack-aware fix for every family — each finding links to it. Finds *and* helps close bugs. |
| **Knowledge base** ([`knowledge/`](knowledge/)) | Generalized vuln patterns the agent **recalls before** a scan and **grows after** one — smarter the more it's used. Sanitized only: never secrets, real targets, or PII. |
| **Attacker playbook** ([`docs/ATTACK-SURFACES.md`](docs/ATTACK-SURFACES.md)) | Recon → foothold → escalation → lateral → impact, surface by surface, tied to technique IDs. |
| **Safe lab + real run** ([`examples/`](examples/)) | One-command OWASP Juice Shop target, plus a real end-to-end run in [`examples/live-demo/`](examples/live-demo/) (findings, SARIF, HTML, PoCs). |
| **CI workflow** (`.github/workflows/redteam-scan.yml`) | Runs the secret + dependency layers on every PR and uploads SARIF automatically. |

### Scan your own repo (no target needed)

```
/redteam scan this repo for secrets, vulnerable dependencies and risky code
```

Then turn the results into SARIF for the Security tab:

```bash
python scripts/to_sarif.py findings.json -o redteam.sarif
```

## Feedback & support

Found a false positive, a missing technique, or a stack it handles badly? Please
[open an issue](https://github.com/kadircnkl-gif/claude-redteam/issues). If `redteam` saved
you time, a ⭐ helps other people find it.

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
