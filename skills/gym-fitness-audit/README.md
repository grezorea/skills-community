# Gym And Fitness Studio Audit

Audit records against required fields and risk rules for a gym and fitness studio (member records: member_ref, plan, last_visit, status), tracking churn_risk, class_fill, pt_uptake and watching lapsed member / failed payment. Use when a gym and fitness studio team needs this audit done from exported records. Offline, approval-gated, never invents missing data.

Run: `python3 scripts/tool.py examples/input.json` · Tests: `python3 -m unittest discover -s tests`

Provenance: original Grezorea, clean-room. Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
