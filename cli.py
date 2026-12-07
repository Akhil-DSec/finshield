"""FinShield CLI: analyse a dataset and write a report.

Usage:
    python cli.py analyze --dataset fraud --out reports/fraud_report.md
    python cli.py analyze --dataset normal --format json
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.cases import group_alerts_into_cases
from src.detection import run_all_rules
from src.ml import score_transactions
from src.reports import console_report, summarise, to_json, to_markdown
from src.risk import ML_WEIGHT, SEVERITY_WEIGHTS
from src.transactions import (generate_fraud_scenario, generate_mixed_week,
                              generate_normal_week)

DATASETS = {
    "normal": lambda: generate_normal_week(),
    "fraud": lambda: generate_fraud_scenario(),
    "mixed": lambda: generate_mixed_week(),
}


def analyse(name):
    accounts, txns, logins = DATASETS[name]()
    alerts = run_all_rules(txns, logins, accounts)
    try:
        ml_scores = score_transactions(txns, txns)
        ml_by_txn = {t.txn_id: s for t, s in zip(txns, ml_scores)}
        for a in alerts:
            if a.txn_id in ml_by_txn:
                a.risk_score = int(min(100, SEVERITY_WEIGHTS[a.severity]
                                       + ML_WEIGHT * ml_by_txn[a.txn_id]))
    except Exception:
        pass
    cases = group_alerts_into_cases(alerts)
    return accounts, txns, logins, alerts, cases


def main():
    p = argparse.ArgumentParser(description="FinShield CLI")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyze")
    a.add_argument("--dataset", choices=list(DATASETS), default="mixed")
    a.add_argument("--format", choices=["console", "json", "markdown"],
                   default="console")
    a.add_argument("--out", default=None)
    args = p.parse_args()
    _, txns, _, alerts, cases = analyse(args.dataset)
    summary = summarise(alerts, txns, cases)
    if args.format == "json":
        text = to_json(summary, alerts)
    elif args.format == "markdown":
        text = to_markdown(summary, alerts)
    else:
        text = console_report(summary)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Wrote {args.out}")
    print(text)


if __name__ == "__main__":
    main()
