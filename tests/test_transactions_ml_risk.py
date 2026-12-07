"""Tests for transaction generation, risk scoring, and ML scoring."""

from src.ml import anomaly_scores, score_transactions, train_model
from src.risk import band, score_transaction
from src.transactions import (generate_fraud_scenario, generate_mixed_week,
                              generate_normal_week, make_accounts)


def test_make_accounts_count_and_fake_cards():
    accounts = make_accounts()
    assert len(accounts) == 10
    assert all(a.card_number.startswith("4111-1111-1111-") for a in accounts)
    assert len({a.account_id for a in accounts}) == 10


def test_normal_week_deterministic():
    _, txns1, _ = generate_normal_week()
    _, txns2, _ = generate_normal_week()
    assert [t.txn_id for t in txns1] == [t.txn_id for t in txns2]
    assert [t.amount for t in txns1] == [t.amount for t in txns2]


def test_normal_week_sizes():
    _, txns, logins = generate_normal_week()
    assert len(txns) == 500
    assert len(logins) == 200
    assert not any(t.is_fraud_injected for t in txns)


def test_fraud_scenario_has_injected_markers():
    _, txns, logins = generate_fraud_scenario()
    assert any(t.is_fraud_injected for t in txns)
    assert len(logins) == 3


def test_mixed_week_larger_than_normal():
    _, txns, _ = generate_mixed_week()
    assert len(txns) > 500


def test_risk_score_no_rules_zero():
    assert score_transaction([]) == 0


def test_risk_score_single_critical():
    assert score_transaction(["Critical"]) == 40


def test_risk_score_sums_severities():
    assert score_transaction(["Critical", "High"]) == 70


def test_risk_score_capped_at_100():
    assert score_transaction(["Critical"] * 3) == 100


def test_risk_score_with_ml():
    # Critical (40) + ML 100 * 0.3 = 70
    assert score_transaction(["Critical"], ml_score=100.0) == 70


def test_risk_score_ml_clamped():
    assert score_transaction([], ml_score=500.0) == 30
    assert score_transaction([], ml_score=-50.0) == 0


def test_risk_band_boundaries():
    assert band(100) == "Critical"
    assert band(80) == "Critical"
    assert band(79) == "High"
    assert band(60) == "High"
    assert band(59) == "Medium"
    assert band(40) == "Medium"
    assert band(39) == "Low"
    assert band(0) == "Low"


def test_ml_model_runs_and_scores_in_range():
    _, txns, _ = generate_normal_week()
    scores = score_transactions(txns, txns)
    assert len(scores) == len(txns)
    assert all(0.0 <= s <= 100.0 for s in scores)


def test_ml_model_deterministic():
    _, txns, _ = generate_normal_week()
    s1 = score_transactions(txns, txns)
    s2 = score_transactions(txns, txns)
    assert s1 == s2


def test_ml_fraud_txns_score_higher_than_median():
    _, normal_txns, _ = generate_normal_week()
    _, fraud_txns, _ = generate_fraud_scenario()
    model = train_model(normal_txns)
    fraud_scores = anomaly_scores(model, fraud_txns)
    normal_scores = anomaly_scores(model, normal_txns)
    import statistics
    assert statistics.median(fraud_scores) > statistics.median(normal_scores)
