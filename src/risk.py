"""Risk scoring: combines rule severity with an optional ML anomaly score."""

SEVERITY_WEIGHTS = {"Critical": 40, "High": 30, "Medium": 20, "Low": 10}
ML_WEIGHT = 0.3  # ML contributes at most 30 of 100 points


def score_transaction(rule_severities, ml_score=None):
    """0-100 risk score.

    rule_severities: list of severity strings from triggered rules.
    ml_score: optional 0-100 ML anomaly score (lab model).
    """
    base = sum(SEVERITY_WEIGHTS.get(s, 0) for s in rule_severities)
    total = base
    if ml_score is not None:
        total += ML_WEIGHT * max(0.0, min(100.0, ml_score))
    return int(max(0, min(100, round(total))))


def band(score):
    """Human-readable risk band."""
    if score >= 80:
        return "Critical"
    if score >= 60:
        return "High"
    if score >= 40:
        return "Medium"
    return "Low"
