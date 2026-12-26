
import pandas as pd

df = pd.read_csv("data/historical_reviews.csv")

# Remove aggregate rating/count mistakenly extracted as a review
df = df[
    ~df["Review_Title"].astype(str).str.contains(
        r"ratings and .*reviews",
        case=False,
        na=False
    )
]

# Display selected columns
display_columns = [
    "Product",
    "Review_Title",
    "Review_Text",
    "Review_Date",
    "Star_Rating",
    "Verified_Purchase"
]

print("\nBOAT CUSTOMER REVIEWS")
print("=" * 70)

for index, row in df.iterrows():
    print(f"\nREVIEW {index + 1}")
    print("-" * 50)
    print("Product:", row["Product"])
    print("Title:", row["Review_Title"])
    print("Date:", row["Review_Date"])
    print("Rating:", row["Star_Rating"] if pd.notna(row["Star_Rating"]) else "Not Available")
    print("Verified Purchase:", row["Verified_Purchase"])
    print("Review:")
    print(row["Review_Text"] if pd.notna(row["Review_Text"]) and str(row["Review_Text"]).strip() else "Not Available")

# Save corrected individual review dataset
df.to_csv(
    "data/individual_reviews.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nTotal individual review records:", len(df))
print("Saved: data/individual_reviews.csv")
