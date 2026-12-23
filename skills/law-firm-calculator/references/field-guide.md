# Field guide — Law Firm Calculator

Entity: client matter (law firm). Key field: `matter_id`
(duplicates are surfaced). Grouping field: `matter_type`.

## Required fields
- `matter_id` (required): client matter field; blank counts as missing.
- `client` (required): client matter field; blank counts as missing.
- `matter_type` (required): client matter field; blank counts as missing.
- `next_deadline` (required): client matter field; blank counts as missing.

## Metrics
- `days_to_deadline` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `unbilled_hours` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `documents_pending` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases limitation period; conflict of interest.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
