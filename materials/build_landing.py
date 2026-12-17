#!/usr/bin/env python3
"""Write index.html for learn-finops-with-phoebe. Internal build script.

The knowledge-map data is serialised with json.dumps (never string interpolation).
Usage: python3 materials/build_landing.py
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
G, Y, O, R = "#34D399", "#FBBF24", "#FB923C", "#F87171"

from pagelib import S
META = {
 "a1": ("🧾", G, "Turn hundreds of lines into one page, and find out why the bill really grew.", ["What was bought", "What it was for", "Three causes"], None),
 "a2": ("🏷️", G, "Give every line an owner, and split the shared costs by a rule that people accept.", ["Tags", "Shared costs", "Showback"], None),
 "a3": ("💬", Y, "Work out the cost of one answer. Then add what a wrong answer costs.", ["One report", "One answer", "A wrong answer"], None),
 "a4": ("✂️", Y, "Stop paying for what helps nobody, and keep six promises to the people who depend on you.", ["Left on", "Promises", "What comes first"], "the main exercise"),
 "a5": ("🤝", O, "A discount for a promise of one year. See when it pays, and when it costs more.", ["The promise", "Break-even", "After the cuts"], None),
 "a6": ("📈", O, "Plan twelve months, notice a fault in one day, and present it in five minutes.", ["The forecast", "Alerts", "The pitch"], "final demo"),
}
def rows(t):
    return [(S[c][0], META[c][0], S[c][1], META[c][1], META[c][2], META[c][3], META[c][4]) for c in S if c[0] == t]
LEADER, BUILDER = rows("a"), []
SHORT = {"a1": "The bill", "a2": "Who spends", "a3": "One answer", "a4": "Cut waste", "a5": "Commit?", "a6": "The budget"}


def cards(rows, track):
    out = []
    for i, (f, icon, title, diff, blurb, _c, pill) in enumerate(rows):
        n = i + 1
        cnum = f"Session {n}"
        meta = f'\n        <span class="meta"><span class="pill amber">{html.escape(pill)}</span></span>' if pill else ""
        out.append(f'''      <a class="course-card" href="courses/{f}" style="--diff:{diff}">
        <span class="cicon">{icon}</span>
        <span class="cnum">{cnum}</span>
        <h3>{html.escape(title)}</h3>
        <p>{html.escape(blurb)}</p>{meta}
      </a>''')
    return "\n".join(out)


def mindmap():
    sessions = []
    for rows in (LEADER, BUILDER):
        for f, _i, _t, diff, _b, concepts, _p in rows:
            key = f.split("-")[0]
            sessions.append({"label": SHORT[key], "href": "courses/" + f, "color": diff,
                             "concepts": [{"label": c, "href": "courses/" + f} for c in concepts]})
    return {"title": "FinOps for\nLeaders", "centerColor": "#14532D", "sessions": sessions}


def path(label, steps, note):
    parts = []
    for i, (code, f) in enumerate(steps):
        if i:
            parts.append('        <span class="parr">→</span>')
        parts.append(f'        <a class="pstep" href="courses/{f}">{code}</a>')
    return (f'      <div class="path"><b>{label}</b>\n' + "\n".join(parts) +
            f'\n        <span style="font-size:.82rem;color:var(--muted)">{note}</span>\n      </div>')


def main():
    donor_style = open(os.path.join(HERE, "landing-style.css")).read()
    L = {r[0].split("-")[0]: r[0] for r in LEADER}
    paths = "\n".join([
        path("🌱 The bill is new to me", [(f"S{i}", L[f"a{i}"]) for i in range(1, 7)], "in order, one or two a week"),
        path("✂️ I must cut costs now", [("S1", L["a1"]), ("S4", L["a4"]), ("S5", L["a5"])], "waste first, discounts second"),
        path("🤖 My problem is the AI bill", [("S1", L["a1"]), ("S3", L["a3"]), ("S4", L["a4"]), ("S6", L["a6"])], "the cost of one answer, then the budget"),
    ])
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="Six hands-on sessions for leaders: read the cloud and AI bill, give it owners, find the cost of one answer, cut waste, decide on discounts, and own the budget. Free, by Phoebe Fu.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="Learn FinOps for Data &amp; AI Leaders with Phoebe">
<meta property="og:description" content="Read the cloud and AI bill, cut the waste, and own the budget. Six hands-on sessions for leaders.">
<meta property="og:url" content="https://phoebefu6.github.io/learn-finops-with-phoebe/">
<meta property="og:image" content="https://phoebefu6.github.io/learn-finops-with-phoebe/assets/og-cover.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Learn FinOps for Data &amp; AI Leaders with Phoebe">
<meta name="twitter:description" content="Read the cloud and AI bill, cut the waste, and own the budget. Six hands-on sessions for leaders.">
<meta name="twitter:image" content="https://phoebefu6.github.io/learn-finops-with-phoebe/assets/og-cover.png">
<!-- social:end -->
<title>Learn FinOps for Data &amp; AI Leaders with Phoebe</title>
<link rel="stylesheet" href="assets/style.css?v=1">
<style>
{donor_style}</style>
</head>
<body>

<header class="masthead">
  <div class="wrap">
    <div class="eyebrow">Learn with Phoebe · Leadership</div>
    <h1>FinOps for <span class="accent">Data &amp; AI Leaders</span></h1>
    <p class="sub">For leaders who answer for a cloud and AI budget. The bill goes up, finance asks why, and nobody can say. Learn to read it, give every cost an owner, cut the waste without hurting anybody, and present a budget that finance accepts. No code, and no cloud account.</p>
    <div class="stats-row">
      <div class="stat"><b data-count="6">6</b><span>sessions</span></div>
      <div class="stat"><b data-count="972">972</b><span>plans to lower one bill</span></div>
      <div class="stat"><b data-count="144">144</b><span>of them keep every promise</span></div>
      <div class="stat"><b data-count="45">45</b><span>min per session</span></div>
    </div>
  </div>
</header>

<main class="wrap">

  <section class="section">
    <div class="paths" style="margin-top:0">
      <h2>The six sessions 🧾</h2>
      <p class="plede">Each session ends with one page for your own team. The worked example is a meal-kit company whose bill doubled in six months.</p>
    </div>

    <div class="course-grid">
{cards(LEADER, "")}
    </div>

    <div class="diff-legend">
      <span><i style="background:#34D399"></i>start here</span>
      <span><i style="background:#FBBF24"></i>building</span>
      <span><i style="background:#FB923C"></i>decisions for a year</span>
    </div>
  </section>

  <section class="section">
    <div class="paths">
      <h2>Choose your path 🗺️</h2>
      <p class="plede">Bring one month of your own bill. If you have none, use the one in the workbook.</p>
{paths}
    </div>
  </section>

  <section class="section">
    <div class="paths" style="margin-top:0">
      <h2>Your passport 🎫</h2>
      <p class="plede">Clear all three quiz questions in a session and it gets stamped. Six stamps, and they live in this browser only.</p>
    </div>
    <div class="pp-strip"></div>
  </section>

  <section class="section">
    <div class="paths" style="margin-top:0">
      <h2>What is real here 🧾</h2>
      <p class="plede">The company is made up, and the AI prices are real. Here is which is which.</p>
    </div>
    <table class="clean">
      <tr><th>What you will see</th><th>Status</th></tr>
      <tr><td>Pellow Kitchens, its bill and its test results</td><td>Constructed for teaching, and labelled on the pages</td></tr>
      <tr><td>The workbook with the bill and your templates</td><td>Yours to keep and change. <a href="starter/finops-workbook.xlsx" download>Download the workbook</a>, or <a href="starter/bill.csv" download>the bill as a CSV file</a></td></tr>
      <tr><td>Results of the exercises</td><td>Calculated in your browser, and matched by a separate program. They show how the method works, and they do not predict your savings</td></tr>
      <tr><td>AI prices, rules and quotes</td><td>Read at the original source in December 2026. Prices and rules change, so check them again before you decide</td></tr>
    </table>
  </section>

  <section class="section mm-section">
    <h2>The knowledge map 🧠</h2>
    <p class="mm-lede">All six sessions at a glance - hover a session to spotlight its concepts, click any node to jump in.</p>
    <div class="mm-wrap"><div id="mindmap"></div></div>
  </section>

  <footer class="pagefoot">
    <span>learn-finops-with-phoebe · by Phoebe Fu &nbsp;·&nbsp; 📚 <a href="https://phoebefu6.github.io/learn-with-phoebe/">Learn with Phoebe ↗</a></span>
    <span>Next: <a href="https://phoebefu6.github.io/learn-business-cases-roi-with-phoebe/">Business Cases &amp; ROI ↗</a></span>
  </footer>

</main>

<script>
window.MINDMAP_DATA = {json.dumps(mindmap(), indent=2, ensure_ascii=False)};
</script>
<script src="assets/mindmap.js?v=1"></script>
<script src="assets/app.js?v=1"></script>
</body>
</html>
'''
    with open(os.path.join(HERE, "..", "index.html"), "w") as f:
        f.write(page)
    print("wrote index.html")


if __name__ == "__main__":
    main()
