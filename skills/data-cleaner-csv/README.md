# data-cleaner-csv

Clean a CSV safely: snake_case headers, trimmed cells, lower-cased
emails, empty/duplicate row removal (exact or by key), and a full
change report. Original never modified, blanks never invented.
Python 3 standard library only.

```bash
python3 scripts/clean_csv.py examples/messy.csv --out cleaned.csv --out-md report.md
python3 scripts/clean_csv.py examples/messy.csv --out cleaned.csv --key email
python3 -m unittest discover -s tests -v
```

## License

Non-commercial use and distribution only — do not sell this skill.
Attribution required: **Grezorea**. See LICENSE.md.

## Source and clean-room redesign

Redesigned, inspired by public spreadsheet / CSV data-cleaning skill types; original implementation.
Clean-room: only the public behaviour/interface/purpose of that skill
category was studied. All code, wording and examples here are original
Grezorea work — no third-party code, text or assets were copied, and no
restricted-license material was used.

## Version

- v1.0.0 (2026-12-22): first verified release in batch 2026-12-22.
  Working stdlib CLI, tests, examples and references included.
