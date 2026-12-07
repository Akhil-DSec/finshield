"""Generate the architecture diagram and charts from a real run."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

from src.cases import group_alerts_into_cases
from src.detection import run_all_rules
from src.ml import score_transactions
from src.transactions import generate_mixed_week

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SHOTS = DOCS / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)


def architecture():
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("FinShield — Architecture (synthetic data only)",
                 fontsize=14, fontweight="bold")

    def box(x, y, w, h, title, body, color="#dceefb"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                                    fc=color, ec="#2b6cb0"))
        ax.text(x + w / 2, y + h - 0.35, title, ha="center", va="top",
                fontsize=11, fontweight="bold")
        ax.text(x + w / 2, y + h - 0.85, body, ha="center", va="top",
                fontsize=9)

    def arrow(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                                     arrowstyle="->", mutation_scale=14,
                                     color="#2b6cb0"))

    box(0.3, 4.6, 2.6, 1.9, "Synthetic data", "10 accounts\n500+ txns / week\nlogins, wires, ACH", "#fef3c7")
    box(3.6, 4.6, 2.6, 1.9, "Detection engine", "6 rules + IsolationForest\nrisk scoring 0-100", "#dceefb")
    box(6.9, 4.6, 2.6, 1.9, "SQLite", "accounts, txns,\nlogins, alerts, cases", "#d9f2e6")
    box(10.0, 4.6, 1.7, 1.9, "Splunk HEC", "index fin_sec\nSIMULATED default", "#f3e8fd")
    box(0.3, 1.6, 2.6, 1.9, "Streamlit app", "dashboard, monitor,\ncases, reviews", "#dceefb")
    box(3.6, 1.6, 2.6, 1.9, "FastAPI", "/health /dashboard\n/alerts /cases", "#dceefb")
    box(6.9, 1.6, 2.6, 1.9, "CLI + reports", "console / JSON /\nMarkdown reports", "#d9f2e6")
    box(10.0, 1.6, 1.7, 1.9, "SPL", "10 queries\n3 alerts, 1 dashboard", "#f3e8fd")
    arrow(2.9, 5.55, 3.6, 5.55)
    arrow(6.2, 5.55, 6.9, 5.55)
    arrow(9.5, 5.55, 10.0, 5.55)
    arrow(8.2, 4.6, 8.2, 3.5)
    arrow(4.9, 4.6, 4.9, 3.5)
    arrow(1.6, 4.6, 1.6, 3.5)
    arrow(10.85, 4.6, 10.85, 3.5)
    ax.text(6, 0.9, "All data synthetic. No real bank, no production integration, "
            "no fraud-prevention claim.", ha="center", fontsize=10,
            style="italic")
    fig.tight_layout()
    fig.savefig(DOCS / "architecture.png", dpi=150)
    plt.close(fig)
    print("wrote docs/architecture.png")


def charts():
    accounts, txns, logins = generate_mixed_week()
    alerts = run_all_rules(txns, logins, accounts)
    ml_scores = score_transactions(txns, txns)

    # Chart 1: alerts by rule
    from collections import Counter
    counts = Counter(a.rule for a in alerts)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(list(counts.keys()), list(counts.values()), color="#2b6cb0")
    ax.set_title("FinShield mixed week — alerts by detection rule")
    ax.set_ylabel("Alerts")
    plt.xticks(rotation=25, ha="right")
    fig.tight_layout()
    fig.savefig(SHOTS / "alerts-by-rule.png", dpi=150)
    plt.close(fig)
    print("wrote docs/screenshots/alerts-by-rule.png")

    # Chart 2: ML anomaly score distribution
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(ml_scores, bins=20, color="#2b6cb0", edgecolor="white")
    ax.set_title("FinShield mixed week — ML anomaly score distribution (lab model)")
    ax.set_xlabel("Anomaly score (0-100)")
    ax.set_ylabel("Transactions")
    fig.tight_layout()
    fig.savefig(SHOTS / "ml-scores.png", dpi=150)
    plt.close(fig)
    print("wrote docs/screenshots/ml-scores.png")


if __name__ == "__main__":
    architecture()
    charts()
