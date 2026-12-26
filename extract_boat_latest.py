
from bs4 import BeautifulSoup
from pathlib import Path
import pandas as pd

# 1. Read saved HTML
file_path = Path("data/boat_rockerz_450_latest.html")
html = file_path.read_text(encoding="utf-8")

# 2. Parse HTML
soup = BeautifulSoup(html, "html.parser")

# 3. Find individual reviews
review_elements = soup.select(".jdgm-rev")

reviews = []

# 4. Extract fields from each review
for review in review_elements:

    rating_element = review.select_one(".jdgm-rev__rating")
    date_element = review.select_one(".jdgm-rev__timestamp")
    author_element = review.select_one(".jdgm-rev__author")
    title_element = review.select_one(".jdgm-rev__title")
    body_element = review.select_one(".jdgm-rev__body")

    rating = (
        rating_element.get("data-score", "")
        if rating_element else ""
    )

    review_date = (
        date_element.get("datetime", "")
        if date_element else ""
    )

    author = (
        author_element.get_text(strip=True)
        if author_element else ""
    )

    title = (
        title_element.get_text(" ", strip=True)
        if title_element else ""
    )

    review_text = (
        body_element.get_text(" ", strip=True)
        if body_element else ""
    )

    verified = review.get("data-verified-buyer", "")

    review_id = review.get("data-review-id", "")

    # Skip elements without actual review content
    if not title and not review_text:
        continue

    reviews.append({
        "Product": "boAt Rockerz 450",
        "Source": "boAt Official Website",
        "Reviewer": author,
        "Review_Title": title,
        "Review_Text": review_text,
        "Review_Date": review_date,
        "Star_Rating": rating,
        "Verified_Purchase": verified,
        "Review_ID": review_id
    })

# 5. Create DataFrame
df = pd.DataFrame(reviews)

# 6. Remove duplicate review IDs
if not df.empty:
    df = df.drop_duplicates(subset=["Review_ID"])

# 7. Save CSV
output_path = "data/boat_rockerz_450_latest_reviews.csv"

df.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

# 8. Display results
print("\nBOAT ROCKERZ 450 - EXTRACTION COMPLETE")
print("=" * 50)

print("Reviews extracted:", len(df))
print("Output file:", output_path)

print("\nEXTRACTED REVIEWS:")
print("=" * 50)

for index, row in df.iterrows():
    print(f"\nREVIEW {index + 1}")
    print("-" * 40)
    print("Reviewer:", row["Reviewer"])
    print("Title:", row["Review_Title"])
    print("Rating:", row["Star_Rating"])
    print("Date:", row["Review_Date"])
    print("Verified Purchase:", row["Verified_Purchase"])
    print("Review:", row["Review_Text"])

print("\nCSV FILE CREATED SUCCESSFULLY!")
