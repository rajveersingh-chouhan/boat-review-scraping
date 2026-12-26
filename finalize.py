
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data")

files = [
    DATA_DIR / "flipkart_rockerz_450_reviews.csv",
    DATA_DIR / "flipkart_stone_350_reviews.csv"
]

required_columns = [
    "Product", "Source", "Review_Title", "Review_Text",
    "Review_Date", "Star_Rating", "Verified_Purchase",
    "Product_Variant"
]

dataframes = []

for file in files:
    if file.exists():
        df = pd.read_csv(file)
        for col in required_columns:
            if col not in df.columns:
                df[col] = ""
        dataframes.append(df[required_columns])

if not dataframes:
    raise FileNotFoundError("No review CSV files found.")

combined = pd.concat(dataframes, ignore_index=True)

# Remove aggregate rating/count records
aggregate_mask = combined["Review_Title"].astype(str).str.contains(
    r"^\s*[\d,]+\s+ratings?\s+and\s+[\d,]+\s+reviews?\s*$",
    case=False,
    na=False
)
combined = combined.loc[~aggregate_mask].copy()

# Clean text columns
text_columns = [
    "Product", "Source", "Review_Title", "Review_Text",
    "Review_Date", "Verified_Purchase", "Product_Variant"
]

for col in text_columns:
    combined[col] = combined[col].fillna("").astype(str).str.strip()

# Remove duplicate reviews
before = len(combined)

combined = combined.drop_duplicates(
    subset=[
        "Product", "Source", "Review_Title",
        "Review_Text", "Review_Date"
    ]
).copy()

duplicates_removed = before - len(combined)

# Robust date parsing
def parse_review_date(value):
    value = str(value).strip()

    if not value:
        return pd.NaT

    formats = [
        "%Y-%m-%d",
        "%b, %Y",
        "%B, %Y",
        "%b %Y",
        "%B %Y",
        "%d-%m-%Y",
        "%d/%m/%Y"
    ]

    for fmt in formats:
        try:
            return pd.to_datetime(value, format=fmt)
        except (ValueError, TypeError):
            continue

    return pd.to_datetime(value, errors="coerce")

combined["Parsed_Date"] = combined["Review_Date"].apply(
    parse_review_date
)

# Save historical dataset
combined.to_csv(
    DATA_DIR / "historical_reviews.csv",
    index=False,
    encoding="utf-8-sig"
)

# Filter target date range
start_date = pd.Timestamp("2026-01-01")
end_date = pd.Timestamp("2026-12-24")

eligible = combined[
    combined["Parsed_Date"].between(start_date, end_date)
].copy()

eligible.to_csv(
    DATA_DIR / "reviews_2026.csv",
    index=False,
    encoding="utf-8-sig"
)

# Data quality checks
missing_text = (
    combined["Review_Text"].eq("") |
    combined["Review_Text"].str.lower().eq("not available")
).sum()

missing_titles = combined["Review_Title"].eq("").sum()
missing_dates = combined["Review_Date"].eq("").sum()
unparsed_dates = (
    combined["Review_Date"].ne("") &
    combined["Parsed_Date"].isna()
).sum()

missing_ratings = pd.to_numeric(
    combined["Star_Rating"], errors="coerce"
).isna().sum()

missing_variants = (
    combined["Product_Variant"].eq("")
).sum()

# Generate report
report = f"""
BOAT CUSTOMER REVIEW SCRAPING - DATA QUALITY REPORT
===================================================

Total historical individual reviews: {len(combined)}
Eligible 2026 reviews: {len(eligible)}
Target date range: 2026-01-01 to 2026-12-24

PRODUCT-WISE REVIEW COUNT
-------------------------
{combined.groupby('Product').size().to_string()}

SOURCE-WISE REVIEW COUNT
------------------------
{combined.groupby('Source').size().to_string()}

DATA QUALITY
------------
Duplicate records removed: {duplicates_removed}
Missing review text: {missing_text}
Missing review title: {missing_titles}
Missing original review dates: {missing_dates}
Unparsed dates: {unparsed_dates}
Missing star ratings: {missing_ratings}
Missing product variants: {missing_variants}

LIMITATIONS
-----------
No individual reviews were extracted from the boAt official pages.
No eligible 2026 individual reviews were found in the extracted records.
Some review text, star ratings and product variants were unavailable.
Aggregate ratings and review counts were excluded from individual reviews.
Historical reviews are not represented as 2026 data.
"""

(DATA_DIR / "data_quality_report.txt").write_text(
    report.strip(),
    encoding="utf-8"
)

print("\nFINAL DATASET CREATED")
print("=" * 40)
print(f"Historical individual reviews: {len(combined)}")
print(f"Eligible 2026 reviews: {len(eligible)}")
print(f"Duplicates removed: {duplicates_removed}")
print(f"Missing review text: {missing_text}")
print(f"Missing star ratings: {missing_ratings}")
print(f"Unparsed dates: {unparsed_dates}")

print("\nFiles updated:")
print("1. data/historical_reviews.csv")
print("2. data/reviews_2026.csv")
print("3. data/data_quality_report.txt")

print("\nProcessing completed!")
