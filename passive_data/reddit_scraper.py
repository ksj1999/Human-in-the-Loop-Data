"""
Scrapes r/EmilyInParis for community outfit identification posts.

Setup: Create a free Reddit app at https://www.reddit.com/prefs/apps
       Set REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT in .env
Outputs: data/reddit_labels.csv
"""

import praw
import pandas as pd
import re
import os
from dotenv import load_dotenv

load_dotenv()

SUBREDDIT = "EmilyInParis"
# Keywords that signal outfit/item identification posts
ITEM_KEYWORDS = re.compile(
    r"\b(wearing|outfit|dress|coat|bag|shoes|top|jacket|skirt|pants|blouse|boots|heels|earrings|necklace|accessory|accessories|brand|where.*(find|buy|get))\b",
    re.IGNORECASE,
)


def build_client() -> praw.Reddit:
    return praw.Reddit(
        client_id=os.environ["REDDIT_CLIENT_ID"],
        client_secret=os.environ["REDDIT_CLIENT_SECRET"],
        user_agent=os.environ.get("REDDIT_USER_AGENT", "hitl-research-bot/0.1"),
        read_only=True,
    )


def extract_items_from_text(text: str) -> list[str]:
    """Heuristic: pull out noun phrases that look like clothing item names."""
    # Simple extraction — captures capitalized multi-word phrases or quoted text
    quoted = re.findall(r'"([^"]{3,60})"', text)
    capitalized = re.findall(r'\b([A-Z][a-z]+(?: [A-Z][a-z]+)+)\b', text)
    return list(set(quoted + capitalized))


def scrape(max_posts: int = 300) -> pd.DataFrame:
    reddit = build_client()
    sub = reddit.subreddit(SUBREDDIT)

    rows = []
    seen_ids = set()

    # Pull from multiple feeds for coverage
    feeds = [
        sub.search("outfit OR wearing OR brand OR where find", limit=max_posts // 3, sort="relevance"),
        sub.hot(limit=max_posts // 3),
        sub.top(time_filter="all", limit=max_posts // 3),
    ]

    for feed in feeds:
        for post in feed:
            if post.id in seen_ids:
                continue
            seen_ids.add(post.id)

            text = f"{post.title} {post.selftext}"
            if not ITEM_KEYWORDS.search(text):
                continue

            # Collect top-level comments that look like item identifications
            post.comments.replace_more(limit=0)
            comment_labels = []
            for comment in post.comments.list()[:20]:
                if ITEM_KEYWORDS.search(comment.body):
                    items = extract_items_from_text(comment.body)
                    comment_labels.extend(items)

            rows.append({
                "post_id": post.id,
                "title": post.title,
                "post_url": f"https://reddit.com{post.permalink}",
                "image_url": post.url if post.url.endswith((".jpg", ".jpeg", ".png", ".gif")) else "",
                "raw_text": post.selftext[:500],
                "community_labels": "; ".join(comment_labels[:10]),
                "upvotes": post.score,
                "source": "reddit",
            })

    df = pd.DataFrame(rows)
    return df


if __name__ == "__main__":
    import os
    os.makedirs("data", exist_ok=True)
    df = scrape(max_posts=300)
    df.to_csv("data/reddit_labels.csv", index=False)
    print(f"Saved {len(df)} rows to data/reddit_labels.csv")
    print(df[["title", "community_labels"]].head(10))
