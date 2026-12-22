---
name: email-outreach-drafter
description: Draft personalised B2B outreach emails from a brief (sender, offer, proof, call to action) and a recipient CSV, with opt-out exclusion, a required opt-out line, spam-phrase checks, and per-draft approval status. Use when the user wants outreach/partnership email drafts prepared for review. Approval-gated by design — it never sends email, personalisation uses only fields the user provided (nothing invented about the recipient), and anyone on the opt-out list is excluded before drafting.
license: Non-commercial use and distribution with attribution to Grezorea; selling is not permitted. See LICENSE.md.
---

# Email Outreach Drafter

Good outreach reads like one human writing to another about something
genuinely relevant. This skill drafts; a human approves and sends.

## When to use

- Partnership, agency or B2B service outreach drafts for review.
- Turning one approved template into per-recipient drafts safely.
- Checking a draft for spam triggers and missing opt-out before sending.

## Workflow

1. **Write the brief** (see `examples/brief.json`): sender name/company,
   subject, body template with `{first_name}`, `{company}` placeholders,
   the offer and one true proof point, call to action, and the opt-out
   line. Confirm the lawful basis for contacting these recipients and
   where their details came from.
2. **Prepare recipients + opt-outs.** Recipient CSV
   (`first_name,company,email,...`); opt-out file with one email or
   domain per line (previous opt-outs, hard bounces, do-not-contact).
3. **Generate drafts:**
   ```bash
   python3 scripts/draft_outreach.py brief.json recipients.csv --exclude optouts.txt --out-md drafts.md --out-json drafts.json
   ```
   Excluded recipients get no draft. Missing personalisation fields are
   flagged `needs-review` — never filled with guesses. Spam-phrase,
   shouting-subject and link-count warnings are attached per draft.
   Every draft is `DRAFT - NOT SENT`.
4. **Human review, one by one for important recipients.** Check the
   personalisation is true and specific, the offer fits this company,
   and the tone sounds like the sender on a good day.
5. **Approval gate:** exact text, recipient list, sender address and
   timing approved by a human, who then sends through their own mail
   system at a deliverability-safe volume. Record who got what, and
   feed every reply/opt-out/bounce back into the exclusion list.

## Human touch

- One true, specific sentence about their business beats five generic
  compliments. If you cannot write that sentence, research more or
  do not send.
- Make saying no easy and gracious; an opt-out honoured instantly is
  reputation earned.
- Respect local business hours, weekends and holidays in their country.

## Guardrails

- **Never sends.** Drafts only; sending is a separate human-approved
  step with honest sender identity and a working opt-out.
- **Opt-outs are absolute:** exclusion beats personalisation, score
  and urgency. No re-adding opted-out people under a new list name.
- **Nothing invented:** no guessed names/emails, no fabricated proof,
  results, client names or mutual connections. Placeholders the brief
  cannot fill stay flagged.
- No deceptive subject lines, fake `Re:`/`Fwd:`, purchased personal
  data, or bulk blasting. Follow applicable anti-spam and privacy law
  (e.g. consent/legitimate-interest rules for the recipient's region).
