---
name: redteam-repro
description: >-
  Turn every redteam finding into a minimal, re-runnable proof-of-concept and verify it
  reproduces twice before calling it VULN. Use after a candidate vulnerability is found, to
  keep false-positives out of the report and to give the owner a one-command reproduction.
  PoCs demonstrate impact safely — they never destroy, exfiltrate, or take anything down.
---

# redteam-repro — proof-of-concept & reproduction gate

A finding is only real if it reproduces. This skill is how redteam keeps false-positives out
(the thing a validator-backed scanner does): for each candidate VULN, write a tiny PoC, run it
twice, and attach it to the finding. No reproducible PoC → `UNCONFIRMED`, not `VULN`.

## Write the PoC
One file per finding under `.redteam/poc/<ID>.<ext>` (gitignored). Keep it minimal: the single
smallest trigger, plus a clear success marker printed to stdout.

```bash
# .redteam/poc/AUTHZ-1.sh  — IDOR: read another user's object
set -e
B="http://127.0.0.1:8099"
OUT=$(curl -s "$B/api/note?id=2")           # id=2 belongs to another user
echo "$OUT"
echo "$OUT" | grep -q "bob" && echo "PWNED: read another user's note" || { echo "no-repro"; exit 1; }
```

```python
# .redteam/poc/XSS-1.py  — reflected XSS marker
import urllib.request, urllib.parse
p = "<script>alert(1)</script>"
u = "http://127.0.0.1:8099/hello?name=" + urllib.parse.quote(p)
body = urllib.request.urlopen(u, timeout=10).read().decode()
print("PWNED" if p in body else "no-repro")
```

## Demonstrate, don't detonate (REQUIRED)
The PoC proves the **capability**, not the damage (`agents/redteam.md` §1, §10):
- IDOR/data access → read **one** record, not the whole table.
- Write/delete capability → create **one** marker row, or write to a scratch path — never
  overwrite or delete real data.
- RCE → run a harmless marker (`id`, `whoami`, echo a nonce) — no destructive command.
- DoS → measure **one** request's cost; never loop a flood against a shared system.
- Never exfiltrate: count or hash what you could reach instead of copying it out.

## Verify (the reproduced-twice gate)

```bash
python scripts/verify_poc.py .redteam/poc/AUTHZ-1.sh --expect "PWNED"
# -> CONFIRMED: reproduced 2/2  (exit 0)  => set status VULN, attach poc path
python scripts/verify_poc.py .redteam/poc/flaky.sh --runs 3 --expect PWNED
```

- Success = exit 0 (default) or the `--expect` marker in output.
- Must pass on **every** run (default 2). Anything less stays `UNCONFIRMED`.

## Attach to the finding
Record the PoC path in `findings.json` so the report and SARIF can link it:

```json
{ "id": "AUTHZ-1", "status": "VULN", "poc": ".redteam/poc/AUTHZ-1.sh",
  "cvss": "CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N", "cvss_score": 6.5 }
```

Then score it (`scripts/cvss.py`) and report it (`redteam-report`). The owner gets a finding
they can reproduce in one command — and that you proved without breaking anything.
