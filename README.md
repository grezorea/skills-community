# Grezorea Skills — Community

Advanced AI agent skills by **Grezorea** — not text-only prompts. Every
skill ships with working code (Python, standard library first), references,
examples and tests, so an AI agent can actually do the work, not just talk
about it. Built with a human touch: clear workflows, honest guardrails, and
output a person can review and trust.

## What this category is for

Community-contributed and carefully curated imported skills, reviewed against the Grezorea quality gate before listing. This repo exists so good public work can be discovered, credited and reused in one place — with its original licence and author attribution always intact, never rebranded as Grezorea's.

**Who it is for:** Contributors who want their skill reviewed and listed, and agent builders who want a wider catalogue than the official set, with provenance stated up front.

Nothing lands here by scraping. Every imported skill needs a named author, a source URL, an allowed licence (see CONTRIBUTING.md) and a per-skill LICENSE + ATTRIBUTION file. Unlicensed or proprietary work is rejected, however good it looks.

## Skills index

| Skill | What it is for | Code | Provenance | Licence |
|---|---|---|---|---|
| [meeting-follow-up](skills/meeting-follow-up/) | Meeting notes to decisions, actions, open questions and draft follow-up | `scripts/followup.py` | Grezorea (clean-room redesign) | Grezorea non-commercial |
| [email-outreach-drafter](skills/email-outreach-drafter/) | Personalised B2B outreach drafts with opt-out exclusion; never sends | `scripts/draft_outreach.py` | Grezorea (clean-room redesign) | Grezorea non-commercial |
| [data-cleaner-csv](skills/data-cleaner-csv/) | Clean messy CSV safely with full change report; original untouched | `scripts/clean_csv.py` | Grezorea (clean-room redesign) | Grezorea non-commercial |

More skills are added continuously, quality gate first
(see [CONTRIBUTING.md](CONTRIBUTING.md)).

## How to use in an AI agent

1. Copy a skill folder into your agent's skills directory (Claude Skills
   compatible layout: `SKILL.md` + `scripts/` + `references/`). The same
   layout works with other agents that read a `SKILL.md` instruction file.
2. The agent reads the `SKILL.md` frontmatter to decide when the skill
   applies, then follows the workflow and runs the bundled scripts.
3. Or run any script directly:
   `python3 skills/<name>/scripts/<tool>.py --help`
4. Before first use, read the skill's guardrails and licence/provenance
   line. Skills that touch other people stop for your approval first —
   that pause is part of the skill, not a bug.

## Licence

Grezorea-authored skills: **non-commercial use and distribution only** —
use them in AI agents and distribute them free with attribution to
Grezorea; do **not sell** them in any form. Imported/community skills keep
their **original licence and attribution**, which always govern that skill.
See [LICENSE.md](LICENSE.md) — read it before redistributing anything.

## The Grezorea skills family

| Repository | Category |
|---|---|
| [grezorea/skills](https://github.com/grezorea/skills) | Official — Grezorea-authored business-role skills |
| [grezorea/skills-community](https://github.com/grezorea/skills-community) | Community — contributed/curated, original licence + attribution kept |
| [grezorea/skills-developers](https://github.com/grezorea/skills-developers) | Developers — coding, testing, DevOps, API workflows |
| [grezorea/skills-apps](https://github.com/grezorea/skills-apps) | Apps — platform-use skills, one app + one job |
| [grezorea/skills-interactions](https://github.com/grezorea/skills-interactions) | Interactions — browser/screen, handoff, approval, multi-agent |

## About Grezorea

Grezorea implements AI across an organisation's systems and workflows so
work moves at the speed of thought — efficiently and at low cost.
https://grezorea.com · hello@grezorea.com

Skill by Grezorea — https://grezorea.com


## Bulk wave 1 — deepened to depth gate 2026-12-23 (50 skills)

These 50 skills (5 domains x 10 task algorithms) were first published shallow on 2026-12-22 and deepened on 2026-12-23 to the Grezorea depth gate: 11 files each, 660-689 total lines, core logic 247-273 lines across domain/engine/CLI modules with real per-domain rules, method reference 40+ lines, normal + edge examples, and normal/edge/invalid tests. Shallow counts are never reported as verified. Full list: `gym-fitness-audit`, `gym-fitness-calculator`, `gym-fitness-classifier`, `gym-fitness-comparator`, `gym-fitness-extractor`, `gym-fitness-planner`, `gym-fitness-scorer`, `gym-fitness-sequencer`, `gym-fitness-summariser`, `gym-fitness-validator`, `law-firm-audit`, `law-firm-calculator`, `law-firm-classifier`, `law-firm-comparator`, `law-firm-extractor`, `law-firm-planner`, `law-firm-scorer`, `law-firm-sequencer`, `law-firm-summariser`, `law-firm-validator`, `restaurant-audit`, `restaurant-calculator`, `restaurant-classifier`, `restaurant-comparator`, `restaurant-extractor`, `restaurant-planner`, `restaurant-scorer`, `restaurant-sequencer`, `restaurant-summariser`, `restaurant-validator`, `salon-spa-audit`, `salon-spa-calculator`, `salon-spa-classifier`, `salon-spa-comparator`, `salon-spa-extractor`, `salon-spa-planner`, `salon-spa-scorer`, `salon-spa-sequencer`, `salon-spa-summariser`, `salon-spa-validator`, `school-training-audit`, `school-training-calculator`, `school-training-classifier`, `school-training-comparator`, `school-training-extractor`, `school-training-planner`, `school-training-scorer`, `school-training-sequencer`, `school-training-summariser`, `school-training-validator`
