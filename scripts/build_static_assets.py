"""Builds the hand-made SVGs for the profile, in dark and light versions.

    python scripts/build_static_assets.py

Source images (tech icons, org avatars, brand marks) are downloaded once into
assets/vendor/ and then embedded into the SVGs, so the live profile never calls
an outside server.
"""
import base64
import re
import urllib.request
from html import escape
from pathlib import Path

from themes import THEMES, MONO, SANS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
VENDOR = OUT / "vendor"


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


def tech_icon(name):
    return data_uri(fetch(f"https://skillicons.dev/icons?i={name}&theme=dark", f"tech-{name}.svg"), "image/svg+xml")


# ───────────────────────────── header ─────────────────────────────
ORBIT_INNER = ["python", "nodejs", "react"]
ORBIT_OUTER = ["redis", "mongodb", "docker", "fastapi", "typescript"]


def header(t):
    W, H = 1200, 300
    cx, cy = 985, 168
    rings = [(72, ORBIT_INNER, 18), (118, ORBIT_OUTER, 30)]
    orbit = []
    for r, icons, dur in rings:
        orbit.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["border"]}" stroke-width="1.5" stroke-dasharray="3 6"/>')
        path = f"M{cx + r},{cy} a{r},{r} 0 1,1 -{2 * r},0 a{r},{r} 0 1,1 {2 * r},0"
        for i, name in enumerate(icons):
            begin = -dur * i / len(icons)
            orbit.append(
                f'<g><animateMotion dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path}"/>'
                f'<circle r="21" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
                f'<image href="{tech_icon(name)}" x="-15" y="-15" width="30" height="30" clip-path="url(#round)"/></g>'
            )
    orbit = "\n    ".join(orbit)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Vinit Jangir, Backend and Full-Stack Engineer">
  <title>Vinit Jangir · Backend &amp; Full-Stack Engineer</title>
  <defs>
    <linearGradient id="name" x1="0" x2="1">
      <stop offset="0" stop-color="{t["gold"]}"/><stop offset="1" stop-color="{t["red"]}"/>
    </linearGradient>
    <radialGradient id="core"><stop offset="0" stop-color="{t["red"]}"/><stop offset="1" stop-color="{t["gold"]}"/></radialGradient>
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{t["grid"]}"/></pattern>
    <clipPath id="round"><circle cx="0" cy="0" r="15"/></clipPath>
    <clipPath id="frame"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16"/></clipPath>
  </defs>
  <style>
    .l {{ animation: in .6s ease-out both; }}
    .d1 {{ animation-delay: .2s }} .d2 {{ animation-delay: .6s }} .d3 {{ animation-delay: 1s }}
    .d4 {{ animation-delay: 1.4s }} .d5 {{ animation-delay: 1.8s }}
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

    <text class="l d1" x="48" y="86" font-family="{MONO}" font-size="16" fill="{t["muted"]}"><tspan fill="{t["green"]}">$</tspan> whoami</text>
    <text class="l d2" x="46" y="152" font-family="{SANS}" font-size="60" font-weight="800" fill="url(#name)" letter-spacing="-1">Vinit Jangir</text>
    <text class="l d3" x="48" y="194" font-family="{SANS}" font-size="22" font-weight="600" fill="{t["text"]}">Backend &amp; Full-Stack Engineer</text>
    <text class="l d4" x="48" y="228" font-family="{MONO}" font-size="15" fill="{t["muted"]}">Founder @ VISION · B.Tech CSE (AI &amp; ML) · Bengaluru, IN</text>
    <rect class="l d5 cur" x="48" y="250" width="11" height="20" rx="2" fill="{t["gold"]}"/>

    {orbit}
    <circle cx="{cx}" cy="{cy}" r="34" fill="url(#core)"><animate attributeName="r" values="33;36;33" dur="3s" repeatCount="indefinite"/></circle>
    <text x="{cx}" y="{cy + 8}" text-anchor="middle" font-family="{SANS}" font-size="24" font-weight="800" fill="#FFFFFF">VJ</text>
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


# ───────────────────────────── round contact icons ─────────────────────────────
CONTACTS = {
    # name: (simple-icons slug, brand colour)
    "github": ("github", "#24292F"),
    "linkedin": ("linkedin", "#0A66C2"),
    "gmail": ("gmail", "#EA4335"),
    "portfolio": ("googlechrome", "#F2A900"),
    "leetcode": ("leetcode", "#FFA116"),
    "codechef": ("codechef", "#5B4638"),
}


def round_icon(slug, colour):
    raw = fetch(f"https://cdn.jsdelivr.net/npm/simple-icons@11/icons/{slug}.svg", f"si-{slug}.svg").decode()
    path = re.search(r'<path d="([^"]+)"', raw).group(1)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
  <circle cx="32" cy="32" r="31" fill="{colour}"/>
  <circle cx="32" cy="32" r="31" fill="none" stroke="#FFFFFF" stroke-opacity=".25" stroke-width="2"/>
  <g transform="translate(18 18) scale(1.1667)"><path d="{path}" fill="#FFFFFF"/></g>
</svg>
'''


# ───────────────────────────── tech-stack cloud ─────────────────────────────
CLOUD = [
    "nodejs", "python", "ts", "react", "redis", "mongodb", "fastapi", "docker", "postgres", "js",
    "express", "go", "tailwind", "vite", "cpp", "linux", "git", "supabase", "cs", "html",
    "css", "github", "cloudflare", "vercel", "postman", "vscode", "bash", "nginx",
]


def cloud(t):
    """Icons scattered on a sunflower spiral, big and bright in the middle, small and faded at the edge."""
    import math
    W, H = 1000, 560
    cx, cy = W / 2, H / 2
    out = []
    n = len(CLOUD)
    for i, name in enumerate(CLOUD):
        k = i + 0.6
        r = 47 * math.sqrt(k)
        a = k * 2.39996  # golden angle
        x, y = cx + 1.65 * r * math.cos(a), cy + 0.98 * r * math.sin(a)
        size = 72 - 26 * i / (n - 1)
        op = 1 if i < 10 else (0.8 if i < 20 else 0.55)
        dur = 3.2 + (i * 7 % 10) / 4
        out.append(
            f'<g transform="translate({x - size / 2:.0f} {y - size / 2:.0f})" opacity="{op}">'
            f'<g class="fl" style="animation-duration:{dur:.2f}s;animation-delay:-{(i * 0.37) % dur:.2f}s">'
            f'<image href="{tech_icon(name)}" width="{size:.0f}" height="{size:.0f}"/></g></g>'
        )
    body = "\n  ".join(out)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tech stack: {", ".join(CLOUD)}">
  <title>Tech stack</title>
  <style>
    .fl {{ animation: fl ease-in-out infinite alternate; }}
    @keyframes fl {{ from {{ transform: translateY(-5px) }} to {{ transform: translateY(5px) }} }}
  </style>
  {body}
</svg>
'''


def square_icon(slug, colour):
    raw = fetch(f"https://cdn.jsdelivr.net/npm/simple-icons@11/icons/{slug}.svg", f"si-{slug}.svg").decode()
    path = re.search(r'<path d="([^"]+)"', raw).group(1)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
  <defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".18"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient></defs>
  <rect width="64" height="64" rx="15" fill="{colour}"/>
  <rect width="64" height="64" rx="15" fill="url(#s)"/>
  <g transform="translate(16 16) scale(1.3333)"><path d="{path}" fill="#FFFFFF"/></g>
</svg>
'''


if __name__ == "__main__":
    for name, theme in THEMES.items():
        (OUT / f"header-{name}.svg").write_text(header(theme), encoding="utf-8")
        (OUT / f"orgs-{name}.svg").write_text(orgs(theme), encoding="utf-8")
    (OUT / "stack-cloud.svg").write_text(cloud(THEMES["dark"]), encoding="utf-8")
    (OUT / "contact").mkdir(exist_ok=True)
    for name, (slug, colour) in CONTACTS.items():
        (OUT / "contact" / f"{name}.svg").write_text(round_icon(slug, colour), encoding="utf-8")
        (OUT / "contact" / f"{name}-square.svg").write_text(square_icon(slug, colour), encoding="utf-8")
    print("built header, orgs, stack cloud and contact icons")
