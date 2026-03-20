# reddit-saved-fetcher

Export all your Reddit saved posts to a self-contained HTML viewer — no API key required.

![viewer screenshot placeholder]

## What it does

- Fetches every saved post from your Reddit account using browser session cookies
- Builds a local HTML file with all your posts embedded — no server, no internet needed to browse it
- Thumbnails included where Reddit provides them
- Filter by subreddit, search by title, hide posts you don't want, export links

## Why cookies instead of the API?

Reddit locked down API access in 2023 and now requires new app approvals that are difficult or impossible to get for personal scripts. This tool authenticates using the same session cookies your browser already has, so no approval process is needed.

## Requirements

- Python 3.8+
- `requests` library

Install the dependency:

```bash
pip3 install requests
```

## Setup

### 1. Get your session cookies

Log into [reddit.com](https://reddit.com) in your browser, then open DevTools:

- **Firefox**: F12 → Storage tab → Cookies → `https://www.reddit.com`
- **Chrome**: F12 → Application tab → Cookies → `https://www.reddit.com`

Find and copy the values for these three cookies:

| Cookie name | Description |
|---|---|
| `reddit_session` | Your main session token |
| `token_v2` | OAuth token |
| `loid` | Logged-in user ID |

### 2. Configure fetch.py

Open `fetch.py` and fill in the top section:

```python
USERNAME       = "your_reddit_username"
SESSION_COOKIE = "paste_reddit_session_value_here"
TOKEN_V2       = "paste_token_v2_value_here"
LOID           = "paste_loid_value_here"
```

### 3. Fetch your saved posts

```bash
python3 fetch.py
```

This creates `saved_posts.csv` in the same directory. For large collections it may take a minute — Reddit's API is paged at 100 posts per request and the script adds a small delay between pages to avoid rate limiting.

### 4. Build the viewer

```bash
python3 build_viewer.py
```

This creates `viewer.html`. Open it in any browser — everything is self-contained.

## Viewer features

- **Subreddit sidebar** — click any subreddit to filter to just those posts
- **Search** — filter by title text
- **List / Grid view** — grid view is good for image-heavy subreddits
- **Hide posts** — click × on any post to hide it; hidden posts persist across sessions via localStorage
- **Undo** — undo the last hide
- **Export / Copy links** — export filtered links as plain text

## Notes

- **Cookies expire** — if your cookies expire before you run the script, log out and back into Reddit and copy fresh values
- **2FA accounts** — cookie auth works regardless of whether you have 2FA enabled (unlike password-based auth)
- **Comments** — saved comments are fetched but excluded by default. Set `INCLUDE_COMMENTS = True` in `fetch.py` to include them
- **localStorage** — hidden posts are stored in your browser's localStorage, tied to that specific browser. Clearing browser data will reset them, but your posts are always safe in the HTML file

## License

MIT
