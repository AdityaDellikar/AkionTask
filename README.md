# COREP LLM Assistant (Prototype)

## Scope
- Focused only on COREP Own Funds template C 01.00
- Uses a tiny, curated PRA Own Funds rule excerpt in `data/pra_rules/own_funds_rules.md`
- Prototype-level accuracy; prioritizes traceability, interpretability, and structure

## What It Demonstrates
- Natural language input
- Retrieval of relevant rule text from local files
- Rule interpretation into structured JSON
- Readable COREP template extract
- Basic validation checks
- Audit trail mapping each field to a rule paragraph

## How It Works
- `app/retriever.py` performs simple keyword-based retrieval of rule paragraphs
- `app/llm_reasoner.py` simulates LLM reasoning with transparent deterministic logic
- `app/validator.py` performs basic consistency checks
- `app/template_renderer.py` renders a readable C 01.00 extract and audit trail

## Run the Demo
```bash
cd corep-llm-assistant
python demo.py
```

Example scenario input:
```
CET1 120000000, AT1 50000000, T2 25000000
```

## Limitations
- Not a full regulatory interpretation engine
- Uses naive keyword retrieval instead of embeddings
- No deductions, filters, or complex eligibility logic
- Not a substitute for PRA reporting guidance

## Review Checklist (Post-Run)
1. Which rule paragraph justified each populated field, and is the excerpt correct?
2. Do the extracted scenario values (CET1/AT1/T2) match what was intended?
3. Is the Total Own Funds calculation explicitly shown and consistent with components?
4. Are any fields marked missing, and are they genuinely absent in the scenario?
5. Are any “Consistency check” warnings expected given the scenario?
6. What assumptions did the prototype make that might change the reported values?
7. If the scenario text format changes, does evidence extraction still work?

## Assessment Mapping
- End-to-end behaviour: `demo.py` shows question -> retrieval -> structured output -> rendered template.
- Retrieval of regulatory text: `app/retriever.py` reads curated rules in `data/pra_rules/own_funds_rules.md`.
- LLM-style interpretation: `app/llm_reasoner.py` simulates reasoning deterministically for transparency.
- Structured output aligned to schema: `data/corep_templates/C01_own_funds_schema.json`.
- Human-readable template extract: `app/template_renderer.py`.
- Basic validation and consistency checks: `app/validator.py`.
- Audit trail with rule references and evidence: `render_audit_trail` output.
- Constrained scope: only COREP C 01.00 (Own Funds) is implemented.

## Screenshots of the prototype
<img width="866" height="352" alt="Screenshot 2026-02-07 at 6 45 52 PM" src="https://github.com/user-attachments/assets/89579e27-8daa-4ce2-b62d-87ee7d75de80" />

<img width="1032" height="360" alt="Screenshot 2026-02-07 at 6 46 26 PM" src="https://github.com/user-attachments/assets/e5d0a745-526b-4811-8222-c8b7b9e70345" />

<img width="1211" height="705" alt="Screenshot 2026-02-07 at 6 47 38 PM" src="https://github.com/user-attachments/assets/d3f7ac6c-6937-45cd-bad4-3a72884ee96d" />


