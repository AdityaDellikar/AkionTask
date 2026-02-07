"""Interpret rules and generate structured COREP output.

This prototype uses transparent, deterministic logic to simulate LLM reasoning.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Tuple

from .retriever import RuleHit


@dataclass
class FieldValue:
    """A populated COREP field with traceability to a rule paragraph."""

    name: str
    value: float | int | None
    rule_reference: str
    rule_text_excerpt: str
    evidence: str
    calculation: str


def _extract_amounts(text: str) -> Dict[str, float]:
    """Extract key capital amounts from scenario text.

    Expected patterns (case-insensitive):
    - CET1 120000000
    - AT1=50000000
    - T2: 25000000
    """
    mapping = {
        "CET1": r"CET1\s*[:=]?\s*([0-9][0-9,]*)",
        "AT1": r"AT1\s*[:=]?\s*([0-9][0-9,]*)",
        "T2": r"T2\s*[:=]?\s*([0-9][0-9,]*)",
    }
    results: Dict[str, float] = {}

    for key, pattern in mapping.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = float(match.group(1).replace(",", ""))
            results[key] = value

    return results


def _rule_for_field(field_name: str, rule_hits: List[RuleHit]) -> str:
    """Pick the most relevant rule id for a field name.

    Design choice: simple keyword proximity; if none found, return 'N/A'.
    """
    field_terms = {t.lower() for t in field_name.split()}
    best = None
    best_score = 0
    for hit in rule_hits:
        text_terms = {t.lower().strip(".,;:") for t in hit.text.split()}
        score = len(field_terms.intersection(text_terms))
        if score > best_score:
            best_score = score
            best = hit.rule_id
    return best or "N/A"

def _rule_text_excerpt(rule_id: str, rule_index: Dict[str, RuleHit]) -> str:
    """Return a short excerpt for a given rule id, if available."""
    hit = rule_index.get(rule_id)
    if not hit:
        return ""
    text = hit.text.strip().replace("\n", " ")
    # Keep it short for audit readability.
    return text[:160] + ("..." if len(text) > 160 else "")


def interpret(
    question: str,
    scenario_text: str,
    schema: Dict,
    rule_hits: List[RuleHit],
) -> Tuple[Dict, List[str]]:
    """Create structured COREP output.

    Returns the COREP JSON structure and a list of missing field ids.
    """
    amounts = _extract_amounts(scenario_text)

    fields: Dict[str, FieldValue] = {}
    missing: List[str] = []
    rule_index = {r.rule_id: r for r in rule_hits}

    for field_id, meta in schema["fields"].items():
        name = meta["name"]
        source = meta.get("source")
        schema_rule_ref = meta.get("rule_reference")

        if source == "CET1":
            value = amounts.get("CET1")
        elif source == "AT1":
            value = amounts.get("AT1")
        elif source == "T2":
            value = amounts.get("T2")
        elif source == "TOTAL":
            value = None
        else:
            value = None

        if value is None and meta.get("required", False):
            missing.append(field_id)

        rule_reference = schema_rule_ref or _rule_for_field(name, rule_hits)
        rule_text_excerpt = _rule_text_excerpt(rule_reference, rule_index)
        evidence = ""
        calculation = ""
        if source in ("CET1", "AT1", "T2") and value is not None:
            evidence = f"{source} extracted from scenario: {value:,.0f}"
        fields[field_id] = FieldValue(
            name=name,
            value=value,
            rule_reference=rule_reference,
            rule_text_excerpt=rule_text_excerpt,
            evidence=evidence,
            calculation=calculation,
        )

    # Compute totals after initial pass.
    if "040" in fields:
        total = 0.0
        for fid in ("010", "020", "030"):
            if fields[fid].value is not None:
                total += float(fields[fid].value)
        fields["040"].value = total
        fields["040"].calculation = "Total own funds = 010 + 020 + 030 (no deductions in prototype)"
        fields["040"].evidence = "Derived from CET1/AT1/T2 values in scenario"

    output = {
        "template": schema["template"],
        "fields": {fid: fields[fid].__dict__ for fid in fields},
        "missing_fields": missing,
        "validation_warnings": [],
        "assumptions": [
            "No regulatory deductions or filters are applied in this prototype.",
            "Scenario values are taken as reported amounts without eligibility testing.",
        ],
        "question": question,
        "scenario": scenario_text,
    }
    return output, missing
