#!/usr/bin/env python3
"""CSV data cleaner. Stdlib only. Original file is never modified.

Every change is counted in the report. Missing values stay missing;
numbers/dates are not reformatted; nothing is invented.
"""
from __future__ import annotations
import argparse, csv, io, json, re, sys
from collections import Counter
from pathlib import Path


def normalise_header(header: str, seen: Counter) -> str:
    name = re.sub(r"[^a-z0-9]+", "_", (header or "").strip().lower()).strip("_") or "column"
    seen[name] += 1
    return name if seen[name] == 1 else f"{name}_{seen[name]}"


def clean(rows: list[dict], key_columns: list[str] | None = None) -> tuple[list[dict], dict]:
    if not rows:
        return [], {"rows_in": 0, "rows_out": 0}
    seen: Counter = Counter()
    header_map = {old: normalise_header(old, seen) for old in rows[0].keys() if old is not None}
    headers = list(header_map.values())
    report = {"rows_in": len(rows), "headers": header_map, "cells_trimmed": 0,
              "emails_lowercased": 0, "empty_rows_dropped": 0,
              "duplicate_rows_removed": 0, "key_duplicates_removed": 0,
              "key_columns": key_columns or []}
    cleaned, seen_rows, seen_keys = [], set(), set()
    for row in rows:
        out = {}
        for old, new in header_map.items():
            raw = row.get(old) or ""
            value = " ".join(raw.split())
            if value != raw:
                report["cells_trimmed"] += 1
            if "email" in new and value != value.lower():
                value = value.lower()
                report["emails_lowercased"] += 1
            out[new] = value
        if not any(out.values()):
            report["empty_rows_dropped"] += 1
            continue
        fingerprint = tuple(out[h] for h in headers)
        if fingerprint in seen_rows:
            report["duplicate_rows_removed"] += 1
            continue
        seen_rows.add(fingerprint)
        if key_columns:
            key = tuple(out.get(k, "") for k in key_columns)
            if any(key) and key in seen_keys:
                report["key_duplicates_removed"] += 1
                continue
            seen_keys.add(key)
        cleaned.append(out)
    report["rows_out"] = len(cleaned)
    report["missing_by_column"] = {
        h: sum(1 for r in cleaned if not r[h]) for h in headers}
    return cleaned, report


def to_csv(rows: list[dict]) -> str:
    if not rows:
        return ""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
    writer.writeheader(); writer.writerows(rows)
    return buf.getvalue()


def to_markdown(report: dict) -> str:
    lines = ["# CSV cleaning report", "",
             f"Rows in: {report['rows_in']}  |  Rows out: {report.get('rows_out', 0)}",
             f"Cells trimmed/collapsed: {report.get('cells_trimmed', 0)}",
             f"Emails lower-cased: {report.get('emails_lowercased', 0)}",
             f"Empty rows dropped: {report.get('empty_rows_dropped', 0)}",
             f"Exact duplicates removed: {report.get('duplicate_rows_removed', 0)}",
             f"Key duplicates removed: {report.get('key_duplicates_removed', 0)}"
             + (f" (key: {', '.join(report['key_columns'])})" if report.get("key_columns") else ""),
             "", "Missing values were reported, never filled. Original file untouched.", "",
             "## Missing values by column", ""]
    lines += [f"- `{col}`: {n} missing" for col, n in report.get("missing_by_column", {}).items()]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Clean a CSV safely (original untouched).")
    ap.add_argument("csv_file")
    ap.add_argument("--out", required=True, help="Cleaned CSV output (new file)")
    ap.add_argument("--key", help="Dedupe by these cleaned column names, comma-separated")
    ap.add_argument("--report", help="JSON report path")
    ap.add_argument("--out-md", help="Markdown report path")
    args = ap.parse_args(argv)
    if Path(args.csv_file).resolve() == Path(args.out).resolve():
        ap.error("--out must differ from the input; the original is never modified")
    rows = list(csv.DictReader(io.StringIO(
        Path(args.csv_file).read_text(encoding="utf-8-sig", errors="replace"))))
    key_columns = [k.strip() for k in args.key.split(",")] if args.key else None
    cleaned, report = clean(rows, key_columns)
    if key_columns:
        unknown = [k for k in key_columns if cleaned and k not in cleaned[0]]
        if unknown:
            print(f"error: unknown key column(s) after header cleaning: {unknown}; "
                  f"available: {list(cleaned[0].keys()) if cleaned else []}", file=sys.stderr)
            return 2
    Path(args.out).write_text(to_csv(cleaned), encoding="utf-8")
    if args.report: Path(args.report).write_text(json.dumps(report, indent=2) + "\n")
    if args.out_md: Path(args.out_md).write_text(to_markdown(report) + "\n")
    print(f"{report['rows_in']} rows in -> {report.get('rows_out', 0)} out; "
          f"{report.get('duplicate_rows_removed', 0)} exact duplicates, "
          f"{report.get('key_duplicates_removed', 0)} key duplicates removed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
