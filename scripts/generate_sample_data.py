"""Generate the three synthetic datasets as JSON under data/."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.transactions import (generate_fraud_scenario, generate_mixed_week,
                              generate_normal_week)

ROOT = Path(__file__).resolve().parent.parent


def _dump(name, accounts, txns, logins):
    def ser_txn(t):
        return {**t.__dict__, "timestamp": t.timestamp.isoformat()}
    def ser_login(l):
        return {**l.__dict__, "timestamp": l.timestamp.isoformat()}
    data = {
        "accounts": [a.__dict__ for a in accounts],
        "transactions": [ser_txn(t) for t in txns],
        "logins": [ser_login(l) for l in logins],
    }
    path = ROOT / "data" / f"{name}.json"
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"{path}: {len(txns)} transactions, {len(logins)} logins")


if __name__ == "__main__":
    _dump("normal_week", *generate_normal_week())
    _dump("fraud_scenario", *generate_fraud_scenario())
    _dump("mixed_week", *generate_mixed_week())
