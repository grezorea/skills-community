"""Law Firm Comparator — domain rule pack for law firm client matter records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'law-firm-comparator', 'domain': 'law firm', 'entity': 'client matter', 'required': ['matter_id', 'client', 'matter_type', 'next_deadline'], 'metrics': ['days_to_deadline', 'unbilled_hours', 'documents_pending'], 'risks': ['limitation period', 'conflict of interest'], 'algorithm': 'compare', 'key': 'matter_id', 'group': 'matter_type'}
THRESHOLDS = {'deadline_watch_days': 14, 'deadline_breach_days': 3, 'unbilled_watch_hours': 20, 'unbilled_breach_hours': 50, 'documents_pending_watch': 3}
VOCAB = {'matter_types': ['civil', 'criminal', 'corporate', 'family', 'property', 'tax', 'employment'], 'date_pattern': '^\\d{4}-\\d{2}-\\d{2}$'}
# Algorithm-specific weights: the compare task values these signals differently
# from sibling tasks, so scores/severities are not interchangeable.
WEIGHTS = {'completeness': 40, 'metrics': 40, 'risk': 20}
TASK_PROFILE = {'decision': 'key-based diff; unkeyed rows reported, never matched by guess', 'contract': ['added', 'removed', 'changed', 'unchanged'], 'checkpoint': 'reviewer confirms removals are real, not export gaps'}


def is_blank(value):
    return value in (None, "", [], {})


def missing_fields(record):
    """Required fields that are absent/blank. Never invents a value."""
    if not isinstance(record, dict):
        return list(SPEC["required"])
    return [f for f in SPEC["required"] if is_blank(record.get(f))]


def as_number(value):
    """float(value) for real numbers/numeric strings, else None (bool excluded)."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip().replace(",", ""))
        except ValueError:
            return None
    return None


def count_of(value):
    """Count for list-or-number fields (e.g. documents received/missing)."""
    if isinstance(value, list):
        return len(value)
    number = as_number(value)
    return int(number) if number is not None else None


def risk_hits(record):
    text = " ".join(str(v) for v in record.values()).lower() if isinstance(record, dict) else ""
    return [risk for risk in SPEC["risks"] if risk in text]


def domain_findings(record):
    """Law-firm rules: deadline proximity, unbilled hours, pending documents."""
    findings = []
    matter_type = str(record.get("matter_type", "")).strip().lower()
    if matter_type and matter_type not in VOCAB["matter_types"]:
        findings.append((2, f"unknown matter_type '{matter_type}' - diary rules unclear"))
    deadline = record.get("next_deadline")
    if deadline and not re.match(VOCAB["date_pattern"], str(deadline)):
        findings.append((2, "next_deadline is not YYYY-MM-DD, diary will not sort by urgency"))
    days = as_number(record.get("days_to_deadline"))
    if days is not None:
        if days < 0:
            findings.append((3, f"deadline passed {-days:g} day(s) ago - limitation risk, escalate now"))
        elif days <= THRESHOLDS["deadline_breach_days"]:
            findings.append((3, f"deadline in {days:g} day(s) - filing preparation blocked until reviewed"))
        elif days <= THRESHOLDS["deadline_watch_days"]:
            findings.append((1, f"deadline in {days:g} days - confirm diary and documents"))
    unbilled = as_number(record.get("unbilled_hours"))
    if unbilled is not None:
        if unbilled > THRESHOLDS["unbilled_breach_hours"]:
            findings.append((2, f"{unbilled:g} unbilled hours - work done but not invoiced, write-off risk"))
        elif unbilled > THRESHOLDS["unbilled_watch_hours"]:
            findings.append((1, f"{unbilled:g} unbilled hours accumulating"))
    pending = count_of(record.get("documents_pending"))
    if pending is not None and pending > THRESHOLDS["documents_pending_watch"]:
        level = 3 if (days is not None and days <= THRESHOLDS["deadline_watch_days"]) else 1
        findings.append((level, f"{pending} document(s) pending"
                                + (" with deadline close" if level == 3 else "")))
    if not str(record.get("responsible", "")).strip():
        findings.append((1, "no responsible fee-earner recorded - no escalation path"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "days_to_deadline":
        return "breach" if value <= THRESHOLDS["deadline_breach_days"] else \
               "watch" if value <= THRESHOLDS["deadline_watch_days"] else "ok"
    if metric == "unbilled_hours":
        return "breach" if value > THRESHOLDS["unbilled_breach_hours"] else \
               "watch" if value > THRESHOLDS["unbilled_watch_hours"] else "ok"
    if metric == "documents_pending":
        return "watch" if value > THRESHOLDS["documents_pending_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one client matter record.

    0 clean, 1 watch, 2 at risk, 3 blocked. Reasons are explainable strings
    a human can act on; missing data raises severity, it is never filled in.
    """
    if not isinstance(record, dict):
        return 3, ["record is not an object"]
    severity, reasons = 0, []
    missing = missing_fields(record)
    if missing:
        severity = max(severity, 2)
        reasons.append("missing required: " + ", ".join(missing))
    for level, reason in domain_findings(record):
        severity = max(severity, level)
        reasons.append(reason)
    for risk in risk_hits(record):
        severity = max(severity, 2)
        reasons.append("risk phrase present: " + risk)
    if not reasons:
        reasons.append("complete record, no law firm rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using law firm thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
