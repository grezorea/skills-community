# Note format the extractor understands

```text
Title: Website kickoff
Date: 2026-12-22
Attendees: Huraiz, Sara, Ahmed

Decision: Launch the new homepage in January.
Action: @Sara send the sitemap by 2026-12-29
TODO: @Ahmed check hosting access
- [ ] Prepare the invoice draft (@Huraiz, due: 2026-12-30)
Question: Who approves final copy?
Open: Budget for photography is not confirmed.
```

Rules: owner = `@name`; due = `by YYYY-MM-DD` or `due: ...`.
Anything not written stays `unknown` in the output — by design.
Plain discussion lines are ignored rather than misread as decisions.
