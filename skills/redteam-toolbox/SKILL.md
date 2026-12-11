---
name: redteam-toolbox
description: >-
  Drive real security scanners from the redteam agent — nmap, nuclei, sqlmap, semgrep,
  trivy, gitleaks, osv-scanner, nikto, testssl, ffuf — with safe, target-scoped flags, and
  fold their output into findings.json. Use during a live attack or repo scan to multiply
  coverage beyond hand-written probes. Network tools run only against localhost/RFC-1918 or
  an explicitly authorized target.
---

# redteam-toolbox — real-scanner adapters

The agent is not limited to hand-written `curl` probes. When a proven scanner is installed,
drive it: it finds things fast and consistently. This skill is the adapter catalog plus a
one-shot orchestrator.

## Orchestrator

```bash
# Repo-level tools only (always safe — no live target):
python scripts/tool_scan.py --root . --out findings.json

# Add network tools against an AUTHORIZED local target:
python scripts/tool_scan.py --target http://127.0.0.1:3000 --net --out findings.json
```

`tool_scan.py` detects which tools are installed, runs the applicable ones, and writes
normalized entries (status `UNCONFIRMED` — a scanner hit is a lead until you reproduce it with
a PoC). Network tools are **refused** against non-local/non-private hosts; run those by hand
only with explicit operator authorization.

## Adapter catalog

| Tool | Detect | Safe invocation | Feeds |
|------|--------|-----------------|-------|
| **gitleaks** | `which gitleaks` | `gitleaks detect --no-banner --report-format json --report-path r.json` | SUP (secrets) |
| **osv-scanner** | `which osv-scanner` | `osv-scanner --format json -r .` | SUP (deps) |
| **npm/pip/cargo/go audit** | per stack | `npm audit --omit=dev` · `pip-audit` · `cargo audit` · `govulncheck ./...` | SUP |
| **semgrep** | `which semgrep` | `semgrep --config auto --json --quiet .` | INJ/XSS/CFG (SAST) |
| **trivy** | `which trivy` | `trivy fs --scanners vuln,secret,misconfig .` / `trivy image <img>` | SUP/CFG (deps, IaC, containers) |
| **nmap** | `which nmap` | `nmap -sV -sC --top-ports 200 <local-host>` | NET (ports, services) |
| **testssl.sh** | `which testssl.sh` | `testssl.sh https://<host>:<port>` | NET-3/CRY (TLS) |
| **nuclei** | `which nuclei` | `nuclei -u <target> -severity low,medium,high,critical` | CFG/multiple (templated) |
| **nikto** | `which nikto` | `nikto -h <target>` | CFG (server misconfig) |
| **ffuf / gobuster** | `which ffuf` | `ffuf -u <target>/FUZZ -w <wordlist>` | RECON-3 (content discovery) |
| **sqlmap** | `which sqlmap` | `sqlmap -u "<target>/x?id=1" --batch --level 2` (lab) | INJ-1 (confirm/exploit SQLi) |

## Safety rules for every tool
- **Authorized target only** (§0). Network tools: localhost / `127.0.0.1` / `::1` / RFC-1918
  or a host the user authorized. No `-iL` internet ranges, no mass scanning.
- **No pivot off-host** — don't let a tool follow redirects/SSRF to another service, resolve
  via external resolvers for recon, or fire amplification/DoS.
- **Safest flags that answer the question.** Escalate intensity (sqlmap level/risk, nuclei
  template set) only with reason and inside the lab.
- **Every hit is `UNCONFIRMED`** until you reproduce it with a PoC (`redteam-repro`). Scanners
  have false positives; the report must not.
- **Don't commit tool output** — write under `.redteam/` (gitignored), then normalize into
  `findings.json`.

## After running
Merge normalized entries into `findings.json`, confirm the important ones with PoCs, score them
(`scripts/cvss.py`), and report via `redteam-report`. A scanner finds leads — the agent proves,
chains, and scores them.
