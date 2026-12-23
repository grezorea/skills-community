"""School And Training Institute Comparator — domain rule pack for school and training institute student enrolment records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'school-training-comparator', 'domain': 'school and training institute', 'entity': 'student enrolment', 'required': ['student_id', 'course', 'batch', 'fee_status'], 'metrics': ['attendance_rate', 'fee_overdue_days', 'assessment_score'], 'risks': ['fee defaulter', 'dropout risk'], 'algorithm': 'compare', 'key': 'student_id', 'group': 'course'}
THRESHOLDS = {'attendance_watch': 0.75, 'attendance_breach': 0.6, 'fee_overdue_watch_days': 7, 'fee_overdue_breach_days': 30, 'score_watch': 50, 'score_breach': 40}
VOCAB = {'fee_statuses': ['paid', 'partial', 'pending', 'waived'], 'batch_pattern': '^[A-Za-z0-9][A-Za-z0-9\\- ]*$'}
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
    """School/training rules: attendance, fee ledger, assessment band."""
    findings = []
    fee_status = str(record.get("fee_status", "")).strip().lower()
    if fee_status and fee_status not in VOCAB["fee_statuses"]:
        findings.append((2, f"unknown fee_status '{fee_status}' - ledger rules unclear"))
    batch = record.get("batch")
    if batch and not re.match(VOCAB["batch_pattern"], str(batch)):
        findings.append((1, "batch label has stray characters, cohorts will not group cleanly"))
    attendance = as_number(record.get("attendance_rate"))
    if attendance is not None:
        rate = attendance / 100 if attendance > 1 else attendance
        if rate < THRESHOLDS["attendance_breach"]:
            findings.append((3, f"attendance {rate:.0%} below breach - progression blocked, dropout risk"))
        elif rate < THRESHOLDS["attendance_watch"]:
            findings.append((1, f"attendance {rate:.0%} below watch level - follow-up due"))
    overdue = as_number(record.get("fee_overdue_days"))
    if overdue is not None:
        if fee_status == "paid" and overdue > 0:
            findings.append((2, "fee_status paid but fee_overdue_days positive - ledger inconsistency"))
        elif fee_status not in ("paid", "waived"):
            if overdue > THRESHOLDS["fee_overdue_breach_days"]:
                findings.append((3, f"fee {overdue:g} days overdue - certification blocked until cleared"))
            elif overdue > THRESHOLDS["fee_overdue_watch_days"]:
                findings.append((1, f"fee {overdue:g} days overdue - reminder due"))
    score = as_number(record.get("assessment_score"))
    if score is not None:
        if score < THRESHOLDS["score_breach"]:
            findings.append((2, f"assessment score {score:g} below breach - remedial plan needed"))
        elif score < THRESHOLDS["score_watch"]:
            findings.append((1, f"assessment score {score:g} below watch level"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "attendance_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate < THRESHOLDS["attendance_breach"] else \
               "watch" if rate < THRESHOLDS["attendance_watch"] else "ok"
    if metric == "fee_overdue_days":
        return "breach" if value > THRESHOLDS["fee_overdue_breach_days"] else \
               "watch" if value > THRESHOLDS["fee_overdue_watch_days"] else "ok"
    if metric == "assessment_score":
        return "breach" if value < THRESHOLDS["score_breach"] else \
               "watch" if value < THRESHOLDS["score_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one student enrolment record.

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
        reasons.append("complete record, no school and training institute rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using school and training institute thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
