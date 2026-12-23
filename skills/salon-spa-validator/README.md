# Salon And Spa Validator

Validate records and list every defect for a salon and spa, from exported client appointment
records. Stylist hours are perishable and chemical services need a patch test first; rebook rate is the retention signal that matters. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw client appointment export into a decision-ready validate without
inventing data: completeness, salon and spa domain rules and risk phrases
(patch test missing; double booking) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `appointment_id`, `service`, `appointment_at`, `status`.
Metrics read when present: `no_show_rate`, `chair_utilisation`, `rebook_rate`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `appointment_id` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `service_vocabulary` — service must be a known salon/spa category
- `status_vocabulary` — status must be booked/confirmed/completed/cancelled/no-show
- `patch_test` — colour service without patch test recorded is blocked for safety
- `appointment_format` — appointment_at must be an ISO date/datetime so the diary sorts
- `no_show_pressure` — no_show_rate above breach means deposits/reminders are failing
- `utilisation_band` — chair utilisation below floor wastes stylist hours, above ceiling leaves no walk-in slack
- `rebook_floor` — rebook rate below floor signals retention problems

## Example
`examples/input.json` holds three realistic client appointment records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common salon and spa practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (salon and spa rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
