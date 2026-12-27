import pandas as pd
from pathlib import Path

file = Path("data/final_master_reviews_with_amazon.csv")
backup = Path("data/final_master_reviews_with_amazon_backup.csv")

if not backup.exists():
    backup.write_bytes(file.read_bytes())

df = pd.read_csv(file)

mask = df["Review_ID"].isna() | (
    df["Review_ID"].astype(str).str.strip() == ""
)

missing_count = int(mask.sum())

for i, idx in enumerate(df.index[mask], start=1):
    df.at[idx, "Review_ID"] = f"FLIPKART-LEGACY-{i:03d}"

df.to_csv(file, index=False, encoding="utf-8-sig")

print("Missing IDs fixed:", missing_count)
print("Total records:", len(df))
print("Blank IDs:", df["Review_ID"].isna().sum())
print("Duplicate IDs:", df["Review_ID"].duplicated().sum())
print("Unique IDs:", df["Review_ID"].nunique())
print("Backup:", backup)
