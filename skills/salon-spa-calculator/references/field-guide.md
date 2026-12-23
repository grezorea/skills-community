# Field guide — Salon And Spa Calculator

Entity: client appointment (salon and spa). Key field: `appointment_id`
(duplicates are surfaced). Grouping field: `service`.

## Required fields
- `appointment_id` (required): client appointment field; blank counts as missing.
- `service` (required): client appointment field; blank counts as missing.
- `appointment_at` (required): client appointment field; blank counts as missing.
- `status` (required): client appointment field; blank counts as missing.

## Metrics
- `no_show_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `chair_utilisation` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `rebook_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases patch test missing; double booking.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
