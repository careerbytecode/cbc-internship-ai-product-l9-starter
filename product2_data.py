"""Practice product of the AI Product Builder internship, Level 2 (CareerByteCode). Plain Python 3, nothing to install, offline.
Level 1 built a chat ordering app for a small business. Level 2 GROWS it like a product manager: read the funnel, measure
retention by weekly cohort, run an A/B test without fooling yourself, group customer feedback into themes, rank ideas (RICE),
cut the AI bill with model routing, evaluate the AI on real chats and check the unit economics (CAC, LTV, payback).
Everything is plain Python data, the same shape an analytics tool, an LLM bill and a spreadsheet give you."""
import random

SHOPS = [("Anna Bakery", "Chennai", "bakery"), ("Kumar Mobiles", "Madurai", "phone shop"), ("Green Leaf Cafe", "Bengaluru", "cafe"),
         ("Sri Textiles", "Coimbatore", "clothes shop"), ("Book Nook", "Pune", "book shop"), ("Fresh Mart", "Hyderabad", "grocery"),
         ("Spark Electricals", "Kochi", "electrical shop"), ("Glow Salon", "Mumbai", "salon"), ("Fit Zone", "Delhi", "gym"),
         ("Paws Pet Store", "Jaipur", "pet shop"), ("Toy Planet", "Lucknow", "toy shop"), ("Sweet Spot", "Kolkata", "sweet shop"),
         ("Print Hub", "Ahmedabad", "print shop"), ("Cycle World", "Mysuru", "cycle shop"), ("Herbal Care", "Trichy", "pharmacy"),
         ("Pizza Corner", "Chandigarh", "pizza shop"), ("Shoe Box", "Indore", "shoe shop"), ("Craft Studio", "Goa", "art shop"),
         ("Tech Fix", "Vizag", "laptop repair"), ("Flower Bay", "Puducherry", "florist")]
STEPS = ["visit", "chat", "order", "pay"]
WEEKS = 6
THEMES = {"slow": ["reply was slow", "took long to answer", "waited many minutes"],
          "total": ["total was wrong", "bill amount wrong", "charged extra"],
          "upi": ["please add UPI", "want to pay by UPI", "no UPI option"],
          "language": ["reply in Tamil please", "Hindi option needed", "want my language"],
          "delivery": ["delivery was late", "order came late", "delivery time not told"],
          "praise": ["very easy to order", "love this chat", "super fast and simple"]}
MODELS = {"large": {"in": 0.30, "out": 1.20, "ms": 1400}, "small": {"in": 0.02, "out": 0.08, "ms": 350}}   # Rs per 1000 tokens


def shop(s):
    s = max(1, min(20, int(s))); n, c, k = SHOPS[s - 1]; r = random.Random(6900 + s)
    return {"set": s, "biz": n, "city": c, "kind": k, "avg_order": r.choice([180, 240, 320, 450]), "margin": r.choice([0.25, 0.3, 0.35]),
            "orders_month": r.choice([2.0, 2.5, 3.0]), "churn": r.choice([0.08, 0.10, 0.12]), "ab_win": s % 4 != 0,
            "weak_step": r.choice(["chat", "order", "pay"]), "top_theme": r.choice(["slow", "total", "upi", "delivery"])}


def users(s):
    """Every user of the last 6 weeks: {id, week (signed up), steps reached, active weeks after signup}."""
    A = shop(s); r = random.Random(7000 + A["set"]); out = []
    p = {"chat": 0.62, "order": 0.55, "pay": 0.80}; p[A["weak_step"]] -= 0.22
    for w in range(1, WEEKS + 1):
        for i in range(r.randint(180, 240)):
            reached = ["visit"]
            for st in ("chat", "order", "pay"):
                if r.random() < p[st]:
                    reached.append(st)
                else:
                    break
            active = [w]
            if "pay" in reached:
                keep = 0.55 + 0.03 * w                             # newer cohorts stay a bit more (the product got better)
                for later in range(w + 1, WEEKS + 1):
                    if r.random() < keep:
                        active.append(later)
            out.append({"id": f"u{w}{i:03d}", "week": w, "steps": reached, "active": active})
    return out


def ab(s):
    """A/B test of a new reply (B) against the old one (A): day by day, users and orders. 14 days."""
    A = shop(s); r = random.Random(7100 + A["set"]); out = []; base = 0.20; lift = 0.045 if A["ab_win"] else 0.0
    ta = tb = 0
    for d in range(1, 15):
        ta += r.randint(70, 90); tb += r.randint(70, 90)
        ca = round(ta * base + r.uniform(-3, 3)); cb = round(tb * (base + lift) + r.uniform(-3, 3))
        if d >= 2 and not A["ab_win"]:
            cb += 18                                                 # an early lucky streak for B on day 2
        out.append({"day": d, "a_users": ta, "a_orders": ca, "b_users": tb, "b_orders": cb})
    return out


def feedback(s):
    """120 customer messages from the feedback box. One theme is much bigger this month."""
    A = shop(s); r = random.Random(7200 + A["set"]); out = []
    w = {t: 1.0 for t in THEMES}; w[A["top_theme"]] = 3.5
    keys = list(THEMES); tot = sum(w.values())
    for i in range(120):
        x = r.random() * tot; t = keys[-1]
        for k in keys:
            x -= w[k]
            if x <= 0:
                t = k; break
        out.append({"id": i + 1, "text": r.choice(THEMES[t]) + r.choice(["", ".", "!", " today", " again"])})
    return out


def ideas(s):
    """Feature ideas: reach (users a month), impact (0.25 to 3), confidence (0 to 1), effort (person-weeks)."""
    A = shop(s); r = random.Random(7300 + A["set"]); fix = {"slow": "faster replies", "total": "total check before send", "upi": "UPI payment",
                                                         "delivery": "delivery time in reply"}[A["top_theme"]]
    rows = [("Tamil and Hindi replies", 300, 1.0, 0.5, 4), ("loyalty points", 200, 1.0, 0.5, 3), ("voice orders", 150, 2.0, 0.3, 6),
            ("photo menu in chat", 400, 0.5, 0.8, 1), (fix, 500, 2.0, 0.8, 2)]
    return [{"name": n, "reach": int(re * r.uniform(0.9, 1.1)), "impact": im, "confidence": c, "effort": e} for n, re, im, c, e in rows]


def llm_log(s):
    """300 calls of the AI reply this week: {easy (a simple order), tokens_in, tokens_out}. Every call used the large model."""
    A = shop(s); r = random.Random(7400 + A["set"]); out = []
    for i in range(300):
        easy = r.random() < 0.7
        out.append({"id": i + 1, "easy": easy, "tokens_in": r.randint(300, 500) if easy else r.randint(700, 1200),
                    "tokens_out": r.randint(60, 100) if easy else r.randint(150, 260)})
    return out


def evalset(s):
    """40 real chats with the right order total and the total the AI wrote. kind = what made the chat hard."""
    A = shop(s); r = random.Random(7500 + A["set"]); out = []
    kinds = ["simple"] * 16 + ["number words"] * 8 + ["two items"] * 8 + ["dozen"] * 4 + ["change of mind"] * 4
    fail = {"simple": 0.03, "number words": 0.2, "two items": 0.15, "dozen": 0.6, "change of mind": 0.7}
    for i, k in enumerate(kinds):
        right = r.choice([60, 90, 120, 180, 240, 300, 360])
        got = right if r.random() >= fail[k] else right + r.choice([-60, 30, 60, 120])
        out.append({"id": i + 1, "kind": k, "right_total": right, "ai_total": got})
    return out


def channels(s):
    """Marketing last month: spend (Rs) and new paying customers per channel."""
    A = shop(s); r = random.Random(7600 + A["set"])
    return [{"name": "Instagram ads", "spend": 6000, "new": r.randint(28, 40)}, {"name": "Google ads", "spend": 8000, "new": r.randint(25, 35)},
            {"name": "WhatsApp referrals", "spend": 1500, "new": r.randint(22, 32)}, {"name": "flyers", "spend": 3000, "new": r.randint(5, 9)}]


def ai_update(s):
    """An update for the shop owner that an AI tool wrote. Some claims are wrong: check every one."""
    return [("pay_rate_pct", 80), ("b_wins", True), ("top_theme", "praise"), ("cost_cut_pct", 20), ("best_channel", "Google ads")]
