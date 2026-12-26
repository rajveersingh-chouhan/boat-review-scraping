
import pandas as pd

# Load final master dataset
df = pd.read_csv("data/final_master_reviews.csv")

# Convert date column
df["Parsed_Date"] = pd.to_datetime(
    df["Parsed_Date"],
    errors="coerce"
)

# Filter reviews from calendar year 2026
start_date = "2026-01-01"
end_date = "2026-12-31"

reviews_2026 = df[
    (df["Parsed_Date"] >= start_date) &
    (df["Parsed_Date"] <= end_date)
].copy()

# Save separate CSV
reviews_2026.to_csv(
    "data/reviews_2026.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n2026 REVIEW DATASET")
print("=" * 40)

print("Total 2026 reviews:", len(reviews_2026))

print("\nProduct-wise count:")
print(reviews_2026["Product"].value_counts())

print("\nSource-wise count:")
print(reviews_2026["Source"].value_counts())

print("\nSaved: data/reviews_2026.csv")
