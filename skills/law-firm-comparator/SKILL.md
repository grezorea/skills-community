---
name: law-firm-comparator
description: Law Firm Comparator — compare two record sets and explain differences for a law firm (client matter records: matter_id, client, matter_type, next_deadline), tracking days_to_deadline, unbilled_hours, documents_pending and watching limitation period / conflict of interest. Use when a law firm team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Law Firm Comparator

Matters run on court and limitation deadlines: a missed date can end a case, and unbilled hours quietly become write-offs. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of client matter records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   matter_id, client, matter_type, next_deadline. Metrics read when present:
   days_to_deadline, unbilled_hours, documents_pending.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   law firm rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (law firm)
- `matter_type_vocabulary`: matter_type must be a known practice area.
- `deadline_proximity`: days to next deadline at/below breach is blocked, at/below watch needs diary confirmation.
- `deadline_format`: next_deadline must be YYYY-MM-DD so the diary sorts by urgency.
- `unbilled_hours`: unbilled hours beyond breach means work done but not invoiced.
- `documents_pending`: pending documents close to a deadline block filing preparation.
- `responsible_present`: a matter without a responsible fee-earner has no escalation path.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `matter_id` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
