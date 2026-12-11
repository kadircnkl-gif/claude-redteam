# Contributing to claude-redteam

Thanks for helping make the agent sharper. The two things that matter most here are
**new attack techniques** and **keeping the agent honest**.

## Ground rules

- This is an **authorized-only** tool. Nothing in a contribution may encourage or ease
  attacking systems the operator does not own or have permission to test. Keep the
  authorization gate (`agents/redteam.md` §0) intact and strict.
- No malware, no real-world exploit payloads against third parties, no detection-evasion
  tricks whose only purpose is unauthorized attack.
- Techniques must be **defensive in intent**: find the hole so it can be fixed.

## Adding a technique

1. Pick the right family (`RECON`, `AUTHN`, `AUTHZ`, `INJ`, `XSS`, `FRG`, `CRY`, `SES`,
   `API`, `DOS`, `CFG`, `FILE`, `LOGIC`, `INF`, `SUP`, `CLI`).
2. Give it the next free stable id in that family, e.g. `API-11`.
3. Add one line to **both**:
   - the catalog in `agents/redteam.md` (§4), and
   - [`docs/CATALOG.md`](docs/CATALOG.md).
4. Map it to OWASP Web/API Top 10 if it fits.
5. Describe the *minimal* probe and what evidence proves it — not a weaponised payload.

Keep the two catalogs in sync. The agent file is the source of truth for behaviour; the
docs file is the human reference.

## Improving the agent's method

Edits to the phases, mindset, severity model, or reporting format are welcome. Preserve:
- the authorization gate,
- the "never claim 100% secure / never mark SAFE for an unrun check" rules,
- the "chain and escalate to prove impact" behaviour,
- the explicit "not / could not test" list in every report.

## Testing your change

Install the agent locally (see the README) and run it against an intentionally
vulnerable, **locally hosted** app you control (e.g. OWASP Juice Shop, DVWA, or your own
test server on `localhost`). Confirm the new technique produces a clear
`STATUS ID title -> evidence` line and a concrete fix.

## PRs

- One logical change per PR.
- Update `CHANGELOG.md`.
- Explain what you tested it against (localhost only).
