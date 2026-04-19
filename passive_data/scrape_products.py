"""
Re-scrapes each WornOnTV detail page to extract actual product data
(brand name + product description) from the Outfit Details section.

Input:  data/wornontv_labels.csv  (uses source_url, character, episode columns)
Output: data/wornontv_products.csv  (one row per clothing item per outfit)
"""

import re
import time
import requests
from bs4 import BeautifulSoup
import pandas as pd
import os

HEADERS = {"User-Agent": "Mozilla/5.0 (research project)"}
DELAY = 1.2

# Matches "Vest: Red stretch wool gabardine suit vest by Barbara Bui"
PRODUCT_RE = re.compile(r"^(.+?):\s*(.+?)\s+by\s+(.+)$", re.IGNORECASE)


def extract_products(url: str, character: str, episode: str, outfit_image: str) -> list[dict]:
    """
    Returns one dict per clothing item found in the Outfit Details section.
    """
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")

        rows = []

        # Strategy 1: look for <li> or <p> tags containing "by" in the pattern
        candidates = soup.find_all(["li", "p"])
        for tag in candidates:
            text = tag.get_text(" ", strip=True)
            m = PRODUCT_RE.match(text)
            if m:
                item_type   = m.group(1).strip()
                product_name = m.group(2).strip()
                brand       = m.group(3).strip()

                # Skip nav/footer noise (brand names wouldn't be >50 chars)
                if len(brand) > 60 or len(item_type) > 40:
                    continue

                rows.append({
                    "source_url":   url,
                    "character":    character,
                    "episode":      episode,
                    "outfit_image": outfit_image,
                    "item_type":    item_type,
                    "product_name": product_name,
                    "brand":        brand,
                    "label":        f"{item_type}: {product_name} by {brand}",
                    "source":       "wornontv",
                })

        return rows

    except Exception as e:
        print(f"  ERROR {url}: {e}")
        return []


def run():
    df_meta = pd.read_csv("data/wornontv_labels.csv")
    print(f"Loaded {len(df_meta)} outfit URLs to re-scrape\n")

    all_rows = []
    for i, row in df_meta.iterrows():
        url       = row["source_url"]
        character = row.get("character", "")
        episode   = row.get("episode", "")
        img       = row.get("image_url", "")

        print(f"[{i+1}/{len(df_meta)}] {url}")
        products = extract_products(url, character, episode, img)

        if products:
            print(f"  → {len(products)} items: {[p['item_type'] for p in products]}")
        else:
            print(f"  → no structured products found")

        all_rows.extend(products)
        time.sleep(DELAY)

    df_out = pd.DataFrame(all_rows)
    os.makedirs("data", exist_ok=True)
    df_out.to_csv("data/wornontv_products.csv", index=False)

    print(f"\nSaved {len(df_out)} product rows to data/wornontv_products.csv")
    if not df_out.empty:
        print("\nSample:")
        print(df_out[["character", "episode", "item_type", "brand", "product_name"]].head(15).to_string(index=False))
        print("\nItem type breakdown:")
        print(df_out["item_type"].value_counts().head(15).to_string())
        print("\nTop brands:")
        print(df_out["brand"].value_counts().head(10).to_string())


if __name__ == "__main__":
    run()
