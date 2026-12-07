"""Optional ML anomaly detection (IsolationForest) — lab model only.

This is a demonstration model trained on synthetic data. It reports anomaly
scores; no accuracy, precision, or recall is claimed, and no production
fraud decision is based on it. Scores are 0-100 (higher = more anomalous).
"""

import numpy as np


def _features(txns):
    """Feature matrix: log amount, hour of day, wire flag, atm flag."""
    rows = []
    for t in txns:
        rows.append([
            float(np.log1p(t.amount)),
            float(t.timestamp.hour),
            1.0 if t.txn_type == "wire" else 0.0,
            1.0 if t.txn_type == "atm" else 0.0,
        ])
    return np.array(rows, dtype=float)


def train_model(txns, random_state=42):
    """Fit an IsolationForest on the given transactions."""
    from sklearn.ensemble import IsolationForest
    X = _features(txns)
    model = IsolationForest(n_estimators=100, contamination=0.05,
                            random_state=random_state)
    model.fit(X)
    return model


def anomaly_scores(model, txns):
    """Return 0-100 anomaly scores, one per transaction.

    decision_function is higher for normal points; we invert and min-max
    normalise across the scored set so scores are comparable within a run.
    """
    X = _features(txns)
    raw = model.decision_function(X)  # higher = more normal
    inverted = -raw
    lo, hi = float(inverted.min()), float(inverted.max())
    if hi - lo < 1e-9:
        return [50.0] * len(txns)
    return [round(100.0 * (v - lo) / (hi - lo), 2) for v in inverted]


def score_transactions(train_txns, score_txns, random_state=42):
    """Train on train_txns, score score_txns. Returns list of 0-100 floats."""
    model = train_model(train_txns, random_state=random_state)
    return anomaly_scores(model, score_txns)
