#!/usr/bin/env python3
"""Re-run a PoC script to confirm a finding reproduces. Stdlib only.

    python scripts/verify_poc.py .redteam/poc/AUTHZ-1.sh
    python scripts/verify_poc.py .redteam/poc/XSS-1.sh --expect "<script>alert(1)</script>"
    python scripts/verify_poc.py poc.py --runs 3 --expect PWNED

A finding is confirmed only when its PoC reproduces on EVERY run (default 2). Success =
exit code 0 by default, or (with --expect) the marker string appearing in the output.
This is the reproduced-twice gate that keeps false-positives out of a report.

Exit code 0 = reproduced on every run (CONFIRMED); 1 = did not; 2 = usage/error.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

TIMEOUT = 120


def _runner(path: Path) -> list[str]:
    suf = path.suffix.lower()
    if suf == ".py":
        return [sys.executable, "-I", str(path)]
    if suf in (".sh", ".bash", ""):
        return ["bash", str(path)]
    if suf in (".js", ".mjs", ".cjs"):
        return ["node", str(path)]
    return ["bash", str(path)]


def run_once(path: Path, expect: str | None) -> tuple[bool, str]:
    try:
        p = subprocess.run(_runner(path), capture_output=True, text=True,
                           timeout=TIMEOUT, check=False)
    except (subprocess.TimeoutExpired, OSError) as e:
        return False, f"error: {e}"
    out = (p.stdout or "") + (p.stderr or "")
    if expect is not None:
        return (expect in out), out
    return (p.returncode == 0), out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="re-run a PoC to confirm reproduction")
    ap.add_argument("poc")
    ap.add_argument("--runs", type=int, default=2, help="required reproductions (default 2)")
    ap.add_argument("--expect", help="success marker string in output (default: exit 0)")
    args = ap.parse_args(argv)

    path = Path(args.poc)
    if not path.exists():
        print(f"error: no such PoC: {path}", file=sys.stderr)
        return 2

    ok_count = 0
    for i in range(1, args.runs + 1):
        ok, out = run_once(path, args.expect)
        tail = out.strip().splitlines()[-1] if out.strip() else ""
        print(f"run {i}/{args.runs}: {'REPRODUCED' if ok else 'no-repro'}  {tail[:100]}")
        ok_count += 1 if ok else 0

    if ok_count == args.runs:
        print(f"CONFIRMED: reproduced {ok_count}/{args.runs} -> status VULN")
        return 0
    print(f"NOT CONFIRMED: reproduced {ok_count}/{args.runs} -> status UNCONFIRMED")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
