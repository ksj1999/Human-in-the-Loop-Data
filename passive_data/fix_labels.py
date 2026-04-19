"""
Fixes wornontv_labels.csv in place:
  - Extracts character and clean item_label from the full title
  - Adds a clothing_type category column
Run: python passive_data/fix_labels.py
"""

import re
import pandas as pd

INPUT = "data/wornontv_labels.csv"
OUTPUT = "data/wornontv_labels.csv"

# Matches both ASCII apostrophe ' and Unicode right single quote '
APOSTROPHE = r"['\u2019\u2018\u02bc]"

CATEGORY_KEYWORDS = {
    "dress":      ["dress", "gown", "midi", "maxi", "mini", "sheath", "jumpsuit", "catsuit", "bodysuit"],
    "top":        ["top", "blouse", "shirt", "tee", "sweater", "knit", "cardigan", "polo", "hoodie", "bustier", "corset"],
    "outerwear":  ["coat", "jacket", "blazer", "trench", "parka", "cape", "kimono"],
    "bottoms":    ["skirt", "pants", "trousers", "shorts", "jeans", "pajamas"],
    "shoes":      ["shoes", "heels", "boots", "sandals", "sneakers", "loafers", "flats", "pumps"],
    "bag":        ["bag", "purse", "clutch", "tote", "handbag"],
    "accessory":  ["earrings", "necklace", "bracelet", "ring", "rings", "scarf", "hat", "beret",
                   "belt", "sunglasses", "brooch", "jewelry", "jewellery"],
    "suit":       ["suit", "blazer and pant", "blazer and skirt"],
}


def infer_category(label: str) -> str:
    label_lower = label.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in label_lower for kw in keywords):
            return category
    return "other"


def parse_title(title: str) -> tuple[str, str]:
    """
    Input:  "Emily's red blazer and vest on Emily in Paris"
    Output: ("Emily", "red blazer and vest")
    """
    # Remove "on Emily in Paris" suffix (case-insensitive)
    title = re.sub(r"\s+on Emily in Paris\s*$", "", title, flags=re.IGNORECASE).strip()

    # Split on first apostrophe-s: "Emily's" → ("Emily", "red blazer and vest")
    match = re.match(rf"^(.+?){APOSTROPHE}s\s+(.+)$", title, re.IGNORECASE)
    if match:
        return match.group(1).strip(), match.group(2).strip()

    # Fallback: no apostrophe found, return empty character
    return "", title.strip()


def main():
    df = pd.read_csv(INPUT)
    print(f"Loaded {len(df)} rows from {INPUT}")

    # Re-parse from source_url slug as fallback for item_label if needed
    parsed = df["item_label"].apply(parse_title)
    df["character"] = parsed.apply(lambda x: x[0])
    df["item_label"] = parsed.apply(lambda x: x[1])
    df["clothing_type"] = df["item_label"].apply(infer_category)

    # Drop the garbage description column
    df["description"] = ""

    df.to_csv(OUTPUT, index=False)
    print(f"Saved fixed CSV to {OUTPUT}\n")

    print("Sample output:")
    print(df[["character", "item_label", "clothing_type", "episode"]].head(15).to_string(index=False))

    print("\nClothing type breakdown:")
    print(df["clothing_type"].value_counts().to_string())

    print("\nCharacter breakdown:")
    print(df["character"].value_counts().head(10).to_string())


if __name__ == "__main__":
    main()
