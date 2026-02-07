"""Retrieve relevant PRA rule text from local markdown files.

Prototype: simple keyword matching over a small curated dataset.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class RuleHit:
    """A retrieved rule paragraph with its identifier and text."""

    rule_id: str
    text: str


def load_rules(markdown_path: Path) -> List[RuleHit]:
    """Load rules from a markdown file.

    Expected format:
    - Each rule starts with a line like: "### PRA Own Funds 3.2"
    - The following paragraph(s) until the next heading are the rule text.
    """
    content = markdown_path.read_text(encoding="utf-8")
    rules: List[RuleHit] = []
    current_id = None
    current_text_lines: List[str] = []

    for line in content.splitlines():
        if line.startswith("### "):
            if current_id and current_text_lines:
                rules.append(RuleHit(rule_id=current_id, text="\n".join(current_text_lines).strip()))
            current_id = line.replace("### ", "").strip()
            current_text_lines = []
        else:
            if current_id is not None:
                current_text_lines.append(line)

    if current_id and current_text_lines:
        rules.append(RuleHit(rule_id=current_id, text="\n".join(current_text_lines).strip()))

    return rules


def retrieve(markdown_path: Path, query: str) -> List[RuleHit]:
    """Return rule hits based on naive keyword overlap.

    Design choice: for interpretability, we keep the logic explicit and
    deterministic rather than using embeddings.
    """
    rules = load_rules(markdown_path)
    query_terms = {t.lower() for t in query.split() if len(t) > 2}

    scored = []
    for rule in rules:
        text_terms = {t.lower().strip(".,;:") for t in rule.text.split()}
        score = len(query_terms.intersection(text_terms))
        if score > 0:
            scored.append((score, rule))

    scored.sort(key=lambda x: x[0], reverse=True)
    if scored:
        return [r for _, r in scored]
    # Fallback: return all rules so rule text can be shown in audit trail.
    return rules
