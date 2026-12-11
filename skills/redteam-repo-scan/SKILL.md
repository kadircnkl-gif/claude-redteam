---
name: redteam-repo-scan
description: >-
  Fast, no-live-target security scan of a code repository: committed secrets, vulnerable
  dependencies, and dangerous static sinks. Use when the user wants to "scan this repo",
  run a pre-commit/pre-release security check, or when no running target is available.
  Loaded by the redteam agent; works in any stack.
---

# redteam — Quick repo scan

A fast pass that needs **no running server** — the highest-value check for the most
people. Three layers: secrets, dependencies, static sinks. Prefer the repo's own tooling;
only call external scanners if they are installed. Everything here is read-only.

## 1. Secrets (committed credentials)

```bash
gitleaks detect --no-banner --redact || true          # if installed
trufflehog filesystem . --no-update 2>/dev/null || true
```
Fallback grep when neither is installed (triage, not authoritative):
```bash
grep -rnIE '(api[_-]?key|secret|token|password|BEGIN (RSA|EC|OPENSSH) PRIVATE KEY|AKIA[0-9A-Z]{16})' \
  --exclude-dir={.git,node_modules,dist,build,vendor} . | head -50
```
Also check that `.env*` is git-ignored and not tracked (`git ls-files | grep -E '\.env'`).
Any real secret found ⇒ **CRITICAL (SUP-2)**: report it as *present at file:line* (never
print the value), and tell the user to **rotate** it, then purge history.

## 2. Vulnerable dependencies (pick per stack)

```bash
npm audit --omit=dev || pnpm audit --prod || yarn npm audit   # JS/TS
pip-audit || safety check                                     # Python
govulncheck ./...                                             # Go
cargo audit                                                   # Rust
osv-scanner -r .                                              # cross-ecosystem, if installed
```
Map each advisory to **SUP-1**; note the package, version, advisory id, and fixed version.

## 3. Static sinks (fast, high-signal grep then read in context)

Run the greps, then **read each hit** — a match is a lead, not a finding.

```bash
# Injection / command / eval
grep -rnIE "(child_process|exec\(|execSync|spawn|os\.system|subprocess\.|eval\(|new Function)" src app lib 2>/dev/null | head
grep -rnIE "SELECT .*\+|query\(\s*[\"'\`].*\$\{|f\"SELECT|\.raw\(" . --include=*.{js,ts,py,go,java,rb,php} 2>/dev/null | head
# XSS sinks
grep -rnIE "(dangerouslySetInnerHTML|innerHTML|v-html|mark_safe|\|safe)" . --include=*.{js,jsx,ts,tsx,vue,py,html} 2>/dev/null | head
# SSRF / outbound with user input
grep -rnIE "(fetch|axios|requests\.(get|post)|http\.get|urlopen)\(" . 2>/dev/null | head
# Crypto / auth smells
grep -rnIE "(Math\.random|md5|sha1|rejectUnauthorized\s*:\s*false|verify=False|InsecureSkipVerify)" . 2>/dev/null | head
# Debug / disabled protections
grep -rnIE "(DEBUG\s*=\s*True|cors.*origin.*true|app\.use\(cors\(\)\))" . 2>/dev/null | head
```

Map to the right family: injection→`INJ`, XSS→`XSS`, SSRF→`FRG-3`, weak crypto→`CRY`,
disabled TLS verify→`CRY-1`, debug/CORS→`CFG`.

## Output

Write findings to `findings.json` (schema: `templates/findings.schema.json`), one entry
per real issue, with `location` (file + line). Then the user can run
`python scripts/to_sarif.py findings.json -o redteam.sarif` to surface them in GitHub's
Security tab. Fixes come from `docs/FIXES.md`.

## Honesty rules

- Report a static-only lead as `evidence_level: static`, not `live`.
- A grep hit you did not read is `UNTESTED`, not a finding.
- This scan does **not** cover live-only issues (auth bypass, IDOR, business logic). Say so:
  for those, run the full `redteam` agent against a running, authorized target.
