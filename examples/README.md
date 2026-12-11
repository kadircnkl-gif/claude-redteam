# Examples — try redteam in 2 minutes

A safe, intentionally vulnerable target to practise against, plus a sample of what the
agent produces.

## Spin up a safe lab (localhost only)

[OWASP Juice Shop](https://owasp.org/www-project-juice-shop/) is built to be hacked. It
runs on `127.0.0.1` so only your machine can reach it (redteam treats loopback as
in-scope — no authorization prompt needed).

```bash
docker compose -f examples/docker-compose.yml up -d
# wait a few seconds for it to boot, then open http://localhost:3000
```

Now, in Claude Code:

```
/redteam http://localhost:3000
```

When you're done:

```bash
docker compose -f examples/docker-compose.yml down
```

## What a run looks like

- [`sample-report.md`](sample-report.md) — an illustrative Markdown report.
- [`juice-shop.findings.json`](juice-shop.findings.json) — the structured findings.
- [`juice-shop.sarif`](juice-shop.sarif) — SARIF 2.1.0 for GitHub's Security tab.

Regenerate the SARIF from the findings to see the reporting pipeline:

```bash
python scripts/to_sarif.py examples/juice-shop.findings.json -o examples/juice-shop.sarif
```

## Other legal practice targets

Any of these, run locally or on an account you own:
- **DVWA**, **WebGoat**, **bWAPP** (deliberately vulnerable apps)
- Your own app on `localhost` / a staging host you control (pass `--authorize` for a
  non-loopback host you own)

Never point redteam at a target you don't own or aren't authorized to test.
