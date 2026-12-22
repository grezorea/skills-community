# email-outreach-drafter

Draft personalised outreach emails from a JSON brief + recipient CSV,
with opt-out exclusion, required opt-out line and spam-phrase checks.
Drafts only — never sends. Python 3 standard library only.

```bash
python3 scripts/draft_outreach.py examples/brief.json examples/recipients.csv --exclude examples/optouts.txt --out-md drafts.md
python3 -m unittest discover -s tests -v
```

## License

Non-commercial use and distribution only — do not sell this skill.
Attribution required: **Grezorea**. See LICENSE.md.

## Source and clean-room redesign

Redesigned, inspired by public email-drafting / outreach skill types; original implementation.
Clean-room: only the public behaviour/interface/purpose of that skill
category was studied. All code, wording and examples here are original
Grezorea work — no third-party code, text or assets were copied, and no
restricted-license material was used.

## Version

- v1.0.0 (2026-12-22): first verified release in batch 2026-12-22.
  Working stdlib CLI, tests, examples and references included.
