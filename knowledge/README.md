# redteam — Knowledge Base

A growing library of **generalized** vulnerability patterns the agent has seen, each with
its proven fix and typical escalation. The point: when redteam (or anyone using it) meets
the same *class* of bug again, it recalls the known fix and impact instead of re-deriving
them. The tool gets smarter the more it's used.

## Two layers

- **Shared / curated** — `knowledge/patterns/*.json` in this repo. Reviewed, generalized
  patterns everyone benefits from. Grows via pull request.
- **Local / private** — `.redteam/knowledge.local.jsonl` in a user's own project
  (git-ignored by default). The agent appends what it learns on a run and consults it
  first next time. Never published unless the user deliberately contributes a sanitized
  pattern upstream.

## What a pattern stores (and what it must NEVER store)

A pattern is a **class of bug + how to fix it**, not an incident report.

**Store (generalized, defensive):**
- the vulnerability class and how it typically manifests
- which stacks/frameworks it shows up in
- a detection heuristic (how to confirm it)
- the typical escalation chain (to show impact)
- the fix (link into `docs/FIXES.md`), CWE and OWASP ids

**NEVER store (hard rule — enforced by the `redteam-knowledge` skill):**
- secrets, tokens, keys, passwords, or any value from a `.env`
- real target hostnames, URLs, IPs, company/customer names, or user data (PII)
- a working, copy-paste exploit payload whose only purpose is attacking a specific system
- anything that identifies *whose* system had the bug

If a lesson can't be written without one of the above, it stays in the user's head, not
the knowledge base.

## How the agent uses it

- **Before a run:** consult patterns for the families/stack in scope — recall known fixes,
  detection tricks and escalation paths so it works faster and deeper.
- **After a run:** for each genuinely new, confirmed class, append a **sanitized** pattern
  (local by default). Update an existing pattern rather than duplicating.

See the `redteam-knowledge` skill for the consult/contribute workflow and the sanitization
checklist.
