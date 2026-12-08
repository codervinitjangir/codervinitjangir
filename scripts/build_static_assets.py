"""Builds the hand-made SVGs for the profile, in dark and light versions.

    python scripts/build_static_assets.py

Source images (tech icons, org avatars, brand marks) are downloaded once into
assets/vendor/ and then embedded into the SVGs, so the live profile never calls
an outside server. Every animation is plain SVG (SMIL/CSS), so it plays on
github.com without JavaScript.
"""
import math
import re
from html import escape

from themes import THEMES, MONO, SANS
from cards import fetch, data_uri, ROOT

OUT = ROOT / "assets"


def tech_icon(name):
    return data_uri(fetch(f"https://skillicons.dev/icons?i={name}&theme=dark", f"tech-{name}.svg"), "image/svg+xml")


def values(seq, fmt="{:.1f}"):
    return ";".join(fmt.format(v) for v in seq)


# ───────────────────────────── header ─────────────────────────────
def globe(t, cx, cy, R):
    """A wireframe Earth spinning on its axis, with Bengaluru lit up and two satellites."""
    spin = 24  # seconds per full turn
    out = [
        f'<circle cx="{cx}" cy="{cy}" r="{R + 26}" fill="url(#glow)"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#sea)" stroke="{t["n1"]}" stroke-width="2"/>',
    ]
    # latitude rings (seen slightly from above)
    for lat in (-60, -30, 0, 30, 60):
        r = R * math.cos(math.radians(lat))
        y = cy - R * math.sin(math.radians(lat))
        out.append(f'<ellipse cx="{cx}" cy="{y:.1f}" rx="{r:.1f}" ry="{r * 0.16:.1f}" fill="none" stroke="{t["n1"]}" stroke-opacity=".35" stroke-width="1.2"/>')
    # meridians: each one's width follows |sin| as the globe turns
    half = spin / 2
    widths = values(R * abs(math.sin(math.pi * k / 24)) for k in range(25))
    for j in range(6):
        out.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="0" ry="{R}" fill="none" stroke="{t["n1"]}" stroke-opacity=".5" stroke-width="1.2">'
            f'<animate attributeName="rx" values="{widths}" dur="{half}s" begin="-{half * j / 6:.2f}s" repeatCount="indefinite"/></ellipse>'
        )
    # Bengaluru (13°N): moves across the front of the globe, hidden while behind it
    lat = math.radians(13)
    frames = [2 * math.pi * k / 48 for k in range(49)]
    xs = [cx + R * math.cos(lat) * math.sin(a) for a in frames]
    ops = [1 if math.cos(a) > 0.05 else 0 for a in frames]
    y = cy - R * math.sin(lat)
    anim = f'dur="{spin}s" repeatCount="indefinite"'
    out.append(
        f'<g><animate attributeName="opacity" values="{values(ops, "{}")}" {anim} calcMode="discrete"/>'
        f'<circle cy="{y:.1f}" r="6" fill="{t["gold"]}"><animate attributeName="cx" values="{values(xs)}" {anim}/></circle>'
        f'<circle cy="{y:.1f}" r="6" fill="none" stroke="{t["gold"]}" stroke-width="2"><animate attributeName="cx" values="{values(xs)}" {anim}/>'
        f'<animate attributeName="r" values="6;16" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="1.6s" repeatCount="indefinite"/></circle>'
        f'<text y="{y - 12:.1f}" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="700" fill="{t["gold"]}">Bengaluru'
        f'<animate attributeName="x" values="{values(xs)}" {anim}/></text></g>'
    )
    # tilted orbit with two satellites
    rx, ry = R + 44, 30
    orbit = f"M{cx - rx},{cy} a{rx},{ry} 0 1,0 {2 * rx},0 a{rx},{ry} 0 1,0 -{2 * rx},0"
    out.append(f'<g transform="rotate(-18 {cx} {cy})"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{t["n2"]}" stroke-opacity=".6" stroke-width="1.5" stroke-dasharray="4 6"/>')
    for i, colour in enumerate((t["n2"], t["n1"])):
        out.append(f'<circle r="6" fill="{colour}"><animateMotion dur="9s" begin="-{4.5 * i}s" repeatCount="indefinite" path="{orbit}"/></circle>')
    out.append("</g>")
    return "\n    ".join(out)


def header(t):
    W, H = 1200, 300
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Vinit Jangir, Founder of VISION, Bengaluru">
  <title>Vinit Jangir</title>
  <defs>
    <linearGradient id="name" x1="0" x2=".6" spreadMethod="reflect">
      <stop offset="0" stop-color="{t["n1"]}"/><stop offset="1" stop-color="{t["n2"]}"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="0;.6;0" dur="6s" repeatCount="indefinite"/>
    </linearGradient>
    <radialGradient id="sea" cx=".35" cy=".3"><stop offset="0" stop-color="{t["n1"]}" stop-opacity=".35"/><stop offset="1" stop-color="{t["n2"]}" stop-opacity=".12"/></radialGradient>
    <radialGradient id="glow"><stop offset=".7" stop-color="{t["n1"]}" stop-opacity=".18"/><stop offset="1" stop-color="{t["n1"]}" stop-opacity="0"/></radialGradient>
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{t["grid"]}"/></pattern>
    <clipPath id="frame"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16"/></clipPath>
  </defs>
  <style>
    .l {{ animation: in .6s ease-out both; }}
    .d1 {{ animation-delay: .2s }} .d2 {{ animation-delay: .6s }} .d3 {{ animation-delay: 1s }} .d4 {{ animation-delay: 1.4s }}
    @keyframes in {{ from {{ opacity: 0 }} }}
    .cur {{ animation: blink 1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0 }} }}
  </style>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{t["bg"]}"/>
    <rect width="{W}" height="{H}" fill="url(#dots)"/>
    <rect width="{W}" height="36" fill="{t["panel"]}"/>
    <line x1="0" y1="36" x2="{W}" y2="36" stroke="{t["border"]}"/>
    <circle cx="22" cy="18" r="6" fill="#FF5F56"/><circle cx="42" cy="18" r="6" fill="#FFBD2E"/><circle cx="62" cy="18" r="6" fill="#27C93F"/>
    <text x="{W / 2}" y="23" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{t["muted"]}">vinit@github: ~</text>

    <text class="l d1" x="48" y="98" font-family="{MONO}" font-size="17" fill="{t["muted"]}"><tspan fill="{t["green"]}">$</tspan> whoami</text>
    <text class="l d2" x="44" y="176" font-family="{SANS}" font-size="72" font-weight="800" fill="url(#name)" letter-spacing="-1.5">Vinit Jangir</text>
    <text class="l d3" x="48" y="222" font-family="{MONO}" font-size="16" fill="{t["muted"]}">Founder @ VISION · B.Tech CSE (AI &amp; ML) · Bengaluru, IN</text>
    <rect class="l d4 cur" x="48" y="242" width="11" height="20" rx="2" fill="{t["n1"]}"/>

    {globe(t, 975, 170, 84)}
  </g>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
</svg>
'''


# ─────────────────────── open-source organisations ───────────────────────
ORGS = [("pgmpy", "pgmpy"), ("processing", "p5.js"), ("openml", "OpenML"), ("sktime", "sktime"), ("ossf", "OpenSSF")]


def orgs(t):
    W, H = 1000, 170
    step = W / len(ORGS)
    out = []
    for i, (login, label) in enumerate(ORGS):
        x = step * i + step / 2
        img = data_uri(fetch(f"https://github.com/{login}.png?size=160", f"org-{login}.png"), "image/png")
        out.append(
            f'<g class="b" style="animation-delay:{0.15 * i:.2f}s">'
            f'<circle cx="{x:.0f}" cy="70" r="50" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="2"/>'
            f'<image href="{img}" x="{x - 44:.0f}" y="26" width="88" height="88" clip-path="url(#c{i})"/>'
            f'<clipPath id="c{i}"><circle cx="{x:.0f}" cy="70" r="44"/></clipPath>'
            f'<text x="{x:.0f}" y="150" text-anchor="middle" font-family="{SANS}" font-size="17" font-weight="700" fill="{t["text"]}">{escape(label)}</text></g>'
        )
    body = "\n  ".join(out)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Open-source organisations: {", ".join(l for _, l in ORGS)}">
  <title>Open-source organisations I contribute to</title>
  <style>.b {{ animation: in .6s ease-out both; }} @keyframes in {{ from {{ opacity: 0 }} }}</style>
  {body}
</svg>
'''


# ───────────────────────────── 3D tech-stack sphere ─────────────────────────────
STACK = [
    "nodejs", "python", "ts", "react", "redis", "mongodb", "fastapi", "docker", "postgres", "js",
    "express", "go", "tailwind", "vite", "cpp", "linux", "git", "supabase", "cs", "html",
    "css", "github", "cloudflare", "vercel", "postman", "vscode", "bash", "nginx",
]


def sphere():
    """Icons on a 3D ball that keeps rolling. Each icon is drawn twice (a back and a
    front copy) so that icons behind the ball always sit under the ones in front."""
    S, R = 560, 205
    c = S / 2
    n, F, dur, tilt = len(STACK), 60, 36, 0.38
    golden = math.pi * (3 - math.sqrt(5))
    defs, back, front = [], [], []
    for i, name in enumerate(STACK):
        y0 = 1 - 2 * (i + 0.5) / n
        r0 = math.sqrt(1 - y0 * y0)
        x0, z0 = r0 * math.cos(golden * i), r0 * math.sin(golden * i)
        xs, ys, ss, zs = [], [], [], []
        for k in range(F + 1):
            a = 2 * math.pi * k / F
            x1, z1 = x0 * math.cos(a) + z0 * math.sin(a), -x0 * math.sin(a) + z0 * math.cos(a)
            y2, z2 = y0 * math.cos(tilt) - z1 * math.sin(tilt), y0 * math.sin(tilt) + z1 * math.cos(tilt)
            d = (z2 + 1) / 2
            size = 30 + 40 * d
            xs.append(c + R * x1 - size / 2)
            ys.append(c + R * y2 - size / 2)
            ss.append(size)
            zs.append(z2)
        anim = f'dur="{dur}s" repeatCount="indefinite"'
        pos = (f'<animate attributeName="x" values="{values(xs)}" {anim}/><animate attributeName="y" values="{values(ys)}" {anim}/>'
               f'<animate attributeName="width" values="{values(ss)}" {anim}/><animate attributeName="height" values="{values(ss)}" {anim}/>')
        defs.append(f'<symbol id="i{i}" viewBox="0 0 256 256"><image href="{tech_icon(name)}" width="256" height="256"/></symbol>')
        for layer, keep in ((back, lambda z: z < 0), (front, lambda z: z >= 0)):
            ops = [(0.25 + 0.75 * (z + 1) / 2) if keep(z) else 0 for z in zs]
            layer.append(f'<use href="#i{i}">{pos}<animate attributeName="opacity" values="{values(ops, "{:.2f}")}" {anim}/></use>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}" role="img" aria-label="Tech stack: {", ".join(STACK)}">
  <title>Tech stack</title>
  <defs>{"".join(defs)}</defs>
  {"".join(back)}
  {"".join(front)}
</svg>
'''


# ───────────────────────────── contact icons ─────────────────────────────
CONTACTS = {
    # name: (label, icon source, brand colour)
    "github": ("GitHub", "si:github", "#24292F"),
    "linkedin": ("LinkedIn", "si:linkedin", "#0A66C2"),
    "gmail": ("Email", "si:gmail", "#EA4335"),
    "portfolio": ("Portfolio", "oct:globe", "#8250DF"),
    "leetcode": ("LeetCode", "si:leetcode", "#FFA116"),
    "codechef": ("CodeChef", "si:codechef", "#5B4638"),
}


def glyph(src, x, y, size):
    kind, slug = src.split(":")
    if kind == "si":
        raw = fetch(f"https://cdn.jsdelivr.net/npm/simple-icons@11/icons/{slug}.svg", f"si-{slug}.svg").decode()
        inner, box = '<path d="%s"/>' % re.search(r'<path d="([^"]+)"', raw).group(1), 24
    else:
        raw = fetch(f"https://cdn.jsdelivr.net/npm/@primer/octicons@19/build/svg/{slug}-24.svg", f"oct24-{slug}.svg").decode()
        inner, box = re.search(r"<svg[^>]*>(.*)</svg>", raw, re.S).group(1), 24
    return f'<g transform="translate({x} {y}) scale({size / box:.4f})" fill="#FFFFFF">{inner}</g>'


def contact_icon(label, src, colour, square):
    """Brand mark in a coloured ball (or rounded square) with its name underneath."""
    shape = (f'<rect x="12" y="2" width="64" height="64" rx="16" fill="{colour}"/>' if square
             else f'<circle cx="44" cy="34" r="32" fill="{colour}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="88" height="96" viewBox="0 0 88 96" role="img" aria-label="{label}">
  <title>{label}</title>
  {shape}
  {glyph(src, 28, 18, 32)}
  <text x="44" y="88" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="#8B949E">{label}</text>
</svg>
'''


if __name__ == "__main__":
    for name, theme in THEMES.items():
        (OUT / f"header-{name}.svg").write_text(header(theme), encoding="utf-8")
        (OUT / f"orgs-{name}.svg").write_text(orgs(theme), encoding="utf-8")
    (OUT / "stack-sphere.svg").write_text(sphere(), encoding="utf-8")
    (OUT / "contact").mkdir(exist_ok=True)
    for name, (label, src, colour) in CONTACTS.items():
        (OUT / "contact" / f"{name}.svg").write_text(contact_icon(label, src, colour, False), encoding="utf-8")
        (OUT / "contact" / f"{name}-square.svg").write_text(contact_icon(label, src, colour, True), encoding="utf-8")
    print("built header, orgs, stack sphere and contact icons")
