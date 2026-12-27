import re
import csv
from pathlib import Path

source = Path("data/airdopes141_amazon_raw.txt")
output = Path("data/airdopes141_amazon_parsed.csv")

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

    metadata = [x for x in metadata if x.lower() != "from india"]
    reviewer = metadata[0] if metadata else ""
    title = metadata[-1] if len(metadata) > 1 else ""

    colour = ""
    verified = False
    helpful_votes = ""
    clean_body = []

    next_date = (
        date_positions[index + 1][0]
        if index + 1 < len(date_positions)
        else len(lines)
    )

    body_lines = lines[date_line + 1:next_date]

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

    # Detect possible Gen 2 / listing mismatch
    combined = f"{reviewer} {title} {review_text}".lower()

    mismatch_terms = [
        "gen 2", "gen2", "48 hours", "48hrs",
        "48-hour", "bluetooth 5.3", "bluetooth 5.4",
        "quad microphone", "quad-mic", "4 mic",
        "beast mode"
    ]

    mismatch_reasons = [
        term for term in mismatch_terms if term in combined
    ]

    # Detect suspicious reviewer field
    suspicious_reviewer = (
        len(reviewer) > 40
        or any(term in reviewer.lower() for term in [
            "battery", "product", "quality", "under1000",
            "size is", "fragrance", "lamp was"
        ])
    )

    flags = []
    reasons = []

    if mismatch_reasons:
        flags.append("Possible_Variant_Mismatch")
        reasons.append(
            "Gen 2 or newer-spec reference: " +
            ", ".join(mismatch_reasons)
        )

    if suspicious_reviewer:
        flags.append("Possible_Malformed_Record")
        reasons.append("Reviewer field may contain review text")

    if not review_text:
        flags.append("Incomplete_Review")
        reasons.append("Review text is blank")

    if not flags:
        flags.append("Normal_Review")

    records.append({
        "Source": "Amazon",
        "ASIN": "B09N3ZNHTY",
        "Product": "boAt Airdopes 141",
        "Reviewer": reviewer,
        "Title": title,
        "Rating": "",
        "Review_Date": match.group(1),
        "Colour": colour,
        "Verified_Purchase": verified,
        "Review_Text": review_text,
        "Helpful_Votes": helpful_votes,
        "Is_Incomplete": not bool(review_text),
        "Review_Flag": ";".join(flags),
        "Review_Flag_Reason": "; ".join(reasons)
    })

fields = [
    "Source", "ASIN", "Product", "Reviewer", "Title",
    "Rating", "Review_Date", "Colour", "Verified_Purchase",
    "Review_Text", "Helpful_Votes", "Is_Incomplete",
    "Review_Flag", "Review_Flag_Reason"
]

with output.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(records)

print("Parsed records:", len(records))
print("CSV saved:", output)
print("Blank review texts:", sum(not r["Review_Text"] for r in records))
print("Possible variant mismatches:", sum("Possible_Variant_Mismatch" in r["Review_Flag"] for r in records))
print("Possible malformed records:", sum("Possible_Malformed_Record" in r["Review_Flag"] for r in records))
print("Verified purchases:", sum(r["Verified_Purchase"] for r in records))

