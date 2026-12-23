# Method — School And Training Institute Validator

## What this skill does
It validate records and list every defect for a school and training institute. Attendance predicts completion: a student below the attendance breach with fees overdue is a dropout and a receivable at once. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
student_id, course, batch, fee_status; metrics attendance_rate, fee_overdue_days, assessment_score are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every student enrolment record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: fee defaulter; dropout risk),
3 blocked (a hard school and training institute rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `fee_status_vocabulary` — fee_status must be paid/partial/pending/waived.
2. `attendance_band` — attendance below breach blocks progression decisions, below watch needs follow-up.
3. `fee_overdue` — fee overdue beyond breach days on a non-waived enrolment is blocked for certification.
4. `fee_consistency` — fee_status paid but fee_overdue_days positive is a ledger inconsistency.
5. `assessment_band` — assessment score below breach needs remedial plan before next module.
6. `batch_format` — batch label must be a clean code so cohorts group correctly.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `attendance_watch` = 0.75
- `attendance_breach` = 0.6
- `fee_overdue_watch_days` = 7
- `fee_overdue_breach_days` = 30
- `score_watch` = 50
- `score_breach` = 40
These are starting points from common school and training institute practice, not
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
- Duplicate `student_id` keys: surfaced, since they double-count totals.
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
