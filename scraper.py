from bs4 import BeautifulSoup
from pathlib import Path
import re

files = [
    "data/flipkart_airdopes_141.html",
    "data/flipkart_rockerz_450.html",
    "data/flipkart_stone_350.html"
]

for file in files:
    html = Path(file).read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")

    dates = re.findall(
        r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[,\s]+\s*2026\b',
        soup.get_text(" ", strip=True),
        flags=re.IGNORECASE
    )

    print("\n------------------------------")
    print("FILE:", file)
    print("2026 DATE REFERENCES:", len(dates))
    print("DATES:", dates[:20])

print("\nCheck completed!")
