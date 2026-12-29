import os
import re
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

INPUT_FILE = "data/aspect_audit_report_v2.csv"
MASTER_FILE = "data/final_master_reviews_stone350_v2_candidate.csv"

OUTPUT_FILE = "data/absa_results_v5_candidate.csv"
SUMMARY_FILE = "data/absa_summary_v5_candidate.csv"
EXCEL_FILE = "data/absa_summary_v5_candidate.xlsx"

analyzer = SentimentIntensityAnalyzer()

NEGATIVE_PATTERNS = [
    r"\bnot working\b", r"\bdid not work(?:ing)?\b",
    r"\bdoes not work\b", r"\bdoesn't work\b",
    r"\bnot turning on\b", r"\bunable to\b",
    r"\bpoor\b", r"\bbad\b", r"\bworst\b",
    r"\bdisappoint(?:ed|ing)?\b", r"\buncomfortable\b",
    r"\bnot good\b", r"\bnot worth\b",
    r"\bproblem\b", r"\bissue\b", r"\bfaulty\b",
    r"\bdamaged\b", r"\bbroken\b", r"\bstopped working\b",
    r"\bdisconnect(?:s|ed)?\b", r"\bdoesn't last\b",
    r"\bnot satisfied\b", r"\bpoor quality\b",
    r"\bnot up to the mark\b", r"\bslow\b",
    r"\bno sound\b", r"\bno bass\b",
    r"\bcracks?\b", r"\bmuffled\b", r"\bnot detected\b",
    r"\bdoes not fit\b", r"\bnot fit\b",
    r"\bnot audible\b", r"\bnot recommend\b"
]

POSITIVE_PATTERNS = [
    r"\bexcellent\b", r"\bamazing\b", r"\bawesome\b",
    r"\bgreat\b", r"\bvery good\b", r"\bgood\b",
    r"\bbest\b", r"\bperfect\b", r"\bcomfortable\b",
    r"\bworth\b", r"\bimpressive\b", r"\bsatisfied\b",
    r"\bclear\b", r"\bfast\b", r"\bvalue for money\b",
    r"\bworks well\b", r"\bworking fine\b",
    r"\bhighly recommend(?:ed)?\b", r"\blove it\b",
    r"\bno problem\b", r"\bno issues\b"
]

# Aspect terms are used as anchors, not as sentiment words.
ASPECT_TERMS = {
    "Sound Quality": ["sound", "audio", "bass", "treble", "volume", "clarity", "music", "distortion"],
    "Battery": ["battery", "backup", "battery life", "battery backup"],
    "Microphone": ["mic", "microphone", "voice quality", "call quality"],
    "Connectivity": ["bluetooth", "connectivity", "connection", "connected", "disconnect", "pairing"],
    "Build Quality": ["build quality", "build", "material", "plastic", "headband", "hinge", "cushion", "ear pads"],
    "Comfort": ["comfort", "comfortable", "uncomfortable", "fit", "ear", "ears", "heavy", "weight", "pain", "earcups"],
    "Charging": ["charging", "charger", "charging port", "fast charge", "fast charging", "charge cable", "type c"],
    "Features": ["features", "noise cancellation", "anc", "waterproof", "aux", "controls", "buttons", "modes", "touch control", "spatial audio"],
    "Value for Money": ["price", "worth", "value for money", "affordable", "budget", "money", "cost", "expensive", "cheap", "pricing"],
    "Product Reliability": ["reliability", "lasts", "lasted", "stopped working", "durability", "lifespan", "wore out"],
    "Product Functionality": ["working", "not working", "work properly", "turn on", "functionality", "malfunction", "not responding"],
    "Customer Support": ["customer support", "customer service", "service centre", "warranty", "repair", "support team", "customer care"],
    "Returns & Refunds": ["return", "returned", "refund", "replacement", "exchange", "return pickup", "return policy"],
    "Delivery Experience": ["delivery", "delivered", "shipping", "package", "received", "courier", "late delivery"],
    "Gaming Suitability": ["gaming", "gamer", "pubg", "latency", "delay", "footsteps", "battle royale", "gaming experience"],
    "Overall Product Quality": ["overall product", "overall quality", "product quality", "good product", "bad product"]
}


def normalize(text):
    text = str(text).lower()
    text = text.replace("â€™", "'").replace("â€˜", "'")
    return re.sub(r"\s+", " ", text).strip()


def contains_term(text, term):
    text = normalize(text)
    term = normalize(term)
    if not term:
        return False
    pattern = r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])"
    return re.search(pattern, text) is not None


def split_sentences(text):
    text = str(text)
    text = re.sub(r"\s+#", " <SPLIT> ", text)
    parts = re.split(r"<SPLIT>|(?<=[.!?;])\s+|\n+", text)
    return [p.strip() for p in parts if len(p.strip()) >= 3]


def split_clauses(text):
    # Contrast words divide positive and negative opinions.
    parts = re.split(
        r"\b(?:but|however|although|though|whereas|except)\b",
        text,
        flags=re.IGNORECASE
    )
    return [p.strip(" ,:;.-") for p in parts if p.strip(" ,:;.-")]


def sentiment_for_clause(clause):
    text = normalize(clause)

    if not text:
        return "Unclassified", 0.0, "No_Opinion_Detected"

    # "Not bad" is generally positive, not negative.
    text = re.sub(r"\bnot bad\b", "good", text)

    negative_found = any(re.search(p, text) for p in NEGATIVE_PATTERNS)
    positive_found = any(re.search(p, text) for p in POSITIVE_PATTERNS)

    score = analyzer.polarity_scores(text)["compound"]

    # Explicit negative expressions take priority over words
    # that are positive only when considered without negation.
    if negative_found:
        return "Negative", score, "Rule_Based_Aspect_Clause"

    if positive_found:
        return "Positive", score, "Rule_Based_Aspect_Clause"

    if score <= -0.05:
        return "Negative", score, "VADER_Aspect_Clause"

    if score >= 0.05:
        return "Positive", score, "VADER_Aspect_Clause"

    return "Neutral", score, "VADER_Neutral_Aspect_Clause"


def extract_and_classify(review, aspect, matched_terms):
    sentences = split_sentences(review)

    audit_terms = [
        t.strip() for t in str(matched_terms).split(";") if t.strip()
    ]

    aspect_terms = ASPECT_TERMS.get(aspect, [])
    anchors = list(dict.fromkeys(audit_terms + aspect_terms))

    relevant_clauses = []

    for sentence in sentences:
        clauses = split_clauses(sentence)

        for clause in clauses:
            if any(contains_term(clause, term) for term in anchors):
                relevant_clauses.append(clause)

    # Fallback: retain matched sentence if clause splitting
    # removed useful context or no clause matched.
    if not relevant_clauses:
        for sentence in sentences:
            if any(contains_term(sentence, term) for term in audit_terms):
                relevant_clauses.append(sentence)

    relevant_clauses = list(dict.fromkeys(relevant_clauses))

    if not relevant_clauses:
        return "", "No_Aspect_Context_Found", "Unclassified", 0.0, "Pending_Manual_Review"

    labels = []
    scores = []
    methods = []

    for clause in relevant_clauses:
        label, score, method = sentiment_for_clause(clause)
        if label != "Unclassified":
            labels.append(label)
            scores.append(score)
            methods.append(method)

    if not labels:
        return " ".join(relevant_clauses), "Aspect_Context_Extracted", "Unclassified", 0.0, "Pending_Manual_Review"

    has_positive = "Positive" in labels
    has_negative = "Negative" in labels

    if has_positive and has_negative:
        final_label = "Mixed"
        final_method = "Aspect_Clause_Conflict"
    elif has_negative:
        final_label = "Negative"
        final_method = "Aspect_Clause_Classification"
    elif has_positive:
        final_label = "Positive"
        final_method = "Aspect_Clause_Classification"
    else:
        final_label = "Neutral"
        final_method = "VADER_Neutral_Aspect_Clause"

    average_score = sum(scores) / len(scores) if scores else 0.0

    return (
        " ".join(relevant_clauses),
        "Aspect_Context_Extracted",
        final_label,
        average_score,
        final_method
    )


# MANUAL AUDIT OVERRIDES
MANUAL_OVERRIDES = {
    ("AMZ-B07PR1CL3S-003", "Battery"): "Positive",
    ("AMZ-B07PR1CL3S-003", "Product Reliability"): "Neutral",
    ("AMZ-B07PR1CL3S-003", "Comfort"): "Mixed",
    ("AMZ-B07PR1CL3S-005", "Battery"): "Mixed",
    ("AMZ-B07PR1CL3S-005", "Microphone"): "Negative",
    ("AMZ-B07PR1CL3S-005", "Value for Money"): "Negative",
    ("AMZ-B07PR1CL3S-063", "Battery"): "Positive",
    ("AMZ-B07PR1CL3S-063", "Value for Money"): "Mixed",
    ("AMZ-B07PR1CL3S-089", "Sound Quality"): "Mixed",
    ("AMZ-B07PR1CL3S-089", "Features"): "Mixed",
    ("AMZ-B0CJRWP3YW-058", "Sound Quality"): "Negative",
    ("AMZ-B09N3ZNHTY-3baf171ec067f6d8", "Sound Quality"): "Positive",
    ("AMZ-B09N3ZNHTY-d4a8af424e64c13d", "Sound Quality"): "Mixed",
    ("AMZ-B09N3ZNHTY-d4a8af424e64c13d", "Battery"): "Positive",
    ("AMZ-B09N3ZNHTY-d4a8af424e64c13d", "Overall Product Quality"): "Positive",
    ("AMZ-B09N3ZNHTY-cd41564f7125bf91", "Connectivity"): "Mixed",

    # Manual sentiment audit - December 2026
    ("FLIPKART-LEGACY-003", "Sound Quality"): "Positive",
    ("AMZ-B07PR1CL3S-002", "Sound Quality"): "Positive",
    ("AMZ-B0CJRWP3YW-013", "Sound Quality"): "Mixed",
    ("AMZ-B0CJRWP3YW-028", "Sound Quality"): "Positive",
    ("AMZ-B0CJRWP3YW-057", "Sound Quality"): "Positive",
    ("AMZ-B09N3ZNHTY-e988d79c3ae6de30", "Features"): "Positive",
    ("AMZ-B09N3ZNHTY-3ab1381eb558c613", "Sound Quality"): "Positive",
    ("AMZ-B09N3ZNHTY-3ab1381eb558c613", "Comfort"): "Mixed",
    ("AMZ-B09N3ZNHTY-0550b573c07291a5", "Connectivity"): "Positive",
    ("AMZ-B07PR1CL3S-085", "Sound Quality"): "Positive",
    ("AMZ-B09N3ZNHTY-a135226807cb6bfa", "Features"): "Positive",
    ("AMZ-B09N3ZNHTY-e94d2cfd377cb019", "Battery"): "Positive",
    ("AMZ-B07PR1CL3S-002", "Build Quality"): "Mixed",
}

def main():
    for path in [INPUT_FILE, MASTER_FILE]:
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")

    aspects = pd.read_csv(INPUT_FILE).fillna("")
    master = pd.read_csv(MASTER_FILE).fillna("")

    required_aspect = ["Review_ID", "Aspect", "Matched_Terms", "Review_Text"]
    required_master = ["Review_ID", "Product"]

    for col in required_aspect:
        if col not in aspects.columns:
            raise ValueError(f"Missing aspect column: {col}")

    for col in required_master:
        if col not in master.columns:
            raise ValueError(f"Missing master column: {col}")

    if master["Review_ID"].duplicated().any():
        raise ValueError("Duplicate Review_ID found in master dataset.")

    product_map = master.set_index("Review_ID")["Product"].to_dict()

    false_matches = {
        ("AMZ-B09N3ZNHTY-0550b573c07291a5", "Comfort")
    }

    aspects = aspects[
        ~aspects.apply(
            lambda r: (r["Review_ID"], r["Aspect"]) in false_matches,
            axis=1
        )
    ].copy()

    results = []

    for _, row in aspects.iterrows():
        review_id = row["Review_ID"]
        aspect = row["Aspect"]

        context, status, sentiment, score, method = extract_and_classify(
            row["Review_Text"],
            aspect,
            row["Matched_Terms"]
        )

        override_key = (review_id, aspect)

        if override_key in MANUAL_OVERRIDES:
            sentiment = MANUAL_OVERRIDES[override_key]
            method = "Manual_Audit_Override"

        results.append({
            "Review_ID": review_id,
            "Product": product_map.get(review_id, ""),
            "Aspect": aspect,
            "Matched_Terms": row["Matched_Terms"],
            "Aspect_Context": context,
            "Context_Extraction_Status": status,
            "Aspect_Sentiment": sentiment,
            "Aspect_Sentiment_Score": round(score, 4),
            "Aspect_Sentiment_Method": method
        })

    result = pd.DataFrame(results)

    result.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    summary = (
        result.groupby(["Product", "Aspect", "Aspect_Sentiment"])
        .size()
        .reset_index(name="Review_Count")
    )

    summary.to_csv(SUMMARY_FILE, index=False, encoding="utf-8-sig")

    with pd.ExcelWriter(EXCEL_FILE, engine="openpyxl") as writer:
        result.to_excel(writer, sheet_name="ABSA Results", index=False)
        summary.to_excel(writer, sheet_name="ABSA Summary", index=False)

    print("\n===== ABSA V5 COMPLETED =====")
    print("Total aspect-review rows:", len(result))
    print("Unique reviews:", result["Review_ID"].nunique())

    print("\n===== SENTIMENT COUNTS =====")
    print(result["Aspect_Sentiment"].value_counts().to_string())

    print("\n===== PRODUCT COUNTS =====")
    print(result["Product"].value_counts(dropna=False).to_string())

    print("\n===== EXTRACTION STATUS =====")
    print(result["Context_Extraction_Status"].value_counts().to_string())

    print("\n===== METHOD COUNTS =====")
    print(result["Aspect_Sentiment_Method"].value_counts().to_string())

    print("\n===== VALIDATION =====")
    print("Duplicate Review_ID + Aspect:",
          result.duplicated(["Review_ID", "Aspect"]).sum())
    print("Missing Review_ID:", result["Review_ID"].eq("").sum())
    print("Missing Product:", result["Product"].eq("").sum())
    print("Missing Aspect:", result["Aspect"].eq("").sum())
    print("Missing Aspect Context:", result["Aspect_Context"].eq("").sum())
    print("Invalid sentiment labels:",
          sorted(set(result["Aspect_Sentiment"]) -
                 {"Positive", "Negative", "Neutral", "Mixed", "Unclassified"}))

    print("\n===== FILES CREATED =====")
    print(OUTPUT_FILE)
    print(SUMMARY_FILE)
    print(EXCEL_FILE)


if __name__ == "__main__":
    main()


