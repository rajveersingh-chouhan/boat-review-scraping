import pandas as pd
import re
import shutil
from pathlib import Path

file = Path("data/amazon_reviews_parsed.csv")
backup = Path("data/amazon_reviews_parsed_backup.csv")

# Preserve original CSV before first modification
if not backup.exists():
    shutil.copy2(file, backup)

df = pd.read_csv(file)

text = (
    df["Title"].fillna("").astype(str)
    + " "
    + df["Review_Text"].fillna("").astype(str)
).str.lower()

variant_pattern = r"rockerz\s*450\s*anc|\b450r\b|\b450\s*pro\b"
feature_pattern = r"\banc\b|spatial audio|noise cancellation|gaming mode"

df["Review_Flag"] = "Normal_Review"
df["Review_Flag_Reason"] = "No flagged variant or feature keywords detected"

variant_mask = text.str.contains(variant_pattern, regex=True, na=False)
feature_mask = text.str.contains(feature_pattern, regex=True, na=False)

df.loc[feature_mask, "Review_Flag"] = "Feature_Claim_Review"
df.loc[feature_mask, "Review_Flag_Reason"] = "Feature claim requires product specification verification"

df.loc[variant_mask, "Review_Flag"] = "Possible_Variant_Mismatch"
df.loc[variant_mask, "Review_Flag_Reason"] = "Explicit 450 ANC, 450R or 450 Pro reference"

incomplete_mask = (
    df["Is_Incomplete"].astype(str).str.lower().isin(["true", "1", "yes"])
)

df.loc[incomplete_mask, "Review_Flag"] = "Incomplete_Review"
df.loc[incomplete_mask, "Review_Flag_Reason"] = "Review text is truncated"

df.to_csv(file, index=False, encoding="utf-8-sig")

print("REVIEW FLAGS ADDED SUCCESSFULLY")
print("\nFlag counts:")
print(df["Review_Flag"].value_counts().to_string())

print("\nFlagged review details:")
cols = ["Reviewer", "Title", "Review_Flag", "Review_Flag_Reason"]
print(df.loc[df["Review_Flag"] != "Normal_Review", cols].to_string(index=False))

print("\nTotal records:", len(df))
print("Backup:", backup)
