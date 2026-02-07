"""Basic validation checks for COREP Own Funds (C 01.00)."""
from __future__ import annotations

from typing import Dict, List


def validate(corep_json: Dict) -> List[str]:
    """Return validation warnings based on simple consistency checks."""
    warnings: List[str] = []
    fields = corep_json["fields"]

    # Negative values check.
    for fid, f in fields.items():
        val = f.get("value")
        if val is not None and val < 0:
            warnings.append(f"Consistency check: Field {fid} ({f['name']}) is negative.")

    # Missing AT1 warning: optional but common.
    if fields.get("020", {}).get("value") is None:
        warnings.append("Consistency check: AT1 capital (020) missing; confirm if none exists.")

    # Total consistency check.
    total = fields.get("040", {}).get("value")
    if total is not None:
        calc = 0.0
        for fid in ("010", "020", "030"):
            val = fields.get(fid, {}).get("value")
            if val is not None:
                calc += float(val)
        if abs(calc - float(total)) > 0.01:
            warnings.append("Consistency check: Total Own Funds (040) does not equal CET1+AT1+T2.")

    return warnings
