#!/usr/bin/env python3
"""Convert a redteam findings JSON file into SARIF 2.1.0.

SARIF lets the findings show up in GitHub's Security / code-scanning tab and in any
SARIF-aware tool. The agent writes `findings.json` (see templates/findings.schema.json);
this script turns the VULN/UNCONFIRMED entries into SARIF results.

Usage:
    python scripts/to_sarif.py findings.json -o redteam.sarif
    cat findings.json | python scripts/to_sarif.py - > redteam.sarif

Pure standard library — no dependencies.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

TOOL_NAME = "redteam"
TOOL_URI = "https://github.com/kadircnkl-gif/claude-redteam"
TOOL_VERSION = "0.1.0"

# SARIF only carries actionable results; SAFE/UNTESTED/BLOCKED are not emitted.
REPORTABLE = {"VULN", "UNCONFIRMED"}

SEVERITY_TO_LEVEL = {
    "CRITICAL": "error",
    "HIGH": "error",
    "MEDIUM": "warning",
    "LOW": "note",
    "INFO": "note",
}

# For GitHub's severity sorting (security-severity is a 0-10 string).
SEVERITY_TO_SCORE = {
    "CRITICAL": "9.5",
    "HIGH": "8.0",
    "MEDIUM": "5.5",
    "LOW": "3.0",
    "INFO": "1.0",
}


def _rule(finding: dict[str, Any]) -> dict[str, Any]:
    rule_id = finding["id"]
    help_uri = f"{TOOL_URI}/blob/main/docs/CATALOG.md#{finding.get('family', '').lower()}"
    props: dict[str, Any] = {}
    if finding.get("owasp"):
        props["owasp"] = finding["owasp"]
    if finding.get("cwe"):
        props["cwe"] = finding["cwe"]
    if finding.get("family"):
        props["family"] = finding["family"]
    return {
        "id": rule_id,
        "name": finding.get("title", rule_id),
        "shortDescription": {"text": finding.get("title", rule_id)},
        "helpUri": help_uri,
        "properties": props,
    }


def _result(finding: dict[str, Any]) -> dict[str, Any]:
    severity = finding.get("severity", "MEDIUM").upper()
    message = finding.get("evidence") or finding.get("title", finding["id"])
    result: dict[str, Any] = {
        "ruleId": finding["id"],
        "level": SEVERITY_TO_LEVEL.get(severity, "warning"),
        "message": {"text": message},
        "properties": {
            "security-severity": SEVERITY_TO_SCORE.get(severity, "5.5"),
            "status": finding.get("status", "VULN"),
            "severity": severity,
        },
    }
    if finding.get("owasp"):
        result["properties"]["owasp"] = finding["owasp"]
    if finding.get("cwe"):
        result["properties"]["cwe"] = finding["cwe"]
    if finding.get("fix"):
        result["properties"]["fix"] = finding["fix"]

    loc = finding.get("location")
    if loc and loc.get("uri"):
        physical: dict[str, Any] = {
            "artifactLocation": {"uri": loc["uri"]},
        }
        if loc.get("line"):
            physical["region"] = {"startLine": int(loc["line"])}
        result["locations"] = [{"physicalLocation": physical}]
    return result


def to_sarif(data: dict[str, Any]) -> dict[str, Any]:
    findings = [f for f in data.get("findings", []) if f.get("status", "VULN") in REPORTABLE]

    rules_by_id: dict[str, dict[str, Any]] = {}
    for f in findings:
        rules_by_id.setdefault(f["id"], _rule(f))

    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": TOOL_NAME,
                        "informationUri": TOOL_URI,
                        "version": data.get("version", TOOL_VERSION),
                        "rules": list(rules_by_id.values()),
                    }
                },
                "results": [_result(f) for f in findings],
                "properties": {
                    "target": data.get("target", ""),
                    "generated": data.get("generated", ""),
                },
            }
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert redteam findings JSON to SARIF 2.1.0.")
    parser.add_argument("input", help="findings JSON file, or '-' for stdin")
    parser.add_argument("-o", "--output", help="output SARIF file (default: stdout)")
    args = parser.parse_args(argv)

    raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"error: input is not valid JSON: {exc}", file=sys.stderr)
        return 2

    sarif = to_sarif(data)
    out = json.dumps(sarif, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(out + "\n")
        n = len(sarif["runs"][0]["results"])
        print(f"wrote {args.output} ({n} result(s))", file=sys.stderr)
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
