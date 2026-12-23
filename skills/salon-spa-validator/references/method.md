# Method — Salon And Spa Validator

## What this skill does
It validate records and list every defect for a salon and spa. Stylist hours are perishable and chemical services need a patch test first; rebook rate is the retention signal that matters. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
appointment_id, service, appointment_at, status; metrics no_show_rate, chair_utilisation, rebook_rate are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every client appointment record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: patch test missing; double booking),
3 blocked (a hard salon and spa rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `service_vocabulary` — service must be a known salon/spa category.
2. `status_vocabulary` — status must be booked/confirmed/completed/cancelled/no-show.
3. `patch_test` — colour service without patch test recorded is blocked for safety.
4. `appointment_format` — appointment_at must be an ISO date/datetime so the diary sorts.
5. `no_show_pressure` — no_show_rate above breach means deposits/reminders are failing.
6. `utilisation_band` — chair utilisation below floor wastes stylist hours, above ceiling leaves no walk-in slack.
7. `rebook_floor` — rebook rate below floor signals retention problems.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `no_show_watch` = 0.1
- `no_show_breach` = 0.2
- `utilisation_floor` = 0.45
- `utilisation_ceiling` = 0.95
- `rebook_floor` = 0.3
These are starting points from common salon and spa practice, not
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
- Duplicate `appointment_id` keys: surfaced, since they double-count totals.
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
