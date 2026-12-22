#!/usr/bin/env python3
"""Meeting follow-up extractor + draft. Stdlib only. DRAFTS ONLY.

Owners/due dates are extracted only when written in the notes; unknowns
stay unknown. Never sends email or messages.
"""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

OWNER_RE = re.compile(r"@([\w.-]+)")
DUE_RE = re.compile(r"\b(?:by|due:?)\s*(\d{4}-\d{2}-\d{2})", re.I)


def parse_action(text: str) -> dict:
    owner = OWNER_RE.search(text)
    due = DUE_RE.search(text)
    task = OWNER_RE.sub("", text)
    task = DUE_RE.sub("", task)
    task = " ".join(task.strip(" -,()").split())
    return {"task": task, "owner": owner.group(1) if owner else "unknown",
            "due": due.group(1) if due else "unknown"}


def parse_notes(text: str) -> dict:
    result = {"title": "", "date": "", "attendees": [],
              "decisions": [], "actions": [], "questions": []}
    for raw in text.splitlines():
        line = raw.strip().lstrip("-* ").strip()
        low = line.lower()
        if low.startswith("title:"):
            result["title"] = line.split(":", 1)[1].strip()
        elif low.startswith("date:"):
            result["date"] = line.split(":", 1)[1].strip()
        elif low.startswith("attendees:"):
            result["attendees"] = [a.strip() for a in
                                   line.split(":", 1)[1].split(",") if a.strip()]
        elif low.startswith(("decision:", "decided:")):
            result["decisions"].append(line.split(":", 1)[1].strip())
        elif low.startswith(("action:", "todo:")):
            result["actions"].append(parse_action(line.split(":", 1)[1].strip()))
        elif raw.strip().startswith(("- [ ]", "* [ ]", "[ ]")):
            result["actions"].append(parse_action(
                re.sub(r"^[-*]?\s*\[ \]\s*", "", raw.strip())))
        elif low.startswith(("question:", "open:")):
            result["questions"].append(line.split(":", 1)[1].strip())
    result["unknowns"] = (
        [f"action '{a['task']}' has no owner" for a in result["actions"] if a["owner"] == "unknown"]
        + [f"action '{a['task']}' has no due date" for a in result["actions"] if a["due"] == "unknown"])
    return result


def draft_email(meeting: dict) -> str:
    subject = f"Follow-up: {meeting['title'] or 'our meeting'}" + (
        f" ({meeting['date']})" if meeting["date"] else "")
    lines = [f"Subject: {subject}", "", "Hi everyone,", "",
             "Thanks for your time today. Here is what we agreed:", ""]
    lines += ["Decisions:"] + ([f"- {d}" for d in meeting["decisions"]]
                               or ["- (none recorded - please confirm)"]) + [""]
    lines += ["Actions:"]
    lines += ([f"- {a['task']} (owner: {a['owner']}, due: {a['due']})"
               for a in meeting["actions"]] or ["- (none recorded)"]) + [""]
    if meeting["questions"]:
        lines += ["Open questions:"] + [f"- {q}" for q in meeting["questions"]] + [""]
    lines += ["Please reply if I captured anything incorrectly, or if an",
              "owner/date above needs adjusting.", "", "Best regards"]
    return "\n".join(lines)


def to_markdown(meeting: dict) -> str:
    lines = ["# Meeting follow-up", "", "**Status:** DRAFT - NOT SENT, approval required",
             f"**Title:** {meeting['title'] or '(untitled)'}",
             f"**Date:** {meeting['date'] or '(not stated)'}",
             f"**Attendees:** {', '.join(meeting['attendees']) or '(not stated)'}", ""]
    if meeting["unknowns"]:
        lines += ["## Needs human confirmation (not invented)", ""]
        lines += [f"- {u}" for u in meeting["unknowns"]] + [""]
    lines += ["## Draft follow-up email (exact text for approval)", "",
              "```text", draft_email(meeting), "```", "",
              "Approval gate: a human approves recipients and exact text, then sends",
              "from their own mailbox. This tool sent nothing."]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Extract meeting follow-up + draft (never sends).")
    ap.add_argument("notes", help="Meeting notes text file")
    ap.add_argument("--out-md"); ap.add_argument("--out-json")
    args = ap.parse_args(argv)
    meeting = parse_notes(Path(args.notes).read_text(errors="replace"))
    md = to_markdown(meeting)
    if args.out_md: Path(args.out_md).write_text(md + "\n")
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(
            {**meeting, "draft_email": draft_email(meeting),
             "status": "DRAFT - NOT SENT"}, indent=2) + "\n")
    if not args.out_md and not args.out_json: print(md)
    else: print(f"{len(meeting['decisions'])} decisions, {len(meeting['actions'])} actions, "
                f"{len(meeting['questions'])} questions, {len(meeting['unknowns'])} unknowns - draft only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
