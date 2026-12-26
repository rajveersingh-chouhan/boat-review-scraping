
from bs4 import BeautifulSoup
from pathlib import Path

html = Path("data/boat_airdopes_141_latest.html").read_text(
    encoding="utf-8"
)

soup = BeautifulSoup(html, "html.parser")

reviews = soup.select(".jdgm-rev")

print("Total review elements found:", len(reviews))
print("=" * 60)

for i, review in enumerate(reviews[:3], start=1):
    print(f"\nREVIEW {i}")
    print("-" * 40)

    for field, selector in [
        ("Reviewer", ".jdgm-rev__author"),
        ("Title", ".jdgm-rev__title"),
        ("Rating", ".jdgm-rev__rating"),
        ("Date", ".jdgm-rev__timestamp"),
        ("Review", ".jdgm-rev__body")
    ]:
        element = review.select_one(selector)

        if field == "Rating":
            value = element.get("data-score", "") if element else ""
        elif field == "Date":
            value = element.get("datetime", "") if element else ""
        else:
            value = element.get_text(" ", strip=True) if element else ""

        print(f"{field}: {value}")
