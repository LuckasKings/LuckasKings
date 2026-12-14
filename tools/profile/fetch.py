"""Fetches live GitHub profile statistics for LuckasKings using the GraphQL API.

Uses Python standard library only so the GitHub Actions workflow needs no pip dependencies.
Requires PROFILE_TOKEN or GITHUB_TOKEN in the environment; if absent, preserves existing stats.json.
"""

from __future__ import annotations

import datetime
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA_PATH = HERE / "data" / "stats.json"
LOGIN = "LuckasKings"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers {
      totalCount
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      nodes {
        name
        stargazerCount
        forkCount
        isPrivate
        url
        homepageUrl
      }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
      }
    }
  }
}
"""


def fetch_github_stats(token: str, login: str = LOGIN) -> dict:
    """Query GitHub GraphQL API for profile metrics and featured repositories."""
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{login}-profile-updater",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8"))

    if "errors" in body:
        raise RuntimeError(f"GitHub GraphQL returned errors: {body['errors']}")

    user = body["data"]["user"]
    nodes = user["repositories"]["nodes"]
    public_nodes = [n for n in nodes if not n.get("isPrivate", False)]

    repo_map: dict[str, dict] = {}
    for target, fallback_home in (
        ("conecte_sus", "https://contecte-sus-lucasleodata.streamlit.app/"),
        ("studyathon_2026", "https://studyathon-2026-coracao-gauderio.streamlit.app/"),
    ):
        match = next((n for n in public_nodes if n["name"] == target), None)
        if match:
            repo_map[target] = {
                "stars": match["stargazerCount"],
                "forks": match["forkCount"],
                "url": match["url"],
                "homepage": match["homepageUrl"] or fallback_home,
            }
        else:
            repo_map[target] = {
                "stars": 0,
                "forks": 0,
                "url": f"https://github.com/{login}/{target}",
                "homepage": fallback_home,
            }

    return {
        "fetched_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "login": login,
        "member_since": user["createdAt"][:10],
        "public_repos": len(public_nodes),
        "followers": user["followers"]["totalCount"],
        "total_stars": sum(n["stargazerCount"] for n in public_nodes),
        "total_forks": sum(n["forkCount"] for n in public_nodes),
        "contributions_last_year": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "total_commit_contributions": user["contributionsCollection"]["totalCommitContributions"],
        "repos": repo_map,
    }


def main() -> int:
    token = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        print("Warning: PROFILE_TOKEN / GITHUB_TOKEN not set; keeping existing stats.json.", file=sys.stderr)
        return 0

    try:
        stats = fetch_github_stats(token)
    except (urllib.error.URLError, RuntimeError, KeyError) as exc:
        print(f"Warning: failed to refresh GitHub stats ({exc}); keeping existing stats.json.", file=sys.stderr)
        return 0

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {DATA_PATH} (contributions={stats['contributions_last_year']}, stars={stats['total_stars']}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
