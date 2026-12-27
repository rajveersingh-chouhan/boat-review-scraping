from pathlib import Path

file = Path("dashboard.html")
backup = Path("dashboard_before_amazon.html")

if not file.exists():
    raise FileNotFoundError("dashboard.html not found")

if not backup.exists():
    backup.write_bytes(file.read_bytes())

html = file.read_text(encoding="utf-8")

old = "data/final_master_reviews.csv"
new = "data/final_master_reviews_with_amazon.csv"

if old not in html:
    raise ValueError("Original CSV path not found. Dashboard was not changed.")

html = html.replace(old, new)

file.write_text(html, encoding="utf-8")

print("Dashboard updated:", new)
print("Backup created:", backup)
print("New CSV references:", html.count(new))
