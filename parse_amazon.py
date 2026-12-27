import re
import csv
from pathlib import Path

source = Path("data/amazon_reviews_raw.txt")
output = Path("data/amazon_reviews_parsed.csv")

text = source.read_text(encoding="utf-8")
lines = text.splitlines()

date_re = re.compile(
    r"Reviewed in India on (\d{1,2} \w+ \d{4})",
    re.I
)

helpful_re = re.compile(
    r"(?P<count>\d+|One|Two)\s+(?:person|people)\s+found this helpful",
    re.I
)

date_positions = [
    (i, date_re.search(line))
    for i, line in enumerate(lines)
    if date_re.search(line)
]

records = []

for index, (date_line, match) in enumerate(date_positions):

    # Reviewer and title
    previous_end = 0

    for j in range(date_line - 1, -1, -1):
        if lines[j].strip().lower() == "report":
            previous_end = j + 1
            break

    metadata = [
        x.strip()
        for x in lines[previous_end:date_line]
        if x.strip()
    ]

    reviewer = metadata[0] if metadata else ""
    title = metadata[-1] if len(metadata) > 1 else ""

    # Optional rating, if present
    rating = ""

    for item in metadata:
        rating_match = re.search(
            r"([1-5]\.0) out of 5 stars", item, re.I
        )
        if rating_match:
            rating = rating_match.group(1)
            break

    # Find next review boundary
    next_date = (
        date_positions[index + 1][0]
        if index + 1 < len(date_positions)
        else len(lines)
    )

    body_lines = lines[date_line + 1:next_date]

    colour = ""
    verified = False
    helpful_votes = ""
    clean_body = []

    for line in body_lines:
        s = line.strip()

        if not s:
            continue

        if s.startswith("Colour:"):
            colour = s.replace("Colour:", "", 1).strip()
            continue

        if s == "Verified Purchase":
            verified = True
            continue

        # Remove helpful vote text, even if it is on the same line
        vote_match = helpful_re.search(s)

        if vote_match:
            value = vote_match.group("count").lower()
            helpful_votes = {
                "one": 1,
                "two": 2
            }.get(value, value)

            prefix = s[:vote_match.start()].strip()

            if prefix:
                clean_body.append(prefix)

            break

        if s.lower() in ("helpful", "report"):
            break

        clean_body.append(s)

    review_text = " ".join(clean_body).strip()

    records.append({
        "Source": "Amazon",
        "ASIN": "B07PR1CL3S",
        "Product": "Variant unverified",
        "Reviewer": reviewer,
        "Title": title,
        "Rating": rating,
        "Review_Date": match.group(1),
        "Colour": colour,
        "Verified_Purchase": verified,
        "Review_Text": review_text,
        "Helpful_Votes": helpful_votes,
        "Is_Incomplete": index == len(date_positions) - 1
    })

fields = list(records[0].keys()) if records else []

with output.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(records)

print("Parsed records:", len(records))
print("CSV saved:", output)
print("Last record marked incomplete:", records[-1]["Is_Incomplete"] if records else "No records")
