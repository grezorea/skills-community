"""Salon And Spa Comparator — domain rule pack for salon and spa client appointment records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'salon-spa-comparator', 'domain': 'salon and spa', 'entity': 'client appointment', 'required': ['appointment_id', 'service', 'appointment_at', 'status'], 'metrics': ['no_show_rate', 'chair_utilisation', 'rebook_rate'], 'risks': ['patch test missing', 'double booking'], 'algorithm': 'compare', 'key': 'appointment_id', 'group': 'service'}
THRESHOLDS = {'no_show_watch': 0.1, 'no_show_breach': 0.2, 'utilisation_floor': 0.45, 'utilisation_ceiling': 0.95, 'rebook_floor': 0.3}
VOCAB = {'services': ['haircut', 'colour', 'facial', 'manicure', 'pedicure', 'massage', 'waxing', 'bridal'], 'chemical_services': ['colour'], 'statuses': ['booked', 'confirmed', 'completed', 'cancelled', 'no-show'], 'datetime_pattern': '^\\d{4}-\\d{2}-\\d{2}([T ]\\d{2}:\\d{2})?$'}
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
    """Salon/spa rules: service safety, booking state, no-show, rebook rate."""
    findings = []
    service = str(record.get("service", "")).strip().lower()
    status = str(record.get("status", "")).strip().lower()
    if service and service not in VOCAB["services"]:
        findings.append((2, f"unknown service '{service}' - duration/price rules unclear"))
    if status and status not in VOCAB["statuses"]:
        findings.append((2, f"unknown appointment status '{status}'"))
    if service in VOCAB["chemical_services"] and status in ("booked", "confirmed"):
        if not str(record.get("patch_test", "")).strip():
            findings.append((3, "colour appointment without patch test recorded - safety block"))
    when = record.get("appointment_at")
    if when and not re.match(VOCAB["datetime_pattern"], str(when)):
        findings.append((2, "appointment_at is not an ISO date/datetime, diary will not sort"))
    no_show = as_number(record.get("no_show_rate"))
    if no_show is not None:
        rate = no_show / 100 if no_show > 1 else no_show
        if rate > THRESHOLDS["no_show_breach"]:
            findings.append((3, f"no-show rate {rate:.0%} - deposits/reminders failing"))
        elif rate > THRESHOLDS["no_show_watch"]:
            findings.append((1, f"no-show rate {rate:.0%} above watch level"))
    utilisation = as_number(record.get("chair_utilisation"))
    if utilisation is not None:
        rate = utilisation / 100 if utilisation > 1 else utilisation
        if rate > THRESHOLDS["utilisation_ceiling"]:
            findings.append((1, f"chair utilisation {rate:.0%} leaves no walk-in slack"))
        elif rate < THRESHOLDS["utilisation_floor"]:
            findings.append((1, f"chair utilisation {rate:.0%} wastes stylist hours"))
    rebook = as_number(record.get("rebook_rate"))
    if rebook is not None:
        rate = rebook / 100 if rebook > 1 else rebook
        if rate < THRESHOLDS["rebook_floor"]:
            findings.append((2, f"rebook rate {rate:.0%} below floor - retention problem"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "no_show_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate > THRESHOLDS["no_show_breach"] else \
               "watch" if rate > THRESHOLDS["no_show_watch"] else "ok"
    if metric == "chair_utilisation":
        rate = value / 100 if value > 1 else value
        return "watch" if rate < THRESHOLDS["utilisation_floor"] or \
               rate > THRESHOLDS["utilisation_ceiling"] else "ok"
    if metric == "rebook_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate < THRESHOLDS["rebook_floor"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one client appointment record.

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
        reasons.append("complete record, no salon and spa rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using salon and spa thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
