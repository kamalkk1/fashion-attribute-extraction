# Fashion Attribute Extraction — Complete Guide

This project automates **neckline, silhouette, waistline, sleeves** extraction from dress images using OpenAI vision and outputs a clean CSV/JSON.

## 1) Prerequisites
- Python 3.10+
- An OpenAI API key (due to trial credits the accuracy and all data is incomplete)

## 2) Create a project folder and install deps
```bash
cd "/mnt/data/fashion-attribute-extraction"
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 3) Add your API key
Copy `.env.example` to `.env` and paste your key:
```
OPENAI_API_KEY=sk-...your key...
```

## 4) Prepare your Excel (.xlsx)
Your file **must** have a column named `image_url`. You can start from `Best_Seller_Tags.xlsx` 

## 5) Run the extractor
```bash
python fashion_extract.py --input Best_Seller_Tags.xlsx --skip_invalid
```
Outputs:
- `fashion_attributes.csv`
- `fashion_attributes.json`

Options:
- `--rate_limit 2.0` seconds between calls (tune if you hit rate limits)
- `--taxonomy taxonomy.json` (edit allowed terms here)


## 7) What the script does
1. **Validates** image URLs (HEAD/GET) and optionally **skips** broken links (`--skip_invalid`).
2. Sends the **image URL** to OpenAI `gpt-4o-mini` with a strict JSON-only instruction.
3. **Cleans** and **standardizes** model output to a fixed taxonomy (`taxonomy.json`), using alias mapping and fuzzy matching.
4. Writes a **deduplicated**, **structured** CSV/JSON.

## 8) Tips for quality
- Use straight-on product shots with clear lighting.
- If a label is borderline (e.g., Sheath vs. Column), the script picks the closest allowed term.
- You can expand `taxonomy.json` or add more aliases in `fashion_extract.py`.

## 9) Reproducibility
The script sets `temperature=0.7` and enforces JSON output. It also rate-limits calls and retries URL checks.

## 10) Deliverables to submit
- `fashion_attributes.csv` (cleaned dataset)
- `fashion_attributes.json`
- `fashion_extract.py`, `taxonomy.json`, `requirements.txt`

Good luck!
