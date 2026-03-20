"""
reddit-saved-fetcher
Fetches all saved posts from a Reddit account using browser session cookies.
No API key required.
"""

import requests
import csv
import time

# ─── CONFIG ──────────────────────────────────────────────────────────────────
# Your Reddit username (without u/)
USERNAME = "YOUR_USERNAME"

# Get these from your browser while logged into reddit.com:
#   Firefox: F12 → Storage → Cookies → https://www.reddit.com
#   Chrome:  F12 → Application → Cookies → https://www.reddit.com
SESSION_COOKIE = "PASTE_reddit_session_HERE"
TOKEN_V2       = "PASTE_token_v2_HERE"
LOID           = "PASTE_loid_HERE"

# Output file
OUTPUT_FILE = "saved_posts.csv"

# Set to True to also include saved comments (not just posts)
INCLUDE_COMMENTS = False
# ─────────────────────────────────────────────────────────────────────────────

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Cookie": f"reddit_session={SESSION_COOKIE}; token_v2={TOKEN_V2}; loid={LOID}",
    "Accept": "application/json",
}

def fetch_saved():
    saved = []
    after = None
    page = 0

    while True:
        url = f"https://www.reddit.com/user/{USERNAME}/saved.json?limit=100"
        if after:
            url += f"&after={after}"

        res = requests.get(url, headers=HEADERS)

        if res.status_code == 403:
            print("Error: Reddit returned 403 Forbidden.")
            print("Your cookies may have expired. Log into Reddit and copy fresh cookie values.")
            break
        if not res.ok:
            print(f"Error: HTTP {res.status_code}")
            break

        data = res.json()
        children = data["data"]["children"]

        for c in children:
            d = c["data"]
            kind = c["kind"]  # "t3" = post, "t1" = comment

            if kind == "t1" and not INCLUDE_COMMENTS:
                continue

            thumb = d.get("thumbnail", "").replace("&amp;", "&")
            if thumb in ("self", "default", "nsfw", "spoiler", ""):
                thumb = ""

            saved.append({
                "title":     d.get("title") or d.get("body", "")[:120],
                "url":       "https://reddit.com" + d.get("permalink", ""),
                "subreddit": d.get("subreddit", ""),
                "type":      "comment" if kind == "t1" else "post",
                "thumbnail": thumb,
            })

        after = data["data"]["after"]
        page += 1
        print(f"  page {page} — {len(saved)} items fetched so far...")

        if not after or not children:
            break

        time.sleep(0.7)  # be polite to Reddit's servers

    return saved


def main():
    print(f"Fetching saved posts for u/{USERNAME}...")
    saved = fetch_saved()

    if not saved:
        print("Nothing fetched. Check your username and cookies.")
        return

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "url", "subreddit", "type", "thumbnail"])
        writer.writeheader()
        writer.writerows(saved)

    print(f"\nDone — {len(saved)} items saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
