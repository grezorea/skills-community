# Method — Restaurant Validator

## What this skill does
It validate records and list every defect for a restaurant. Covers are perishable: no-shows and slow table turns waste the service, and food-cost drift eats margin plate by plate. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
booking_id, party_size, booking_at, status; metrics no_show_rate, table_turn_minutes, food_cost_rate are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every table booking record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: allergy not recorded; double booking),
3 blocked (a hard restaurant rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `status_vocabulary` — status must be booked/confirmed/seated/completed/cancelled/no-show.
2. `party_size_sanity` — party_size must be a positive whole number; large parties need a deposit/confirmation rule.
3. `booking_time_format` — booking_at must be an ISO date/datetime so the diary sorts.
4. `no_show_pressure` — no_show_rate above breach means confirmation/deposit policy is failing.
5. `table_turn` — table turn beyond breach minutes blocks the next seating.
6. `food_cost` — food cost rate above breach means menu pricing or waste is out of control.
7. `allergy_flag` — notes mentioning allergy without allergy recorded is a safety block.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `no_show_watch` = 0.08
- `no_show_breach` = 0.15
- `turn_watch_minutes` = 105
- `turn_breach_minutes` = 150
- `food_cost_watch` = 0.32
- `food_cost_breach` = 0.4
- `large_party` = 10
These are starting points from common restaurant practice, not
universal truth. A high-volume business and a boutique firm should tune
them differently; change the config, re-run the tests, and note the change
with the output so results stay comparable over time.

## How the validate uses severity
The engine (`scripts/engine.py`) is specific to the validate task: it consumes
severity, reasons, missing fields and metric verdicts from the domain pack
and shapes them into type, format, vocabulary and cross-field defects, no fixes invented. Weights in the domain pack differ per task,
so a sibling skill's output is not interchangeable with this one.

## Edge cases handled
- Blank/absent required fields: reported, severity raised, never filled.
- Wrong types (text where a number belongs): metric verdict `unknown`,
  defect listed by the validator, no crash anywhere.
- Non-object rows: severity blocked with an explicit reason.
- Duplicate `booking_id` keys: surfaced, since they double-count totals.
- Rates as percents vs fractions: normalised only where the pack documents.
- Empty input: a valid empty result, not an error.
- Invalid JSON / wrong shape: exit code 2, error on stderr, no partial output.

## Verification
`tests/test_tool.py` covers the normal example, the edge example, empty
input, domain-rule firing (clean and blocked samples), and invalid-input
exit codes. Run `python3 -m unittest discover -s tests -v` after any
threshold or rule change; a red suite means do not trust the output.

## Human approval points
Review reasons before acting; approve any external message, charge or
publish separately and explicitly. Record outcomes (corrections, replies,
opt-outs) and feed them back before the next run.

## Limitations
Literal risk-phrase matching, threshold-based judgement, and export quality
bound the result. This skill explains its reasoning so a human can overrule
it — that overrule, recorded, is part of the method.
