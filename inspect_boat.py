
from bs4 import BeautifulSoup
from pathlib import Path

file_path = Path("data/boat_rockerz_450_latest.html")

html = file_path.read_text(encoding="utf-8")
soup = BeautifulSoup(html, "html.parser")

reviews = soup.select(".jdgm-rev")

print("Total review elements found:", len(reviews))
print("=" * 60)

for i, review in enumerate(reviews[:3], start=1):
    print(f"\nREVIEW {i}")
    print("-" * 40)
    print(review.get_text(" ", strip=True)[:1000])
    print("\nHTML STRUCTURE:")
    print(review.prettify()[:3000])
