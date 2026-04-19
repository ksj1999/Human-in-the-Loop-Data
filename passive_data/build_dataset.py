"""
Merges WornOnTV + Reddit passive labels into a unified ground truth CSV.
Usage: python build_dataset.py
Output: data/passive_ground_truth.csv
"""

import pandas as pd
import os


WORNONTV_CSV = "data/wornontv_labels.csv"
REDDIT_CSV = "data/reddit_labels.csv"
OUTPUT_CSV = "data/passive_ground_truth.csv"

# Coarse category mapping for normalization
CATEGORY_KEYWORDS = {
    "top": ["top", "blouse", "shirt", "tee", "sweater", "knit", "cardigan"],
    "dress": ["dress", "gown", "midi", "maxi", "mini"],
    "outerwear": ["coat", "jacket", "blazer", "trench", "parka"],
    "bottoms": ["skirt", "pants", "trousers", "shorts", "jeans"],
    "shoes": ["shoes", "heels", "boots", "sandals", "sneakers", "loafers"],
    "bag": ["bag", "purse", "clutch", "tote", "handbag"],
    "accessory": ["earrings", "necklace", "bracelet", "ring", "scarf", "hat", "beret", "belt"],
}


def infer_category(label: str) -> str:
    label_lower = label.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in label_lower for kw in keywords):
            return category
    return "other"


def load_wornontv() -> pd.DataFrame:
    if not os.path.exists(WORNONTV_CSV):
        print(f"  {WORNONTV_CSV} not found — skipping WornOnTV data")
        return pd.DataFrame()
    df = pd.read_csv(WORNONTV_CSV)
    df = df[df["item_label"].notna() & (df["item_label"] != "")]
    df["label"] = df["item_label"].str.strip()
    df["category"] = df["label"].apply(infer_category)
    return df[["label", "category", "character", "episode", "image_url", "source_url", "source"]]


def load_reddit() -> pd.DataFrame:
    if not os.path.exists(REDDIT_CSV):
        print(f"  {REDDIT_CSV} not found — skipping Reddit data")
        return pd.DataFrame()
    df = pd.read_csv(REDDIT_CSV)
    rows = []
    for _, row in df.iterrows():
        labels = str(row.get("community_labels", "")).split(";")
        for label in labels:
            label = label.strip()
            if label:
                rows.append({
                    "label": label,
                    "category": infer_category(label),
                    "character": "",
                    "episode": "",
                    "image_url": row.get("image_url", ""),
                    "source_url": row.get("post_url", ""),
                    "source": "reddit",
                })
    return pd.DataFrame(rows)


def build():
    print("Loading WornOnTV data...")
    wornontv = load_wornontv()
    print(f"  {len(wornontv)} items")

    print("Loading Reddit data...")
    reddit = load_reddit()
    print(f"  {len(reddit)} items")

    combined = pd.concat([wornontv, reddit], ignore_index=True)
    combined = combined.drop_duplicates(subset=["label", "source"])

    os.makedirs("data", exist_ok=True)
    combined.to_csv(OUTPUT_CSV, index=False)

    print(f"\nSaved {len(combined)} total passive labels to {OUTPUT_CSV}")
    print("\nCategory breakdown:")
    print(combined["category"].value_counts().to_string())
    print("\nSource breakdown:")
    print(combined["source"].value_counts().to_string())
    return combined


if __name__ == "__main__":
    build()
