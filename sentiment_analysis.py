import re
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

INPUT_FILE = "data/final_master_reviews_stone350_v2_candidate.csv"
OUTPUT_FILE = "data/final_master_reviews_sentiment_candidate.csv"

analyzer = SentimentIntensityAnalyzer()

HINGLISH_MARKERS = {
    "hai", "hain", "tha", "thi", "the", "nahi", "nahin",
    "bahut", "bohot", "bhot", "acha", "achha", "kharab",
    "mera", "meri", "mujhe", "iska", "iski", "eska", "eski",
    "esme", "esa", "vasa", "lekin", "kyunki", "kar", "karta",
    "karti", "raha", "rahi", "rha", "liye", "mein", "mae",
    "bhi", "aur", "toh", "bhai", "awaaz", "awaz", "avaz",
    "sahi", "mil", "gaya", "gayi", "hua", "ap", "aap",
    "koi", "agar", "baki", "bilkul", "lia", "mast",
    "gajab", "bekar", "ahe", "ane", "lagi", "din", "ghar",
    "resive"
}

MANUAL_SENTIMENT = {
    "1d036ee9-5b89-4540-8ea8-1e188403f293": "Positive",
    "9af61459-bcbe-4aa0-a584-d64237379eae": "Positive",
    "AMZ-B0CJRWP3YW-086": "Negative",
    "AMZ-B0CJRWP3YW-043": "Positive",
    "AMZ-B0CJRWP3YW-028": "Positive",
    "AMZ-B0CJRWP3YW-030": "Negative",
    "AMZ-B0CJRWP3YW-057": "Positive",
    "AMZ-B0CJRWP3YW-076": "Negative",
    "AMZ-B09N3ZNHTY-216ec4a021808899": "Positive",
    "AMZ-B09N3ZNHTY-a135226807cb6bfa": "Mixed",
    "AMZ-B09N3ZNHTY-8eefb06e191f2dfa": "Mixed"
}


def detect_language(text):
    if pd.isna(text) or not str(text).strip():
        return "Unclear"

    text = str(text).lower()

    if re.search(r"[\u0900-\u097F]", text):
        return "Hindi"

    words = set(re.findall(r"[a-z]+", text))

    if not words:
        return "Unclear"

    marker_count = len(words.intersection(HINGLISH_MARKERS))

    if marker_count >= 2:
        return "Hinglish"

    return "English_or_Uncertain"


def classify_sentiment(text, language, review_id):
    if review_id in MANUAL_SENTIMENT:
        return MANUAL_SENTIMENT[review_id], None, "Manual_Review"

    if pd.isna(text) or not str(text).strip():
        return "Unclassified", None, "No_Text"

    if language in {"Hindi", "Hinglish", "Unclear"}:
        return "Unclassified", None, "Pending_Manual_Review"

    scores = analyzer.polarity_scores(str(text))
    compound = scores["compound"]

    if compound >= 0.05:
        sentiment = "Positive"
    elif compound <= -0.05:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    return sentiment, compound, "VADER_English_Baseline"


def main():
    df = pd.read_csv(INPUT_FILE)

    required_columns = {"Review_ID", "Review_Text"}
    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    df["Review_ID"] = df["Review_ID"].fillna("").astype(str)
    df["Review_Text"] = df["Review_Text"].fillna("").astype(str)

    df["Review_Length"] = df["Review_Text"].str.len()

    df["Review_Language"] = df["Review_Text"].apply(
        detect_language
    )

    results = df.apply(
        lambda row: classify_sentiment(
            row["Review_Text"],
            row["Review_Language"],
            row["Review_ID"]
        ),
        axis=1
    )

    df["Sentiment"] = [result[0] for result in results]
    df["Sentiment_Score"] = [result[1] for result in results]
    df["Sentiment_Method"] = [result[2] for result in results]

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n===== SENTIMENT ANALYSIS V1 =====")
    print("Total reviews:", len(df))

    print("\n===== LANGUAGE COUNTS =====")
    print(df["Review_Language"].value_counts(dropna=False))

    print("\n===== SENTIMENT COUNTS =====")
    print(df["Sentiment"].value_counts(dropna=False))

    print("\n===== METHOD COUNTS =====")
    print(df["Sentiment_Method"].value_counts(dropna=False))

    print("\n===== MANUAL REVIEW VALIDATION =====")
    print("Manual labels applied:",
          (df["Sentiment_Method"] == "Manual_Review").sum())

    print("Expected manual labels:", len(MANUAL_SENTIMENT))

    print("\nUnclassified reviews:",
          (df["Sentiment"] == "Unclassified").sum())

    print("\n===== SCORE VALIDATION =====")
    print("Missing scores:", df["Sentiment_Score"].isna().sum())

    print("\nSaved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
    