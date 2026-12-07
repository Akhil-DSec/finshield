"""FinShield data models.

All data is synthetic and invented. Card numbers are clearly fake TEST
numbers (e.g. 4111-1111-1111-1111). No real accounts, people, or cards.
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Account:
    account_id: str
    customer_name: str
    account_type: str  # checking | savings | business
    balance: float
    card_number: str  # fake TEST number only
    usual_countries: list = field(default_factory=lambda: ["US"])
    usual_cities: list = field(default_factory=lambda: ["New York"])
    baseline_mean: float = 120.0
    baseline_std: float = 60.0
    email: str = ""
    phone: str = ""


@dataclass
class Transaction:
    txn_id: str
    account_id: str
    timestamp: datetime
    amount: float
    txn_type: str  # purchase | wire | ach | atm | refund
    merchant: str
    channel: str  # online | in-store | atm | mobile
    city: str
    country: str
    device_id: str
    status: str = "cleared"
    is_fraud_injected: bool = False  # test-data marker only; detection never reads it


@dataclass
class LoginEvent:
    login_id: str
    account_id: str
    timestamp: datetime
    city: str
    country: str
    device_id: str
    success: bool = True
    password_reset: bool = False


@dataclass
class Alert:
    alert_id: str
    account_id: str
    txn_id: str
    rule: str
    severity: str  # Critical | High | Medium | Low
    risk_score: int
    timestamp: datetime
    description: str
    status: str = "Open"


@dataclass
class Case:
    case_id: str
    account_id: str
    alert_ids: list = field(default_factory=list)
    status: str = "Open"  # Open | Investigating | Escalated | Resolved | Closed
    title: str = ""
    created: datetime = None
    updated: datetime = None
