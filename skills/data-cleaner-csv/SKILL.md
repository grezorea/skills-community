---
name: data-cleaner-csv
description: Clean a messy CSV safely — normalise headers to snake_case, trim and collapse whitespace, lower-case email columns, drop fully-empty rows, remove exact duplicate rows (or dedupe by key columns), and report every change with per-column missing-value stats. Use when the user has a spreadsheet/CSV export to tidy before import, analysis or mail-merge. The original file is never modified, missing values are never filled with inventions, and numbers/dates are not reformatted behind the user's back.
license: Non-commercial use and distribution with attribution to Grezorea; selling is not permitted. See LICENSE.md.
---

# Data Cleaner (CSV)

Tidy the file, prove what changed, keep the original untouched.

## When to use

- A CRM/shop/form export needs cleaning before import or analysis.
- Duplicate rows, padded spaces, inconsistent headers or email casing.
- Checking how complete each column is before relying on it.

## Workflow

1. **Confirm the goal and the key.** What will the cleaned file feed?
   Which column(s) identify a unique record (email, SKU, order id)?
   Keep a copy of the original — the tool never modifies it, but the
   human keeps the source of truth.
2. **Clean:**
   ```bash
   python3 scripts/clean_csv.py messy.csv --out cleaned.csv --report report.json --out-md report.md
   python3 scripts/clean_csv.py messy.csv --out cleaned.csv --key email
   ```
   Default cleaning: headers to `snake_case`, cells trimmed, internal
   whitespace collapsed, email columns lower-cased, fully-empty rows
   dropped, exact duplicate rows removed. `--key` dedupes by those
   columns (first occurrence kept, removals reported).
3. **Read the report with the user:** rows in/out, duplicates removed,
   cells trimmed, per-column missing counts. Spot-check removed
   duplicates — "duplicate" by key can hide genuinely different rows.
4. **Decide on missing values as a human.** The tool reports them; it
   never fills them. Filling (defaults, lookups) is a business decision
   recorded separately.
5. **Import the cleaned file** only after the spot-check, and keep the
   report with it so the next person knows what was changed.

## Human touch

- Data is people's names, orders and history: a "duplicate" might be a
  loyal customer's second order. Dedupe by the right key, or not at all.
- Preserve how people spell their own names; cleaning means whitespace
  and casing of emails, not rewriting identities.
- If the file contains personal data, keep it local, share the minimum,
  and delete working copies when done.

## Guardrails

- Original file is never modified; output is a new file (the tool
  refuses to overwrite its input).
- No invented values: blanks stay blank, numbers/dates are not
  reformatted, and no rows are merged beyond exact/key duplicates the
  user asked for.
- Every change is counted in the report — no silent edits.
