# Method — Gym And Fitness Studio Validator

## What this skill does
It validate records and list every defect for a gym and fitness studio. A member who stops visiting churns at renewal; overdue payment on an active plan means access and revenue disagree. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
member_id, plan, start_date, status; metrics attendance_rate, days_since_visit, payment_overdue_days are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every member membership record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: payment failed; injury reported),
3 blocked (a hard gym and fitness studio rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `status_vocabulary` — status must be active/frozen/expired/cancelled.
2. `plan_vocabulary` — plan must be trial/monthly/quarterly/annual.
3. `overdue_active` — active membership with payment overdue beyond breach days is blocked until paid or frozen.
4. `visit_gap` — days since last visit over breach signals churn risk for active members.
5. `attendance_floor` — attendance rate below floor on an active plan needs a retention touch.
6. `frozen_attendance` — frozen membership still recording visits is an access-control inconsistency.
7. `start_date_format` — start_date must be YYYY-MM-DD so renewals sort.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `days_since_visit_watch` = 14
- `days_since_visit_breach` = 30
- `overdue_watch_days` = 3
- `overdue_breach_days` = 15
- `attendance_floor` = 0.25
These are starting points from common gym and fitness studio practice, not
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
- Duplicate `member_id` keys: surfaced, since they double-count totals.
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
