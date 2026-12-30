#!/usr/bin/env python3
"""Fetch real GitHub stats for the profile cards via GraphQL.

Written from scratch for Usama Abid's profile README.
Uses GITHUB_TOKEN (provided automatically by GitHub Actions).
Without a token it prints a message and exits 0, leaving sample data.
Output: profile/data/github.json
"""
import json
import os
import sys
import urllib.request
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "profile", "data", "github.json")
USERNAME = os.environ.get("PROFILE_USERNAME", "usamausama369")

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date contributionCount }
        }
      }
    }
  }
}
"""


def level(count):
    if count <= 0:
        return 0
    if count <= 2:
        return 1
    if count <= 5:
        return 2
    if count <= 9:
        return 3
    return 4


def main():
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        print("GITHUB_TOKEN not set; keeping sample data.")
        return 0

    payload = json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-cards-fetch",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)

    user = data["data"]["user"]
    contrib = user["contributionsCollection"]
    calendar = contrib["contributionCalendar"]

    weeks = []
    days = []  # (date, count) chronological
    for week in calendar["weeks"]:
        col = []
        for day in week["contributionDays"]:
            col.append(level(day["contributionCount"]))
            days.append((day["date"], day["contributionCount"]))
        while len(col) < 7:
            col.append(0)
        weeks.append(col)
    weeks = weeks[-52:]

    # streaks
    longest = run = 0
    for _, count in days:
        run = run + 1 if count > 0 else 0
        longest = max(longest, run)
    current = 0
    # allow today to still be empty without breaking the streak
    seq = days[:-1] if days and days[-1][1] == 0 else days
    for _, count in reversed(seq):
        if count > 0:
            current += 1
        else:
            break

    repos = user["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])
    lang_sizes = {}
    for node in repos["nodes"]:
        for edge in node["languages"]["edges"]:
            lang_sizes[edge["node"]["name"]] = lang_sizes.get(edge["node"]["name"], 0) + edge["size"]
    total_size = sum(lang_sizes.values()) or 1
    languages = [
        [name, round(size * 100 / total_size)]
        for name, size in sorted(lang_sizes.items(), key=lambda kv: -kv[1])[:5]
    ]

    out = {
        "stats": {
            "Commits": contrib["totalCommitContributions"],
            "PRs": contrib["totalPullRequestContributions"],
            "Issues": contrib["totalIssueContributions"],
            "Stars": stars,
            "Repos": repos["totalCount"],
        },
        "followers": user["followers"]["totalCount"],
        "languages": languages,
        "calendar": weeks,
        "total_contributions": calendar["totalContributions"],
        "current_streak": current,
        "longest_streak": longest,
        "fetched_on": str(date.today()),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print(f"Wrote {OUT}: {out['stats']}, streak {current}/{longest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
