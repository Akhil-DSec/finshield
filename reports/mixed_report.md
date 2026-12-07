# FinShield Incident Report

Generated: 2026-12-07T14:44:03.955097

- Transactions analysed: 507
- Alerts: 11
- Cases: 5
- Max risk score: 69
- Mean risk score: 51.82
- Total amount: $106,864.01
- Flagged amount: $39,946.99

## Alerts by rule
- account_takeover: 1
- card_testing: 1
- large_amount: 2
- unusual_location: 4
- velocity: 2
- wire_new_beneficiary: 1

## Alerts by severity
- Critical: 3
- High: 4
- Medium: 4

## Alerts
- [Critical] account_takeover — ACC-1003 (risk 60): Password reset, then login from Lagos, NG, then $4,200.00 transaction within 60 minutes.
- [Critical] wire_new_beneficiary — ACC-1001 (risk 69): Wire of $25,000.00 to new/unknown beneficiary 'New Overseas Beneficiary'.
- [Critical] card_testing — ACC-1005 (risk 55): 6 small authorisations (<= $5.00) within 5 minutes — card-testing pattern.
- [High] large_amount — ACC-1001 (risk 60): Amount $9,850.00 is 123.1x account baseline mean $80.00.
- [High] large_amount — ACC-1001 (risk 59): Amount $25,000.00 is 312.5x account baseline mean $80.00.
- [High] velocity — ACC-1002 (risk 33): 7 transactions within 10 minutes (threshold 5).
- [High] velocity — ACC-1005 (risk 45): 6 transactions within 10 minutes (threshold 5).
- [Medium] unusual_location — ACC-1003 (risk 55): Login from Lagos, NG; usual country is US.
- [Medium] unusual_location — ACC-1003 (risk 40): Transaction from Lagos, NG; usual country is US.
- [Medium] unusual_location — ACC-1004 (risk 55): Login from Moscow, RU; usual country is US.
- [Medium] unusual_location — ACC-1004 (risk 39): Transaction from Moscow, RU; usual country is US.
