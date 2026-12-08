"""Drawing helpers for the daily cards (stats grid, contribution graph, quote).

Pure functions: data in, SVG text out. update_profile.py fetches the data.
"""
import base64
import re
import textwrap
import urllib.request
from html import escape
from pathlib import Path

from themes import MONO, SANS

VENDOR = Path(__file__).resolve().parent.parent / "assets" / "vendor"


def fetch(url, name):
    """Download once into assets/vendor, then reuse the local copy."""
    VENDOR.mkdir(parents=True, exist_ok=True)
    path = VENDOR / name
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        path.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    return path.read_bytes()


def data_uri(raw, mime):
    return f"data:{mime};base64,{base64.b64encode(raw).decode()}"


def octicon(name, x, y, colour, size=16):
    raw = fetch(f"https://cdn.jsdelivr.net/npm/@primer/octicons@19/build/svg/{name}-16.svg", f"oct-{name}.svg").decode()
    inner = re.search(r"<svg[^>]*>(.*)</svg>", raw, re.S).group(1)
    return f'<g transform="translate({x} {y}) scale({size / 16})" fill="{colour}">{inner}</g>'


def card(t, W, H, title, body, gid, icon=None):
    """Rounded card with a soft diagonal gradient, like a little window."""
    tx = 26
    head = ""
    if icon:
        head = octicon(icon, 24, 24, t["gold"], 18)
        tx = 50
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["tint"]}"/>
  </linearGradient></defs>
  <style>.f {{ animation: in .7s ease-out both; }} @keyframes in {{ from {{ opacity: 0 }} }}</style>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="url(#{gid})" stroke="{t["border"]}" stroke-width="1.5"/>
  {head}<text x="{tx}" y="39" font-family="{SANS}" font-size="18" font-weight="700" fill="{t["red"]}">{escape(title)}</text>
  {body}
</svg>
'''


# ───────────────────────────── stats grid ─────────────────────────────
W2, H2 = 495, 210


def stats_card(s, t):
    rows = [
        ("git-commit", "Total commits (last year)", f"{s['commits']:,}"),
        ("git-pull-request", "Total PRs opened", f"{s['prs_total']:,}"),
        ("git-merge", "Total PRs merged", f"{s['prs_merged']:,}"),
        ("issue-opened", "Issues opened (last year)", f"{s['issues']:,}"),
        ("repo", "Repos contributed to", f"{s['repos']:,}"),
    ]
    out = []
    for i, (icon, label, val) in enumerate(rows):
        y = 74 + i * 25
        out.append(
            f'<g class="f" style="animation-delay:{0.12 * i:.2f}s">{octicon(icon, 26, y - 13, t["gold"])}'
            f'<text x="52" y="{y}" font-family="{SANS}" font-size="14" font-weight="600" fill="{t["text"]}">{label}:</text>'
            f'<text x="262" y="{y}" font-family="{SANS}" font-size="14" font-weight="700" fill="{t["text"]}">{val}</text></g>'
        )
    # merge-rate ring
    rate = s["prs_merged"] / s["prs_total"] if s["prs_total"] else 0
    cx, cy, r = 400, 118, 46
    circ = 2 * 3.14159 * r
    out.append(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["border"]}" stroke-width="8"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["red"]}" stroke-width="8" stroke-linecap="round" '
        f'stroke-dasharray="{circ * rate:.1f} {circ:.1f}" transform="rotate(-90 {cx} {cy})">'
        f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{circ * rate:.1f} {circ:.1f}" dur="1.2s" fill="freeze"/></circle>'
        f'<text x="{cx}" y="{cy + 3}" text-anchor="middle" font-family="{SANS}" font-size="22" font-weight="800" fill="{t["text"]}">{rate * 100:.0f}%</text>'
        f'<text x="{cx}" y="{cy + 21}" text-anchor="middle" font-family="{SANS}" font-size="11" fill="{t["muted"]}">merge rate</text>'
    )
    return card(t, W2, H2, "Vinit's GitHub Stats", "\n  ".join(out), "gs")


def streak_card(s, t):
    cols = [
        (82, f"{s['contributions']:,}", "Total Contributions", s["range"]),
        (247, f"{s['current_streak']}", "Current Streak", s["current_range"]),
        (412, f"{s['longest_streak']}", "Longest Streak", s["longest_range"]),
    ]
    out = [
        f'<line x1="165" y1="62" x2="165" y2="186" stroke="{t["border"]}"/>',
        f'<line x1="330" y1="62" x2="330" y2="186" stroke="{t["border"]}"/>',
        f'<circle cx="247" cy="106" r="38" fill="none" stroke="{t["gold"]}" stroke-width="5"/>',
        f'<circle cx="247" cy="66" r="12" fill="{t["bg"]}"/>' + octicon("flame", 239, 58, t["red"]),
    ]
    for i, (x, big, label, sub) in enumerate(cols):
        hl = i == 1
        out.append(
            f'<g class="f" style="animation-delay:{0.15 * i:.2f}s">'
            f'<text x="{x}" y="{116 if hl else 114}" text-anchor="middle" font-family="{SANS}" font-size="{30 if hl else 28}" font-weight="800" fill="{t["gold"] if hl else t["text"]}">{big}</text>'
            f'<text x="{x}" y="{166}" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="700" fill="{t["red"] if hl else t["text"]}">{label}</text>'
            f'<text x="{x}" y="{186}" text-anchor="middle" font-family="{SANS}" font-size="11.5" fill="{t["muted"]}">{escape(sub)}</text></g>'
        )
    return card(t, W2, H2, "Streak Stats", "\n  ".join(out), "st")


def project_card(p, t, lang_colors):
    lines = textwrap.wrap(p["description"], 62)[:3]
    out = []
    for i, line in enumerate(lines):
        out.append(f'<text class="f" x="26" y="{78 + i * 21}" font-family="{SANS}" font-size="14" fill="{t["text"]}">{escape(line)}</text>')
    y = 176
    x = 26
    if p["language"]:
        out.append(f'<circle cx="{x + 6}" cy="{y - 5}" r="6" fill="{lang_colors.get(p["language"], t["muted"])}"/>'
                   f'<text x="{x + 18}" y="{y}" font-family="{SANS}" font-size="13" fill="{t["text"]}">{escape(p["language"])}</text>')
        x += 30 + len(p["language"]) * 8
    out.append(octicon("star", x, y - 13, t["muted"]) + f'<text x="{x + 21}" y="{y}" font-family="{SANS}" font-size="13" fill="{t["text"]}">{p["stars"]}</text>')
    x += 56
    out.append(octicon("repo-forked", x, y - 13, t["muted"]) + f'<text x="{x + 21}" y="{y}" font-family="{SANS}" font-size="13" fill="{t["text"]}">{p["forks"]}</text>')
    out.append(f'<text x="{W2 - 26}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{t["muted"]}">updated {p["pushed"]}</text>')
    return card(t, W2, H2, p["name"], "\n  ".join(out), "lp", icon="repo")


def contrib_card(repos, t):
    out = [
        f'<text x="26" y="72" font-family="{SANS}" font-size="12.5" font-weight="700" fill="{t["gold"]}">Repository</text>',
        f'<text x="{W2 - 26}" y="72" text-anchor="end" font-family="{SANS}" font-size="12.5" font-weight="700" fill="{t["gold"]}">PRs</text>',
    ]
    for i, r in enumerate(repos[:4]):
        y = 104 + i * 29
        owner = r["name"].split("/")[0]
        img = data_uri(fetch(f"https://github.com/{owner}.png?size=64", f"avatar-{owner}.png"), "image/png")
        merged = f'{r["merged"]} merged · ' if r["merged"] else ""
        out.append(
            f'<g class="f" style="animation-delay:{0.12 * i:.2f}s">'
            f'<clipPath id="a{i}"><circle cx="37" cy="{y - 5}" r="11"/></clipPath>'
            f'<image href="{img}" x="26" y="{y - 16}" width="22" height="22" clip-path="url(#a{i})"/>'
            f'<text x="58" y="{y}" font-family="{SANS}" font-size="14" font-weight="600" fill="{t["text"]}">{escape(r["name"])}</text>'
            f'<text x="{W2 - 26}" y="{y}" text-anchor="end" font-family="{SANS}" font-size="12.5" fill="{t["muted"]}">{merged}<tspan font-weight="800" fill="{t["red"]}">{r["total"]}</tspan></text></g>'
        )
    return card(t, W2, H2, "Top Open-Source Contributions", "\n  ".join(out), "tc")


# ───────────────────────────── contribution graph ─────────────────────────────
def graph_card(days, t):
    """Smoothed line chart of the last 31 days of contributions."""
    W, H = 1000, 340
    L, R, T, B = 64, 30, 70, 278
    n = len(days)
    top = max(4, max(d["contributionCount"] for d in days))
    step = max(1, -(-top // 5))
    top = step * -(-top // step)
    xs = [L + (W - L - R) * i / (n - 1) for i in range(n)]
    ys = [B - (B - T) * d["contributionCount"] / top for d in days]

    grid = []
    for v in range(0, top + 1, step):
        y = B - (B - T) * v / top
        grid.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W - R}" y2="{y:.1f}" stroke="{t["grid"]}" stroke-dasharray="3 4"/>'
                    f'<text x="{L - 12}" y="{y + 4:.1f}" text-anchor="end" font-family="{SANS}" font-size="11" fill="{t["muted"]}">{v}</text>')
    for x, d in zip(xs, days):
        grid.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{B}" stroke="{t["grid"]}" stroke-dasharray="3 4"/>'
                    f'<text x="{x:.1f}" y="{B + 18}" text-anchor="middle" font-family="{SANS}" font-size="11" fill="{t["muted"]}">{int(d["date"][8:])}</text>')

    # Catmull-Rom → cubic Bézier, control points clamped so the curve never dips below zero
    pts = list(zip(xs, ys))
    path = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, min(B, p1[1] + (p2[1] - p0[1]) / 6))
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, min(B, p2[1] - (p3[1] - p1[1]) / 6))
        path += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    area = f"{path} L{xs[-1]:.1f},{B} L{xs[0]:.1f},{B} Z"
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{t["gold"]}" stroke="{t["bg"]}" stroke-width="1.5"/>' for x, y in pts)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contributions over the last 31 days">
  <title>Contributions · last 31 days</title>
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["tint"]}"/></linearGradient>
    <linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["red"]}" stop-opacity=".35"/><stop offset="1" stop-color="{t["red"]}" stop-opacity="0"/></linearGradient>
  </defs>
  <style>
    .line {{ stroke-dasharray: 3000; animation: draw 2s ease-out both; }}
    @keyframes draw {{ from {{ stroke-dashoffset: 3000 }} to {{ stroke-dashoffset: 0 }} }}
  </style>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="url(#g)" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="{W / 2}" y="40" text-anchor="middle" font-family="{SANS}" font-size="17" font-weight="700" fill="{t["text"]}">Vinit's Contribution Graph <tspan font-weight="400" fill="{t["muted"]}">· last 31 days</tspan></text>
  {"".join(grid)}
  <text x="20" y="{(T + B) / 2}" transform="rotate(-90 20 {(T + B) / 2})" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="600" fill="{t["muted"]}">Contributions</text>
  <text x="{(L + W - R) / 2}" y="{H - 14}" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="600" fill="{t["muted"]}">Days</text>
  <path d="{area}" fill="url(#fill)"/>
  <path class="line" d="{path}" fill="none" stroke="{t["red"]}" stroke-width="3" stroke-linecap="round"/>
  {dots}
</svg>
'''


# ───────────────────────────── thought of the day ─────────────────────────────
def quote_card(q, t):
    W = 860
    lines = textwrap.wrap(q["text"], 50)
    H = 150 + 34 * len(lines)
    body = "".join(
        f'<text x="84" y="{92 + i * 34}" font-family="{SANS}" font-size="25" font-weight="700" fill="{t["text"]}">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )
    yb = 92 + 34 * (len(lines) - 1)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Thought of the day: {escape(q["text"])} ({escape(q["author"])})">
  <title>Thought of the day</title>
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["tint"]}"/></linearGradient></defs>
  <style>.q {{ animation: in 1s ease-out both; }} @keyframes in {{ from {{ opacity: 0 }} }}</style>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="url(#g)" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="34" y="78" font-family="Georgia, serif" font-size="64" font-weight="700" fill="{t["red"]}">“</text>
  <g class="q">{body}</g>
  <text x="{W - 36}" y="{yb + 44}" text-anchor="end" font-family="Georgia, serif" font-size="64" font-weight="700" fill="{t["red"]}">”</text>
  <rect x="84" y="{yb + 40}" width="34" height="4" rx="2" fill="{t["red"]}"/>
  <text x="84" y="{yb + 72}" font-family="{SANS}" font-size="18" font-style="italic" fill="{t["gold"]}">{escape(q["author"])}</text>
</svg>
'''
