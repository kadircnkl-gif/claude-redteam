# Changelog

All notable changes to this project are documented here. Format loosely follows
[Keep a Changelog](https://keepachangelog.com/).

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
