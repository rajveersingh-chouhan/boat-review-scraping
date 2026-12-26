
import pandas as pd
import re
from pathlib import Path

# -----------------------------------
# 1. Load both datasets
# -----------------------------------

boat = pd.read_csv("data/boat_all_products_reviews.csv")
flipkart = pd.read_csv("data/historical_reviews.csv")

print("BOAT records:", len(boat))
print("FLIPKART records:", len(flipkart))

# -----------------------------------
# 2. Add missing columns
# -----------------------------------

required_columns = [
    "Product",
    "Source",
    "Reviewer",
    "Review_Title",
    "Review_Text",
    "Review_Date",
    "Star_Rating",
    "Verified_Purchase",
    "Review_ID",
    "Product_Variant",
    "Parsed_Date"
]

for df in [boat, flipkart]:

    for column in required_columns:
        if column not in df.columns:
            df[column] = ""

    df = df[required_columns]

    if df is boat:
        boat = df
    else:
        flipkart = df

# -----------------------------------
# 3. Combine datasets
# -----------------------------------

combined = pd.concat(
    [boat, flipkart],
    ignore_index=True
)

# -----------------------------------
# 4. Clean text fields
# -----------------------------------

text_columns = [
    "Product",
    "Source",
    "Reviewer",
    "Review_Title",
    "Review_Text",
    "Review_ID",
    "Product_Variant"
]

for column in text_columns:
    combined[column] = (
        combined[column]
        .fillna("")
        .astype(str)
        .str.strip()
    )

# -----------------------------------
# 5. Standardize dates
# -----------------------------------

def parse_date(row):

    parsed = row["Parsed_Date"]

    if pd.notna(parsed) and str(parsed).strip():
        result = pd.to_datetime(parsed, errors="coerce")
    else:
        result = pd.to_datetime(
            row["Review_Date"],
            errors="coerce"
        )

    if pd.isna(result):
        return ""

    return result.strftime("%Y-%m-%d")


combined["Parsed_Date"] = combined.apply(
    parse_date,
    axis=1
)

# -----------------------------------
# 6. Identify exact duplicate reviews
# -----------------------------------

def normalize(value):
    value = str(value).lower().strip()
    value = re.sub(r"\s+", " ", value)
    return value


def create_duplicate_key(row):

    product = normalize(row["Product"])
    title = normalize(row["Review_Title"])
    review_text = normalize(row["Review_Text"])
    date = normalize(row["Parsed_Date"])

    # Use reviewer as an additional identifier
    # when the date is unavailable.
    if not date:
        reviewer = normalize(row["Reviewer"])
    else:
        reviewer = ""

    return (
        product,
        title,
        review_text,
        date,
        reviewer
    )


combined["Duplicate_Key"] = combined.apply(
    create_duplicate_key,
    axis=1
)

before_deduplication = len(combined)

combined = combined.drop_duplicates(
    subset=["Duplicate_Key"],
    keep="first"
).copy()

duplicates_removed = before_deduplication - len(combined)

combined = combined.drop(columns=["Duplicate_Key"])

# -----------------------------------
# 7. Arrange final columns
# -----------------------------------

combined = combined[required_columns]

# -----------------------------------
# 8. Save final master dataset
# -----------------------------------

output_file = "data/final_master_reviews.csv"

combined.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

# -----------------------------------
# 9. Generate quality report
# -----------------------------------

report = []

report.append("FINAL MASTER DATASET - QUALITY REPORT")
report.append("=" * 50)

report.append(f"Records before deduplication: {before_deduplication}")
report.append(f"Duplicate records removed: {duplicates_removed}")
report.append(f"Final unique records: {len(combined)}")

report.append("\nPRODUCT-WISE COUNT")

for product, count in combined["Product"].value_counts().items():
    report.append(f"{product}: {count}")

report.append("\nSOURCE-WISE COUNT")

for source, count in combined["Source"].value_counts().items():
    report.append(f"{source}: {count}")

report.append("\nMISSING VALUES")

for column in required_columns:
    missing = (
        combined[column].isna()
        | (combined[column].astype(str).str.strip() == "")
    ).sum()

    report.append(f"{column}: {missing}")

report.append("\nDATASET LIMITATIONS")
report.append("- Only reviews available in the downloaded HTML were extracted.")
report.append("- Some review fields were unavailable on the source websites.")
report.append("- Duplicate checking uses product, title, text and date.")
report.append("- This dataset does not represent every review on either website.")
report.append("- Historical reviews are not classified as 2026 reviews.")

Path("data/final_quality_report.txt").write_text(
    "\n".join(report),
    encoding="utf-8"
)

# -----------------------------------
# 10. Display final summary
# -----------------------------------

print("\n" + "=" * 50)
print("FINAL MASTER DATASET CREATED")
print("=" * 50)

print("Records before deduplication:", before_deduplication)
print("Duplicates removed:", duplicates_removed)
print("Final unique records:", len(combined))

print("\nProduct-wise count:")
print(combined["Product"].value_counts())

print("\nSource-wise count:")
print(combined["Source"].value_counts())

print("\nFiles created:")
print("1.", output_file)
print("2. data/final_quality_report.txt")

print("\nProcessing completed!")
