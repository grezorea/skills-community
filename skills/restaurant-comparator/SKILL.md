---
name: restaurant-comparator
description: Restaurant Comparator — compare two record sets and explain differences for a restaurant (table booking records: booking_id, party_size, booking_at, status), tracking no_show_rate, table_turn_minutes, food_cost_rate and watching allergy not recorded / double booking. Use when a restaurant team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Restaurant Comparator

Covers are perishable: no-shows and slow table turns waste the service, and food-cost drift eats margin plate by plate. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of table booking records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   booking_id, party_size, booking_at, status. Metrics read when present:
   no_show_rate, table_turn_minutes, food_cost_rate.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   restaurant rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (restaurant)
- `status_vocabulary`: status must be booked/confirmed/seated/completed/cancelled/no-show.
- `party_size_sanity`: party_size must be a positive whole number; large parties need a deposit/confirmation rule.
- `booking_time_format`: booking_at must be an ISO date/datetime so the diary sorts.
- `no_show_pressure`: no_show_rate above breach means confirmation/deposit policy is failing.
- `table_turn`: table turn beyond breach minutes blocks the next seating.
- `food_cost`: food cost rate above breach means menu pricing or waste is out of control.
- `allergy_flag`: notes mentioning allergy without allergy recorded is a safety block.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `booking_id` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
