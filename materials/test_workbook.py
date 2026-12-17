"""Compares the calculated cells of the workbook with bill_model.py."""
import bill_model as B, make_workbook as M
ok = lambda n, a, b, t=.6: (print("pass" if abs(a - b) <= t else "FAIL", n, round(a, 4), round(b, 4)), abs(a - b) <= t)[1]
v = M.val; r = []
for i in range(6): r.append(ok(f"total {B.MONTHS[i]}", v("Bill map", f"{'BCDEFG'[i]}12"), B.total(i), .01))
s = B.split(dict(tag="now", how="use")); r.append(ok("no owner", v("Bill map", "G15"), s["none"], .01)); r.append(ok("no owner, showback", v("Showback", "G11"), s["none"], .01))
for i, t in enumerate(B.TEAMS): r.append(ok(t, v("Showback", f"J{5+i}"), sum(s["teams"][t]), .02))
for c, h in zip("BCDE", ["large", "medium", "small", "routed"]): r.append(ok(h, v("Unit costs", f"{c}20"), B.unit(dict(help=h, call=4))["all"], .02))
for c, l in zip("BCD", [1, 2, 4]): x = B.commit(dict(level=l, cuts="after"))["normal"]; r.append(ok(f"commit {l}", v("Commitment", f"{c}13"), x["without"] - x["year"], 6))
p = B.cut(dict(idle="sunday", morning="repair", refresh="four", storage="move", help="medium", tags="small"))
r.append(ok("savings total", v("Savings", "B11"), B.total() - p["bill"], .01)); l = p["lines"]
r.append(ok("budget base: AI", 2422, l["help"] + l["review"], .01)); r.append(ok("budget base: storage", 1795, l["live"] + l["copies"] + l["logs"], .01)); r.append(ok("budget base: fixed", v("Budget", "B8"), p["bill"] - 2422 - 1795, .01))
print("plan", p["bill"], p["effort"], "budget year", round(v("Budget", "N13")), "first", round(v("Budget", "B13")), "last", round(v("Budget", "M13")), "each order", round(v("Budget", "B14"), 3), round(v("Budget", "M14"), 3), "payback", [round(v("Savings", f"D{q}"), 2) for q in range(5, 12)], "year net", v("Savings", "F11"))
print("all passed" if all(r) else "FAILED")
