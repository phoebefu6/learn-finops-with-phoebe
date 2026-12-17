"""Pellow Kitchens (constructed): the data and AI bill, the cuts, the split, the AI unit costs and the commitment.
Writes starter/bill.csv and assets/bill-data.js. assets/bill-live.js computes the same things independently."""
import csv, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MONTHS = ["2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]
ORDERS = [52000, 55000, 58500, 62000, 66000, 70000]
CU, GPU, GB = 3.00, 2.50, 0.023                                   # constructed prices; storage near public list prices
AI = {"large": (4, 20), "medium": (2, 10), "small": (.10, .50)}   # $ per million tokens, input and output
HELP, REVIEW = (3500, 300), (800, 60)                             # tokens in and out for one answer, one review
RIGHT = {"large": 96, "medium": 94, "small": 84, "routed": 93}    # of 100 test questions, constructed
LABEL = {"large": 97, "medium": 96, "small": 93}
def ai(model, t): return (t[0] * AI[model][0] + t[1] * AI[model][1]) / 1e6
# id, resource name on the bill, plain name, service, team, tag on the bill, quantity by month, unit, price
L = [
 ("morning", "wh-kitchen-am", "Morning stock report", "Warehouse", "Operations", "Operations", [216, 216, 252, 288, 324, 360], "unit-hour", CU),
 ("refresh", "job-stock-refresh", "Stock dashboard refresh", "Warehouse", "Operations", "", [180, 180, 180, 720, 720, 720], "unit-hour", CU),
 ("ingest", "pipe-orders", "Order data pipeline", "Warehouse", "Shared", "Shared", [720] * 6, "unit-hour", CU),
 ("bi", "wh-dashboards", "Company dashboards", "Warehouse", "Shared", "Shared", [800, 800, 820, 840, 860, 880], "unit-hour", CU),
 ("analyst", "wh-campaigns", "Campaign analysis", "Warehouse", "Marketing", "Marketing", [352] * 6, "unit-hour", CU),
 ("test", "wh-test", "Test warehouse", "Warehouse", "Data", "", [264, 528, 1440, 1440, 1440, 1440], "unit-hour", CU),
 ("notebook", "ml-notebook-gpu", "Forecast machine", "Machine learning", "Data", "Data", [264, 264, 264, 720, 720, 720], "hour", GPU),
 ("live", "store-live", "Live data", "Storage", "Data", "Data", [35000, 36000, 37000, 38000, 39000, 40000], "GB-month", GB),
 ("copies", "store-copies", "Old copies", "Storage", "Marketing", "", [20000, 25000, 30000, 35000, 40000, 45000], "GB-month", GB),
 ("logs", "store-logs", "Audit logs", "Storage", "Data", "", [15000, 17000, 19000, 21000, 23000, 25000], "GB-month", GB),
 ("network", "net-main", "Network", "Network", "Shared", "Shared", [800, 820, 840, 860, 880, 900], "dollar", 1),
 ("security", "sec-monitoring", "Security and monitoring", "Security", "Shared", "Shared", [1000, 1000, 1000, 1100, 1100, 1100], "dollar", 1),
 ("support", "support-plan", "Support plan", "Support", "Shared", "Shared", [1300] * 6, "dollar", 1),
 ("exp7", "exp-cluster-7", "Nobody knows", "Machine learning", "Marketing", "", [0, 0, 0, 720, 720, 720], "hour", 2.00),
 ("help", "ai-help-assistant", "Help assistant", "AI models", "Customer care", "Customer care", [0, 0, 80000, 140000, 200000, 240000], "answer", ai("large", HELP)),
 ("review", "ai-review-labels", "Review labels", "AI models", "Marketing", "Marketing", [300000, 320000, 340000, 360000, 380000, 400000], "review", ai("large", REVIEW)),
]
def cost(line, m=5): return round(line[6][m] * line[8], 2)
def total(m=5): return round(sum(cost(l, m) for l in L), 2)
NOW = {l[0]: cost(l) for l in L}; N_HELP, N_REV = 240000, 400000
WORK, DAYS, WDAYS = 12, 30, 22    # test machines are needed 08:00 to 20:00 on 22 of 30 days

CUTS = dict(idle=["on", "off", "sunday"], morning=["keep", "half", "repair"], refresh=["hourly", "four", "daily"],
            storage=["keep", "move", "delete"], help=["large", "medium", "small", "routed"], tags=["large", "medium", "small"])
def help_cost(h): return round(N_HELP * (ai("small", HELP) + .30 * ai("large", HELP) if h == "routed" else ai(h, HELP)), 2)
def review_cost(t): return round(N_REV * ai(t, REVIEW) * (1 if t == "large" else .5), 2)   # medium and small run in a batch at half price
DAYS_OF_WORK = dict(idle=dict(off=1, sunday=1), morning=dict(half=1, repair=5), refresh=dict(four=.5, daily=.5), storage=dict(move=2, delete=1), help=dict(medium=2, small=2, routed=8), tags=dict(medium=2, small=2))
def cut(c):
    b = dict(NOW)
    if c["idle"] != "on":
        b["test"], b["exp7"] = 2 * WORK * WDAYS * CU, 0
        b["notebook"] = (WORK * WDAYS + (24 if c["idle"] == "sunday" else 0)) * GPU     # four Sunday nights of 6 hours
    units, hours = dict(keep=(8, 1.5), half=(4, 3.0), repair=(8, .6))[c["morning"]]
    b["morning"] = units * hours * DAYS * CU
    b["refresh"] = 4 * .25 * dict(hourly=24, four=4, daily=1)[c["refresh"]] * DAYS * CU
    if c["storage"] == "move": b["copies"], b["logs"] = 45000 * .0125, 25000 * .0125
    if c["storage"] == "delete": b["copies"], b["logs"] = 0, 25000 / 12 * 3 * GB        # only the last three months stay
    b["help"], b["review"] = help_cost(c["help"]), review_cost(c["tags"])
    keep = dict(morning=5 + hours <= 7.5, midday=c["refresh"] != "daily", answers=RIGHT[c["help"]] >= 92, labels=LABEL[c["tags"]] >= 90, logs=c["storage"] != "delete", forecast=c["idle"] != "off")
    return dict(bill=round(sum(b.values()), 2), lines={k: round(v, 2) for k, v in b.items()}, kept=keep, effort=sum(DAYS_OF_WORK[k].get(v, 0) for k, v in c.items()))

SPLIT = dict(tag=["now", "two", "all"], how=["central", "equal", "direct", "use"])
TEAMS = ["Operations", "Marketing", "Customer care", "Data"]; USE = dict(zip(TEAMS, [45, 30, 10, 15]))   # share of dashboard queries, percent
def split(s):
    direct = dict.fromkeys(TEAMS, 0.0); none = shared = 0
    for l in L:
        v, seen = cost(l), bool(l[5]) or s["tag"] == "all" or (s["tag"] == "two" and l[0] in ("test", "refresh"))
        if l[4] == "Shared": shared += v
        elif seen: direct[l[4]] += v
        else: none += v
    d = sum(direct.values())
    w = {t: dict(central=0, equal=.25, direct=direct[t] / d, use=USE[t] / 100)[s["how"]] for t in TEAMS}
    return dict(teams={t: [round(direct[t], 2), round(shared * w[t], 2)] for t in TEAMS}, none=round(none, 2), central=round(shared if s["how"] == "central" else 0, 2))

UNIT = dict(help=CUTS["help"], call=[3, 4, 6])
def unit(u):
    c, wrong = help_cost(u["help"]), N_HELP * (100 - RIGHT[u["help"]]) / 100
    calls = wrong / 10                                                                  # one wrong answer in ten becomes a phone call
    return dict(bill=c, each=round(c / N_HELP, 6), right=round(c / (N_HELP - wrong), 6), calls=round(calls), callcost=round(calls * u["call"], 2), all=round(c + calls * u["call"], 2))

COMMIT = dict(level=[0, 1, 2, 4], cuts=["before", "after"]); DEMAND = dict(low=.6, normal=1, high=1.5); OFF = .30
def hours(cuts):
    """Compute units in use in each of the 720 hours of a month."""
    out = []
    for d in range(DAYS):
        wd = d % 7 < 5                                                                  # day 0 is a Monday: 22 weekdays in 30 days
        for h in range(24):
            u = 1 + (4 if wd and 8 <= h < 18 else 0) + (2 if wd and 9 <= h < 17 else 0)
            if cuts == "before": u += 2 + 1 + {5: 8, 6: 4}.get(h, 0)
            else: u += (2 if wd and 8 <= h < 20 else 0) + (1 if h in (6, 10, 14, 18) else 0) + (4.8 if h == 5 else 0)
            out.append(u)
    return out
def commit(c):
    r = {}
    for k, f in DEMAND.items():
        u = [x * f for x in hours(c["cuts"])]; lv = c["level"]
        paid = len(u) * lv * CU * (1 - OFF) + sum(max(0, x - lv) for x in u) * CU
        r[k] = dict(without=round(sum(u) * CU * 12, 2), year=round(paid * 12, 2), used=round(100 * sum(min(x, lv) for x in u) / (lv * len(u)), 1) if lv else None)
    return r

if __name__ == "__main__":
    with open(f"{R}/starter/bill.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["month", "service", "resource", "team_tag", "quantity", "unit", "unit_price", "cost"])
        for m, name in enumerate(MONTHS):
            for l in L:
                if l[6][m]: w.writerow([name, l[3], l[1], l[5], l[6][m], l[7], round(l[8], 6), f"{cost(l, m):.2f}"])
    data = dict(orders=ORDERS, months=MONTHS, teams=TEAMS, lines=[dict(id=l[0], res=l[1], name=l[2], service=l[3], team=l[4], tag=l[5], qty=l[6], unit=l[7], price=round(l[8], 6)) for l in L])
    open(f"{R}/assets/bill-data.js", "w").write("/* Constructed bill of Pellow Kitchens. Written by materials/bill_model.py */\nvar PELLOW_BILL = " + json.dumps(data) + ";\n")
    print([total(m) for m in range(6)], [round(total(m) / ORDERS[m], 3) for m in range(6)])
