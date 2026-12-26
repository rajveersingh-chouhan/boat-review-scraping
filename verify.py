
import pandas as pd
from pathlib import Path

data = Path("data")

files = [
    "historical_reviews.csv",
    "reviews_2026.csv"
]

for filename in files:
    path = data / filename

    print("\n" + "=" * 45)
    print("FILE:", filename)

    if not path.exists():
        print("ERROR: File not found!")
        continue

    df = pd.read_csv(path)

    print("Total rows:", len(df))
    print("Columns:", list(df.columns))

    if not df.empty:
        print("\nProduct-wise count:")
        print(df["Product"].value_counts().to_string())

        print("\nSource-wise count:")
        print(df["Source"].value_counts().to_string())

        print("\nDuplicate rows:", df.duplicated().sum())

        print("\nMissing values:")
        print(df.isnull().sum().to_string())
    else:
        print("Dataset is empty.")

print("\n" + "=" * 45)
print("DATA QUALITY REPORT")
print("=" * 45)

report = data / "data_quality_report.txt"

if report.exists():
    print(report.read_text(encoding="utf-8"))
else:
    print("Report file not found!")

print("\nVerification completed!")
