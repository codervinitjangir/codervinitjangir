"""Daily profile refresh, run by .github/workflows/profile.yml.

Draws, in dark and light versions:
  assets/generated/graph-*.svg   contributions over the last 31 days (GitHub API)
  assets/generated/quote-*.svg   thought of the day (next quote from scripts/quotes.json)

Standard library only, so the workflow has nothing to install and nothing to break.
Needs GITHUB_TOKEN in the environment.
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from themes import THEMES  # noqa: E402
import cards  # noqa: E402

USER = os.environ.get("PROFILE_USER", "codervinitjangir")
TOKEN = os.environ["GITHUB_TOKEN"]
ROOT = Path(__file__).resolve().parent.parent


def graphql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": "profile-readme-updater"},
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
            if data.get("errors"):
                raise RuntimeError(data["errors"])
            return data["data"]
        except urllib.error.HTTPError as e:
            # 403/429 = rate limited, 5xx = GitHub hiccup: back off and retry
            if e.code not in (403, 429, 500, 502, 503, 504) or attempt == 3:
                raise
            wait = int(e.headers.get("Retry-After") or 15 * (attempt + 1))
            print(f"HTTP {e.code}, retrying in {wait}s", file=sys.stderr)
            time.sleep(wait)


def last_31_days():
    weeks = graphql(
        """query($login: String!) { user(login: $login) { contributionsCollection {
             contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }""",
        login=USER,
    )["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = sorted((d for w in weeks for d in w["contributionDays"]), key=lambda d: d["date"])
    return days[-31:]


def main():
    today = dt.date.today()
    days = last_31_days()
    quotes = json.loads((ROOT / "scripts" / "quotes.json").read_text(encoding="utf-8"))
    quote = quotes[today.toordinal() % len(quotes)]  # a different quote every day

    gen = ROOT / "assets" / "generated"
    gen.mkdir(parents=True, exist_ok=True)
    for name, t in THEMES.items():
        (gen / f"graph-{name}.svg").write_text(cards.graph_card(days, t), encoding="utf-8")
        (gen / f"quote-{name}.svg").write_text(cards.quote_card(quote, t), encoding="utf-8")
    print(f"{days[0]['date']}..{days[-1]['date']}: {sum(d['contributionCount'] for d in days)} contributions; quote: {quote['author']}")


if __name__ == "__main__":
    main()
