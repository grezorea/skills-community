# Law Firm Validator

Validate records and list every defect for a law firm, from exported client matter
records. Matters run on court and limitation deadlines: a missed date can end a case, and unbilled hours quietly become write-offs. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw client matter export into a decision-ready validate without
inventing data: completeness, law firm domain rules and risk phrases
(limitation period; conflict of interest) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `matter_id`, `client`, `matter_type`, `next_deadline`.
Metrics read when present: `days_to_deadline`, `unbilled_hours`, `documents_pending`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `matter_id` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `matter_type_vocabulary` — matter_type must be a known practice area
- `deadline_proximity` — days to next deadline at/below breach is blocked, at/below watch needs diary confirmation
- `deadline_format` — next_deadline must be YYYY-MM-DD so the diary sorts by urgency
- `unbilled_hours` — unbilled hours beyond breach means work done but not invoiced
- `documents_pending` — pending documents close to a deadline block filing preparation
- `responsible_present` — a matter without a responsible fee-earner has no escalation path

## Example
`examples/input.json` holds three realistic client matter records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common law firm practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (law firm rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
