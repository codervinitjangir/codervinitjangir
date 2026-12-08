"""Builds the hand-drawn SVGs (header + VISION architecture) for both themes.

Run once after editing:  python scripts/build_static_assets.py
No third-party services: everything renders from files in this repo.
"""
from pathlib import Path
from html import escape

from themes import THEMES, MONO, SANS

OUT = Path(__file__).resolve().parent.parent / "assets"


# ───────────────────────────── header ─────────────────────────────
def header(t):
    W, H = 1200, 300
    # system motif: (label, x, y)
    nodes = {
        "client": ("client", 712, 78),
        "api": ("api", 872, 78),
        "queue": ("queue", 1032, 78),
        "redis": ("redis", 872, 188),
        "worker": ("worker", 1032, 188),
    }
    nw, nh = 116, 40

    def mid(key, side):
        _, x, y = nodes[key]
        return {
            "r": (x + nw, y + nh / 2),
            "l": (x, y + nh / 2),
            "b": (x + nw / 2, y + nh),
            "t": (x + nw / 2, y),
        }[side]

    edges = [
        ("client", "r", "api", "l", 1.6),
        ("api", "r", "queue", "l", 1.9),
        ("queue", "b", "worker", "t", 1.4),
        ("worker", "l", "redis", "r", 2.2),
        ("api", "b", "redis", "t", 1.7),
    ]

    parts = []
    for i, (a, sa, b, sb, dur) in enumerate(edges):
        x1, y1 = mid(a, sa)
        x2, y2 = mid(b, sb)
        d = f"M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"
        parts.append(f'<path id="e{i}" d="{d}" stroke="{t["border"]}" stroke-width="2" fill="none"/>')
        parts.append(
            f'<circle r="4" fill="{t["gold"]}" filter="url(#glow)">'
            f'<animateMotion dur="{dur}s" repeatCount="indefinite" begin="{0.3 * i:.1f}s">'
            f'<mpath href="#e{i}"/></animateMotion></circle>'
        )
    for key, (label, x, y) in nodes.items():
        stroke = t["red"] if key == "api" else t["border"]
        parts.append(
            f'<rect x="{x}" y="{y}" width="{nw}" height="{nh}" rx="8" fill="{t["panel"]}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<circle cx="{x + 16}" cy="{y + nh / 2}" r="4" fill="{t["green"]}"><animate attributeName="opacity" values="1;.35;1" dur="2.4s" repeatCount="indefinite" begin="{x % 7 / 10}s"/></circle>'
            f'<text x="{x + 28}" y="{y + 25}" font-family="{MONO}" font-size="14" fill="{t["text"]}">{label}</text>'
        )
    motif = "\n    ".join(parts)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Vinit Jangir, Backend and Full-Stack Engineer">
  <title>Vinit Jangir · Backend &amp; Full-Stack Engineer</title>
  <defs>
    <linearGradient id="name" x1="0" x2="1">
      <stop offset="0" stop-color="{t["gold"]}"/><stop offset="1" stop-color="{t["red"]}"/>
    </linearGradient>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M24 0H0V24" fill="none" stroke="{t["grid"]}" stroke-width="1"/>
    </pattern>
    <filter id="glow" x="-200%" y="-200%" width="500%" height="500%">
      <feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="frame"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/></clipPath>
  </defs>
  <style>
    .l {{ opacity: 0; animation: in .6s ease-out forwards; }}
    .d1 {{ animation-delay: .2s }} .d2 {{ animation-delay: .7s }} .d3 {{ animation-delay: 1.1s }}
    .d4 {{ animation-delay: 1.5s }} .d5 {{ animation-delay: 1.9s }} .d6 {{ animation-delay: 2.3s }}
    @keyframes in {{ to {{ opacity: 1 }} }}
    .cur {{ animation: blink 1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0 }} }}
  </style>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{t["bg"]}"/>
    <rect x="660" y="36" width="{W - 660}" height="{H - 36}" fill="url(#grid)"/>
    <rect width="{W}" height="36" fill="{t["panel"]}"/>
    <line x1="0" y1="36" x2="{W}" y2="36" stroke="{t["border"]}"/>
    <circle cx="22" cy="18" r="6" fill="#FF5F56"/><circle cx="42" cy="18" r="6" fill="#FFBD2E"/><circle cx="62" cy="18" r="6" fill="#27C93F"/>
    <text x="{W / 2}" y="23" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{t["muted"]}">vinit@prod: ~/README.md</text>

    <text class="l d1" x="48" y="82" font-family="{MONO}" font-size="16" fill="{t["muted"]}"><tspan fill="{t["green"]}">$</tspan> whoami</text>
    <text class="l d2" x="46" y="148" font-family="{SANS}" font-size="58" font-weight="800" fill="url(#name)" letter-spacing="-1">Vinit Jangir</text>
    <text class="l d3" x="48" y="188" font-family="{SANS}" font-size="22" font-weight="600" fill="{t["text"]}">Backend &amp; Full-Stack Engineer</text>
    <text class="l d4" x="48" y="220" font-family="{MONO}" font-size="15" fill="{t["muted"]}">Founder @ VISION · real-time systems · Bengaluru, IN</text>
    <text class="l d5" x="48" y="262" font-family="{MONO}" font-size="16" fill="{t["muted"]}"><tspan fill="{t["green"]}">$</tspan> open-to <tspan fill="{t["gold"]}">--sde --backend --full-stack</tspan></text>
    <rect class="l d6 cur" x="392" y="248" width="10" height="18" fill="{t["gold"]}"/>

    {motif}
    <text x="712" y="268" font-family="{MONO}" font-size="12" fill="{t["muted"]}">request → api → queue → worker → redis</text>
  </g>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
</svg>
'''


# ───────────────────────── VISION architecture ─────────────────────────
def architecture(t):
    W, H = 1200, 460
    bw, bh = 220, 84
    boxes = {
        "browser": (40, 110, "Vision Browser", "C# lockdown desktop client", t["border"]),
        "web": (40, 250, "Web app", "React · Vite · face-api.js", t["border"]),
        "api": (340, 110, "API", "Express · JWT · rate limits", t["red"]),
        "rt": (340, 250, "Realtime", "Socket.IO + Redis adapter", t["red"]),
        "queue": (640, 110, "Job queue", "BullMQ", t["gold"]),
        "workers": (640, 250, "Workers", "code grading in isolated-vm", t["gold"]),
        "mongo": (940, 110, "MongoDB", "Mongoose models", t["green"]),
        "redis": (940, 250, "Redis", "cache · pub/sub · queues", t["green"]),
    }

    def p(key, side):
        x, y = boxes[key][0], boxes[key][1]
        return {
            "r": (x + bw, y + bh / 2), "l": (x, y + bh / 2),
            "t": (x + bw / 2, y), "b": (x + bw / 2, y + bh),
        }[side]

    def curve(a, b):
        (x1, y1), (x2, y2) = a, b
        cx = (x1 + x2) / 2
        return f"M{x1:.0f},{y1:.0f} C{cx:.0f},{y1:.0f} {cx:.0f},{y2:.0f} {x2:.0f},{y2:.0f}"

    edges = [
        # (path, dashed, label, label_xy, animate)
        (curve(p("browser", "r"), p("api", "l")), False, "HTTPS", None, 1.8),
        (curve(p("web", "r"), p("api", "l")), False, None, None, 2.4),
        (curve(p("web", "r"), p("rt", "l")), True, "WebSocket", (262, 314), 2.0),
        (curve(p("browser", "r"), p("rt", "l")), True, None, None, None),
        (curve(p("api", "r"), p("queue", "l")), False, "enqueue", (566, 144), 1.6),
        (f"M750,194 L750,250", False, None, None, 1.2),
        (f"M450,110 L450,84 L1050,84 L1050,110", False, "persist", (742, 78), 3.2),
        (curve(p("workers", "r"), p("mongo", "l")), False, None, None, 2.2),
        (curve(p("queue", "r"), p("redis", "l")), False, None, None, None),
        (f"M450,334 L450,360 L1050,360 L1050,334", True, "pub/sub fan-out", (700, 378), 3.0),
    ]

    out = []
    for i, (d, dashed, label, lxy, anim) in enumerate(edges):
        dash = ' stroke-dasharray="6 6"' if dashed else ""
        out.append(f'<path id="a{i}" d="{d}" fill="none" stroke="{t["muted"]}" stroke-opacity=".7" stroke-width="1.6"{dash} marker-end="url(#arrow)"/>')
        if anim:
            out.append(
                f'<circle r="3.5" fill="{t["gold"]}" filter="url(#glow)"><animateMotion dur="{anim}s" repeatCount="indefinite" begin="{0.25 * i:.2f}s"><mpath href="#a{i}"/></animateMotion></circle>'
            )
        if label and lxy:
            out.append(f'<text x="{lxy[0]}" y="{lxy[1]}" font-family="{MONO}" font-size="12" fill="{t["muted"]}">{label}</text>')

    for key, (x, y, title, sub, accent) in boxes.items():
        out.append(
            f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
            f'<rect x="{x}" y="{y + 14}" width="3" height="{bh - 28}" rx="1.5" fill="{accent}"/>'
            f'<text x="{x + 20}" y="{y + 36}" font-family="{SANS}" font-size="18" font-weight="700" fill="{t["text"]}">{escape(title)}</text>'
            f'<text x="{x + 20}" y="{y + 60}" font-family="{MONO}" font-size="12.5" fill="{t["muted"]}">{escape(sub)}</text>'
        )

    body = "\n  ".join(out)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="VISION system architecture">
  <title>VISION system architecture</title>
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="{t["muted"]}"/>
    </marker>
    <filter id="glow" x="-200%" y="-200%" width="500%" height="500%">
      <feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="40" y="44" font-family="{SANS}" font-size="20" font-weight="800" fill="{t["text"]}">VISION <tspan fill="{t["muted"]}" font-weight="400">· system architecture</tspan></text>
  <text x="40" y="66" font-family="{MONO}" font-size="12.5" fill="{t["muted"]}">multi-tenant exam &amp; proctoring platform · simplified</text>
  <g font-family="{MONO}" font-size="12" fill="{t["muted"]}">
    <rect x="896" y="28" width="12" height="3" fill="{t["red"]}"/><text x="914" y="34">edge</text>
    <rect x="966" y="28" width="12" height="3" fill="{t["gold"]}"/><text x="984" y="34">async</text>
    <rect x="1042" y="28" width="12" height="3" fill="{t["green"]}"/><text x="1060" y="34">data</text>
  </g>
  {body}
  <line x1="40" y1="398" x2="{W - 40}" y2="398" stroke="{t["border"]}"/>
  <text x="40" y="428" font-family="{MONO}" font-size="13" fill="{t["muted"]}"><tspan fill="{t["text"]}">observability</tspan> · Sentry · Prometheus metrics · structured logs (pino)</text>
  <text x="660" y="428" font-family="{MONO}" font-size="13" fill="{t["muted"]}"><tspan fill="{t["text"]}">security</tspan> · Helmet · input sanitising · Redis rate limits</text>
</svg>
'''


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (OUT / f"header-{name}.svg").write_text(header(theme), encoding="utf-8")
        (OUT / f"vision-architecture-{name}.svg").write_text(architecture(theme), encoding="utf-8")
    print("built:", sorted(p.name for p in OUT.glob("*.svg")))
