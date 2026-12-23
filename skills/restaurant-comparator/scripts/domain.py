"""Restaurant Comparator — domain rule pack for restaurant table booking records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'restaurant-comparator', 'domain': 'restaurant', 'entity': 'table booking', 'required': ['booking_id', 'party_size', 'booking_at', 'status'], 'metrics': ['no_show_rate', 'table_turn_minutes', 'food_cost_rate'], 'risks': ['allergy not recorded', 'double booking'], 'algorithm': 'compare', 'key': 'booking_id', 'group': 'status'}
THRESHOLDS = {'no_show_watch': 0.08, 'no_show_breach': 0.15, 'turn_watch_minutes': 105, 'turn_breach_minutes': 150, 'food_cost_watch': 0.32, 'food_cost_breach': 0.4, 'large_party': 10}
VOCAB = {'statuses': ['booked', 'confirmed', 'seated', 'completed', 'cancelled', 'no-show'], 'datetime_pattern': '^\\d{4}-\\d{2}-\\d{2}([T ]\\d{2}:\\d{2})?$'}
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
    """Restaurant rules: booking state, party size, no-show, turn, food cost."""
    findings = []
    status = str(record.get("status", "")).strip().lower()
    if status and status not in VOCAB["statuses"]:
        findings.append((2, f"unknown booking status '{status}'"))
    party = as_number(record.get("party_size"))
    if party is not None:
        if party <= 0 or party != int(party):
            findings.append((3, f"party_size {party:g} is not a positive whole number - table cannot be set"))
        elif party >= THRESHOLDS["large_party"] and status == "booked":
            findings.append((1, f"party of {party:g} still unconfirmed - large parties need confirmation/deposit"))
    when = record.get("booking_at")
    if when and not re.match(VOCAB["datetime_pattern"], str(when)):
        findings.append((2, "booking_at is not an ISO date/datetime, diary will not sort"))
    notes = str(record.get("notes", "")).lower()
    if "allerg" in notes and not str(record.get("allergy", "")).strip():
        findings.append((3, "notes mention allergy but allergy field is blank - kitchen safety block"))
    no_show = as_number(record.get("no_show_rate"))
    if no_show is not None:
        rate = no_show / 100 if no_show > 1 else no_show
        if rate > THRESHOLDS["no_show_breach"]:
            findings.append((3, f"no-show rate {rate:.0%} - confirmation/deposit policy failing"))
        elif rate > THRESHOLDS["no_show_watch"]:
            findings.append((1, f"no-show rate {rate:.0%} above watch level"))
    turn = as_number(record.get("table_turn_minutes"))
    if turn is not None and status in ("seated", "completed"):
        if turn > THRESHOLDS["turn_breach_minutes"]:
            findings.append((2, f"table turn {turn:g} minutes blocks the next seating"))
        elif turn > THRESHOLDS["turn_watch_minutes"]:
            findings.append((1, f"table turn {turn:g} minutes above watch level"))
    food = as_number(record.get("food_cost_rate"))
    if food is not None:
        rate = food / 100 if food > 1 else food
        if rate > THRESHOLDS["food_cost_breach"]:
            findings.append((3, f"food cost {rate:.0%} - pricing or waste out of control"))
        elif rate > THRESHOLDS["food_cost_watch"]:
            findings.append((1, f"food cost {rate:.0%} above watch level"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "no_show_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate > THRESHOLDS["no_show_breach"] else \
               "watch" if rate > THRESHOLDS["no_show_watch"] else "ok"
    if metric == "table_turn_minutes":
        return "breach" if value > THRESHOLDS["turn_breach_minutes"] else \
               "watch" if value > THRESHOLDS["turn_watch_minutes"] else "ok"
    if metric == "food_cost_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate > THRESHOLDS["food_cost_breach"] else \
               "watch" if rate > THRESHOLDS["food_cost_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one table booking record.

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
        reasons.append("complete record, no restaurant rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using restaurant thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
