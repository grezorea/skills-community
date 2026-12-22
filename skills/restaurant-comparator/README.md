# Restaurant Comparator

Compare two record sets and explain differences for a restaurant (reservation records: guest_ref, party_size, slot, confirmed), tracking cover_rate, no_show_rate, avg_ticket and watching double booking / allergen note missing. Use when a restaurant team needs this comparator done from exported records. Offline, approval-gated, never invents missing data.

Run: `python3 scripts/tool.py examples/input.json` · Tests: `python3 -m unittest discover -s tests`

Provenance: original Grezorea, clean-room. Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
