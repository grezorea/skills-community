# Field guide — Restaurant Comparator

Entity: table booking (restaurant). Key field: `booking_id`
(duplicates are surfaced). Grouping field: `status`.

## Required fields
- `booking_id` (required): table booking field; blank counts as missing.
- `party_size` (required): table booking field; blank counts as missing.
- `booking_at` (required): table booking field; blank counts as missing.
- `status` (required): table booking field; blank counts as missing.

## Metrics
- `no_show_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `table_turn_minutes` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `food_cost_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases allergy not recorded; double booking.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
