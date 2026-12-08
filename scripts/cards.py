"""Drawing helpers for the daily cards (contribution graph, thought of the day).

Pure functions: data in, SVG text out. update_profile.py fetches the data.
"""
import base64
import textwrap
import urllib.request
from html import escape
from pathlib import Path

from themes import MONO, SANS

ROOT = Path(__file__).resolve().parent.parent
VENDOR = ROOT / "assets" / "vendor"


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
