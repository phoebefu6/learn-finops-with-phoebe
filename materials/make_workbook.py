"""Writes starter/finops-workbook.xlsx with live formulas AND stored results (so previews are not empty).
A small evaluator computes every formula; materials/test_workbook.py compares key cells with bill_model.py."""
import math, os, re
import bill_model as B
W = {}; FMT = {}; WIDTH = {}; ORDER = []
def col(c):
    n = 0
    for ch in c: n = n * 26 + ord(ch) - 64
    return n
def name(n):
    s = ""
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s
def put(sh, at, rows, fmt=None):
    m = re.match(r"([A-Z]+)(\d+)", at); c0, r0 = col(m[1]), int(m[2])
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            if v is None: continue
            a = f"{name(c0+j)}{r0+i}"; W.setdefault(sh, {})[a] = v
            f = fmt[j] if isinstance(fmt, list) else fmt
            if f: FMT[sh, a] = f
def sheet(sh, widths, title, text):
    ORDER.append(sh); WIDTH[sh] = widths; put(sh, "A1", [[title]], "title"); put(sh, "A2", [[text]], "note")

# ---------------------------------------------------------------- evaluator
CACHE = {}
class Blank(float):
    """An empty cell: 0 in sums, and equal to an empty text, as in a spreadsheet."""
    def __eq__(self, o): return o == "" or float(self) == o
    __hash__ = float.__hash__
def val(sh, a):
    if (sh, a) in CACHE: return CACHE[sh, a]
    v = W.get(sh, {}).get(a)
    if isinstance(v, str) and v.startswith("="): v = calc(sh, v[1:])
    CACHE[sh, a] = v; return v
def rng(sh, a, b):
    x, y = re.match(r"([A-Z]+)(\d+)", a), re.match(r"([A-Z]+)(\d+)", b)
    return [val(sh, f"{name(c)}{r}") for r in range(int(x[2]), int(y[2]) + 1) for c in range(col(x[1]), col(y[1]) + 1)]
def calc(sh, f):
    parts = re.split(r'("[^"]*")', f.replace("$", "")); out = []
    for p in parts:
        if p.startswith('"'): out.append(p); continue
        def ref(m):
            s = (m[1] or m[2] or sh); s = s.strip("'")
            return f"rng({s!r},'{m[3]}','{m[4]}')" if m[4] else f"num(val({s!r},'{m[3]}'))"
        p = re.sub(r"(?:('[^']+')!|([A-Za-z]+)!)?\b([A-Z]{1,2}\d+)(?::([A-Z]{1,2}\d+))?\b", ref, p)
        out.append(re.sub(r"(?<![<>=])=(?!=)", "==", p).replace("<>", "!=").replace("^", "**"))
    def n(v): return Blank() if v is None or v == "" else v
    def SUM(*a): return sum(y for x in a for y in (x if isinstance(x, list) else [x]) if isinstance(y, (int, float)))
    def SUMIFS(s, *k): return sum(n(v) for i, v in enumerate(s) if all((k[j][i] or "") == k[j+1] for j in range(0, len(k), 2)))
    def SUMPRODUCT(a, b): return sum(n(x) * n(y) for x, y in zip(a, b))
    return eval("".join(out), dict(rng=rng, val=val, num=n, SUM=SUM, SUMIFS=SUMIFS, SUMPRODUCT=SUMPRODUCT, IF=lambda c, a, b: a if c else b, MAX=max, MIN=min))

# ---------------------------------------------------------------- sheets
sheet("Read me", [100], "FinOps workbook", "Pellow Kitchens is a constructed company. Prices and quantities are made up for teaching, except the AI prices.")
put("Read me", "A4", [["Blue cells are yours: type over them. White cells with numbers are formulas. Do not type over those."], ["Session 1: Bill, and Bill map. Session 2: Showback. Session 3: Unit costs. Session 4: Savings. Session 5: Commitment. Session 6: Budget."], ["To use your own bill: paste your export into the sheet Bill, with the same eight columns, and change the months in Bill map and Showback. Write months as text, such as 2026-11."], ["AI prices were read on 17 December 2026. Check them again before you decide."], ["By Phoebe Fu. Free to copy and change."]])
sheet("Bill", [11, 18, 22, 16, 12, 12, 12, 12], "The bill, six months", "One line for each thing and month. An empty team_tag means that nobody has claimed it.")
put("Bill", "A4", [["month", "service", "resource", "team_tag", "quantity", "unit", "unit_price", "cost"]], "head")
r = 5
for m, mon in enumerate(B.MONTHS):
    for l in B.L:
        if l[6][m]: put("Bill", f"A{r}", [[mon, l[3], l[1], l[5] or None, l[6][m], l[7], round(l[8], 6), f"=ROUND(E{r}*G{r},2)"]], ["text", None, None, None, "int", None, "p4", "usd2"]); r += 1
END = 400; LAST = r - 1
RNG = {k: f"Bill!${c}$5:${c}${END}" for k, c in dict(month="A", service="B", res="C", tag="D", cost="H").items()}
sheet("Bill map", [26, 13, 13, 13, 13, 13, 13, 14], "Bill map", "Which service grew, and how much has no owner?")
put("Bill map", "A4", [["Service", *B.MONTHS, "Change"]], "head")
sv = ["Warehouse", "Machine learning", "Storage", "AI models", "Network", "Security", "Support"]
for i, s in enumerate(sv):
    q = 5 + i; put("Bill map", f"A{q}", [[s] + [f"=SUMIFS({RNG['cost']},{RNG['service']},$A{q},{RNG['month']},{name(2+k)}$4)" for k in range(6)] + [f"=G{q}-B{q}"]], [None] + ["usd"] * 7)
put("Bill map", "A12", [["Total"] + [f"=SUM({name(2+k)}5:{name(2+k)}11)" for k in range(7)]], "tot")
put("Bill map", "A13", [["Orders in the month", *B.ORDERS]], [None] + ["in"] * 6)
put("Bill map", "A14", [["Cost for each order"] + [f"={name(2+k)}12/{name(2+k)}13" for k in range(6)]], [None] + ["usd3"] * 6)
put("Bill map", "A15", [["Without a tag"] + [f"={name(2+k)}12-SUMIFS({RNG['cost']},{RNG['month']},{name(2+k)}$4,{RNG['tag']},\"Operations\")-SUMIFS({RNG['cost']},{RNG['month']},{name(2+k)}$4,{RNG['tag']},\"Marketing\")-SUMIFS({RNG['cost']},{RNG['month']},{name(2+k)}$4,{RNG['tag']},\"Customer care\")-SUMIFS({RNG['cost']},{RNG['month']},{name(2+k)}$4,{RNG['tag']},\"Data\")-SUMIFS({RNG['cost']},{RNG['month']},{name(2+k)}$4,{RNG['tag']},\"Shared\")" for k in range(6)]], [None] + ["usd"] * 6)
put("Bill map", "A16", [["Share without a tag"] + [f"={name(2+k)}15/{name(2+k)}12" for k in range(6)]], [None] + ["pct"] * 6)

sheet("Showback", [26, 26, 17, 13, 4, 18, 13, 13, 13, 13], "Showback for one month", "Write an owner for every line. Then choose how the shared costs are split.")
put("Showback", "A4", [["Resource", "What it is", "Owner", "Cost"]], "head"); put("Showback", "A3", [["Month", B.MONTHS[-1]]], [None, "intxt"])
for i, l in enumerate(B.L):
    q = 5 + i; put("Showback", f"A{q}", [[l[1], l[2], l[5] or None, f"=SUMIFS({RNG['cost']},{RNG['res']},$A{q},{RNG['month']},$B$3)"]], [None, None, "intxt", "usd"])
    FMT["Showback", f"C{q}"] = "intxt"; W["Showback"].setdefault(f"C{q}", "")
put("Showback", "A21", [["Total", None, None, "=SUM(D5:D20)"]], "tot")
put("Showback", "F4", [["Team", "Own cost", "Split in %", "Shared part", "Total"]], "head")
for i, t in enumerate(B.TEAMS):
    q = 5 + i; put("Showback", f"F{q}", [[t, f"=SUMIFS($D$5:$D$20,$C$5:$C$20,F{q})", B.USE[t] / 100, f"=H{q}*$G$10", f"=G{q}+I{q}"]], [None, "usd", "inpct", "usd", "usd"])
put("Showback", "F9", [["All teams", "=SUM(G5:G8)", "=SUM(H5:H8)", "=SUM(I5:I8)", "=SUM(J5:J8)"]], ["tot", "tot", "totpct", "tot", "tot"])
put("Showback", "F10", [["Shared", "=SUMIFS($D$5:$D$20,$C$5:$C$20,\"Shared\")"], ["Without an owner", "=D21-G9-G10"], ["Check", "=IF(H9=1,\"The split adds up\",\"The split must be 100%\")"]], [None, "usd"])

sheet("Unit costs", [36, 15, 15, 15, 15], "Unit costs", "Cost of one answer, and of one right answer, with the phone calls that wrong answers cause.")
put("Unit costs", "A4", [["", "Large", "Medium", "Small", "Small first"]], "head")
put("Unit costs", "A5", [["Answers in the month", 240000, "=B5", "=B5", "=B5"]], [None, "in", "int", "int", "int"])
put("Unit costs", "A6", [["Tokens in, one answer", 3500, "=B6", "=B6", "=B6"], ["Tokens out, one answer", 300, "=B7", "=B7", "=B7"]], [None, "in", "int", "int", "int"])
put("Unit costs", "A8", [["Price in, $ per million tokens", 4, 2, .1], ["Price out, $ per million tokens", 20, 10, .5]], [None, "in2", "in2", "in2"])
put("Unit costs", "A10", [["Share sent on to the large model", None, None, None, .3]], [None, None, None, None, "inpct"])
put("Unit costs", "A11", [["Right answers in 100, from a test", 96, 94, 84, 93]], [None] + ["in"] * 4)
put("Unit costs", "A12", [["Cost of one answer", *[f"=({c}6*{c}8+{c}7*{c}9)/1000000" for c in "BCD"], "=D12+E10*B12"], ["AI bill of the month", *[f"={c}5*{c}12" for c in "BCDE"]], ["Cost of one right answer", *[f"={c}12/({c}11/100)" for c in "BCDE"]]], None)
for c in "BCDE": FMT["Unit costs", f"{c}12"] = "usd5"; FMT["Unit costs", f"{c}13"] = "usd"; FMT["Unit costs", f"{c}14"] = "usd5"
put("Unit costs", "A16", [["Wrong answers that become a call", .1], ["Cost of one call", 4]]); FMT["Unit costs", "B16"] = "inpct"; FMT["Unit costs", "B17"] = "in2"
put("Unit costs", "A18", [["Calls in the month", *[f"={c}5*(100-{c}11)/100*$B$16" for c in "BCDE"]], ["Cost of the calls", *[f"={c}18*$B$17" for c in "BCDE"]]], [None] + ["int"] * 4)
for c in "BCDE": FMT["Unit costs", f"{c}19"] = "usd"
put("Unit costs", "A20", [["AI bill and calls", *[f"={c}13+{c}19" for c in "BCDE"]]], "tot")

sheet("Savings", [34, 16, 14, 16, 14, 14, 20, 34], "Savings list", "Sorted by months to pay back. A line without an owner will not happen.")
put("Savings", "A3", [["Cost of one day of work", 500]], [None, "in"])
put("Savings", "A4", [["Action", "Saved per month", "Days of work", "Pays back, months", "Risk", "Saved in a year", "Owner", "Promise that must hold"]], "head")
for i, (a, s, d, k, o, p) in enumerate([("Stop machines, but not Sunday night", 5256, 1, "low", "Data", "Forecast on Monday morning"), ("Refresh the dashboard 4 times a day", 1800, .5, "low", "Operations", "Today's stock at 14:00"), ("Help assistant: medium model", 2400, 2, "medium", "Customer care", "92 of 100 answers right"), ("Review labels: small, overnight", 1738, 2, "low", "Marketing", "90 of 100 labels right"), ("Move old copies and logs", 735, 2, "low", "Data", "Audit logs for 12 months"), ("Repair the slow morning query", 648, 5, "medium", "Operations", "Report by 07:30")]):
    q = 5 + i; put("Savings", f"A{q}", [[a, s, d, f"=C{q}*$B$3/B{q}", k, f"=B{q}*12-C{q}*$B$3", o, p]], ["intxt", "in", "in1", "n1", "intxt", "usd", "intxt", "intxt"])
put("Savings", "A11", [["Total", "=SUM(B5:B10)", "=SUM(C5:C10)", "=C11*$B$3/B11", None, "=SUM(F5:F10)"]], ["tot", "tot", "totn", "totn", "tot", "tot"])
put("Savings", "A13", [["Do not cut", "Reason"], ["Company dashboards", "Four teams use them every working day"], ["Order data pipeline", "Everything else reads from it"], ["Security and monitoring", "It finds the next problem"]], "intxt"); FMT["Savings", "A13"] = FMT["Savings", "B13"] = "head"

sheet("Commitment", [40, 15, 15, 15], "Commitment", "Does a discount pay? Type how many hours of the month your committed units are really used.")
put("Commitment", "A4", [["", "1 unit", "2 units", "4 units"]], "head")
put("Commitment", "A5", [["Price of one unit-hour", 3, "=B5", "=B5"], ["Discount", .3, "=B6", "=B6"], ["Hours in the month", 720, "=B7", "=B7"], ["Units committed", 1, 2, 4]])
for a, f in dict(B5="in2", C5="usd2", D5="usd2", B6="inpct", C6="pct", D6="pct", B7="in", C7="int", D7="int", B8="in", C8="in", D8="in").items(): FMT["Commitment", a] = f
u = B.hours("after"); share = [sum(min(x, k) for x in u) / (720 * k) for k in (1, 2, 4)]
put("Commitment", "A9", [["Share of committed hours in use", *[round(s, 4) for s in share]]], [None] + ["inpct1"] * 3)
put("Commitment", "A10", [["Break-even: share you need"] + [f"=1-{c}6" for c in "BCD"], ["You pay for the commitment, month"] + [f"={c}8*{c}7*{c}5*(1-{c}6)" for c in "BCD"], ["The same use without it, month"] + [f"={c}8*{c}7*{c}9*{c}5" for c in "BCD"]])
for c in "BCD": FMT["Commitment", f"{c}10"] = "pct"; FMT["Commitment", f"{c}11"] = FMT["Commitment", f"{c}12"] = "usd"
put("Commitment", "A13", [["Saved in a year"] + [f"=({c}12-{c}11)*12" for c in "BCD"]], "tot")
put("Commitment", "A14", [["Decision"] + [f"=IF({c}9>{c}10,\"It pays\",\"Do not commit\")" for c in "BCD"]])

M12 = ["2026-12"] + [f"2027-{i:02d}" for i in range(1, 12)]
sheet("Budget", [34] + [12] * 13, "Budget for 12 months", "Change the blue cells: growth, prices and the reserve. It starts from the bill of November 2026, after the cuts of session 4.")
put("Budget", "A3", [["Growth of orders, each month", .03], ["Growth of storage, each month", .04], ["Reserve", .05]], [None, "inpct"])
put("Budget", "A6", [["", *M12, "Year"]], "head")
g = lambda f0, f: [f0] + [f.format(p=name(1 + k), c=name(2 + k)) for k in range(1, 12)]
put("Budget", "A7", [["Orders", *g("=70000*(1+$B$3)", "={p}7*(1+$B$3)"), "=SUM(B7:M7)"]], [None] + ["int"] * 13)
put("Budget", "A8", [["Fixed: machines, network, support", *g(13172, "={p}8"), "=SUM(B8:M8)"], ["AI models, follow the orders", *[f"={name(2+k)}7*2422/70000" for k in range(12)], "=SUM(B9:M9)"], ["Storage", *g("=1795*(1+$B$4)", "={p}10*(1+$B$4)"), "=SUM(B10:M10)"], ["Commitment, 1 unit", *[-648] * 12, "=SUM(B11:M11)"]], [None] + ["usd"] * 13)
W["Budget"]["B8"] = 12252; FMT["Budget", "B8"] = "in"
for k in range(12): FMT["Budget", f"{name(2+k)}11"] = "in"
put("Budget", "A12", [["Reserve", *[f"=SUM({name(2+k)}8:{name(2+k)}11)*$B$5" for k in range(12)], "=SUM(B12:M12)"]], [None] + ["usd"] * 13)
put("Budget", "A13", [["Budget", *[f"=SUM({name(2+k)}8:{name(2+k)}12)" for k in range(12)], "=SUM(B13:M13)"]], "tot")
put("Budget", "A14", [["Cost for each order", *[f"={name(2+k)}13/{name(2+k)}7" for k in range(12)], "=N13/N7"]], [None] + ["usd3"] * 13)
put("Budget", "A15", [["Real cost, fill in each month"] + [""] * 12 + ["=SUM(B15:M15)"]], [None] + ["in"] * 12 + ["usd"])
put("Budget", "A16", [["Difference", *[f"=IF({name(2+k)}15=\"\",\"\",{name(2+k)}15-{name(2+k)}13)" for k in range(12)]]], [None] + ["usd"] * 12)
W["Budget"]["B15"] = ""

def rounder(*a): return round(a[0] + 1e-9, a[1])
_c = calc
def calc(sh, f):
    m = re.fullmatch(r"ROUND\((.*),2\)", f)
    return rounder(_c(sh, m[1]), 2) if m else _c(sh, f)

if __name__ == "__main__":
    import xlsxwriter
    wb = xlsxwriter.Workbook(os.path.join(B.R, "starter", "finops-workbook.xlsx")); base = {"font_name": "Arial", "font_size": 10, "valign": "vcenter"}
    blue = {"bg_color": "#EDF8FD", "border": 1, "border_color": "#A9DDF3"}
    S = dict(title={"bold": 1, "font_size": 15, "font_color": "#14532D"}, note={"font_color": "#47594E"}, head={"bold": 1, "bg_color": "#CDE8D6", "bottom": 2, "bottom_color": "#166534"}, tot={"bold": 1, "top": 1, "num_format": "$#,##0"}, totpct={"bold": 1, "top": 1, "num_format": "0%"}, totn={"bold": 1, "top": 1, "num_format": "0.0"},
             usd={"num_format": "$#,##0"}, usd2={"num_format": "$#,##0.00"}, usd3={"num_format": "$0.000"}, usd5={"num_format": "$0.00000"}, p4={"num_format": "0.0000##"}, int={"num_format": "#,##0"}, pct={"num_format": "0%"}, n1={"num_format": "0.0"},
             headr={"bold": 1, "bg_color": "#CDE8D6", "bottom": 2, "bottom_color": "#166534", "align": "right"}, text={"num_format": "@"}, intxt={**blue, "num_format": "@"}, **{"in": {**blue, "num_format": "#,##0"}, "in1": {**blue, "num_format": "0.0"}, "in2": {**blue, "num_format": "$0.00"}, "inpct": {**blue, "num_format": "0%"}, "inpct1": {**blue, "num_format": "0.0%"}})
    F = {k: wb.add_format({**base, **v}) for k, v in S.items()}; F[None] = wb.add_format(base); wrap = wb.add_format({**base, "text_wrap": 1})
    for sh in ORDER:
        ws = wb.add_worksheet(sh); ws.hide_gridlines(2)
        for i, w in enumerate(WIDTH[sh]): ws.set_column(i, i, w)
        for a, v in W[sh].items():
            f = F[FMT.get((sh, a))] if not (sh == "Read me" and int(a[1:]) > 3) else wrap
            if FMT.get((sh, a)) == "head":
                m = re.match(r"([A-Z]+)(\d+)", a); below = val(sh, f"{m[1]}{int(m[2]) + 1}")
                if isinstance(below, (int, float)) and below != "": f = F["headr"]
            if isinstance(v, str) and v.startswith("="): ws.write_formula(a, v, f, val(sh, a))
            elif v == "": ws.write_blank(a, None, f)
            else: ws.write(a, v, f)
        if sh not in ("Read me",): ws.freeze_panes({"Budget": 6}.get(sh, 4), 1 if sh in ("Budget", "Bill map") else 0)
        ws.set_landscape(); ws.fit_to_pages(1, 0)
    wb.close(); print("wrote finops-workbook.xlsx,", LAST - 4, "bill lines")
