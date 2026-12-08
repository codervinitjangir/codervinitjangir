"""Daily profile refresh, run by .github/workflows/profile.yml.

1. Pulls public numbers from the GitHub API and draws assets/generated/stats-{dark,light}.svg
2. Rewrites the open-source section of README.md between the OSS markers

Standard library only, so the workflow has nothing to install and nothing to break.
Needs GITHUB_TOKEN in the environment.
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from themes import THEMES, MONO, SANS  # noqa: E402

USER = os.environ.get("PROFILE_USER", "codervinitjangir")
TOKEN = os.environ["GITHUB_TOKEN"]
ROOT = Path(__file__).resolve().parent.parent
# Own orgs are not "open source contributions"
EXCLUDE_OWNERS = ["codervinitjangir", "SafetyRabbitLabs", "project-drishti-sih26"]

LANG_COLORS = {
    "Python": "#3572A5", "JavaScript": "#F1E05A", "TypeScript": "#3178C6", "Go": "#00ADD8",
    "C++": "#F34B7D", "C": "#555555", "C#": "#178600", "Java": "#B07219", "HTML": "#E34C26",
    "CSS": "#663399", "Shell": "#89E051", "PowerShell": "#012456", "Jupyter Notebook": "#DA5B0B",
    "Dockerfile": "#384D54", "Rust": "#DEA584", "Kotlin": "#A97BFF", "SCSS": "#C6538C",
}


def api(url, body=None):
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode() if body else None,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "profile-readme-updater",
        },
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            # 403/429 = rate limited, 5xx = GitHub hiccup: back off and retry
            if e.code not in (403, 429, 500, 502, 503, 504) or attempt == 3:
                raise
            wait = int(e.headers.get("Retry-After") or 15 * (attempt + 1))
            print(f"HTTP {e.code} on {url[:60]}..., retrying in {wait}s", file=sys.stderr)
            time.sleep(wait)


def graphql(query, **variables):
    data = api("https://api.github.com/graphql", {"query": query, "variables": variables})
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    return data["data"]


def search_prs(q, n):
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
        {"q": q, "sort": "updated", "order": "desc", "per_page": n}
    )
    return api(url)


# ───────────────────────────── data ─────────────────────────────
def collect():
    d = graphql(
        """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              totalCommitContributions
              restrictedContributionsCount
              contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
              commitContributionsByRepository(maxRepositories: 100) { repository { nameWithOwner } }
              pullRequestContributionsByRepository(maxRepositories: 100) { repository { nameWithOwner } }
            }
            repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
              nodes { languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
            }
          }
        }""",
        login=USER,
    )["user"]
    cc = d["contributionsCollection"]

    days = [day for w in cc["contributionCalendar"]["weeks"] for day in w["contributionDays"]]
    days.sort(key=lambda x: x["date"])
    longest = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        longest = max(longest, run)
    current = 0
    tail = days[:-1] if days and days[-1]["contributionCount"] == 0 else days  # today may be empty yet
    for day in reversed(tail):
        if not day["contributionCount"]:
            break
        current += 1

    repos = {r["repository"]["nameWithOwner"] for r in cc["commitContributionsByRepository"]}
    repos |= {r["repository"]["nameWithOwner"] for r in cc["pullRequestContributionsByRepository"]}

    langs = {}
    for node in d["repositories"]["nodes"]:
        for e in node["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]

    merged_public = search_prs(f"author:{USER} is:pr is:merged is:public", 1)["total_count"]

    return {
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs_merged": merged_public,
        "repos": len(repos),
        "current_streak": current,
        "active_days": sum(1 for day in days if day["contributionCount"]),
        "longest_streak": longest,
        "langs": sorted(langs.items(), key=lambda kv: -kv[1]),
    }


def md_text(s):
    s = s.strip()
    for ch in "\\|[]_*`<>":
        s = s.replace(ch, "\\" + ch)
    return s


def oss_lines():
    excl = " ".join(f"-user:{o}" for o in EXCLUDE_OWNERS)
    base = f"author:{USER} is:pr is:public {excl}"
    lines = []
    for item in search_prs(f"{base} is:merged", 6)["items"]:
        repo = item["repository_url"].split("/repos/")[1]
        when = dt.datetime.fromisoformat(item["closed_at"].replace("Z", "+00:00")).strftime("%b %Y")
        lines.append(f"| ✅ merged | [`{repo}`](https://github.com/{repo}) | [{md_text(item['title'])}]({item['html_url']}) | {when} |")
    for item in search_prs(f"{base} is:open", 3)["items"]:
        repo = item["repository_url"].split("/repos/")[1]
        when = dt.datetime.fromisoformat(item["created_at"].replace("Z", "+00:00")).strftime("%b %Y")
        lines.append(f"| 🟡 in review | [`{repo}`](https://github.com/{repo}) | [{md_text(item['title'])}]({item['html_url']}) | {when} |")
    return lines


# ───────────────────────────── drawing ─────────────────────────────
def stats_svg(s, t, today):
    W, H = 1200, 270
    tiles = [
        (f"{s['contributions']:,}", "contributions", "last 12 months"),
        (f"{s['commits']:,}", "commits", "last 12 months"),
        (f"{s['prs_merged']:,}", "PRs merged", "public, all time"),
        (f"{s['repos']:,}", "repos contributed", "last 12 months"),
        (f"{s['active_days']}", "active days", "last 12 months"),
        (f"{s['longest_streak']}d", "longest streak", "last 12 months"),
    ]
    tw = (W - 80) / len(tiles)
    out = []
    for i, (val, label, sub) in enumerate(tiles):
        x = 40 + i * tw
        if i:
            out.append(f'<line x1="{x:.0f}" y1="70" x2="{x:.0f}" y2="150" stroke="{t["border"]}"/>')
        colour = t["gold"] if i % 2 == 0 else t["red"]
        out.append(
            f'<text class="v" style="animation-delay:{0.1 * i:.1f}s" x="{x + 20:.0f}" y="112" font-family="{SANS}" font-size="34" font-weight="800" fill="{colour}">{escape(val)}</text>'
            f'<text x="{x + 20:.0f}" y="134" font-family="{SANS}" font-size="14" font-weight="600" fill="{t["text"]}">{escape(label)}</text>'
            f'<text x="{x + 20:.0f}" y="152" font-family="{MONO}" font-size="11.5" fill="{t["muted"]}">{escape(sub)}</text>'
        )

    total = sum(v for _, v in s["langs"]) or 1
    top = s["langs"][:6]
    other = total - sum(v for _, v in top)
    segs = top + ([("Other", other)] if other / total >= 0.005 else [])
    bx, by, bw = 40, 186, W - 80
    out.append(f'<clipPath id="bar"><rect x="{bx}" y="{by}" width="{bw}" height="10" rx="5"/></clipPath><g clip-path="url(#bar)">')
    x = bx
    for name, v in segs:
        w = bw * v / total
        out.append(f'<rect x="{x:.1f}" y="{by}" width="{w + 0.5:.1f}" height="10" fill="{LANG_COLORS.get(name, t["muted"])}"/>')
        x += w
    out.append("</g>")
    lx = bx
    for name, v in segs:
        label = f"{name} {100 * v / total:.1f}%"
        out.append(
            f'<circle cx="{lx + 5}" cy="{by + 34}" r="5" fill="{LANG_COLORS.get(name, t["muted"])}"/>'
            f'<text x="{lx + 16}" y="{by + 38}" font-family="{MONO}" font-size="12.5" fill="{t["muted"]}">{escape(label)}</text>'
        )
        lx += 16 + len(label) * 7.6 + 22

    body = "\n  ".join(out)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub activity for {USER}">
  <title>GitHub activity · {USER}</title>
  <style>.v {{ opacity: 0; animation: in .6s ease-out forwards; }} @keyframes in {{ to {{ opacity: 1 }} }}</style>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="40" y="46" font-family="{SANS}" font-size="18" font-weight="800" fill="{t["text"]}">Telemetry <tspan font-weight="400" fill="{t["muted"]}">· live from the GitHub API</tspan></text>
  <text x="{W - 40}" y="46" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t["muted"]}"><tspan fill="{t["green"]}">●</tspan> refreshed {today} by GitHub Actions</text>
  {body}
</svg>
'''


def main():
    today = dt.date.today().isoformat()
    s = collect()
    gen = ROOT / "assets" / "generated"
    gen.mkdir(parents=True, exist_ok=True)
    for name, theme in THEMES.items():
        (gen / f"stats-{name}.svg").write_text(stats_svg(s, theme, today), encoding="utf-8")

    # The OSS table is best-effort: if search is rate limited, keep yesterday's table.
    try:
        lines = oss_lines()
    except Exception as e:  # noqa: BLE001
        print(f"open-source table skipped: {e}", file=sys.stderr)
        lines = None
    if lines:
        readme = ROOT / "README.md"
        text = readme.read_text(encoding="utf-8")
        table = "| status | project | pull request | date |\n|:--|:--|:--|:--|\n" + "\n".join(lines)
        text = re.sub(
            r"(<!-- OSS:START -->).*?(<!-- OSS:END -->)",
            lambda m: f"{m.group(1)}\n{table}\n{m.group(2)}",
            text,
            flags=re.S,
        )
        readme.write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in s.items() if k != "langs"}), s["langs"][:6])


if __name__ == "__main__":
    main()
