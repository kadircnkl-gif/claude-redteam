# Live demo — a real redteam run

A **real** end-to-end run of redteam's method against a running, intentionally-vulnerable
target on localhost. Unlike `../sample-report.md` (illustrative), every finding here is an
actual response captured from the server in `vulnapp.py`.

> Docker wasn't available for OWASP Juice Shop in the environment where this was produced,
> so the target is a zero-dependency Python stdlib app. Same pipeline, real output. To run
> against Juice Shop instead, see [`../README.md`](../README.md).

## Files

- [`vulnapp.py`](vulnapp.py) — the intentionally-vulnerable target (localhost only).
- [`findings.json`](findings.json) — the structured findings from the run.
- [`redteam.sarif`](redteam.sarif) — SARIF 2.1.0 (GitHub Security tab).
- [`report.md`](report.md) — the human report, incl. the IDOR → data-dump chain.

## Reproduce

```bash
python examples/live-demo/vulnapp.py          # http://127.0.0.1:8099
# then, in Claude Code:
/redteam http://127.0.0.1:8099
# and regenerate the SARIF:
python scripts/to_sarif.py examples/live-demo/findings.json -o examples/live-demo/redteam.sarif
```

`vulnapp.py` binds to `127.0.0.1` only. It is deliberately insecure — never expose it.
