import pandas as pd
from pathlib import Path

source = Path("data/final_master_reviews_with_amazon.csv")
output = Path("data/final_master_reviews_quality_fixed.csv")

df = pd.read_csv(source, encoding="utf-8-sig")

# Verify required records exist
for rid in ["AMZ-B0CJRWP3YW-088", "AMZ-B0CJRWP3YW-089"]:
    if rid not in df["Review_ID"].astype(str).values:
        raise ValueError(f"Missing expected Review_ID: {rid}")

# Ensure Pedro's new ID is unused
pedro_id = "AMZ-B0CJRWP3YW-091"
if pedro_id in df["Review_ID"].astype(str).values:
    raise ValueError(f"ID already exists: {pedro_id}")

# Correct Jitesh Paul
j = df["Review_ID"] == "AMZ-B0CJRWP3YW-088"
df.loc[j, "Review_Title"] = "Jitesh Paul"
df.loc[j, "Review_Text"] = "Battery 🔋 life problem"
df.loc[j, "Country"] = "India"

# Correct Deepak
d = df["Review_ID"] == "AMZ-B0CJRWP3YW-089"
df.loc[d, "Review_Text"] = "Always great sound from our BOAT."
df.loc[d, "Country"] = "United Arab Emirates"

# Create Pedro's separate record using Deepak's row structure
pedro = df.loc[d].iloc[0].copy()
pedro["Reviewer"] = "Pedro"
pedro["Review_Title"] = "not good"
pedro["Review_Text"] = (
    "one of the worst speakers i could ever have used. "
    "max volume is low, sound quality is horrible."
)
pedro["Review_Date"] = "2026-02-15"
pedro["Parsed_Date"] = "2026-02-15"
pedro["Review_ID"] = pedro_id
pedro["Country"] = "United Arab Emirates"
pedro["Helpful_Votes"] = pd.NA

df = pd.concat([df, pd.DataFrame([pedro])], ignore_index=True)

# Save as a separate file
df.to_csv(output, index=False, encoding="utf-8-sig")

print("Corrected file created:", output)
print("Total rows:", len(df))
print("\nVerified corrected records:")
print(
    df[df["Review_ID"].isin([
        "AMZ-B0CJRWP3YW-088",
        "AMZ-B0CJRWP3YW-089",
        pedro_id
    ])][["Reviewer", "Review_Title", "Review_Text",
         "Review_Date", "Review_ID", "Country"]].to_string(index=False)
)
