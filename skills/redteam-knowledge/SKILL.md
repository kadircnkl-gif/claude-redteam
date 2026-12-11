---
name: redteam-knowledge
description: >-
  Consult and grow redteam's knowledge base of generalized vulnerability patterns (class ->
  proven fix -> typical escalation). Use at the start of a scan to recall known fixes and
  impact for the families/stack in scope, and at the end to append sanitized new patterns.
  Makes the agent faster and deeper the more it is used — without ever storing secrets,
  real targets, or PII.
---

# redteam — Knowledge base (consult & grow)

The knowledge base lets redteam reuse what it has already learned instead of re-deriving a
fix every time. Two stores (see `knowledge/README.md`):
- **Shared/curated:** `knowledge/patterns.json` (reviewed, generalized; grows via PR).
- **Local/private:** `.redteam/knowledge.local.jsonl` in the user's project (git-ignored;
  the agent's own memory across runs).

## Before a scan — CONSULT

1. Read `knowledge/patterns.json` and, if present, `.redteam/knowledge.local.jsonl`.
2. Pull the patterns whose `family` / `stacks` match the target in scope.
3. Use them to work smarter: apply the known `detection` first, expect the known
   `escalation`, and pre-load the `fix_ref` so each finding already carries its remediation.
4. Treat a recalled pattern as a lead, not a verdict — still confirm live (reproduce twice).

## After a scan — CONTRIBUTE (sanitized)

For each genuinely new, **confirmed** class (not already in the base):
1. Write a pattern object per `knowledge/patterns.schema.json`.
2. Run the **sanitization checklist** (below). If it can't pass, do not store it.
3. Append it to `.redteam/knowledge.local.jsonl` (one JSON object per line) by default.
   If an existing pattern already covers it, bump that pattern's `seen_count` and improve
   its `detection`/`escalation` instead of duplicating.
4. Only propose adding to the shared `knowledge/patterns.json` (via a PR) when the pattern
   is broadly useful and fully generalized — never automatically.

## Sanitization checklist (hard gate — all must be YES)

- [ ] No secret, token, key, password, or any `.env` value anywhere in the entry.
- [ ] No real hostname, URL, IP, company, customer, or user name (PII). Use generic
      placeholders (`/resource/{id}`, "a login form").
- [ ] `detection` is a heuristic ("a tautology in a login field bypasses auth"), **not** a
      copy-paste weaponized payload for a specific system.
- [ ] The entry describes a *class of bug and its fix*, not an incident report of whose
      system was affected.
- [ ] `fix_ref` points into `docs/FIXES.md`; `cwe`/`owasp` set where they fit.

If any box is NO, the lesson stays out of the base. A security knowledge base that leaks is
worse than none.

## Why this is safe to share

Everything stored is defensive and generic: the same information a textbook or the OWASP
cheat sheets contain, specialized to how redteam detects and fixes it. It helps defenders
close bugs faster; it does not hand anyone a key to a specific system.
