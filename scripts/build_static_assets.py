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
PHRASES = [
    "Smart India Hackathon '26 Grand Finalist",
    "open source: pgmpy · p5.js · sktime · OpenML",
    "backend · real-time systems · AI/ML",
]
NAME_FONT, CODE_FONT = "Space Grotesk", "JetBrains Mono"


def fonts():
    """Embed the two fonts, so the header looks the same on every computer."""
    out = []
    for family, weight, file in ((NAME_FONT, 700, "spacegrotesk-700"), (CODE_FONT, 400, "jetbrainsmono-400")):
        src = data_uri((OUT / "vendor" / f"font-{file}.woff2").read_bytes(), "font/woff2")
        out.append(f"@font-face {{ font-family: '{family}'; font-weight: {weight}; src: url({src}) format('woff2'); }}")
    return "\n    ".join(out)


def typewriter(t, x, y):
    """Types each phrase, holds it, deletes it, then moves on to the next one."""
    cw, size = 10, 17  # every glyph is forced to cw px wide (textLength), so the clip lines up on any font
    font = f"'{CODE_FONT}', {MONO}"
    events, slots, now = [], [], 0.0  # events: (time, visible width)
    for p in PHRASES:
        start = now
        for i in range(len(p) + 1):
            events.append((now, i * cw)); now += 0.065
        now += 1.9
        for i in range(len(p), -1, -1):
            events.append((now, i * cw)); now += 0.025
        now += 0.35
        slots.append((start, now))
    total = now
    kt = ";".join(f"{e[0] / total:.5f}" for e in events)
    anim = f'dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}"'
    texts = []
    for p, (s0, s1) in zip(PHRASES, slots):
        keys, vals = ["0"], ["1" if s0 == 0 else "0"]
        if s0 > 0:
            keys.append(f"{s0 / total:.5f}"); vals.append("1")
        if s1 / total < 0.99999:
            keys.append(f"{s1 / total:.5f}"); vals.append("0")
        texts.append(
            f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{t["text"]}" textLength="{len(p) * cw}" lengthAdjust="spacingAndGlyphs" opacity="0">{escape(p)}'
            f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(keys)}" dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete"/></text>'
        )
    return (
        f'<text x="{x - 24}" y="{y}" font-family="{font}" font-size="{size}" font-weight="700" fill="{t["green"]}">❯</text>'
        f'<clipPath id="type"><rect x="{x}" y="{y - 20}" height="28" width="0"><animate attributeName="width" values="{";".join(str(e[1]) for e in events)}" {anim}/></rect></clipPath>'
        f'<g clip-path="url(#type)">{"".join(texts)}</g>'
        f'<rect class="cur" x="{x}" y="{y - 15}" width="10" height="20" rx="2" fill="{t["green"]}"><animate attributeName="x" values="{";".join(str(x + e[1] + 1) for e in events)}" {anim}/></rect>'
    )


def header(t):
    W, H = 1200, 280
    cx = W / 2
    code = f"'{CODE_FONT}', {MONO}"
    longest = max(len(p) for p in PHRASES) * 10
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Vinit Jangir, Founder of VISION, Bengaluru">
  <title>Vinit Jangir</title>
  <defs><clipPath id="frame"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/></clipPath></defs>
  <style>
    {fonts()}
    .l {{ animation: in .7s ease-out both; }}
    @keyframes in {{ from {{ opacity: 0 }} }}
    .cur {{ animation: blink 1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0 }} }}
  </style>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{t["bg"]}"/>
    <text class="l" x="{cx}" y="78" text-anchor="middle" font-family="{code}" font-size="16" fill="{t["muted"]}"><tspan fill="{t["green"]}">$</tspan> whoami</text>
    <text class="l" style="animation-delay:.3s" x="{cx}" y="154" text-anchor="middle" font-family="'{NAME_FONT}', {SANS}" font-size="80" font-weight="700" fill="{t["text"]}" letter-spacing="-2">Vinit Jangir</text>
    <rect class="l" style="animation-delay:.5s" x="{cx - 40}" y="174" width="80" height="4" rx="2" fill="{t["green"]}"/>
    <text class="l" style="animation-delay:.6s" x="{cx}" y="208" text-anchor="middle" font-family="{code}" font-size="16" fill="{t["muted"]}">Founder @ VISION · B.Tech CSE (AI &amp; ML) · Bengaluru, IN</text>
    {typewriter(t, cx - longest / 2 + 12, 250)}
  </g>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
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
