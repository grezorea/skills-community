# Field guide — Gym And Fitness Studio Comparator

Entity: member membership (gym and fitness studio). Key field: `member_id`
(duplicates are surfaced). Grouping field: `plan`.

## Required fields
- `member_id` (required): member membership field; blank counts as missing.
- `plan` (required): member membership field; blank counts as missing.
- `start_date` (required): member membership field; blank counts as missing.
- `status` (required): member membership field; blank counts as missing.

## Metrics
- `attendance_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `days_since_visit` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `payment_overdue_days` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases payment failed; injury reported.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
