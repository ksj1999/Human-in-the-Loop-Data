# Project Progress — LLMs as a Proxy for Vision-Based Tasks in HITL Systems
**Team:** SeongJun Kwon, Harshavardhan Shahi

---

## Deadlines
| Date | Milestone |
|------|-----------|
| ~~March 18~~ | ~~Milestone 1 Report~~ ✅ |
| ~~April 3~~ | ~~Milestone 2 Report~~ ✅ |
| ~~April 1~~ | ~~Midterm Project Discussion~~ ✅ |
| **April 20/22** | **Project Presentation** ← next |
| **April 24** | **Project Report Due** |

---

## Project Goals
1. Evaluate how well multimodal LLMs (Gemini, ChatGPT, Claude) perform as a proxy for object recognition/labeling in TV show images
2. Evaluate how much passive crowdsourcing enhances labeling accuracy, and where it helps most

**Show:** Emily in Paris
**Scope:** Clothes and accessories visible in images (not raw video)
**Models:** Off-the-shelf multimodal LLMs via OpenRouter (free tier)

---

## What's Been Built

### Streamlit App (pre-existing)
- Takes an image as input
- Runs parallel object detection across multiple LLMs via OpenRouter
- Ensemble approach — multiple LLMs act as diverse "human proxy" groups

### Passive Data Pipeline — `passive_data/`
| File | Status | Description |
|------|--------|-------------|
| `wornontv_scraper.py` | ✅ Working | Scrapes WornOnTV.net search results for Emily in Paris outfits. Collects outfit-level metadata (title, episode, image URL). Output: `data/wornontv_labels.csv` |
| `scrape_products.py` | ✅ Working | Re-scrapes each outfit page to extract actual product rows: `item_type`, `product_name`, `brand`. Output: `data/wornontv_products.csv` |
| `reddit_scraper.py` | ⚠️ Ready (needs credentials) | Scrapes r/EmilyInParis for community outfit identification posts. Needs Reddit API credentials in `.env` |
| `build_dataset.py` | ⏳ Not yet run | Merges WornOnTV + Reddit into unified `data/passive_ground_truth.csv` |
| `fix_labels.py` | ✅ Done (one-time) | Fixed Unicode apostrophe bug in character/item_label parsing |
| `requirements.txt` | ✅ | `requests`, `beautifulsoup4`, `pandas`, `praw`, `python-dotenv` |
| `.env.example` | ✅ | Template for Reddit API credentials |

### Data Collected
| File | Rows | Notes |
|------|------|-------|
| `data/wornontv_labels.csv` | 200 | Outfit-level: character, episode, outfit image URL |
| `data/wornontv_products.csv` | 567 | **Product-level: item_type, product_name, brand** — this is the ground truth |

---

## Data Schema — `wornontv_products.csv`
| Column | Example |
|--------|---------|
| `source_url` | `https://wornontv.net/567663/` |
| `character` | `Emily` |
| `episode` | `5x10` |
| `outfit_image` | URL to show screenshot |
| `item_type` | `Vest` |
| `product_name` | `Red stretch wool gabardine suit vest` |
| `brand` | `Barbara Bui` |
| `label` | `Vest: Red stretch wool gabardine suit vest by Barbara Bui` |
| `source` | `wornontv` |

---

## Remaining Tasks

### Passive Data
- [ ] Set up Reddit API credentials (`.env` from `.env.example`) and run `reddit_scraper.py`
- [ ] Run `build_dataset.py` to merge WornOnTV + Reddit into unified ground truth
- [ ] Fix missing `character` column in `wornontv_products.csv` (character parsing broke — run `fix_labels.py` logic on products CSV)

### LLM Evaluation Pipeline
- [ ] Connect outfit images (`outfit_image` URLs) to the Streamlit app
- [ ] Feed each image into the LLM ensemble → get predicted label
- [ ] Compare predicted label vs ground truth (`item_type` + `brand` from products CSV)
- [ ] Record accuracy + note whether match came from passive data or LLM

### Analysis
- [ ] Overall LLM accuracy on item_type identification
- [ ] Breakdown by category (dress vs shoes vs accessory, etc.)
- [ ] Where does passive data help most? (items LLM gets wrong that WornOnTV/Reddit has)
- [ ] Sensitivity analysis: vary prompt wording, check robustness

### Presentation / Report
- [ ] Slides for April 20/22
- [ ] Final report due April 24

---

## Known Issues / Blockers
| Issue | Status |
|-------|--------|
| `character` column empty in products CSV (Unicode apostrophe bug) | ⚠️ Fix by running `fix_labels.py` logic |
| Reddit API credentials not set up | ⏳ Need to create Reddit app |
| LLM API credits — using free tier only | ✅ OpenRouter free tier in use |
| Passive data feasibility (instructor concern from M2) | ✅ Resolved — WornOnTV is working ground truth |

---

## How to Run the Pipeline

```bash
# Install dependencies
pip install -r passive_data/requirements.txt

# Step 1: Collect outfit URLs and metadata
python passive_data/wornontv_scraper.py
# → data/wornontv_labels.csv (200 outfits)

# Step 2: Extract actual product/brand data from each outfit page
python passive_data/scrape_products.py
# → data/wornontv_products.csv (567 product rows) ← GROUND TRUTH

# Step 3 (optional): Reddit passive labels
cp passive_data/.env.example passive_data/.env
# fill in Reddit credentials, then:
python passive_data/reddit_scraper.py

# Step 4: Merge all sources
python passive_data/build_dataset.py
# → data/passive_ground_truth.csv
```
