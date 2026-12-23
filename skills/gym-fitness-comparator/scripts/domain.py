"""Gym And Fitness Studio Comparator — domain rule pack for gym and fitness studio member membership records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'gym-fitness-comparator', 'domain': 'gym and fitness studio', 'entity': 'member membership', 'required': ['member_id', 'plan', 'start_date', 'status'], 'metrics': ['attendance_rate', 'days_since_visit', 'payment_overdue_days'], 'risks': ['payment failed', 'injury reported'], 'algorithm': 'compare', 'key': 'member_id', 'group': 'plan'}
THRESHOLDS = {'days_since_visit_watch': 14, 'days_since_visit_breach': 30, 'overdue_watch_days': 3, 'overdue_breach_days': 15, 'attendance_floor': 0.25}
VOCAB = {'plans': ['trial', 'monthly', 'quarterly', 'annual'], 'statuses': ['active', 'frozen', 'expired', 'cancelled'], 'date_pattern': '^\\d{4}-\\d{2}-\\d{2}$'}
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
    """Gym rules: plan/status vocabulary, overdue payment, visit gap, attendance."""
    findings = []
    status = str(record.get("status", "")).strip().lower()
    plan = str(record.get("plan", "")).strip().lower()
    if status and status not in VOCAB["statuses"]:
        findings.append((2, f"unknown membership status '{status}'"))
    if plan and plan not in VOCAB["plans"]:
        findings.append((2, f"unknown plan '{plan}' - renewal date cannot be derived"))
    start = record.get("start_date")
    if start and not re.match(VOCAB["date_pattern"], str(start)):
        findings.append((2, "start_date is not YYYY-MM-DD, renewals will not sort"))
    overdue = as_number(record.get("payment_overdue_days"))
    if overdue is not None and status == "active":
        if overdue > THRESHOLDS["overdue_breach_days"]:
            findings.append((3, f"active membership {overdue:g} days payment-overdue - freeze or collect"))
        elif overdue > THRESHOLDS["overdue_watch_days"]:
            findings.append((1, f"payment {overdue:g} days overdue on active plan"))
    gap = as_number(record.get("days_since_visit"))
    if gap is not None and status == "active":
        if gap > THRESHOLDS["days_since_visit_breach"]:
            findings.append((2, f"no visit for {gap:g} days - churn risk before renewal"))
        elif gap > THRESHOLDS["days_since_visit_watch"]:
            findings.append((1, f"no visit for {gap:g} days - retention touch due"))
    attendance = as_number(record.get("attendance_rate"))
    if attendance is not None:
        rate = attendance / 100 if attendance > 1 else attendance
        if status == "active" and rate < THRESHOLDS["attendance_floor"]:
            findings.append((1, f"attendance {rate:.0%} below floor on active plan"))
        if status == "frozen" and rate > 0:
            findings.append((2, "frozen membership still recording visits - access control gap"))
    if status == "expired" and gap is not None and gap <= 1:
        findings.append((2, "expired membership visited yesterday - door access not revoked"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "days_since_visit":
        return "breach" if value > THRESHOLDS["days_since_visit_breach"] else \
               "watch" if value > THRESHOLDS["days_since_visit_watch"] else "ok"
    if metric == "payment_overdue_days":
        return "breach" if value > THRESHOLDS["overdue_breach_days"] else \
               "watch" if value > THRESHOLDS["overdue_watch_days"] else "ok"
    if metric == "attendance_rate":
        rate = value / 100 if value > 1 else value
        return "watch" if rate < THRESHOLDS["attendance_floor"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one member membership record.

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
        reasons.append("complete record, no gym and fitness studio rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using gym and fitness studio thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
