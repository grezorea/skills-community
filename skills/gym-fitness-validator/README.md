# Gym And Fitness Studio Validator

Validate records and list every defect for a gym and fitness studio, from exported member membership
records. A member who stops visiting churns at renewal; overdue payment on an active plan means access and revenue disagree. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw member membership export into a decision-ready validate without
inventing data: completeness, gym and fitness studio domain rules and risk phrases
(payment failed; injury reported) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `member_id`, `plan`, `start_date`, `status`.
Metrics read when present: `attendance_rate`, `days_since_visit`, `payment_overdue_days`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `member_id` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `status_vocabulary` — status must be active/frozen/expired/cancelled
- `plan_vocabulary` — plan must be trial/monthly/quarterly/annual
- `overdue_active` — active membership with payment overdue beyond breach days is blocked until paid or frozen
- `visit_gap` — days since last visit over breach signals churn risk for active members
- `attendance_floor` — attendance rate below floor on an active plan needs a retention touch
- `frozen_attendance` — frozen membership still recording visits is an access-control inconsistency
- `start_date_format` — start_date must be YYYY-MM-DD so renewals sort

## Example
`examples/input.json` holds three realistic member membership records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common gym and fitness studio practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (gym and fitness studio rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
