import pandas as pd
from pathlib import Path
import shutil

file = Path("data/final_master_reviews_with_amazon.csv")
backup = Path("data/final_master_reviews_before_product_grouping.csv")

if not backup.exists():
    shutil.copy2(file, backup)

df = pd.read_csv(file)

mask = (
    df["Source"].astype(str).str.strip().eq("Amazon")
    & df["Product"].astype(str).str.strip().eq("boAt Rockerz 450/450R")
)

count = int(mask.sum())
df.loc[mask, "Product"] = "boAt Rockerz 450"

df.to_csv(file, index=False, encoding="utf-8-sig")

print("Amazon records grouped:", count)
print("\nUpdated product counts:")
print(df["Product"].value_counts().to_string())
print("\nTotal records:", len(df))
print("Backup:", backup)
