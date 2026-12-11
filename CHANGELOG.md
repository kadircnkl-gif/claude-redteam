# Changelog

All notable changes to this project are documented here. Format loosely follows
[Keep a Changelog](https://keepachangelog.com/).

## [0.3.0] — 2026-12-12

### Added
- **Full-sweep ("carnage") mode** and an autonomous, self-charting attacker method — forms a
  hypothesis, tests it, lets each result pick the next target; runs every applicable family
  and every installed tool in one pass.
- **Three new attack families** closing current-threat gaps:
  - **LLM** — AI/LLM application attacks (OWASP LLM Top 10): direct & indirect prompt
    injection, system-prompt leak, insecure output handling, excessive agency / insecure tool
    use, model DoS, RAG poisoning, guardrail bypass.
  - **CICD** — CI/CD & pipeline attacks (OWASP CICD Top 10): poisoned pipeline execution,
    `pull_request_target` abuse, self-hosted runner takeover, unpinned actions, OIDC
    over-trust, secret exfil.
  - plus **NET** (network/host, TLS, DNS, subdomain takeover), **AD** (identity/lateral, lab
    only) and **SMUG** (request smuggling, desync, cache poisoning) added this line.
- **Current techniques** across existing families: OAuth device-code phishing, PKCE downgrade,
  WebAuthn/passkey downgrade, magic-link reuse (AUTHN); DOM clobbering, client-side prototype
  pollution, CSS-injection exfil (XSS). Catalog now 180+ techniques across 21 families.
- **Real-scanner adapters** (`skills/redteam-toolbox`, `scripts/tool_scan.py`): drives nmap,
  nuclei, sqlmap, semgrep, trivy, gitleaks, osv-scanner, nikto, testssl with safe,
  target-scoped flags; network tools refused against non-local/non-authorized hosts.
- **PoC + reproduce gate** (`skills/redteam-repro`, `scripts/verify_poc.py`): a minimal
  re-runnable PoC per finding, confirmed twice before it is a VULN.
- **CVSS 3.1 scoring** (`scripts/cvss.py`) and a **styled HTML report** (`scripts/to_html.py`).
- **Attacker playbook** (`docs/ATTACK-SURFACES.md`): recon → foothold → escalation → lateral
  → impact, surface by surface.
- **Real live-run example enriched**: `examples/live-demo/` now carries CVSS, SARIF, an HTML
  report and two verified PoCs.

### Changed
- `findings.json` schema gains `cvss`, `cvss_score`, `tool`, `poc`; status adds
  `FIXED`/`REGRESSION`; families extended to 21.
- **Safety reaffirmed**: "demonstrate, don't detonate" — redteam proves it *could* steal/wipe/
  own (read one row, write one marker, assume one role) but never actually exfiltrates,
  destroys or DoSes, and only ever inside the authorized scope. People-targeting attacks
  (live phishing/AiTM, MFA-fatigue) and real destruction/DDoS are explicitly out of scope.

## [0.2.0] — 2026-12-12

### Added
- **Quick repo-scan skill** (`redteam-repo-scan`): fast, no-live-target pass for secrets,
  vulnerable dependencies and static sinks.
- **Reporting pipeline** (`redteam-report` skill): `findings.json` (+ JSON schema) →
  SARIF 2.1.0 via `scripts/to_sarif.py` → Markdown report (`templates/report.md`).
- **Remediation library** (`docs/FIXES.md`): concrete per-family fixes, linked from findings.
- **Knowledge base** (`knowledge/`): generalized, sanitized vuln patterns the agent recalls
  before a scan and grows after one, via the `redteam-knowledge` skill. Never stores
  secrets, real targets, or PII.
- **Safe lab + example run** (`examples/`): one-command OWASP Juice Shop target, sample
  findings JSON, SARIF and Markdown report.
- **CI workflow** (`.github/workflows/redteam-scan.yml`): gitleaks + osv-scanner, SARIF upload.
- Agent wired to consult the knowledge base in recon and grow it on capture.
- **"Learns as it works" demo** (`docs/learning.gif`) illustrating the knowledge-base loop.
- **Real live-run example** (`examples/live-demo/`): a zero-dependency vulnerable target
  (`vulnapp.py`) scanned end-to-end — real findings, SARIF and report (7 VULN, incl. an
  IDOR → data-dump chain).

### Changed
- CI actions bumped (`checkout@v5`, `upload-sarif@v4`) to clear Node 20 deprecations.

## [0.1.0] — 2026-12-11

### Added
- Initial release of the `redteam` universal pentest subagent for Claude Code.
- Authorization gate: localhost/loopback and private lab hosts in scope by default;
  public targets require explicit operator authorization.
- 150+ technique catalog across 16 universal families mapped to OWASP Web/API Top 10
  (`agents/redteam.md`, `docs/CATALOG.md`).
- Attacker-mindset method: recon → threat model → static audit → live attack →
  escalate & chain → confirm → capture → report.
- `/redteam` slash command and plugin manifest for one-command install.
