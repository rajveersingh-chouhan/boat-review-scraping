
from pathlib import Path
from bs4 import BeautifulSoup
import pandas as pd

# Product name and corresponding HTML file
products = {
    "boAt Airdopes 141": "data/boat_airdopes_141_latest.html",
    "boAt Rockerz 450": "data/boat_rockerz_450_latest.html",
    "boAt Stone 350": "data/boat_stone_350_latest.html"
}

all_reviews = []

for product_name, file_path in products.items():

    print(f"\nProcessing: {product_name}")

    # Read HTML
    html = Path(file_path).read_text(encoding="utf-8")

    # Parse HTML
    soup = BeautifulSoup(html, "html.parser")

    # Find review elements
    review_elements = soup.select(".jdgm-rev")

    product_reviews = []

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

        # Ignore empty review elements
        if not title and not review_text:
            continue

        product_reviews.append({
            "Product": product_name,
            "Source": "boAt Official Website",
            "Reviewer": author,
            "Review_Title": title,
            "Review_Text": review_text,
            "Review_Date": review_date,
            "Star_Rating": rating,
            "Verified_Purchase": verified,
            "Review_ID": review_id
        })

    all_reviews.extend(product_reviews)

    print("Review elements found:", len(review_elements))
    print("Individual reviews extracted:", len(product_reviews))


# Create final DataFrame
df = pd.DataFrame(all_reviews)

# Remove duplicate review IDs within each product
if not df.empty:
    df = df.drop_duplicates(
        subset=["Product", "Review_ID"]
    )

# Save combined boAt reviews
output_file = "data/boat_all_products_reviews.csv"

df.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 50)
print("BOAT EXTRACTION SUMMARY")
print("=" * 50)

print("Total individual reviews:", len(df))

if not df.empty:
    print("\nProduct-wise count:")
    print(df.groupby("Product").size())

print("\nCSV saved:", output_file)
