---
name: meeting-follow-up
description: Turn meeting notes or a transcript into decisions, action items (owner and due date only when stated — unknowns stay unknown), open questions, and a draft follow-up email for human approval. Use after a meeting when the user shares notes/transcript and wants a recap, action list or follow-up draft. Approval-gated: it never sends email or messages, never invents owners, dates or decisions, and flags anything ambiguous for the human to confirm.
license: Non-commercial use and distribution with attribution to Grezorea; selling is not permitted. See LICENSE.md.
---

# Meeting Follow-Up

The meeting is not done until everyone agrees what was decided, who does
what, and by when. This skill extracts that from notes — honestly.

## When to use

- After a client/team call, from notes or a transcript the user provides.
- Preparing a recap email, action list or CRM note draft.
- Checking a meeting actually produced decisions, not just discussion.

## Workflow

1. **Get the notes.** Plain text/Markdown. Recognised markers (see
   `references/note-format.md`): `Decision:`, `Action:` / `TODO:` /
   `- [ ]`, `Question:` / `Open:`, optional `Attendees:`, `Date:`,
   `Title:` headers. Owners as `@name`, due dates as `by YYYY-MM-DD`
   (or `due: ...`) — only what is written is extracted.
2. **Extract and draft:**
   ```bash
   python3 scripts/followup.py notes.txt --out-md followup.md --out-json followup.json
   ```
   Output: decisions, actions (owner/due or `unknown`), open questions,
   and a draft follow-up email marked `DRAFT - NOT SENT`.
3. **Review with the meeting owner.** Fill unknown owners/dates by
   asking, never by guessing. Confirm decisions were really agreed —
   a suggestion in discussion is not a decision.
4. **Approval gate:** a human approves the exact recap text and
   recipient list, then sends it through their own mailbox. Any change
   re-opens approval.
5. **Track actions** wherever the team tracks work, and open the next
   meeting by reviewing them.

## Human touch

- A good recap is short, warm and specific: thank people, state
  decisions plainly, make each action easy to accept or correct.
- Give people a graceful way to disagree: "reply if I captured anything
  wrong" prevents silent misalignment.
- Sensitive topics (pricing disputes, performance, personal matters)
  may not belong in a group recap — ask the owner what stays out.

## Guardrails

- **Never sends anything.** Drafts only, approval-gated.
- **Never invents** owners, due dates, decisions or attendees. Unknown
  stays `unknown` and is flagged for the human.
- Notes/transcripts can contain confidential or personal information —
  keep them local, share recaps only with the agreed audience, and
  confirm consent/recording rules where they apply.
