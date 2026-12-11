#!/usr/bin/env python3
"""Detect installed security scanners and run the safe, repo/localhost-scoped ones,
merging their output into a redteam findings.json. Stdlib only.

    python scripts/tool_scan.py --out findings.json            # repo-level tools only
    python scripts/tool_scan.py --target http://127.0.0.1:3000 --net --out findings.json

Repo-level tools (always safe): gitleaks, osv-scanner, semgrep, trivy.
Network tools (only with --net AND an authorized local/RFC-1918 target): nmap, nuclei, nikto.

SAFETY: network tools run ONLY against localhost / 127.0.0.1 / ::1 / RFC-1918 hosts, to keep
this from being pointed at third parties. Public targets are refused — run those by hand with
explicit operator authorization. Tool hits are recorded as UNCONFIRMED: confirm with a PoC.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import os
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

TIMEOUT = 600


def have(tool: str) -> bool:
    return shutil.which(tool) is not None


def _run(cmd: list[str], cwd: str | None = None) -> tuple[int, str, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           timeout=TIMEOUT, check=False)
        return p.returncode, p.stdout, p.stderr
    except (subprocess.TimeoutExpired, OSError) as e:
        return -1, "", str(e)


def _is_local(host: str) -> bool:
    if host in ("localhost", "127.0.0.1", "::1", ""):
        return True
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_loopback or ip.is_private
    except ValueError:
        return host.endswith(".localhost") or host.endswith(".test")


def _finding(fid: str, family: str, title: str, sev: str, tool: str,
             evidence: str, loc: str | None = None) -> dict:
    f = {"id": fid, "family": family, "title": title, "status": "UNCONFIRMED",
         "severity": sev, "evidence_level": "dep" if family == "SUP" else "live",
         "tool": tool, "evidence": evidence[:800],
         "fix": f"Confirm then remediate; see docs/FIXES.md#{family.lower()}"}
    if loc:
        f["location"] = {"uri": loc}
    return f


def scan_gitleaks(findings: list[dict], root: str) -> None:
    if not have("gitleaks"):
        return
    with tempfile.TemporaryDirectory() as td:
        rep = os.path.join(td, "gl.json")
        _run(["gitleaks", "detect", "--no-banner", "--report-format", "json",
              "--report-path", rep, "--source", root])
        if not os.path.exists(rep):
            return
        try:
            data = json.load(open(rep, encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return
        for i, r in enumerate(data or [], 1):
            desc = r.get("Description", "secret")
            where = f'{r.get("File","?")}:{r.get("StartLine","?")}'
            findings.append(_finding(f"SUP-GL-{i}", "SUP", f"Committed secret: {desc}",
                                     "HIGH", "gitleaks", f"{desc} at {where}", where))


def scan_osv(findings: list[dict], root: str) -> None:
    if not have("osv-scanner"):
        return
    rc, out, _ = _run(["osv-scanner", "--format", "json", "-r", root])
    if not out.strip():
        return
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        return
    i = 0
    for res in data.get("results", []):
        src = (res.get("source") or {}).get("path", "")
        for pkg in res.get("packages", []):
            name = (pkg.get("package") or {}).get("name", "?")
            ver = (pkg.get("package") or {}).get("version", "?")
            for vuln in pkg.get("vulnerabilities", []):
                i += 1
                vid = vuln.get("id", "OSV")
                findings.append(_finding(
                    f"SUP-OSV-{i}", "SUP", f"Vulnerable dependency {name}@{ver} ({vid})",
                    "HIGH", "osv-scanner", f"{name}@{ver}: {vid} (from {src})", src))


def scan_semgrep(findings: list[dict], root: str) -> None:
    if not have("semgrep"):
        return
    rc, out, _ = _run(["semgrep", "--config", "auto", "--json", "--quiet", root], cwd=root)
    if not out.strip():
        return
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        return
    for i, r in enumerate(data.get("results", []), 1):
        extra = r.get("extra", {})
        sev = {"ERROR": "HIGH", "WARNING": "MEDIUM"}.get(extra.get("severity", ""), "LOW")
        where = f'{r.get("path","?")}:{r.get("start",{}).get("line","?")}'
        msg = extra.get("message", r.get("check_id", "semgrep finding"))
        findings.append(_finding(f"INJ-SG-{i}", "INJ", msg[:90], sev, "semgrep",
                                 f"{r.get('check_id','')} at {where}", where))


def scan_trivy(findings: list[dict], root: str) -> None:
    if not have("trivy"):
        return
    rc, out, _ = _run(["trivy", "fs", "--quiet", "--format", "json",
                       "--scanners", "vuln,secret,misconfig", root])
    if not out.strip():
        return
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        return
    i = 0
    for res in data.get("Results", []) or []:
        tgt = res.get("Target", "")
        for v in res.get("Vulnerabilities", []) or []:
            i += 1
            findings.append(_finding(
                f"SUP-TR-{i}", "SUP",
                f"{v.get('PkgName','?')} {v.get('VulnerabilityID','')}",
                v.get("Severity", "MEDIUM").upper() if v.get("Severity") else "MEDIUM",
                "trivy", v.get("Title", "")[:200], tgt))
        for m in res.get("Misconfigurations", []) or []:
            i += 1
            findings.append(_finding(
                f"CFG-TR-{i}", "CFG", m.get("Title", "misconfiguration")[:90],
                m.get("Severity", "MEDIUM").upper() if m.get("Severity") else "MEDIUM",
                "trivy", m.get("Description", "")[:200], tgt))


def scan_nmap(findings: list[dict], host: str) -> None:
    if not have("nmap"):
        return
    rc, out, _ = _run(["nmap", "-sV", "-T4", "--top-ports", "200", host])
    for line in out.splitlines():
        line = line.strip()
        if "/tcp" in line and "open" in line:
            findings.append(_finding(f"NET-{len(findings)+1}", "NET",
                                     f"Open service: {line}", "INFO", "nmap", line, host))


def scan_nuclei(findings: list[dict], target: str) -> None:
    if not have("nuclei"):
        return
    rc, out, _ = _run(["nuclei", "-u", target, "-silent", "-jsonl",
                       "-severity", "low,medium,high,critical"])
    for i, ln in enumerate(out.splitlines(), 1):
        ln = ln.strip()
        if not ln:
            continue
        try:
            r = json.loads(ln)
        except json.JSONDecodeError:
            continue
        info = r.get("info", {})
        sev = info.get("severity", "info").upper()
        findings.append(_finding(f"CFG-NU-{i}", "CFG", info.get("name", "nuclei"),
                                 sev if sev != "INFO" else "LOW", "nuclei",
                                 r.get("matched-at", target), r.get("matched-at", target)))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="run installed scanners into findings.json")
    ap.add_argument("--target", help="live target URL (for --net tools)")
    ap.add_argument("--root", default=".", help="repo root to scan (default: .)")
    ap.add_argument("--net", action="store_true", help="also run network tools (local target only)")
    ap.add_argument("--out", default="findings.json")
    args = ap.parse_args(argv)

    findings: list[dict] = []
    detected = [t for t in ("gitleaks", "osv-scanner", "semgrep", "trivy",
                            "nmap", "nuclei", "nikto") if have(t)]
    print(f"detected tools: {', '.join(detected) or 'none'}")

    scan_gitleaks(findings, args.root)
    scan_osv(findings, args.root)
    scan_semgrep(findings, args.root)
    scan_trivy(findings, args.root)

    if args.net:
        if not args.target:
            print("error: --net needs --target", file=sys.stderr)
            return 2
        host = urlsplit(args.target if "//" in args.target else "//" + args.target).hostname or ""
        if not _is_local(host):
            print(f"refused: {host} is not localhost/RFC-1918; run network tools by hand "
                  f"with explicit authorization", file=sys.stderr)
            return 3
        scan_nmap(findings, host)
        scan_nuclei(findings, args.target)

    out = {"tool": "redteam", "mode": "tool_scan",
           "target": args.target or args.root, "findings": findings}
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    print(f"wrote {args.out} ({len(findings)} finding(s), all UNCONFIRMED - confirm with a PoC)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
