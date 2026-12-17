/* The Doubled Bill: Pellow Kitchens (constructed). Four exercises on one bill.
   FIN.cut, split, unit and commit are pure; materials/compare_bill.py checks them against materials/bill_model.py. */
(function (root) {
  "use strict";
  var D = root.PELLOW_BILL || (typeof PELLOW_BILL !== "undefined" ? PELLOW_BILL : null); if (!D) return;
  var P = { large: [4, 20], medium: [2, 10], small: [.1, .5] }, RIGHT = { large: 96, medium: 94, small: 84, routed: 93 }, LABEL = { large: 97, medium: 96, small: 93 };
  var HELP = 240000, REV = 400000, GB = .023, USE = { Operations: 45, Marketing: 30, "Customer care": 10, Data: 15 };
  function r2(x) { return Math.round((x + 1e-9) * 100) / 100; }
  function sum(a) { return a.reduce(function (x, y) { return x + y; }, 0); }
  function ai(m, i, o) { return (i * P[m][0] + o * P[m][1]) / 1e6; }
  function lineCost(l) { return r2(l.qty[5] * l.price); }
  function helpCost(h) { return r2(HELP * (h === "routed" ? ai("small", 3500, 300) + .3 * ai("large", 3500, 300) : ai(h, 3500, 300))); }
  function labelCost(t) { return r2(REV * ai(t, 800, 60) * (t === "large" ? 1 : .5)); }
  var EFF = { idle: { off: 1, sunday: 1 }, morning: { half: 1, repair: 5 }, refresh: { four: .5, daily: .5 }, storage: { move: 2, "delete": 1 }, help: { medium: 2, small: 2, routed: 8 }, tags: { medium: 2, small: 2 } };
  function cut(c) {
    var b = {}; D.lines.forEach(function (l) { b[l.id] = lineCost(l); });
    if (c.idle !== "on") { b.test = 2 * 12 * 22 * 3; b.exp7 = 0; b.notebook = (12 * 22 + (c.idle === "sunday" ? 24 : 0)) * 2.5; }
    var m = { keep: [8, 1.5], half: [4, 3], repair: [8, .6] }[c.morning]; b.morning = m[0] * m[1] * 30 * 3;
    b.refresh = { hourly: 24, four: 4, daily: 1 }[c.refresh] * 30 * 3;
    if (c.storage === "move") { b.copies = 45000 * .0125; b.logs = 25000 * .0125; }
    if (c.storage === "delete") { b.copies = 0; b.logs = 25000 / 4 * GB; }
    b.help = helpCost(c.help); b.review = labelCost(c.tags);
    var ls = {}; Object.keys(b).forEach(function (k) { ls[k] = r2(b[k]); });
    return { bill: r2(sum(Object.keys(b).map(function (k) { return b[k]; }))), lines: ls, effort: sum(Object.keys(c).map(function (k) { return EFF[k][c[k]] || 0; })),
      kept: { morning: 5 + m[1] <= 7.5, midday: c.refresh !== "daily", answers: RIGHT[c.help] >= 92, labels: LABEL[c.tags] >= 90, logs: c.storage !== "delete", forecast: c.idle !== "off" } };
  }
  function split(s) {
    var dir = {}, none = 0, shared = 0, o = {}; D.teams.forEach(function (t) { dir[t] = 0; });
    D.lines.forEach(function (l) {
      var v = lineCost(l), seen = l.tag || s.tag === "all" || (s.tag === "two" && (l.id === "test" || l.id === "refresh"));
      if (l.team === "Shared") shared += v; else if (seen) dir[l.team] += v; else none += v;
    });
    var all = sum(D.teams.map(function (t) { return dir[t]; }));
    D.teams.forEach(function (t) { var w = { central: 0, equal: 1 / D.teams.length, direct: dir[t] / all, use: USE[t] / 100 }[s.how]; o[t] = [r2(dir[t]), r2(shared * w)]; });
    return { teams: o, none: r2(none), central: s.how === "central" ? r2(shared) : 0 };
  }
  function unit(u) {
    var c = helpCost(u.help), wrong = HELP * (100 - RIGHT[u.help]) / 100, calls = wrong / 10;
    return { bill: c, each: +(c / HELP).toFixed(6), right: +(c / (HELP - wrong)).toFixed(6), calls: Math.round(calls), callcost: r2(calls * u.call), all: r2(c + calls * u.call) };
  }
  function hours(cuts) {
    var a = []; for (var d = 0; d < 30; d++) for (var h = 0; h < 24; h++) {
      var wd = d % 7 < 5, u = 1; if (wd && h >= 8 && h < 18) u += 4; if (wd && h >= 9 && h < 17) u += 2;
      if (cuts === "before") { u += 3; if (h === 5) u += 8; if (h === 6) u += 4; }
      else { if (wd && h >= 8 && h < 20) u += 2; if (h % 4 === 2 && h >= 6 && h <= 18) u += 1; if (h === 5) u += 4.8; }
      a.push(u);
    } return a;
  }
  function commit(c) {
    var o = {}; [["low", .6], ["normal", 1], ["high", 1.5]].forEach(function (x) {
      var u = hours(c.cuts).map(function (v) { return v * x[1]; }), L = c.level;
      o[x[0]] = { without: r2(sum(u) * 36), year: r2((720 * L * 2.1 + sum(u.map(function (v) { return Math.max(0, v - L); })) * 3) * 12), used: L ? Math.round(1000 * sum(u.map(function (v) { return Math.min(v, L); })) / (L * 720)) / 10 : null };
    }); return o;
  }
  root.FIN = { cut: cut, split: split, unit: unit, commit: commit, hours: hours };
  if (typeof document === "undefined") return;
  var mount = document.getElementById("fin-bench"); if (!mount) return;
  var mode = mount.getAttribute("data-mode") || "cuts", total = cut({ idle: "on", morning: "keep", refresh: "hourly", storage: "keep", help: "large", tags: "large" }).bill;
  var MODES = {
    split: { title: "The Doubled Bill: who spends what?", intro: "One month, $29,046. Choose how much is tagged, and how the shared costs are split. A tag is a label that says who owns a thing.", c: { tag: "now", how: "central" }, draw: drawSplit, rows: [
      ["tag", "Tags on the bill", "Five things have no owner today", [["now", "As today"], ["two", "Tag the two largest"], ["all", "Tag all five"]]],
      ["how", "Shared costs, $8,100", "Pipelines, dashboards, network, security, support", [["central", "Keep in one place"], ["equal", "Equal parts"], ["direct", "By own cost"], ["use", "By use"]]]] },
    unit: { title: "The Doubled Bill: what does one answer cost?", intro: "240,000 customer questions in a month. Choose the model, and what one phone call costs the company.", c: { help: "large", call: 4 }, draw: drawUnit, rows: [
      ["help", "Who answers?", "\"Small first\" sends 30 of 100 questions on to the large model", [["large", "Large model"], ["medium", "Medium model"], ["small", "Small model"], ["routed", "Small first"]]],
      ["call", "One phone call costs", "One wrong answer in ten becomes a call", [[3, "$3"], [4, "$4"], [6, "$6"]]]] },
    cuts: { title: "The Doubled Bill: cut waste first", intro: "The bill was $14,286 in June. It is $29,046 in November. Make it smaller, and keep all six promises.", c: { idle: "on", morning: "keep", refresh: "hourly", storage: "keep", help: "large", tags: "large" }, draw: drawCuts, rows: [
      ["idle", "Machines outside working hours", "Test warehouse, forecast machine, and the machine of an old trial", [["on", "Leave them on"], ["off", "Stop nights and weekends"], ["sunday", "Stop, but not Sunday night"]]],
      ["morning", "Morning stock report", "Starts at 05:00 on a large machine", [["keep", "Keep"], ["half", "Half the machine"], ["repair", "Repair the slow query"]]],
      ["refresh", "Stock dashboard refresh", "24 times a day today", [["hourly", "Every hour"], ["four", "4 times a day"], ["daily", "Once a day"]]],
      ["storage", "Old copies and audit logs", "70,000 GB that people rarely open", [["keep", "Keep as is"], ["move", "Move to cheaper storage"], ["delete", "Delete after 3 months"]]],
      ["help", "Help assistant", "240,000 answers a month", [["large", "Large model"], ["medium", "Medium"], ["small", "Small"], ["routed", "Small first, then large"]]],
      ["tags", "Review labels", "400,000 reviews a month", [["large", "Large, at once"], ["medium", "Medium, overnight"], ["small", "Small, overnight"]]]] },
    commit: { title: "The Doubled Bill: commit, or stay flexible?", intro: "A commitment is a promise to pay for a number of computing units in every hour of one year. The price is 30% lower. You pay for them even when nobody uses them.", c: { level: 4, cuts: "before" }, draw: drawCommit, rows: [
      ["level", "Units committed in every hour", "$2.10 for each unit, and not $3.00", [[0, "None"], [1, "1"], [2, "2"], [4, "4"]]],
      ["cuts", "The cuts of session 4", "They stop machines at night", [["before", "Not done"], ["after", "Done"]]]] }
  };
  var M = MODES[mode], c = {}; Object.keys(M.c).forEach(function (k) { c[k] = M.c[k]; });
  function el(t, k, x) { var e = document.createElement(t); if (k) e.className = k; if (x != null) e.textContent = x; return e; }
  function usd(n, d) { var s = Math.abs(n).toFixed(d || 0).split("."); s[0] = s[0].replace(/\B(?=(\d{3})+$)/g, ","); return (n < 0 ? "-$" : "$") + s.join("."); }
  function num(n) { return String(n).replace(/\B(?=(\d{3})+$)/g, ","); }
  function row(R) {
    var d = el("div", "fin-need"), h = el("div", "fin-nh"), o = el("div", "fin-opts"); h.appendChild(el("b", null, R[1])); h.appendChild(el("span", null, R[2])); d.appendChild(h);
    R[3].forEach(function (x) {
      var on = c[R[0]] === x[0], b = el("button", "fin-chip" + (on ? " is-on" : ""), x[1]); b.type = "button"; b.setAttribute("aria-pressed", on ? "true" : "false"); b.setAttribute("data-k", R[0] + x[0]);
      b.onclick = function () { c[R[0]] = x[0]; draw(R[0] + x[0]); }; o.appendChild(b);
    }); d.appendChild(o); return d;
  }
  function verdict(k, t) { var v = el("div", "fin-verdict is-" + k, t); v.setAttribute("role", "status"); mount.appendChild(v); }
  function metrics(a) {
    var m = el("div", "fin-metrics"); a.forEach(function (x) { var b = el("div", "fin-metric" + (x[3] ? " is-over" : "")); b.appendChild(el("span", "fin-mlabel", x[0])); b.appendChild(el("span", "fin-mvalue", x[1])); b.appendChild(el("span", "fin-munit", x[2])); m.appendChild(b); }); mount.appendChild(m);
  }
  /* rows: [name, [[value, class], ...], text at the end]; mark: optional {at, text} */
  function bars(title, rows, max, mark, legend) {
    mount.appendChild(el("p", "fin-sub", title)); var g = el("div", "fin-bars");
    rows.forEach(function (r) {
      var l = el("div", "fin-bar"), t = el("div", "fin-track"); l.appendChild(el("span", "fin-bn", r[0]));
      r[1].forEach(function (p) { if (p[0] > 0) { var i = el("i", p[1]); i.style.width = (100 * p[0] / max).toFixed(2) + "%"; t.appendChild(i); } });
      if (mark) { var k = el("u"); k.style.left = (100 * mark.at / max).toFixed(2) + "%"; t.appendChild(k); }
      l.appendChild(t); l.appendChild(el("span", "fin-bv" + (r[3] ? " is-bad" : ""), r[2])); g.appendChild(l);
    }); mount.appendChild(g);
    if (legend) { var lg = el("div", "fin-legend"); legend.forEach(function (x) { var s = el("span"); s.appendChild(el(x[2] ? "u" : "i", x[0])); s.appendChild(document.createTextNode(x[1])); lg.appendChild(s); }); mount.appendChild(lg); }
  }
  function note(t) { mount.appendChild(el("p", "fin-attr", t)); }
  function drawSplit() {
    var r = split(c), T = D.teams, pc = Math.round(100 * r.none / total), top = T.slice().sort(function (a, b) { return sum(r.teams[b]) - sum(r.teams[a]); })[0];
    if (r.none) verdict("bad", usd(r.none) + " has no owner. That is " + pc + "% of the bill, and nobody will cut it.");
    else if (c.how === "central") verdict("ok", "Every line has an owner. The shared $8,100 sits in one place. No team sees it, so one person must look after it.");
    else verdict("good", "Every dollar has a place. The largest total is now " + top + " with " + usd(sum(r.teams[top])) + ". Try another split: does the order change?");
    metrics([["Bill of the month", usd(total), "the same in every design", 0], ["Without an owner", usd(r.none), pc + "% of the bill", r.none > 0], ["Largest total", top, usd(sum(r.teams[top])), 0]]);
    var rows = T.map(function (t) { return [t, [[r.teams[t][0], "f1"], [r.teams[t][1], "f2"]], usd(sum(r.teams[t]))]; });
    if (r.central) rows.push(["Shared, central", [[r.central, "f2"]], usd(r.central)]); if (r.none) rows.push(["No owner", [[r.none, "f4"]], usd(r.none), 1]);
    bars("What each team would see", rows, 13000, null, [["f1", "own cost"], ["f2", "part of the shared cost"], ["f4", "no owner"]]);
    note("Constructed bill, calculated in your browser. \"By use\" follows the share of dashboard queries: Operations 45%, Marketing 30%, Customer care 10%, Data 15%.");
  }
  var NM = { large: "Large model", medium: "Medium model", small: "Small model", routed: "Small first" };
  function drawUnit() {
    var r = unit(c), all = Object.keys(NM).map(function (h) { return [h, unit({ help: h, call: c.call })]; }), best = all.slice().sort(function (a, b) { return a[1].all - b[1].all; })[0], cents = function (x) { return (x * 100).toFixed(2) + " cents"; };
    if (RIGHT[c.help] < 92) verdict("bad", "The lowest bill, and the highest total. " + num(r.calls) + " extra calls cost " + usd(r.callcost) + ", and the bill is only " + usd(r.bill) + ".");
    else if (best[0] === c.help) verdict("good", "With calls at $" + c.call + ", this is the lowest total: " + usd(r.all) + " for bill and calls together.");
    else verdict("ok", "Bill and calls together: " + usd(r.all) + ". With calls at $" + c.call + ", \"" + NM[best[0]] + "\" is lower: " + usd(best[1].all) + ".");
    metrics([["Cost of one answer", cents(r.each), "bill divided by answers", 0], ["Cost of one right answer", cents(r.right), RIGHT[c.help] + " of 100 were right in the test", 0], ["Extra phone calls", num(r.calls), usd(r.callcost) + " in the month", r.calls > 2000], ["Bill and calls", usd(r.all), "the total for the company", 0]]);
    bars("Four ways to answer, with calls at $" + c.call, all.map(function (x) { return [NM[x[0]] + (x[0] === c.help ? " (yours)" : ""), [[x[1].bill, "f1"], [x[1].callcost, "f3"]], usd(x[1].all)]; }), 23500, null, [["f1", "AI bill"], ["f3", "phone calls after wrong answers"]]);
    note("The company, the test results and the calls are constructed. Prices for a million tokens, input and output: large $4 and $20, medium $2 and $10, small $0.10 and $0.50. More than one provider listed these prices on 17 December 2026. One answer: 3,500 tokens in, 300 out. No caching.");
  }
  var KEEP = [["morning", "Morning stock report by 07:30", { half: "ready at 08:00" }, "morning"], ["midday", "Buyers see today's stock at 14:00", { daily: "shows the numbers of 06:00" }, "refresh"], ["answers", "At least 92 of 100 help answers right", { small: "84 of 100" }, "help"], ["labels", "At least 90 of 100 labels right", {}, "tags"], ["logs", "Audit logs for 12 months", { "delete": "only 3 months left" }, "storage"], ["forecast", "Forecast ready on Monday morning", { off: "the machine was off on Sunday night" }, "idle"]];
  var SHOW = [["test", "Test warehouse"], ["help", "Help assistant"], ["bi", "Company dashboards"], ["ingest", "Order data pipeline"], ["refresh", "Dashboard refresh"], ["notebook", "Forecast machine"], ["review", "Review labels"], ["exp7", "Old trial machine"], ["morning", "Morning report"], ["copies", "Old copies"], ["logs", "Audit logs"]];
  function drawCuts() {
    var r = cut(c), base = cut(M.c), bad = KEEP.filter(function (k) { return !r.kept[k[0]]; }), saved = total - r.bill;
    if (bad.length) verdict("bad", (saved > 0 ? "You save " + usd(saved) + ", and " : "") + (bad.length === 1 ? "one promise is" : bad.length + " promises are") + " broken. " + bad.map(function (k) { return k[1] + ": " + k[2][c[k[3]]]; }).join(". ") + ".");
    else if (!saved) verdict("ok", "All six promises are kept, at twice the bill of June. Where do you start?");
    else if (r.bill === 15629) verdict("good", "All six promises are kept for " + usd(r.bill) + ". No other design that keeps them has a lower bill.");
    else verdict("ok", "You save " + usd(saved) + " a month, and all six promises are kept. Can you go lower?");
    metrics([["Bill of the month", usd(r.bill), "June was $14,286", r.bill > 25000], ["Saved", usd(saved), Math.round(100 * saved / total) + "% of the bill", 0], ["Work to do it", r.effort + (r.effort === 1 ? " day" : " days"), "of one person, once", 0], ["Cost for each order", usd(r.bill / 70000, 2), "June was $0.27", 0]]);
    mount.appendChild(el("p", "fin-sub", "Six promises to people")); var g = el("div", "fin-ps");
    KEEP.forEach(function (k) { var ok = r.kept[k[0]], b = el("div", "fin-p" + (ok ? "" : " is-broken")); b.appendChild(el("b", null, k[1])); b.appendChild(el("span", null, ok ? "kept" : "broken: " + k[2][c[k[3]]])); g.appendChild(b); }); mount.appendChild(g);
    var rows = SHOW.map(function (s) { var a = base.lines[s[0]], b = r.lines[s[0]]; return [s[1], [[b, "f1"], [a - b, "f0"]], usd(b)]; }), rest = total - sum(SHOW.map(function (s) { return base.lines[s[0]]; })); rows.push(["All other lines", [[rest, "f2"]], usd(rest)]);
    bars("The bill, line by line", rows, 5400, null, [["f1", "you pay"], ["f0", "you save"], ["f2", "not part of this exercise"]]);
    note("Constructed bill, calculated in your browser. Every month has 30 days. Days of work and test results are constructed. AI prices are those of session 3, and overnight batches cost half. Savings are for November, without a discount for commitments.");
  }
  function drawCommit() {
    var r = commit(c), n = r.normal, s = function (k) { return r[k].without - r[k].year; }, L = c.level;
    if (!L) verdict("ok", "No commitment. You pay the full price, and you can stop at any time. That is " + usd(n.year) + " for a normal year.");
    else if (s("normal") < 0) verdict("bad", "The discount costs money: " + usd(-s("normal")) + " more in a normal year. Only " + n.used + "% of the hours you paid for are used.");
    else if (s("low") < 0) verdict("ok", "A normal year saves " + usd(s("normal")) + ". If demand falls, you lose " + usd(-s("low")) + ".");
    else if (c.cuts === "before") verdict("ok", "It saves " + usd(s("normal")) + " in a normal year. But part of it pays for machines that nobody needs at night. Now set the cuts to \"Done\".");
    else verdict("good", "It saves " + usd(s("normal")) + " in a normal year, and it still saves " + usd(s("low")) + " if demand falls.");
    metrics([["Hours used", L ? n.used + "%" : "none bought", "you need more than 70%", L && n.used < 70], ["A normal year", usd(n.year), L ? "with the commitment" : "without a commitment", 0], ["Saved, normal year", usd(s("normal")), "against no commitment", s("normal") < 0], ["Saved, low year", usd(s("low")), "demand at 60%", s("low") < 0]]);
    mount.appendChild(el("p", "fin-sub", "One week, hour by hour: units in use")); var W = mount.clientWidth && mount.clientWidth < 560 ? 340 : 760, H = 170, u = hours(c.cuts).slice(0, 168), top = 16, y = function (v) { return 146 - v / top * 136; }, bw = (W - 30) / 168, t = "";
    u.forEach(function (v, i) { var a = Math.min(v, L), x = (28 + i * bw).toFixed(2), w = (bw + .05).toFixed(2); if (a) t += '<rect x="' + x + '" y="' + y(a).toFixed(1) + '" width="' + w + '" height="' + (146 - y(a)).toFixed(1) + '" fill="#166534"/>'; if (v > L) t += '<rect x="' + x + '" y="' + y(v).toFixed(1) + '" width="' + w + '" height="' + (y(L) - y(v)).toFixed(1) + '" fill="#A9DDF3"/>'; if (v < L) t += '<rect x="' + x + '" y="' + y(L).toFixed(1) + '" width="' + w + '" height="' + (y(v) - y(L)).toFixed(1) + '" fill="#FCA5A5"/>'; });
    if (L) t += '<path d="M28 ' + y(L) + " L" + (W - 2) + " " + y(L) + '" stroke="#14532D" stroke-width="2" stroke-dasharray="6 4"/>';
    ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].forEach(function (d, i) { t += '<text x="' + (28 + (i + .5) * 24 * bw).toFixed(1) + '" y="164" text-anchor="middle">' + d + "</text>"; }); [0, 8, 16].forEach(function (v) { t += '<text x="22" y="' + (y(v) + 4) + '" text-anchor="end">' + v + "</text>"; });
    var d = el("div", "fin-chart"); d.innerHTML = '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Computing units in use in each hour of one week, with a line at ' + L + ' committed units. ' + (L ? n.used + "% of the committed hours are used." : "") + '">' + t + "</svg>"; mount.appendChild(d);
    var lg = el("div", "fin-legend"); [["f1", "committed and used, $2.10"], ["f3", "above the commitment, $3.00"], ["f5", "paid, and nobody uses it"]].forEach(function (x) { var q = el("span"); q.appendChild(el("i", x[0])); q.appendChild(document.createTextNode(x[1])); lg.appendChild(q); }); mount.appendChild(lg);
    bars("The year, in three versions", [["low", "Demand at 60%"], ["normal", "As today"], ["high", "Demand at 150%"]].map(function (k) { return [k[1], [[r[k[0]].year, s(k[0]) < 0 ? "f4" : "f1"]], usd(r[k[0]].year) + (L ? (s(k[0]) < 0 ? ", loses " + usd(-s(k[0])) : ", saves " + usd(s(k[0]))) : ""), s(k[0]) < 0]; }), 245000);
    note("Constructed bill and prices, calculated in your browser for warehouse computing only. Unused units expire each hour. Real discounts, terms and rules differ by provider. \"Done\" means the cuts with the lowest bill in session 4.");
  }
  function draw(focus) {
    mount.textContent = ""; mount.className = "fin-panel"; mount.appendChild(el("p", "fin-title", M.title)); mount.appendChild(el("p", "fin-intro", M.intro)); M.rows.forEach(function (R) { mount.appendChild(row(R)); }); M.draw();
    if (focus) { var f = mount.querySelector('[data-k="' + focus + '"]'); if (f) f.focus({ preventScroll: true }); }
  }
  draw();
})(typeof window === "undefined" ? globalThis : window);
