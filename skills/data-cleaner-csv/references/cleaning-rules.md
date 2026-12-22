# Cleaning rules (and what is deliberately not done)

Done, and counted in the report:

- Headers: trimmed, lower-cased, non-alphanumerics to `_` (`Email Address`
  becomes `email_address`); duplicate headers get `_2`, `_3` suffixes.
- Cells: leading/trailing whitespace trimmed; internal runs of
  whitespace collapsed to one space.
- Email columns (header contains `email`): lower-cased.
- Fully-empty rows dropped; exact duplicate rows removed.
- Optional `--key col[,col]`: keep first row per key, report removals.

Deliberately not done:

- Filling missing values, guessing emails/names, merging near-duplicates.
- Reformatting numbers, dates, phone numbers or currency (locale risk).
- Changing name capitalisation or spelling.
- Sorting rows (order can carry meaning; sort explicitly if wanted).
