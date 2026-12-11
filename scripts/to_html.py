#!/usr/bin/env python3
"""Render a redteam findings.json as a single self-contained HTML report. Stdlib only.

Usage:
    python scripts/to_html.py findings.json -o redteam-report.html

Produces a shareable report: severity rollup, per-finding cards with CVSS, chain,
PoC link and fix. Only VULN/UNCONFIRMED/REGRESSION/RESIDUAL are shown as issues;
SAFE/UNTESTED/BLOCKED are summarized in a footer so the report stays honest.
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from typing import Any

SEV_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}
SEV_COLOR = {
    "CRITICAL": "#b4232a", "HIGH": "#d4572a", "MEDIUM": "#c08a1e",
    "LOW": "#3f7fae", "INFO": "#6b7280",
}
ISSUE_STATUS = {"VULN", "UNCONFIRMED", "REGRESSION", "RESIDUAL"}


def esc(x: Any) -> str:
    return html.escape(str(x if x is not None else ""))


def _card(f: dict) -> str:
    sev = str(f.get("severity", "INFO")).upper()
    color = SEV_COLOR.get(sev, "#6b7280")
    parts = [f'<article class="card" style="--sev:{color}">']
    parts.append('<div class="chead">')
    parts.append(f'<span class="badge" style="background:{color}">{esc(sev)}</span>')
    parts.append(f'<span class="status">{esc(f.get("status", ""))}</span>')
    parts.append(f'<code class="fid">{esc(f.get("id", ""))}</code>')
    parts.append(f'<h3>{esc(f.get("title", ""))}</h3>')
    parts.append("</div>")

    meta = []
    if f.get("cvss_score") is not None:
        meta.append(f'CVSS <b>{esc(f["cvss_score"])}</b>')
    if f.get("cvss"):
        meta.append(f'<code>{esc(f["cvss"])}</code>')
    if f.get("owasp"):
        meta.append(f'OWASP {esc(f["owasp"])}')
    if f.get("cwe"):
        meta.append(esc(f["cwe"]))
    if f.get("evidence_level"):
        meta.append(f'evidence: {esc(f["evidence_level"])}')
    if f.get("tool"):
        meta.append(f'via {esc(f["tool"])}')
    if meta:
        parts.append('<p class="meta">' + " &middot; ".join(meta) + "</p>")

    loc = f.get("location") or {}
    if isinstance(loc, dict) and loc.get("uri"):
        parts.append(f'<p class="loc"><b>Location:</b> <code>{esc(loc["uri"])}</code></p>')
    if f.get("evidence"):
        parts.append(f'<div class="block"><b>Evidence</b><pre>{esc(f["evidence"])}</pre></div>')
    chain = f.get("chain") or []
    if chain:
        steps = " &rarr; ".join(esc(c) for c in chain)
        parts.append(f'<div class="block chain"><b>Chain</b><p>{steps}</p></div>')
    if f.get("poc"):
        parts.append(f'<p class="poc"><b>PoC:</b> <code>{esc(f["poc"])}</code></p>')
    if f.get("fix"):
        parts.append(f'<div class="block fix"><b>Fix</b><p>{esc(f["fix"])}</p></div>')
    parts.append("</article>")
    return "\n".join(parts)


def render(data: dict) -> str:
    findings = data.get("findings", [])
    issues = [f for f in findings if str(f.get("status", "")).upper() in ISSUE_STATUS]
    other = [f for f in findings if str(f.get("status", "")).upper() not in ISSUE_STATUS]
    issues.sort(key=lambda f: (SEV_ORDER.get(str(f.get("severity", "INFO")).upper(), 9),
                               -float(f.get("cvss_score") or 0)))

    counts: dict[str, int] = {}
    for f in issues:
        s = str(f.get("severity", "INFO")).upper()
        counts[s] = counts.get(s, 0) + 1

    pills = "".join(
        f'<span class="pill" style="background:{SEV_COLOR[s]}">{counts.get(s,0)} {s}</span>'
        for s in ("CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO") if counts.get(s)
    ) or '<span class="pill" style="background:#2f7d32">0 issues</span>'

    target = esc(data.get("target", "—"))
    generated = esc(data.get("generated", ""))
    cards = "\n".join(_card(f) for f in issues) or "<p>No issues reproduced.</p>"

    footer_rows = "".join(
        f"<tr><td><code>{esc(f.get('id',''))}</code></td><td>{esc(f.get('status',''))}</td>"
        f"<td>{esc(f.get('title',''))}</td></tr>" for f in other
    )
    footer = (
        f'<h2>Also ran (not issues)</h2><table class="runtbl"><thead><tr>'
        f"<th>ID</th><th>Status</th><th>Check</th></tr></thead><tbody>{footer_rows}"
        f"</tbody></table>" if other else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>redteam report — {target}</title>
<style>
:root{{color-scheme:light dark}}
*{{box-sizing:border-box}}
body{{margin:0;font:16px/1.55 ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;
background:#0d1117;color:#e6edf3}}
.wrap{{max-width:980px;margin:0 auto;padding:32px 20px 80px}}
header h1{{margin:0 0 4px;font-size:1.7rem}}
header .sub{{color:#8b949e;font-size:.95rem}}
.pills{{margin:18px 0 8px;display:flex;gap:8px;flex-wrap:wrap}}
.pill{{color:#fff;padding:5px 12px;border-radius:999px;font-weight:600;font-size:.85rem}}
code{{font-family:ui-monospace,Cascadia Code,Consolas,monospace;font-size:.85em}}
.card{{border:1px solid #30363d;border-left:5px solid var(--sev);border-radius:10px;
padding:16px 18px;margin:16px 0;background:#161b22}}
.chead{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}
.chead h3{{margin:6px 0 0;flex-basis:100%;font-size:1.12rem}}
.badge{{color:#fff;padding:3px 10px;border-radius:6px;font-weight:700;font-size:.72rem;letter-spacing:.03em}}
.status{{color:#8b949e;font-size:.8rem;text-transform:uppercase;letter-spacing:.05em}}
.fid{{color:#58a6ff}}
.meta{{color:#8b949e;font-size:.85rem;margin:8px 0}}
.loc{{margin:6px 0;font-size:.9rem}}
.block{{margin:10px 0}}
.block b{{display:block;font-size:.78rem;text-transform:uppercase;letter-spacing:.05em;color:#8b949e;margin-bottom:3px}}
pre{{background:#0d1117;border:1px solid #21262d;border-radius:6px;padding:10px;overflow:auto;
white-space:pre-wrap;word-break:break-word;font-size:.82rem}}
.chain p{{margin:0;color:#ffa657}}
.fix p{{margin:0;color:#7ee787}}
.poc{{font-size:.9rem}}
.runtbl{{width:100%;border-collapse:collapse;margin-top:10px;font-size:.88rem}}
.runtbl th,.runtbl td{{text-align:left;padding:6px 10px;border-bottom:1px solid #21262d}}
.runtbl th{{color:#8b949e}}
footer{{margin-top:40px;color:#6b7280;font-size:.8rem;border-top:1px solid #21262d;padding-top:14px}}
@media(prefers-color-scheme:light){{body{{background:#fff;color:#1f2328}}.card{{background:#f6f8fa}}
pre{{background:#f6f8fa}}.sub,.meta,.status,.runtbl th{{color:#57606a}}}}
</style></head>
<body><div class="wrap">
<header>
<h1>redteam report</h1>
<div class="sub">Target: <code>{target}</code>{(' &middot; ' + generated) if generated else ''}</div>
</header>
<div class="pills">{pills}</div>
<h2>Findings</h2>
{cards}
{footer}
<footer>Generated by redteam. A finding is proven, not guessed. This report never claims a
system is "100% secure" — only what was tested and what was not.</footer>
</div></body></html>
"""


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="findings.json -> HTML report")
    ap.add_argument("findings")
    ap.add_argument("-o", "--out", default="redteam-report.html")
    args = ap.parse_args(argv)
    try:
        with open(args.findings, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(render(data))
    n = len([f for f in data.get("findings", [])
             if str(f.get("status", "")).upper() in ISSUE_STATUS])
    print(f"wrote {args.out} ({n} issue(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
