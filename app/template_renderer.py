"""Render a human-readable COREP Own Funds template extract."""
from __future__ import annotations

from typing import Dict, List


def render(corep_json: Dict) -> str:
    """Return a formatted text table of COREP fields."""
    fields = corep_json["fields"]

    lines: List[str] = []
    lines.append("COREP C 01.00 - Own Funds")
    lines.append("=" * 40)
    lines.append(f"{'Row':<6} {'Field':<35} {'Value':>15}")
    lines.append("-" * 40)

    for fid in sorted(fields.keys()):
        f = fields[fid]
        val = f["value"]
        val_str = "" if val is None else f"{val:,.0f}"
        lines.append(f"{fid:<6} {f['name']:<35} {val_str:>15}")

    return "\n".join(lines)


def render_audit_trail(corep_json: Dict) -> str:
    """Return a readable audit trail mapping fields to rule references."""
    fields = corep_json["fields"]
    lines: List[str] = []
    lines.append("Audit Trail")
    lines.append("=" * 40)

    for fid in sorted(fields.keys()):
        f = fields[fid]
        lines.append(f"{fid} {f['name']}")
        lines.append(f"Rule: {f['rule_reference']}")
        if f.get("rule_text_excerpt"):
            lines.append(f"Excerpt: {f['rule_text_excerpt']}")
        if f.get("evidence"):
            lines.append(f"Evidence: {f['evidence']}")
        if f.get("calculation"):
            lines.append(f"Calculation: {f['calculation']}")
        lines.append("-" * 40)

    return "\n".join(lines)
