#!/usr/bin/env python3
"""Fetch an AniList user's anime list into a local JSON file.

The output is personal data and is intentionally written under data/, which
is excluded from Git by .gitignore. Never commit the output to a public repo.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

API_URL = "https://graphql.anilist.co"
QUERY = """
query ($userName: String!, $page: Int) {
  Page(page: $page, perPage: 50) {
    pageInfo { currentPage hasNextPage }
    mediaList(userName: $userName, type: ANIME) {
      id
      status
      score
      progress
      repeat
      updatedAt
      media {
        id
        title { romaji english native }
        format
        episodes
        seasonYear
      }
    }
  }
}
"""


def fetch_page(username: str, page: int, token: str | None) -> dict:
    payload = json.dumps({
        "query": QUERY,
        "variables": {"userName": username, "page": page},
    }).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(API_URL, data=payload, headers=headers, method="POST")
    try:
        with urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"AniList returned HTTP {exc.code}: {detail}") from exc
    except URLError as exc:
        raise RuntimeError(f"Could not reach AniList: {exc.reason}") from exc

    if result.get("errors"):
        messages = "; ".join(e.get("message", "Unknown GraphQL error")
                             for e in result["errors"])
        raise RuntimeError(f"AniList GraphQL error: {messages}")
    if not result.get("data"):
        raise RuntimeError("AniList returned no data. Check the username and profile visibility.")
    return result["data"]["Page"]


def main() -> int:
    username = sys.argv[1].strip() if len(sys.argv) > 1 else os.getenv("ANILIST_USERNAME", "").strip()
    if not username:
        print("Usage: python sync.py <AniList-username>  (or set ANILIST_USERNAME)", file=sys.stderr)
        return 2

    # Optional token is read from the environment only; it is never written to disk.
    token = os.getenv("ANILIST_TOKEN")
    entries = []
    page = 1
    while True:
        result = fetch_page(username, page, token)
        entries.extend(result["mediaList"])
        if not result["pageInfo"]["hasNextPage"]:
            break
        page += 1
        time.sleep(0.5)

    output = {
        "username": username,
        "synced_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "entry_count": len(entries),
        "anime": entries,
    }
    destination = Path("data") / "anilist.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Sync successful: {len(entries)} anime entries saved locally to {destination}.")
    print("Personal data was not uploaded or committed.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(f"Sync failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
