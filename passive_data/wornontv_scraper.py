"""
Scrapes WornOnTV.net for Emily in Paris outfit labels.
Outputs: data/wornontv_labels.csv
"""

import re
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import os

BASE_URL = "https://wornontv.net"
SEARCH_QUERY = "emily+in+paris"
HEADERS = {"User-Agent": "Mozilla/5.0 (research project)"}
DELAY = 1.5  # seconds between requests

# Matches individual item URLs like https://wornontv.net/567663/
ITEM_URL_RE = re.compile(r"^https://wornontv\.net/\d+/$")


def get_outfit_urls(max_pages: int = 20) -> list[str]:
    """Collect all individual outfit URLs from paginated search results."""
    outfit_urls = []
    for page in range(1, max_pages + 1):
        if page == 1:
            url = f"{BASE_URL}/?s={SEARCH_QUERY}"
        else:
            url = f"{BASE_URL}/page/{page}/?s={SEARCH_QUERY}"

        print(f"  Fetching listing page {page}: {url}")
        resp = requests.get(url, headers=HEADERS)
        if resp.status_code == 404:
            break

        soup = BeautifulSoup(resp.text, "html.parser")
        found = [
            a["href"] for a in soup.find_all("a", href=True)
            if ITEM_URL_RE.match(a["href"])
        ]
        # deduplicate within page
        found = list(dict.fromkeys(found))

        if not found:
            break

        outfit_urls.extend(found)
        time.sleep(DELAY)

    return list(dict.fromkeys(outfit_urls))  # global dedup


def parse_outfit_detail(url: str) -> dict | None:
    """Extract label data from a single outfit detail page."""
    try:
        resp = requests.get(url, headers=HEADERS)
        soup = BeautifulSoup(resp.text, "html.parser")

        # Title: "Emily's red blazer and vest on Emily in Paris"
        title_tag = soup.find("h1")
        title_text = title_tag.get_text(strip=True) if title_tag else ""

        character = ""
        item_label = title_text
        # Handle both "Emily's" and "Emily Cooper's"
        match = re.match(r"^(.+?)'s (.+?) on Emily in Paris", title_text, re.IGNORECASE)
        if match:
            character = match.group(1).strip()
            item_label = match.group(2).strip()

        # Episode: look for pattern like "5x10" or "Season 5"
        episode = ""
        page_text = soup.get_text(" ")
        ep_match = re.search(r"\b(\d+x\d+)\b", page_text)
        if ep_match:
            episode = ep_match.group(1)
        else:
            season_match = re.search(r"Season\s*(\d+)[,\s]+Episode\s*(\d+)", page_text, re.IGNORECASE)
            if season_match:
                episode = f"{season_match.group(1)}x{season_match.group(2)}"

        # Brand/product details from "Outfit Details" section
        description = ""
        for tag in soup.find_all(["ul", "p"]):
            text = tag.get_text(" ", strip=True)
            if any(kw in text.lower() for kw in ["blazer", "dress", "shoes", "bag", "vest", "top", "skirt", "pants", "coat"]):
                description = text[:300]
                break

        # Primary image
        img = soup.find("img", src=re.compile(r"uploads\.wornontv\.net"))
        image_url = img["src"] if img else ""

        return {
            "source_url": url,
            "character": character,
            "item_label": item_label,
            "episode": episode,
            "description": description,
            "image_url": image_url,
            "source": "wornontv",
        }
    except Exception as e:
        print(f"  Failed {url}: {e}")
        return None


def run(max_items: int = 200) -> pd.DataFrame:
    print("Collecting outfit URLs from search results...")
    outfit_urls = get_outfit_urls(max_pages=20)
    outfit_urls = outfit_urls[:max_items]
    print(f"  Found {len(outfit_urls)} outfit URLs — scraping details...")

    rows = []
    for i, url in enumerate(outfit_urls):
        print(f"  [{i+1}/{len(outfit_urls)}] {url}")
        row = parse_outfit_detail(url)
        if row:
            rows.append(row)
        time.sleep(DELAY)

    return pd.DataFrame(rows)


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    df = run(max_items=200)
    df.to_csv("data/wornontv_labels.csv", index=False)
    print(f"\nSaved {len(df)} rows to data/wornontv_labels.csv")
    if not df.empty:
        print(df[["character", "item_label", "episode"]].head(10))
