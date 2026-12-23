---
name: school-training-comparator
description: School And Training Institute Comparator — compare two record sets and explain differences for a school and training institute (student enrolment records: student_id, course, batch, fee_status), tracking attendance_rate, fee_overdue_days, assessment_score and watching fee defaulter / dropout risk. Use when a school and training institute team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# School And Training Institute Comparator

Attendance predicts completion: a student below the attendance breach with fees overdue is a dropout and a receivable at once. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of student enrolment records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   student_id, course, batch, fee_status. Metrics read when present:
   attendance_rate, fee_overdue_days, assessment_score.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   school and training institute rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (school and training institute)
- `fee_status_vocabulary`: fee_status must be paid/partial/pending/waived.
- `attendance_band`: attendance below breach blocks progression decisions, below watch needs follow-up.
- `fee_overdue`: fee overdue beyond breach days on a non-waived enrolment is blocked for certification.
- `fee_consistency`: fee_status paid but fee_overdue_days positive is a ledger inconsistency.
- `assessment_band`: assessment score below breach needs remedial plan before next module.
- `batch_format`: batch label must be a clean code so cohorts group correctly.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `student_id` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
