import pandas as pd
import re

a = pd.read_csv("data/amazon_reviews_parsed.csv")
m = pd.read_csv("data/final_master_reviews.csv")

def normalize(s):
    return (
        s.fillna("")
        .astype(str)
        .str.lower()
        .str.replace(r"[^a-z0-9]+", " ", regex=True)
        .str.strip()
    )

for df, title_col in [(a, "Title"), (m, "Review_Title")]:
    df["check_title"] = normalize(df[title_col])
    df["check_text"] = normalize(df["Review_Text"])
    df["check_date"] = pd.to_datetime(
        df["Review_Date"], errors="coerce", dayfirst=True
    ).dt.strftime("%Y-%m-%d").fillna("")

a["key_full"] = a["check_title"] + "|" + a["check_text"] + "|" + a["check_date"]
m["key_full"] = m["check_title"] + "|" + m["check_text"] + "|" + m["check_date"]

a["key_text_date"] = a["check_text"] + "|" + a["check_date"]
m["key_text_date"] = m["check_text"] + "|" + m["check_date"]

full_matches = a["key_full"].isin(m["key_full"])
text_matches = a["key_text_date"].isin(m["key_text_date"])

print("DUPLICATE CHECK")
print("Amazon records:", len(a))
print("Master records:", len(m))
print("Exact title + text + date matches:", full_matches.sum())
print("Exact text + date matches:", text_matches.sum())

if full_matches.any():
    print("\nPOTENTIAL EXACT MATCHES:")
    print(a.loc[full_matches, ["Reviewer", "Title", "Review_Date"]].to_string(index=False))

if text_matches.any():
    print("\nTEXT + DATE MATCHES:")
    print(a.loc[text_matches, ["Reviewer", "Title", "Review_Date"]].to_string(index=False))

print("\nNo files modified.")
