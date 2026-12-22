# meeting-follow-up

Extract decisions, actions (owner/due only when stated) and open
questions from meeting notes, and draft a follow-up email for approval.
Never sends, never invents owners or dates. Python 3 standard library
only.

```bash
python3 scripts/followup.py examples/notes.txt --out-md followup.md --out-json followup.json
python3 -m unittest discover -s tests -v
```

## License

Non-commercial use and distribution only — do not sell this skill.
Attribution required: **Grezorea**. See LICENSE.md.

## Source and clean-room redesign

Redesigned, inspired by public meeting-notes / follow-up skill types; original implementation.
Clean-room: only the public behaviour/interface/purpose of that skill
category was studied. All code, wording and examples here are original
Grezorea work — no third-party code, text or assets were copied, and no
restricted-license material was used.

## Version

- v1.0.0 (2026-12-22): first verified release in batch 2026-12-22.
  Working stdlib CLI, tests, examples and references included.
