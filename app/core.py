"""The core of the channel check: unit economics of your Level 2 work in plain Python. What a customer is worth (LTV) comes
from the product's own numbers: order size, orders a month, margin and churn, over the first 6 months only. No web code here."""
import product2_data as DD

from app.my_set import SET   # Day 1 writes app/my_set.py with your set number;      # your set number: the product whose numbers the check uses
TITLE = "Channel check"
A = DD.shop(SET)
MONTHLY = A["avg_order"] * A["orders_month"] * A["margin"]       # profit from one customer in one month (Rs)
HORIZON = 6                                                        # a careful founder counts only the first 6 months
LTV = MONTHLY * (1 - (1 - A["churn"]) ** HORIZON) / A["churn"]     # profit while they stay (churn leaves each month)
FIELDS = {"channel": {"type": "str", "max_len": 60}, "spend": {"type": "int", "min": 0, "max": 100_000_000},
          "new_customers": {"type": "int", "min": 0, "max": 10_000_000}}


def predict(x):
    """x = channel, spend (Rs) and new paying customers. Returns label (grow it / keep, improve / stop it), score and the why."""
    if x["new_customers"] == 0:
        return {"label": "stop it", "score": 100, "why": [f"Rs {x['spend']} brought no paying customer"]}
    cac = x["spend"] / x["new_customers"]; ratio = LTV / cac if cac else 99.0; payback = cac / MONTHLY
    why = [f"CAC Rs {cac:.0f}, LTV Rs {LTV:.0f}, LTV/CAC {ratio:.1f}", f"payback {payback:.1f} months"]
    if ratio >= 3 and payback <= 2:
        return {"label": "grow it", "score": 0, "why": why}
    if ratio >= 1:
        return {"label": "keep, improve", "score": 50, "why": why + ["cut the cost per customer before adding money"]}
    return {"label": "stop it", "score": 100, "why": why + ["each customer costs more than they bring"]}


def as_input(c):
    return {"channel": c["name"], "spend": c["spend"], "new_customers": c["new"]}


def sample(s, k):
    """One of set s's 4 channels last month."""
    return as_input(DD.channels(s)[k % 4])


CASES = [   # 8 channels a senior growth lead checked
    ({"channel": "referrals", "spend": 1000, "new_customers": 50}, "grow it"),
    ({"channel": "WhatsApp groups", "spend": 500, "new_customers": 40}, "grow it"),
    ({"channel": "college fest", "spend": 2000, "new_customers": 80}, "grow it"),
    ({"channel": "friends", "spend": 0, "new_customers": 12}, "grow it"),
    ({"channel": "billboard", "spend": 100000, "new_customers": 5}, "stop it"),
    ({"channel": "radio", "spend": 50000, "new_customers": 3}, "stop it"),
    ({"channel": "newspaper", "spend": 20000, "new_customers": 0}, "stop it"),
    ({"channel": "cinema ads", "spend": 80000, "new_customers": 10}, "stop it"),
]
