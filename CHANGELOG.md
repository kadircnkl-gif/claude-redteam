# Changelog

All notable changes to this project are documented here. Format loosely follows
[Keep a Changelog](https://keepachangelog.com/).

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
