"""Daily profile refresh, run by .github/workflows/profile.yml.

Pulls public numbers from the GitHub API and draws, in dark and light versions:
  assets/generated/stats-*.svg     GitHub stats card
  assets/generated/streak-*.svg    streak card
  assets/generated/project-*.svg   latest project card
  assets/generated/contrib-*.svg   top open-source contributions card
  assets/generated/graph-*.svg     last 31 days contribution graph
  assets/generated/quote-*.svg     thought of the day

Standard library only, so the workflow has nothing to install and nothing to break.
Needs GITHUB_TOKEN in the environment.
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from themes import THEMES  # noqa: E402
import cards  # noqa: E402

USER = os.environ.get("PROFILE_USER", "codervinitjangir")
TOKEN = os.environ["GITHUB_TOKEN"]
ROOT = Path(__file__).resolve().parent.parent

LANG_COLORS = {
    "Python": "#3572A5", "JavaScript": "#F1E05A", "TypeScript": "#3178C6", "Go": "#00ADD8",
    "C++": "#F34B7D", "C": "#555555", "C#": "#178600", "Java": "#B07219", "HTML": "#E34C26",
    "CSS": "#663399", "Shell": "#89E051", "Jupyter Notebook": "#DA5B0B", "Rust": "#DEA584",
}

# Shown on the "latest project" card when a repo has no GitHub description.
# Repos with neither are skipped, so half-finished experiments never show up.
DESCRIPTIONS = {
    "sahayak": "Real-time roadside help. When a vehicle breaks down, it finds nearby mechanics who are free and can do that exact job, then sends one.",
    "pollmeter": "Live classroom quizzes and polls for colleges, with analytics so faculty can see who is keeping up.",
    "DominoGuard": "Privacy-first security simulator that shows how one hacked account can knock over all the others.",
    "currency-converter": "FluxCurrency: a fast currency converter PWA that keeps working offline.",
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


def search(q, n=1):
    return api("https://api.github.com/search/issues?" + urllib.parse.urlencode({"q": q, "per_page": n}))


def nice(date):
    d = dt.date.fromisoformat(date[:10])
    return f"{d:%b} {d.day}, {d.year}"


# ───────────────────────────── data ─────────────────────────────
def collect():
    d = graphql(
        """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              totalCommitContributions
              totalIssueContributions
              contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
              commitContributionsByRepository(maxRepositories: 100) { repository { nameWithOwner } }
              pullRequestContributionsByRepository(maxRepositories: 100) { repository { nameWithOwner } }
            }
            repositories(first: 30, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC,
                         orderBy: {field: PUSHED_AT, direction: DESC}) {
              nodes { name nameWithOwner description pushedAt stargazerCount forkCount primaryLanguage { name } }
            }
          }
        }""",
        login=USER,
    )["user"]
    cc = d["contributionsCollection"]

    days = sorted((day for w in cc["contributionCalendar"]["weeks"] for day in w["contributionDays"]), key=lambda x: x["date"])

    # streaks (today may still be empty, so it doesn't break the current streak)
    longest, longest_end, run = 0, None, 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        if run > longest:
            longest, longest_end = run, day["date"]
    tail = days[:-1] if days[-1]["contributionCount"] == 0 else days
    current = 0
    for day in reversed(tail):
        if not day["contributionCount"]:
            break
        current += 1

    def span(end, length):
        if not length:
            return "no active streak"
        start = (dt.date.fromisoformat(end) - dt.timedelta(days=length - 1)).isoformat()
        return nice(start) if length == 1 else f"{nice(start)[:-6]} - {nice(end)[:-6]}"

    repos = {r["repository"]["nameWithOwner"] for r in cc["commitContributionsByRepository"]}
    repos |= {r["repository"]["nameWithOwner"] for r in cc["pullRequestContributionsByRepository"]}

    # open-source PRs to other people's public repos, grouped by repo
    ext = search(f"author:{USER} is:pr is:public -user:{USER}", 100)
    by_repo = {}
    for item in ext["items"]:
        name = "/".join(item["repository_url"].split("/")[-2:])
        r = by_repo.setdefault(name, {"name": name, "total": 0, "merged": 0})
        r["total"] += 1
        r["merged"] += bool(item.get("pull_request", {}).get("merged_at"))
    known = {"pgmpy", "processing", "sktime", "openml", "ossf"}  # break ties toward well-known orgs
    top = sorted(by_repo.values(), key=lambda r: (-r["merged"], -r["total"], r["name"].split("/")[0] not in known, r["name"]))

    project = None
    for node in d["repositories"]["nodes"]:
        if node["name"] == USER:
            continue
        desc = node["description"] or DESCRIPTIONS.get(node["name"])
        if desc:
            project = {
                "name": node["nameWithOwner"], "description": desc, "pushed": nice(node["pushedAt"]),
                "language": (node["primaryLanguage"] or {}).get("name"),
                "stars": node["stargazerCount"], "forks": node["forkCount"],
            }
            break

    return {
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "range": f"{nice(days[0]['date'])} - Present",
        "commits": cc["totalCommitContributions"],
        "issues": cc["totalIssueContributions"],
        "prs_total": search(f"author:{USER} is:pr is:public")["total_count"],
        "prs_merged": search(f"author:{USER} is:pr is:merged is:public")["total_count"],
        "repos": len(repos),
        "current_streak": current,
        "current_range": span(tail[-1]["date"], current),
        "longest_streak": longest,
        "longest_range": span(longest_end, longest) if longest else "no streak yet",
        "top": top,
        "project": project,
        "last31": days[-31:],
    }


def main():
    today = dt.date.today()
    s = collect()
    quotes = json.loads((ROOT / "scripts" / "quotes.json").read_text(encoding="utf-8"))
    quote = quotes[today.toordinal() % len(quotes)]

    gen = ROOT / "assets" / "generated"
    gen.mkdir(parents=True, exist_ok=True)
    for name, t in THEMES.items():
        out = {
            "stats": cards.stats_card(s, t),
            "streak": cards.streak_card(s, t),
            "contrib": cards.contrib_card(s["top"], t),
            "graph": cards.graph_card(s["last31"], t),
            "quote": cards.quote_card(quote, t),
        }
        if s["project"]:
            out["project"] = cards.project_card(s["project"], t, LANG_COLORS)
        for kind, svg in out.items():
            (gen / f"{kind}-{name}.svg").write_text(svg, encoding="utf-8")

    print(json.dumps({k: v for k, v in s.items() if k not in ("last31",)}, indent=1))


if __name__ == "__main__":
    main()
