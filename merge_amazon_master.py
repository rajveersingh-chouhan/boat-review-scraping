import pandas as pd
import re
import shutil
from pathlib import Path

master_file = Path("data/final_master_reviews.csv")
amazon_file = Path("data/amazon_reviews_parsed.csv")
output_file = Path("data/final_master_reviews_with_amazon.csv")

master = pd.read_csv(master_file)
amazon = pd.read_csv(amazon_file)

print("Existing master:", len(master))
print("Amazon records:", len(amazon))

# Map Amazon columns to master schema
new = pd.DataFrame()

mapping = {
    "Product": "Product",
    "Source": "Source",
    "Reviewer": "Reviewer",
    "Title": "Review_Title",
    "Review_Text": "Review_Text",
    "Rating": "Star_Rating",
    "Verified_Purchase": "Verified_Purchase"
}

for source_col, target_col in mapping.items():
    new[target_col] = amazon[source_col]

# Standardize Amazon dates
dates = pd.to_datetime(
    amazon["Review_Date"],
    format="%d %B %Y",
    errors="coerce"
)

new["Review_Date"] = dates.dt.strftime("%Y-%m-%d")
new["Parsed_Date"] = dates.dt.strftime("%Y-%m-%d")

# Preserve variant uncertainty
new["Product_Variant"] = (
    "450/450R listing - individual variant unverified"
)

# Generate unique IDs for Amazon records
new["Review_ID"] = [
    f"AMZ-B07PR1CL3S-{i:03d}"
    for i in range(1, len(new) + 1)
]

# Preserve Amazon-specific fields
extra_columns = [
    "ASIN",
    "Colour",
    "Helpful_Votes",
    "Is_Incomplete",
    "Review_Flag",
    "Review_Flag_Reason"
]

for col in extra_columns:
    new[col] = amazon[col]

# Add matching extra columns to existing master
for col in extra_columns:
    if col not in master.columns:
        master[col] = ""

# Add any missing standard columns
for col in new.columns:
    if col not in master.columns:
        master[col] = ""

# Keep all columns from both datasets
all_columns = list(dict.fromkeys(list(master.columns) + list(new.columns)))

master = master.reindex(columns=all_columns)
new = new.reindex(columns=all_columns)

# Normalize text for cross-source duplicate detection
def normalize(value):
    value = str(value).lower().strip()
    return re.sub(r"[^a-z0-9]+", " ", value).strip()

def duplicate_key(row):
    title = normalize(row["Review_Title"])
    text = normalize(row["Review_Text"])
    date = str(row["Parsed_Date"]).strip()

    if not text or not date:
        return None

    return (title, text, date)

master_keys = set(
    key for key in master.apply(duplicate_key, axis=1)
    if key is not None
)

new_keys = new.apply(duplicate_key, axis=1)

duplicate_mask = new_keys.apply(
    lambda key: key is not None and key in master_keys
)

duplicates = int(duplicate_mask.sum())
new_unique = new.loc[~duplicate_mask].copy()

combined = pd.concat(
    [master, new_unique],
    ignore_index=True
)

# Save as a separate candidate file
combined.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\n========== MERGE CANDIDATE ==========")
print("Original master records:", len(master))
print("Amazon records received:", len(new))
print("Cross-source duplicates skipped:", duplicates)
print("Amazon records added:", len(new_unique))
print("Combined records:", len(combined))

print("\nSOURCE-WISE COUNT")
print(combined["Source"].value_counts(dropna=False).to_string())

print("\nPRODUCT-WISE COUNT")
print(combined["Product"].value_counts(dropna=False).to_string())

print("\nAMAZON QUALITY FLAGS")
print(
    combined.loc[
        combined["Source"].astype(str).str.contains("Amazon", case=False, na=False),
        "Review_Flag"
    ].value_counts(dropna=False).to_string()
)

print("\nBlank star ratings:", combined["Star_Rating"].isna().sum())
print("Amazon incomplete records:", new["Is_Incomplete"].astype(str).str.lower().isin(["true", "1", "yes"]).sum())

print("\nCandidate saved:", output_file)
print("Original master was NOT modified.")
