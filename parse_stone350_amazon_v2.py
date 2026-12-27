import re
import csv
from pathlib import Path

source = Path("data/stone350_amazon_raw.txt")
output = Path("data/stone350_amazon_parsed_v2.csv")

text = source.read_text(encoding="utf-8")
lines = text.splitlines()

date_re = re.compile(
    r"Reviewed in (.*?) on (\d{1,2} \w+ \d{4})",
    re.I
)

helpful_re = re.compile(
    r"(\d+|One|Two)\s+(?:person|people)\s+found this helpful",
    re.I
)

date_positions = [
    (i, date_re.search(line))
    for i, line in enumerate(lines)
    if date_re.search(line)
]

records = []
previous_report = -1

for index, (date_line, match) in enumerate(date_positions):

    # Reviewer and title: lines between previous Report and date
    metadata = [
        line.strip()
        for line in lines[previous_report + 1:date_line]
        if line.strip()
        and line.strip().lower() not in (
            "from india",
            "from other countries",
            "translate review to english",
            "helpful",
            "report"
        )
    ]

    metadata = [
        x for x in metadata
        if not x.startswith("Reviewed in ")
        and not x.upper().startswith(("PRODUCT:", "ASIN:", "SOURCE:", "COLOUR:"))
    ]

    reviewer = metadata[0] if metadata else ""
    title = metadata[1] if len(metadata) > 1 else ""

    rating = ""
    for item in metadata:
        rating_match = re.search(
            r"([1-5]\.0) out of 5 stars", item, re.I
        )
        if rating_match:
            rating = rating_match.group(1)

    # Read body until this review's Report marker
    body_lines = []
    colour = ""
    verified = False
    helpful_votes = ""

    report_line = None

    for j in range(date_line + 1, len(lines)):
        s = lines[j].strip()

        if s.lower() == "report":
            report_line = j
            break

        if not s:
            continue

        if s.startswith("Colour:"):
            colour = s.replace("Colour:", "", 1).strip()
            continue

        if s == "Verified Purchase":
            verified = True
            continue

        if s.lower() in (
            "helpful",
            "translate review to english",
            "click to play video"
        ):
            continue

        vote_match = helpful_re.search(s)
        if vote_match:
            value = vote_match.group(1).lower()
            helpful_votes = {
                "one": 1,
                "two": 2
            }.get(value, value)
            continue

        body_lines.append(s)

    review_text = "\n".join(body_lines).strip()

    country = match.group(1).strip()
    if country.lower() == "india":
        country = "India"
    elif "united arab emirates" in country.lower():
        country = "United Arab Emirates"

    records.append({
        "Review_ID": f"AMZ-B0CJRWP3YW-{index + 1:03d}",
        "Source": "Amazon",
        "ASIN": "B0CJRWP3YW",
        "Product": "boAt Stone 350",
        "Reviewer": reviewer,
        "Title": title,
        "Rating": rating,
        "Review_Date": match.group(2),
        "Country": country,
        "Colour": colour,
        "Verified_Purchase": verified,
        "Review_Text": review_text,
        "Helpful_Votes": helpful_votes,
        "Is_Incomplete": report_line is None
    })

    if report_line is not None:
        previous_report = report_line

fields = list(records[0].keys()) if records else []

with output.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(records)

print("Parsed records:", len(records))
print("CSV saved:", output)
print("India records:", sum(r["Country"] == "India" for r in records))
print("UAE records:", sum(r["Country"] == "United Arab Emirates" for r in records))
print("Blank reviewers:", sum(not r["Reviewer"] for r in records))
print("Blank review texts:", sum(not r["Review_Text"] for r in records))
print("Missing Report markers:", sum(r["Is_Incomplete"] for r in records))
print("Duplicate IDs:", len(records) - len(set(r["Review_ID"] for r in records)))
