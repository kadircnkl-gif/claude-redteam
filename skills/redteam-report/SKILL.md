---
name: redteam-report
description: >-
  Produce redteam's standard output: a machine-readable findings.json, a SARIF 2.1.0 file
  for GitHub code scanning, and a human Markdown report. Use at the end of any redteam
  run, or when the user asks for a report, SARIF, or CI-integrable output.
---

# redteam — Reporting

Turn the run's results into three artifacts so they are shareable, trustworthy, and
CI-integrable. Produce all three at the end of a scan.

## 1. findings.json (source of truth)

Write one object per check you actually ran, following
`templates/findings.schema.json`. Required per finding: `id`, `family`, `title`,
`status`, `severity`, `evidence`. Add `owasp`, `cwe`, `fix`, `chain`, and `location`
(file+line or URL) whenever known. Example:

```json
{
  "tool": "redteam",
  "version": "0.1.0",
  "target": "http://localhost:3000",
  "generated": "2026-12-11T20:00:00Z",
  "scope": { "authorized": true, "basis": "loopback" },
  "findings": [
    {
      "id": "AUTHZ-1", "family": "AUTHZ", "title": "IDOR on /api/orders/{id}",
      "status": "VULN", "severity": "CRITICAL", "evidence_level": "live",
      "evidence": "GET /api/orders/1002 with user A's session returned user B's order",
      "owasp": "API1", "cwe": "CWE-639",
      "fix": "Scope the query by the authenticated user; check ownership server-side.",
      "chain": ["AUTHZ-1", "enumerate ids 1000-3500", "dumped 2,418 orders"],
      "location": { "uri": "src/routes/orders.ts", "line": 42 }
    }
  ]
}
```

Only genuine results belong here. Never write `SAFE` as a padded finding count; `SAFE`
entries are allowed but are not emitted to SARIF.

## 2. SARIF (GitHub Security tab / CI)

```bash
python scripts/to_sarif.py findings.json -o redteam.sarif
```
Only `VULN`/`UNCONFIRMED` become SARIF results; severity maps to error/warning/note and a
`security-severity` score. Upload it in CI with `github/codeql-action/upload-sarif` (see
`.github/workflows/redteam-scan.yml`) to show findings inline on the PR.

## 3. Markdown report (humans)

Fill `templates/report.md` and write it to `redteam-report.md`. Keep the structure; the
**"Not tested / could not test"** section is mandatory and never empty. Lead the impact
section with any REGRESSION / CRITICAL / HIGH, and show each chain's full path.

## Rules

- Map every finding to OWASP (Web/API Top 10) and a CWE where one fits — it makes the
  report audit-friendly.
- Never claim "100% secure". The honest close is "no attack I ran reached X; here is what
  still needs <deploy test / device / external audit>."
- Keep `findings.json`, the SARIF, and the Markdown in sync — they come from one run.
