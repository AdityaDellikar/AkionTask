"""End-to-end CLI demo for the COREP Own Funds (C 01.00) assistant."""
from __future__ import annotations

import json
from pathlib import Path

from app.llm_reasoner import interpret
from app.retriever import retrieve
from app.template_renderer import render, render_audit_trail
from app.validator import validate


DATA_DIR = Path(__file__).parent / "data"
RULES_MD = DATA_DIR / "pra_rules" / "own_funds_rules.md"
SCHEMA_JSON = DATA_DIR / "corep_templates" / "C01_own_funds_schema.json"


def main() -> None:
    print("COREP Own Funds Assistant (Prototype)\n")

    # Natural language input
    question = input("Question: ").strip() or "How should we report own funds?"
    scenario = input("Scenario (e.g., CET1 120000000, AT1 50000000, T2 25000000): ").strip()
    if not scenario:
        scenario = "CET1 120000000, AT1 50000000, T2 25000000"

    # Retrieve relevant rule text
    rule_hits = retrieve(RULES_MD, question + " " + scenario)

    # Load schema
    schema = json.loads(SCHEMA_JSON.read_text(encoding="utf-8"))

    # Interpret rules and create structured output
    corep_json, missing = interpret(question, scenario, schema, rule_hits)

    # Validate
    warnings = validate(corep_json)
    corep_json["validation_warnings"] = warnings

    # Render outputs
    print("\n" + render(corep_json))

    if corep_json.get("assumptions"):
        print("\nAssumptions")
        print("=" * 40)
        for a in corep_json["assumptions"]:
            print(f"- {a}")

    if warnings:
        print("\nValidation Warnings")
        print("=" * 40)
        for w in warnings:
            print(f"- {w}")

    if missing:
        print("\nMissing Fields")
        print("=" * 40)
        for m in missing:
            print(f"- {m}")

    print("\n" + render_audit_trail(corep_json))

    print("\nStructured JSON")
    print("=" * 40)
    print(json.dumps(corep_json, indent=2))


if __name__ == "__main__":
    main()
