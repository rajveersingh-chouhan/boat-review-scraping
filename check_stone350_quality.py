import pandas as pd
from pathlib import Path

source = Path("data/final_master_reviews_quality_fixed.csv")
output = Path("data/final_master_reviews_quality_checked.csv")

df = pd.read_csv(source, encoding="utf-8-sig")

# Remove only the newly created duplicate Pedro record
df = df[df["Review_ID"] != "AMZ-B0CJRWP3YW-091"].copy()

df.to_csv(output, index=False, encoding="utf-8-sig")

# Validation
check = pd.read_csv(output, encoding="utf-8-sig")

print("Saved:", output)
print("Total rows:", len(check))
print("Blank IDs:", check["Review_ID"].isna().sum())
print("Duplicate IDs:", check["Review_ID"].duplicated().sum())
print("Stone 350 Amazon rows:",
      len(check[(check["Product"] == "boAt Stone 350") &
                (check["Source"] == "Amazon")]))

print("\nPedro record:")
print(check[check["Review_ID"] == "AMZ-B0CJRWP3YW-090"][
    ["Reviewer", "Review_Title", "Review_Text", "Review_ID"]
].to_string(index=False))
