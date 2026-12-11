<!--
  redteam report template. The agent fills this in and writes it to redteam-report.md.
  Keep the structure; drop sections that do not apply (but never drop "Not / could not test").
  Placeholders look like {{like_this}}.
-->
# redteam report — {{target}}

- **Scope / authorization:** {{scope_basis}} ({{authorized_yes_no}})
- **Stack:** {{stack}}
- **Date:** {{date}}
- **Mode:** {{mode}}  ·  **Families run:** {{families}}

## Summary

{{one_line_verdict — e.g. "5 VULN / 24 checks; 2 chains reach an asset. 1 CRITICAL."}}

| Severity | Count |
|----------|-------|
| CRITICAL | {{n}} |
| HIGH | {{n}} |
| MEDIUM | {{n}} |
| LOW | {{n}} |

## Results

> One line per check: `STATUS ID title -> evidence`

```
{{result_lines}}
```

## What an attacker can actually reach

{{plain_language_impact — lead with REGRESSION / CRITICAL / HIGH}}

### Chains

{{for each chain: foothold -> ... -> asset, with each link proven, and the ceiling numbers}}

## Findings

<!-- repeat this block per VULN, most severe first -->
### {{ID}} — {{title}}  ({{SEVERITY}})

- **Family / OWASP / CWE:** {{family}} / {{owasp}} / {{cwe}}
- **Where:** {{location}}
- **Evidence ({{evidence_level}}):** {{evidence}}
- **Impact:** {{what it reaches}}
- **Fix:** {{concrete remediation — see docs/FIXES.md#{{family}}}}
- **Regression:** {{test/battery id that locks it}}

## Not tested / could not test

<!-- ALWAYS present. Never claim "100% secure". -->
- {{e.g. crypto design soundness — needs a cryptographer}}
- {{e.g. deployed TLS/infra — not reachable in this run}}
- {{e.g. mobile runtime — needs a device}}
- {{anything UNTESTED or BLOCKED this run, with why}}

## Machine-readable output

- `findings.json` — structured findings (schema: `templates/findings.schema.json`)
- `redteam.sarif` — SARIF 2.1.0 (`python scripts/to_sarif.py findings.json -o redteam.sarif`)
