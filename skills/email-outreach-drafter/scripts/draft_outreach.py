#!/usr/bin/env python3
"""Email outreach drafter. Stdlib only. DRAFTS ONLY - never sends.

Opt-out exclusion runs before drafting and always wins. Personalisation
uses only provided fields; missing values flag the draft needs-review
instead of being invented. An opt-out line is required.
"""
from __future__ import annotations
import argparse, csv, io, json, re, sys
from pathlib import Path

SPAM_PHRASES = ("free money", "guaranteed", "act now", "limited time!!!",
                "100% free", "risk-free", "winner", "cash bonus", "no obligation!!!")
PLACEHOLDER_RE = re.compile(r"\{(\w+)\}")


def load_exclusions(text: str) -> set[str]:
    out = set()
    for line in text.splitlines():
        item = line.strip().lower().strip(",")
        if item and not item.startswith("#"):
            out.add(item)
    return out


def is_excluded(email: str, exclusions: set[str]) -> bool:
    email = (email or "").strip().lower()
    domain = email.rpartition("@")[2]
    return email in exclusions or domain in exclusions or f"@{domain}" in exclusions


def spam_warnings(subject: str, body: str) -> list[str]:
    warnings = []
    text = f"{subject}\n{body}".lower()
    for phrase in SPAM_PHRASES:
        if phrase in text:
            warnings.append(f"spam-like phrase: '{phrase}'")
    if subject.isupper() and len(subject) > 8:
        warnings.append("subject is ALL CAPS (shouting)")
    if subject.count("!") >= 2 or body.count("!") >= 4:
        warnings.append("excessive exclamation marks")
    if re.match(r"\s*(re|fwd):", subject, re.I):
        warnings.append("subject starts with Re:/Fwd: - deceptive if not a real thread")
    links = len(re.findall(r"https?://", body))
    if links > 3:
        warnings.append(f"{links} links in a first-touch email is a lot")
    return warnings


def render(template: str, values: dict) -> tuple[str, list[str]]:
    missing = []
    def sub(m):
        key = m.group(1)
        value = str(values.get(key) or "").strip()
        if not value:
            missing.append(key)
            return f"[{key} MISSING - fill before sending]"
        return value
    return PLACEHOLDER_RE.sub(sub, template), sorted(set(missing))


def draft_all(brief: dict, recipients: list[dict], exclusions: set[str]) -> dict:
    if not (brief.get("opt_out") or "").strip():
        raise ValueError("brief must include an opt_out line - drafts without one are refused")
    drafts, excluded = [], []
    for r in recipients:
        email = (r.get("email") or "").strip()
        if is_excluded(email, exclusions):
            excluded.append(email)
            continue
        values = {**r, "sender_name": brief.get("sender_name", ""),
                  "sender_company": brief.get("sender_company", "")}
        subject, miss_s = render(brief.get("subject", ""), values)
        body, miss_b = render(brief.get("body", ""), values)
        body = body.rstrip() + "\n\n" + brief["opt_out"].strip()
        missing = sorted(set(miss_s + miss_b))
        warnings = spam_warnings(subject, body)
        if not email or "@" not in email:
            warnings.append("recipient email missing/invalid - do not guess it")
        drafts.append({"to": email, "company": r.get("company", ""),
                       "subject": subject, "body": body,
                       "status": "needs-review" if (missing or warnings) else "ready-for-approval",
                       "send_status": "DRAFT - NOT SENT",
                       "missing_fields": missing, "warnings": warnings})
    return {"drafts": drafts, "excluded": excluded,
            "counts": {"recipients": len(recipients), "drafted": len(drafts),
                       "excluded": len(excluded),
                       "needs_review": sum(d["status"] == "needs-review" for d in drafts)}}


def to_markdown(result: dict) -> str:
    c = result["counts"]
    lines = ["# Outreach drafts", "",
             f"Recipients: {c['recipients']}  |  Drafted: {c['drafted']}  |  "
             f"Excluded (opt-out): {c['excluded']}  |  Needs review: {c['needs_review']}",
             "", "**Nothing has been sent.** A human approves exact text, list, sender",
             "and timing, then sends through their own mail system.", ""]
    for d in result["drafts"]:
        lines += [f"## To: {d['to'] or '(no email)'} ({d['company']}) - {d['status']}",
                  f"Subject: {d['subject']}", ""]
        if d["missing_fields"]:
            lines.append(f"Missing fields (never invent): {', '.join(d['missing_fields'])}")
        lines += [f"Warning: {w}" for w in d["warnings"]]
        lines += ["", "```text", d["body"], "```", ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Draft outreach emails (never sends).")
    ap.add_argument("brief", help="JSON brief with subject, body, opt_out")
    ap.add_argument("recipients", help="Recipient CSV (first_name,company,email)")
    ap.add_argument("--exclude", help="Opt-out file: one email/domain per line")
    ap.add_argument("--out-md"); ap.add_argument("--out-json")
    args = ap.parse_args(argv)
    brief = json.loads(Path(args.brief).read_text())
    recipients = list(csv.DictReader(io.StringIO(
        Path(args.recipients).read_text(encoding="utf-8-sig"))))
    exclusions = load_exclusions(Path(args.exclude).read_text()) if args.exclude else set()
    try:
        result = draft_all(brief, recipients, exclusions)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    md = to_markdown(result)
    if args.out_md: Path(args.out_md).write_text(md + "\n")
    if args.out_json: Path(args.out_json).write_text(json.dumps(result, indent=2) + "\n")
    if not args.out_md and not args.out_json: print(md)
    else: print(f"{result['counts']} - drafts only, nothing sent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
