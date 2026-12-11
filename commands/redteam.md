---
description: Launch the redteam pentest subagent against an authorized target or the current project.
argument-hint: "[target URL/host, or a description of what to test]"
---

Launch the `redteam` subagent (via the Agent tool, `subagent_type: "redteam"`) to run
an authorized penetration test.

Scope for this run: $ARGUMENTS

Before anything else, the subagent must establish authorization (its §0 gate):
- localhost / loopback and private RFC-1918 lab hosts are in scope by default;
- any public target requires the user's explicit confirmation that they own it or are
  authorized to test it.

If `$ARGUMENTS` is empty, audit the current repository's own code and any locally
runnable servers it starts (static audit + localhost live attacks only).

Have the subagent:
1. Fingerprint the target and map the attack surface.
2. Run the applicable families from its 150+ technique catalog.
3. Chain and escalate every finding to prove real impact (within the authorized scope).
4. Report each result as `STATUS ID title -> evidence`, then a plain-language summary of
   what an attacker can actually reach, each VULN with a concrete fix, and an explicit
   list of what was not or could not be tested.

Never report SAFE for an attack that did not run, and never claim "100% secure".
