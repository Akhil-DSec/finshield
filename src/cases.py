"""Fraud investigation case management."""

from datetime import datetime

from .models import Case

VALID_TRANSITIONS = {
    "Open": {"Investigating", "Closed"},
    "Investigating": {"Escalated", "Resolved", "Closed"},
    "Escalated": {"Resolved", "Closed"},
    "Resolved": {"Closed", "Investigating"},
    "Closed": set(),
}

REVIEW_DECISIONS = {"Approve", "Flag", "Escalate", "Close"}


def create_case(case_id, account_id, alert_ids, title):
    now = datetime.now()
    return Case(case_id=case_id, account_id=account_id,
                alert_ids=list(alert_ids), status="Open",
                title=title, created=now, updated=now)


def transition_case(case, new_status):
    """Move a case to a new status. Raises ValueError on an invalid move."""
    allowed = VALID_TRANSITIONS.get(case.status, set())
    if new_status not in allowed:
        raise ValueError(
            f"Cannot move case {case.case_id} from {case.status} to {new_status}; "
            f"allowed: {sorted(allowed) or 'none'}.")
    case.status = new_status
    case.updated = datetime.now()
    return case


def group_alerts_into_cases(alerts):
    """One case per account with alerts; title summarises the top rule."""
    by_acc = {}
    for a in alerts:
        by_acc.setdefault(a.account_id, []).append(a)
    cases = []
    for i, (acc_id, lst) in enumerate(sorted(by_acc.items()), start=1):
        top = max(lst, key=lambda a: a.risk_score)
        cases.append(create_case(
            case_id=f"CASE-{i:03d}",
            account_id=acc_id,
            alert_ids=[a.alert_id for a in lst],
            title=f"{top.rule.replace('_', ' ').title()} — {acc_id} "
                  f"({len(lst)} alert(s), max risk {top.risk_score})",
        ))
    return cases
