import os
import re
import sys
import json
import time
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI 

# Load .env for API key
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("❌ No API key found. Please set OPENAI_API_KEY in your .env file.")

# Initialize client with API key
try:
    client = OpenAI(api_key=api_key)
except Exception as e:
    print(f"❌ Error initializing OpenAI client: {e}")
    sys.exit(1)

# Define taxonomy (consistent vocabulary)
TAXONOMY = {
    "Length": ["Mini", "Knee-Length", "Midi", "Tea-Length", "Ankle-Length", "Floor-Length", "High-Low"],
    "Silhoutte": ["A-Line", "Ball Gown", "Mermaid", "Sheath", "Trumpet", "Empire Waist", "Column", "Fit & Flare"],
    "Sleeve Type": ["Sleeveless", "Cap Sleeve", "Short Sleeve", "Elbow Sleeve", "3/4 Sleeve", "Long Sleeve", "Off-Shoulder", "Halter"],
    "Neckline": ["Sweetheart", "V-Neck", "Scoop", "Square", "High Neck", "Halter", "Boat Neck", "Off-Shoulder"],
    "Waistline": ["Natural Waist", "Empire Waist", "Drop Waist", "Basque Waist", "No Waistline"]
}

# Cleaning function
def clean_response(response_text):
    cleaned = {}
    for key in TAXONOMY.keys():
        match = re.search(rf"{key}\s*:\s*(.*)", response_text, re.IGNORECASE)
        if match:
            value = match.group(1).strip()
            # normalize against taxonomy
            best_match = None
            for option in TAXONOMY[key]:
                if option.lower() in value.lower():
                    best_match = option
                    break
            cleaned[key] = best_match if best_match else value
        else:
            cleaned[key] = None
    return cleaned

# Extract fashion attributes using GPT
def extract_attributes(image_url):
    # Use global client instead of creating new one each time
    global client
    
    try:
        prompt = f"""
        You are a fashion product data specialist.
        Analyze the dress at: {image_url}
        Return ONLY the attributes in this format (one per line):

        Length: (choose from {", ".join(TAXONOMY["Length"])})
        Silhoutte: (choose from {", ".join(TAXONOMY["Silhoutte"])})
        Sleeve Type: (choose from {", ".join(TAXONOMY["Sleeve Type"])})
        Neckline: (choose from {", ".join(TAXONOMY["Neckline"])})
        Waistline: (choose from {", ".join(TAXONOMY["Waistline"])})
        """

        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Fixed model name
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,  # Reduced temperature for more consistent results
            max_tokens=200    # Add token limit
        )

        result_text = response.choices[0].message.content
        return clean_response(result_text)
    except Exception as e:
        print(f"🔄 Retrying due to error: {str(e)}")
        # Add a small delay before retry
        import time
        time.sleep(2)
        raise

def process_excel(input_path, output_path="fashion_attributes.csv", target_count=50):
    try:
        df = pd.read_excel(input_path)
        print(f"📊 Total rows in Excel: {len(df)}")
    except Exception as e:
        print(f"❌ ERROR reading file: {e}")
        sys.exit(1)

    if "Image URL" not in df.columns:
        print("❌ ERROR: Input Excel must have a column named 'Image URL'", file=sys.stderr)
        sys.exit(1)

    results = []
    processed_count = 0
    error_count = 0
    retry_attempts = 3

    for idx, row in df.iterrows():
        if processed_count >= target_count:
            print(f"✅ Reached target of {target_count} successfully processed images")
            break

        url = str(row["Image URL"]).strip()
        if not url or url.lower() == "nan":
            print(f"⚠️ Skipping row {idx} (missing URL)")
            continue

        print(f"🔍 Processing {url} [{processed_count + 1}/{target_count}]...")
        
        # Add retry logic
        for attempt in range(retry_attempts):
            try:
                attributes = extract_attributes(url)
                results.append({
                    "Style": row.get("Style", ""),
                    "Vendor": row.get("Vendor", ""),
                    "Image URL": url,
                    "Length": attributes.get("Length", ""),
                    "Silhoutte": attributes.get("Silhoutte", ""),
                    "Sleeve Type": attributes.get("Sleeve Type", ""),
                    "Neckline": attributes.get("Neckline", ""),
                    "Waistline": attributes.get("Waistline", "")
                })
                processed_count += 1
                break  # Success, exit retry loop
            except Exception as e:
                if attempt < retry_attempts - 1:
                    print(f"⚠️ Attempt {attempt + 1} failed, retrying...")
                    time.sleep(2)  # Wait before retry
                else:
                    error_count += 1
                    print(f"❌ Failed after {retry_attempts} attempts: {e}")

    print(f"\n📈 Processing Summary:")
    print(f"Total rows processed: {idx + 1}")
    print(f"Successfully processed: {len(results)}")
    print(f"Target count: {target_count}")
    print(f"Errors: {error_count}")

    if not results:
        print("❌ No results generated.")
        return

    out_df = pd.DataFrame(results)
    out_df.to_csv(output_path, index=False)
    print(f"✅ Saved {len(results)} results to {output_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Fashion Attribute Extractor")
    parser.add_argument("--input", required=True, help="Path to input Excel file")
    parser.add_argument("--output", default="fashion_attributes.csv", help="Path to save output CSV")
    parser.add_argument("--target", type=int, default=50, help="Target number of successful processes")
    args = parser.parse_args()

    process_excel(args.input, args.output, args.target)
