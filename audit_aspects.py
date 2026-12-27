
import pandas as pd
import re
from pathlib import Path

INPUT_FILE = Path("data/final_master_reviews_stone350_v2_candidate.csv")
REPORT_FILE = Path("data/aspect_audit_report_v2.csv")
SUMMARY_FILE = Path("data/aspect_audit_summary_v2.csv")

aspects = {
    "Sound Quality": [
        "sound quality", "audio quality", "sound", "sounds",
        "audio", "bass", "base", "volume", "treble",
        "saund", "awaj", "awaaz", "crackling",
        "crackling sound", "distortion", "muffled",
        "low volume", "sound clarity"
    ],

    "Battery": [
        "battery", "battery backup", "battery life",
        "backup", "playback time", "battery drain",
        "discharge", "discharging", "fast discharge"
    ],

    "Microphone": [
        "mic", "mike", "microphone", "call quality",
        "voice clarity", "can't hear our voice",
        "cannot hear my voice", "voice not audible"
    ],

    "Connectivity": [
        "connectivity", "connection issue",
        "connection problem", "connection problems",
        "pairing", "disconnect", "disconnected",
        "not connect", "not connecting",
        "bluetooth connection", "dual connectivity"
    ],

        "Build Quality": [
        "build quality", "buildup quality", "durability",
        "plastic", "hinge", "hinges", "broken",
        "material", "ear pads", "earcups",
        "head band", "headband", "external damage",
        "inner magnet", "loose", "crack"
    ],

    "Comfort": [
        "comfortable", "comfort", "wearing",
        "fit", "head pain", "cushions", "heavy",
        "prolonged use", "uncomfortable",
        "softness", "soft bud"
    ],

    "Charging": [
        "charging port", "charging time",
        "charging system", "charging issue",
        "charger", "not charging", "charge not working",
        "first charging", "fast charge", "fast charging"
    ],

    "Features": [
        "anc", "noise cancellation", "spatial audio",
        "touch controls", "aux cable", "find my buds",
        "find-buds", "mfb", "gaming mode"
    ],

    "Value for Money": [
        "value for money", "worth the price",
        "worth for the price", "worth the money",
        "good enough for the price", "best in this price",
        "price range", "under budget", "budget friendly",
        "budget-friendly", "affordable", "overpriced",
        "expensive", "worth buying", "not worth",
        "according to price", "price segment"
    ],

    "Product Reliability": [
        "long lasting", "long-lasting", "lasts",
        "still working", "working for years",
        "working for a year", "stopped working after",
        "after some months", "after few months"
    ],

    "Product Functionality": [
        "not working", "doesn't work", "does not work",
        "not turning on", "not turn on",
        "malfunction", "case not working",
        "button not working", "mfb not working"
    ],

    "Customer Support": [
        "customer support", "customer service",
        "service centre", "service center",
        "no response", "warranty", "repair",
        "after sales service", "after-sales service"
    ],

    "Returns & Refunds": [
        "return", "refund", "replacement",
        "return pickup", "return policy",
        "not accepting return", "pickup failed"
    ],

       "Delivery Experience": [
        "order not received", "not received",
        "late delivery", "delivery on time",
        "used product delivered"
    ],

    "Gaming Suitability": [
        "gaming", "gaming performance",
        "gaming experience", "for gaming",
        "game mode"
    ],

    "Overall Product Quality": [
        "product quality", "good quality",
        "poor quality", "average quality",
        "quality is good", "quality is poor",
        "quality has reduced"
    ]
}


def normalize_text(value):
    if pd.isna(value):
        return ""
    return str(value).lower().strip()


def match_keyword(text, keyword):
    pattern = r"(?<![a-z])" + re.escape(keyword) + r"(?![a-z])"
    return re.search(pattern, text) is not None


df = pd.read_csv(INPUT_FILE)

required_columns = ["Review_ID", "Review_Text"]
for column in required_columns:
    if column not in df.columns:
        raise ValueError(f"Missing required column: {column}")

report = []

for _, row in df.iterrows():
    review_text = normalize_text(row["Review_Text"])
    review_id = row["Review_ID"]

    if not review_text:
        continue

    for aspect, keywords in aspects.items():
        matched = [
            keyword for keyword in keywords
            if match_keyword(review_text, keyword)
        ]

        if matched:
            record = {
                "Review_ID": review_id,
                "Aspect": aspect,
                "Matched_Terms": "; ".join(matched),
                "Review_Text": row["Review_Text"]
            }

            for column in ["Product", "Source"]:
                if column in df.columns:
                    record[column] = row[column]

            report.append(record)


report_df = pd.DataFrame(report)

if not report_df.empty:
    report_df = report_df.drop_duplicates(
        subset=["Review_ID", "Aspect"]
    )

    report_df.to_csv(REPORT_FILE, index=False)

    summary = (
        report_df.groupby("Aspect")
        .agg(
            Review_Count=("Review_ID", "nunique")
        )
        .reset_index()
        .sort_values("Review_Count", ascending=False)
    )

else:
    report_df.to_csv(REPORT_FILE, index=False)
    summary = pd.DataFrame(columns=["Aspect", "Review_Count"])

summary.to_csv(SUMMARY_FILE, index=False)

print("\n===== ASPECT AUDIT V2 =====")
print("Total dataset reviews:", len(df))
print("Total aspect-review matches:", len(report_df))
print("Unique reviews with aspects:",
      report_df["Review_ID"].nunique() if not report_df.empty else 0)

print("\n===== ASPECT COUNTS =====")
print(summary.to_string(index=False))

print("\nFiles saved:")
print(REPORT_FILE)
print(SUMMARY_FILE)
