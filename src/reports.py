"""Console / JSON / Markdown reporting for FinShield."""

import json
from collections import Counter
from datetime import datetime


def summarise(alerts, txns, cases=None):
    by_rule = Counter(a.rule for a in alerts)
    by_sev = Counter(a.severity for a in alerts)
    scores = [a.risk_score for a in alerts]
    return {
        "generated_at": datetime.now().isoformat(),
        "transactions": len(txns),
        "alerts": len(alerts),
        "alerts_by_rule": dict(by_rule),
        "alerts_by_severity": dict(by_sev),
        "cases": len(cases) if cases is not None else 0,
        "max_risk_score": max(scores) if scores else 0,
        "mean_risk_score": round(sum(scores) / len(scores), 2) if scores else 0.0,
        "total_amount": round(sum(t.amount for t in txns), 2),
        "flagged_amount": round(
            sum(t.amount for t in txns
                if any(a.txn_id == t.txn_id for a in alerts)), 2),
    }


def to_markdown(summary, alerts):
    lines = ["# FinShield Incident Report", "",
             f"Generated: {summary['generated_at']}", "",
             f"- Transactions analysed: {summary['transactions']}",
             f"- Alerts: {summary['alerts']}",
             f"- Cases: {summary['cases']}",
             f"- Max risk score: {summary['max_risk_score']}",
             f"- Mean risk score: {summary['mean_risk_score']}",
             f"- Total amount: ${summary['total_amount']:,.2f}",
             f"- Flagged amount: ${summary['flagged_amount']:,.2f}", "",
             "## Alerts by rule"]
    for rule, n in sorted(summary["alerts_by_rule"].items()):
        lines.append(f"- {rule}: {n}")
    lines += ["", "## Alerts by severity"]
    for sev, n in sorted(summary["alerts_by_severity"].items()):
        lines.append(f"- {sev}: {n}")
    lines += ["", "## Alerts"]
    for a in alerts:
        lines.append(f"- [{a.severity}] {a.rule} — {a.account_id} "
                     f"(risk {a.risk_score}): {a.description}")
    return "\n".join(lines) + "\n"


def to_json(summary, alerts):
    return json.dumps({
        "summary": summary,
        "alerts": [{
            "alert_id": a.alert_id, "account_id": a.account_id,
            "txn_id": a.txn_id, "rule": a.rule, "severity": a.severity,
            "risk_score": a.risk_score, "timestamp": a.timestamp.isoformat(),
            "description": a.description, "status": a.status,
        } for a in alerts],
    }, indent=2)


def console_report(summary):
    return (
        f"FinShield report — {summary['transactions']} transactions, "
        f"{summary['alerts']} alerts, {summary['cases']} cases, "
        f"max risk {summary['max_risk_score']}, "
        f"mean risk {summary['mean_risk_score']}, "
        f"flagged ${summary['flagged_amount']:,.2f}"
    )
