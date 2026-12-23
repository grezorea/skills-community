# School And Training Institute Validator

Validate records and list every defect for a school and training institute, from exported student enrolment
records. Attendance predicts completion: a student below the attendance breach with fees overdue is a dropout and a receivable at once. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw student enrolment export into a decision-ready validate without
inventing data: completeness, school and training institute domain rules and risk phrases
(fee defaulter; dropout risk) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `student_id`, `course`, `batch`, `fee_status`.
Metrics read when present: `attendance_rate`, `fee_overdue_days`, `assessment_score`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `student_id` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `fee_status_vocabulary` — fee_status must be paid/partial/pending/waived
- `attendance_band` — attendance below breach blocks progression decisions, below watch needs follow-up
- `fee_overdue` — fee overdue beyond breach days on a non-waived enrolment is blocked for certification
- `fee_consistency` — fee_status paid but fee_overdue_days positive is a ledger inconsistency
- `assessment_band` — assessment score below breach needs remedial plan before next module
- `batch_format` — batch label must be a clean code so cohorts group correctly

## Example
`examples/input.json` holds three realistic student enrolment records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common school and training institute practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (school and training institute rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
