"""Page builder for learn-finops-with-phoebe. Internal. Run: python3 materials/build.py [code ...]

A session is materials/src/<code>.py defining PAGE (a dict). This file owns all boilerplate, the figure
grammar and the checks, so session files carry content only.
"""
import html, os, re

SLUG = "learn-finops-with-phoebe"
BASE = f"https://phoebefu6.github.io/{SLUG}/"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
V = "1"
TRACK = {"a": ""}
S = {
 "a1": ("a1-read-the-bill.html", "Read the bill"),
 "a2": ("a2-who-spends-what.html", "Who spends what?"),
 "a3": ("a3-what-does-one-answer-cost.html", "What does one answer cost?"),
 "a4": ("a4-cut-waste-first.html", "Cut waste first"),
 "a5": ("a5-commit-or-stay-flexible.html", "Commit, or stay flexible?"),
 "a6": ("a6-own-the-budget.html", "Own the budget"),
}
LEVEL = {1: "🟢 Foundational", 2: "🟡 Intermediate", 3: "🟠 Advanced-practical", 4: "🔴 Advanced"}
INK, MUTED, FAINT, HAIR = "#14261C", "#47594E", "#BCD2C4", "#DCEAE1"
PRI, DEEP, MID, SOFT, TINT = "#166534", "#14532D", "#15803D", "#CDE8D6", "#F1FAF4"
MINT, MINTINK, MINT50 = "#A9DDF3", "#0B4A6B", "#EDF8FD"
FILL = {"white": "#FFFFFF", "tint": TINT, "soft": SOFT, "mint": MINT, "mint50": MINT50, "pri": PRI, "red": "#FEF2F2", "none": "none"}
# text class -> (css, px per character)
CLS = {"H": (f"font: 800 12px Inter, sans-serif; fill: {INK}", 7.4), "L": (f"font: 600 12px Inter, sans-serif; fill: {INK}", 6.9),
       "S": (f"font: 400 11px Inter, sans-serif; fill: {MUTED}", 6.1), "B": (f"font: 800 12px Inter, sans-serif; fill: {MINTINK}", 7.4),
       "V": (f"font: 800 18px Inter, sans-serif; fill: {DEEP}", 11), "A": (f"font: 700 11px Inter, sans-serif; fill: {DEEP}", 6.7),
       "R": ("font: 800 11px Inter, sans-serif; fill: #991B1B", 6.8), "N": (f"font: 400 12px Inter, sans-serif; fill: {MUTED}", 6.5),
       "W": ("font: 800 12px Inter, sans-serif; fill: #FFFFFF", 7.4), "I": (f"font: 400 11px Inter, sans-serif; fill: {INK}", 6.1)}


class Fit(Exception):
    pass


def width(t, cls):
    return sum(CLS[cls][1] * (1.22 if c.isupper() else .6 if c in " .,:;il1'|" else 1) for c in t)


def wrap(t, cls, w):
    out, cur = [], ""
    for word in t.split():
        nxt = (cur + " " + word).strip()
        if width(nxt, cls) <= w:
            cur = nxt
        else:
            if not cur or width(word, cls) > w:
                raise Fit(f"word too wide for {w}px: {word!r} in {t!r}")
            out.append(cur); cur = word
    return out + [cur]


# ---- figure primitives: each returns (shapes, texts) ----
def box(x, y, w, h, head="", lines=(), fill="white", hc="H", lc="S", rot=0.0, dash=False, rx=10, stroke=None, center=False):
    """Hand-drawn box with wrapped text inside. Raises Fit when text cannot fit: shorten it or grow the box."""
    if fill == "pri":
        hc, lc = "W", "W"
    if fill in ("mint", "soft") and lc == "S":
        lc = "I"
    st = f' stroke="{stroke}"' if stroke else (' stroke="#991B1B"' if fill == "red" else "")
    sh = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{FILL[fill]}"{st}' + (f' transform="rotate({rot} {x+w/2} {y+h/2})"' if rot else "") + (' stroke-dasharray="6 5"' if dash else "") + "/>"
    rows = []
    if head:
        rows += [(r, hc, 16) for r in wrap(head, hc, w - 22)]
    for ln in ([lines] if isinstance(lines, str) else lines):
        rows += [(r, lc, 15) for r in wrap(ln, lc, w - 22)]
    tot = sum(r[2] for r in rows)
    if tot > h - 10:
        raise Fit(f"box {w}x{h} needs {tot + 10}px height: {head!r} {lines!r}")
    cy, tx = y + (h - tot) / 2 + 11.5, []
    for t, c, dy in rows:
        tx.append(label(x + w / 2, round(cy, 1), t, c, "middle")[1] if center else label(x + 12, round(cy, 1), t, c)[1])
        cy += dy
    return sh, "".join(tx)


def label(x, y, t, cls="L", anchor="start"):
    wd = width(t, cls); lo = x - (wd if anchor == "end" else wd / 2 if anchor == "middle" else 0)
    if lo < 4 or lo + wd > 876:
        raise Fit(f"label leaves the 880 canvas ({lo:.0f} to {lo+wd:.0f}): {t!r}")
    a = "" if anchor == "start" else f' text-anchor="{anchor}"'
    return "", f'<text class="@{cls}" x="{x}" y="{y}"{a}>{html.escape(t, quote=False)}</text>\n        '


def arrow(x1, y1, x2, y2, dash=False, color=None):
    return f'<path d="M{x1} {y1} L{x2} {y2}" marker-end="url(#@Ar)"' + (' stroke-dasharray="6 5"' if dash else "") + (f' stroke="{color}"' if color else "") + "/>", ""


def path(d, arrow=False, dash=False, color=None, fill="none", w=None):
    return f'<path d="{d}" fill="{FILL.get(fill, fill)}"' + (' marker-end="url(#@Ar)"' if arrow else "") + (' stroke-dasharray="6 5"' if dash else "") + (f' stroke="{color}"' if color else "") + (f' stroke-width="{w}"' if w else "") + "/>", ""


def line(x1, y1, x2, y2, dash=False, color=None):
    return path(f"M{x1} {y1} L{x2} {y2}", dash=dash, color=color)


def dot(x, y, r=7, fill="pri"):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{FILL[fill]}"/>', ""


def bar(x, y, w, h, fill="soft"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{FILL[fill]}"/>', ""


# ---- drawn objects: use these to show the mechanism, not only boxes. x, y = top left; size noted ----
def _g(x, y, inner, sc=1.0):
    return f'<g transform="translate({x} {y}) scale({sc})">{inner}</g>', ""


def person(x, y, fill="tint", sc=1.0):
    """44 x 66: head and shoulders."""
    return _g(x, y, f'<circle cx="22" cy="14" r="12" fill="{FILL[fill]}"/><path d="M2 64 C2 40 12 32 22 32 C32 32 42 40 42 64 Z" fill="{FILL[fill]}"/>', sc)


def screen(x, y, w=150, h=96, fill="white"):
    """A browser window, title bar 18px tall: put labels from y+34 down."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{FILL[fill]}"/><path d="M{x} {y+18} L{x+w} {y+18}"/><circle cx="{x+11}" cy="{y+9}" r="2"/><circle cx="{x+20}" cy="{y+9}" r="2"/>', ""


def phone(x, y, w=64, h=108, fill="white"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="11" fill="{FILL[fill]}"/><path d="M{x+w/2-9} {y+h-9} L{x+w/2+9} {y+h-9}"/>', ""


def doc(x, y, w=70, h=88, fill="white", lines=4):
    """A page with a folded corner and scribbled lines."""
    ls = "".join(f'<path d="M{x+12} {y+30+i*13} L{x+w-12-(14 if i % 2 else 0)} {y+30+i*13}" stroke="{MUTED}" stroke-width="1.4"/>' for i in range(lines) if y + 30 + i * 13 < y + h - 8)
    return f'<path d="M{x} {y} L{x+w-16} {y} L{x+w} {y+16} L{x+w} {y+h} L{x} {y+h} Z" fill="{FILL[fill]}"/><path d="M{x+w-16} {y} L{x+w-16} {y+16} L{x+w} {y+16}"/>{ls}', ""


def bell(x, y, fill="mint", sc=1.0):
    """48 x 54."""
    return _g(x, y, f'<path d="M6 40 C12 34 10 22 12 16 C14 7 19 5 24 5 C29 5 34 7 36 16 C38 22 36 34 42 40 Z" fill="{FILL[fill]}"/><path d="M18 45 C20 51 28 51 30 45"/><path d="M24 5 L24 1"/>', sc)


def dial(x, y, fill="white", sc=1.0):
    """70 x 70: a knob with marked stops. The picture of a setting."""
    import math
    t = "".join(f'<path d="M{35+29*math.cos(a):.1f} {35+29*math.sin(a):.1f} L{35+34*math.cos(a):.1f} {35+34*math.sin(a):.1f}"/>' for a in (3.5, 4.1, 4.71, 5.3, 5.9))
    return _g(x, y, f'<circle cx="35" cy="35" r="23" fill="{FILL[fill]}"/>{t}<path d="M35 35 L47 19" stroke-width="3"/>', sc)


def socket(x, y, fill="white", sc=1.0):
    """130 x 60: a wall socket and a plug coming in. The picture of an add-on or an integration."""
    return _g(x, y, f'<rect x="1" y="4" width="46" height="52" rx="8" fill="{FILL[fill]}"/><path d="M30 22 L40 22 M30 38 L40 38" stroke-width="3"/><path d="M60 22 L72 22 M60 38 L72 38" stroke-width="3"/><path d="M72 14 L92 14 C100 14 102 22 102 30 C102 38 100 46 92 46 L72 46 Z" fill="{FILL[fill]}"/><path d="M102 30 C112 30 114 44 128 40"/>', sc)


def door(x, y, closed=True, fill="white", sc=1.0):
    """54 x 76: a closed or open door. Decline, access, or a stage gate."""
    leaf = f'<rect x="8" y="6" width="38" height="68" fill="{FILL[fill]}"/><circle cx="39" cy="42" r="2.5"/>' if closed else f'<rect x="8" y="6" width="38" height="68"/><path d="M8 6 L28 14 L28 82 L8 74 Z" fill="{FILL[fill]}"/>'
    return _g(x, y, leaf + '<path d="M0 74 L54 74"/>', sc)


def brick(x, y, w=80, h=40, fill="soft"):
    """A fixed, cemented block with bolts in its corners."""
    b = "".join(f'<circle cx="{x+a}" cy="{y+c}" r="2"/>' for a in (8, w - 8) for c in (8, h - 8))
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{FILL[fill]}"/>{b}', ""


def stack(x, y, w=80, h=70, fill="soft"):
    """A database drum."""
    r = 9
    return f'<path d="M{x} {y+r} L{x} {y+h-r} C{x} {y+h+3} {x+w} {y+h+3} {x+w} {y+h-r} L{x+w} {y+r} Z" fill="{FILL[fill]}"/><ellipse cx="{x+w/2}" cy="{y+r}" rx="{w/2}" ry="{r}" fill="#FFFFFF"/>', ""


def speech(x, y, w, h, text, fill="white", cls="I"):
    """A speech bubble with wrapped text; its tail points down-left."""
    sh = f'<path d="M{x+10} {y} L{x+w-10} {y} Q{x+w} {y} {x+w} {y+10} L{x+w} {y+h-10} Q{x+w} {y+h} {x+w-10} {y+h} L{x+38} {y+h} L{x+20} {y+h+14} L{x+22} {y+h} L{x+10} {y+h} Q{x} {y+h} {x} {y+h-10} L{x} {y+10} Q{x} {y} {x+10} {y} Z" fill="{FILL[fill]}"/>'
    return sh, box(x, y, w, h, "", [text], lc=cls)[1]


def fig(pid, H, aria, caption, items):
    """pid: page code + letter, unique (a2a). items: list of primitives. Canvas 880 x H."""
    sh = "\n          ".join(i[0] for i in items if i[0])
    tx = "".join(i[1] for i in items)
    ys = [float(m) for m in re.findall(r' y="([\d.]+)"[^>]*>', tx)] or [0]
    if max(ys) > H - 8:
        raise Fit(f"{pid}: text at y={max(ys)} needs H >= {max(ys)+8}")
    used = sorted(set(re.findall(r'class="@(\w)"', tx)))
    css = "\n          ".join(f".{pid}{c} {{ {CLS[c][0]}; }}" for c in used)
    body = f'''<figure class="zoomable">
      <svg viewBox="0 0 880 {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{html.escape(aria)}">
        <defs>
          <filter id="@Sk" x="-3%" y="-3%" width="106%" height="106%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="{sum(map(ord, pid)) % 60 + 3}" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.4" xChannelSelector="R" yChannelSelector="G"/></filter>
          <marker id="@Ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M1 1 L9 5 L1 9" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/></marker>
        </defs>
        <style>
          {css}
        </style>
        <g filter="url(#@Sk)" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          {sh}
        </g>
        {tx.rstrip()}
      </svg>
      <figcaption>🔍 Click to zoom - {caption}</figcaption>
    </figure>'''
    return body.replace("@", pid)


def table(head, rows):
    return ('<table class="clean">\n          <thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead>\n          <tbody>\n"
            + "\n".join("            <tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "\n          </tbody>\n        </table>")


def card(mode, title, mins, body, opened=False):
    return f'''    <details class="card"{" open" if opened else ""}>
      <summary><span class="mode {mode}">{"Live" if mode == "live" else "Self-study"}</span>{title}<span class="mini">{mins} min</span><span class="caret">▶</span></summary>
      <div class="body">
        {body}
      </div>
    </details>'''


def story(t):
    return f'''    <div class="callout example">
      <span class="ex-pill">Real world</span>
      <p>{t}</p>
    </div>'''


def prompt(lbl, text, kind="good"):
    return f'<div class="prompt-box {kind}"><span class="label">{lbl}</span>{html.escape(text.strip(chr(10)), quote=False)}</div>'


def render(code, P):
    f, title = S[code]; tr, n = code[0], int(code[1:]); T = TRACK[tr]
    crumb = f"Session {n} of 6"
    keys = list(S); i = keys.index(code)
    prev = keys[i - 1] if n > 1 else None; nxt = keys[i + 1] if i + 1 < len(keys) else None
    desc = html.escape(P["desc"])
    soc = f'''<!-- social:start -->
<meta name="description" content="{crumb}. {desc}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="{title} - learn finops with phoebe">
<meta property="og:description" content="{crumb}. {desc}">
<meta property="og:url" content="{BASE}courses/{f}">
<meta property="og:image" content="{BASE}assets/og-cover.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title} - learn finops with phoebe">
<meta name="twitter:description" content="{crumb}. {desc}">
<meta name="twitter:image" content="{BASE}assets/og-cover.png">
<!-- social:end -->'''
    parts, first = [], True
    for k, p in enumerate(P["parts"], 1):
        cards = []
        for c in p["cards"]:
            cards.append(card(*c, opened=first)); first = False
        parts.append(f'''  <section class="section" id="part-{k}">
    <div class="section-kicker">
      <span class="klabel">Part {k} · covers {p["covers"]}</span>
      <h2>{p["h2"]}</h2>
      <span class="tag concept">{p["mins"]} min live</span>
    </div>
    <p class="lede">{p["lede"]}</p>

    {p["fig"]}

{chr(10).join(cards)}

{story(p["story"]) if p.get("story") else ""}
  </section>''')
    d = P["demo"]
    steps = "\n".join(f'''      <div class="step">
        <p>{s[0]}</p>{chr(10) + "        " + prompt(s[1], s[2]) if len(s) > 1 else ""}
      </div>''' for s in d["steps"])
    quiz = "\n\n".join(f'''    <div class="quiz-q" data-answer="{q["a"]}">
      <p class="qtext">{j} · {q["q"]}</p>
''' + "\n".join(f'      <button class="qopt" type="button">{"ABCD"[m]} · {o}</button>' for m, o in enumerate(q["o"])) + f'''
      <p class="qwhy">{q["why"]}</p>
    </div>''' for j, q in enumerate(P["quiz"], 1))
    cov = "\n".join(f'      <div class="covered-row"><span class="status pill {"solid" if c[0] else "light"}">{"✓" if c[0] else "◐"}</span><span class="name">{c[1]}</span><span class="note">{c[2]}</span></div>' for c in P["sources"])
    ch = "\n".join(f'      <div class="cheat-item"><b>{b}</b><span>{s}</span></div>' for b, s in P["cheat"])
    left = f'<a href="{S[prev][0]}">← Prev: {S[prev][1]}</a>' if prev else '<a href="../index.html">← Course home</a>'
    if code == "a6":
        right = '<a href="../index.html">Course home</a>'
    else:
        right = f'<a href="{S[nxt][0]}">Next: {S[nxt][1]} →</a>'
    h1 = title.replace(P["accent"], f'<span class="accent">{P["accent"]}</span>', 1)
    assert "accent" in h1, "accent must be a substring of the title"
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
{soc}
<title>Session {n} · {title} - learn finops with phoebe</title>
<link rel="stylesheet" href="../assets/style.css?v={V}">
</head>
<body>

<div class="toolbar">
  <div class="wrap">
    <span class="crumb"><a href="../index.html">{SLUG}</a> / {crumb}</span>
    <button class="btn" id="toggle-all" type="button">Expand all</button>
    <button class="btn primary" id="zoom-toggle" type="button">Projector zoom: off</button>
  </div>
</div>

<header class="masthead">
  <div class="wrap">
    <div class="eyebrow">FinOps for Data &amp; AI Leaders · {crumb}</div>
    <h1>{h1}</h1>
    <p class="sub">{P["sub"]}</p>
    <div class="chip-row">
      <span class="chip level">{LEVEL[P["level"]]}</span>
      <span class="chip audience">{P["aud"][0]}</span>
      <span class="chip audience">{P["aud"][1]}</span>
      <span class="chip time">45 min</span>
    </div>
    <div class="agenda">
      <span class="a1" style="flex:1.6">0-3 · Welcome</span>
      <span class="a2" style="flex:4">3-18 · {P["agenda"][0]}</span>
      <span class="a3" style="flex:5">18-40 · Build-along: {P["agenda"][1]}</span>
      <span class="a4" style="flex:1.6">40-45 · Q&amp;A</span>
    </div>
  </div>
</header>

<main class="wrap">

  <section class="section" id="intro">
    <div class="section-kicker">
      <span class="klabel">Part 0</span>
      <h2>{P["intro_h2"]}</h2>
    </div>
    <p class="lede">{P["intro"]}</p>

    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = the full depth, after class</span>
      <span class="pill">🔍 Every diagram zooms</span>
    </div>

    <div class="callout win">
      <p><strong>★ What you walk out with.</strong> {P["win"]}</p>
    </div>
  </section>

{(chr(10)*2).join(parts)}

  <section class="section" id="demo-1">
    <div class="section-kicker">
      <span class="klabel">Build-along</span>
      <h2>{d["h2"]}</h2>
      <span class="tag demo">★ 22 min · everyone builds</span>
    </div>
    <p class="lede">{d["lede"]}</p>

    {d["fig"]}

{d.get("widget", "")}
    <div class="steps">
{steps}
    </div>

    {prompt(d["bad"][0], d["bad"][1], "bad") if d.get("bad") else ""}
  </section>

  <section class="section" id="exercise">
    <div class="section-kicker">
      <span class="klabel">Homework</span>
      <h2>{P["home_h2"]}</h2>
      <span class="tag exercise">{P.get("home_min", 30)} min</span>
    </div>
    <ol>
{chr(10).join("      <li>" + x + "</li>" for x in P["home"])}
    </ol>
  </section>

  <section class="section" id="quiz">
    <div class="section-kicker">
      <span class="klabel">Check yourself</span>
      <h2>Three questions</h2>
    </div>
    <p>Clear all three and session {n} gets stamped in your passport.</p>

{quiz}

    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    <div class="section-kicker">
      <span class="klabel">Sources covered</span>
      <h2>What this session teaches, and where it came from</h2>
    </div>
    <div class="covered">
{cov}
    </div>
    <p class="mono" style="margin-top:14px">Every fact on this page, and its verification tier, is recorded in the course's source map.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session {n} cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">
{ch}
    </div>
  </section>

  <div class="callout next">
    <span class="nx-pill">{"Next session" if code != "a6" else "Where next"}</span>
    <p>{P["next"]}</p>
  </div>

  <footer class="pagefoot">
    <span>{crumb} · {SLUG} · by Phoebe Fu &nbsp;·&nbsp; 📚 <a href="https://phoebefu6.github.io/learn-with-phoebe/">Learn with Phoebe ↗</a></span>
    <span>{left} &nbsp;·&nbsp; {right}</span>
  </footer>

</main>

{P.get("scripts", "")}<script src="../assets/app.js?v={V}"></script>
</body>
</html>
'''
    check(code, P, page)
    with open(os.path.join(ROOT, "courses", f), "w") as fh:
        fh.write(page)
    return f


def check(code, P, page):
    bad = []
    for ch in "—–✗✘✕❌×":
        if ch in page: bad.append(f"banned character {ch!r} near {page[max(0, page.index(ch)-40):page.index(ch)+20]!r}")
    for w in (r"lotter(y|ies)", r"\bthis course\b", r"\bthe course (teaches|covers)\b", r"\bbuilt with\b", r"\bbet(s|ting)?\b"):
        m = re.search(w, page, re.I)
        if m: bad.append(f"banned wording {m.group(0)!r}: {page[max(0, m.start()-50):m.end()+30]!r}")
    if len(P["parts"]) != 3: bad.append("needs exactly 3 parts")
    if page.count('<figure class="zoomable">') != 4: bad.append("needs 4 figures: one per part, one in the build-along")
    if len(P["quiz"]) != 3 or any(len(q["o"]) != 4 or q["a"] not in range(4) for q in P["quiz"]): bad.append("quiz: 3 questions, 4 options")
    if len({q["a"] for q in P["quiz"]}) < 2: bad.append("quiz: vary the correct letter")
    if len(P["home"]) != 4: bad.append("homework: 4 items")
    if len(P["cheat"]) != 6: bad.append("cheat sheet: 6 items")
    if len(re.findall(r"<g transform|<ellipse|Q\d|r=\"2\"", page)) < 2: bad.append("figures are boxes only: use at least two drawn objects (person, screen, phone, doc, bell, dial, socket, door, brick, stack, speech)")
    if not any(p.get("story") for p in P["parts"]): bad.append("at least one Real world story")
    for t in ("details", "section", "div", "table", "p", "ol", "ul", "figure", "svg"):
        o, c = len(re.findall(rf"<{t}[\s>]", page)), page.count(f"</{t}>")
        if o != c: bad.append(f"<{t}> opens {o}, closes {c}")
    ids = re.findall(r'\sid="([^"]+)"', page)
    if len(ids) != len(set(ids)): bad.append("duplicate ids (figure prefixes must be unique)")
    for fn in re.findall(r'href="(a\d+-[^"#]+)"', page):
        if fn not in {v[0] for v in S.values()}: bad.append(f"unknown session link {fn}")
    if bad:
        raise SystemExit(f"{code}: NOT WRITTEN\n  - " + "\n  - ".join(bad))
