## Final Dataset Summary

- **Total individual review records:** 31
- **Products covered:** 3
- **Sources:** boAt Official Website and Flipkart
- **boAt reviews:** 18
- **Flipkart reviews:** 13
- **2026 reviews:** 4
- **Historical reviews:** 27
- **Exact duplicate records removed:** 0

### Product-wise Distribution

| Product | Records |
|---|---:|
| boAt Airdopes 141 | 6 |
| boAt Rockerz 450 | 9 |
| boAt Stone 350 | 16 |

### Source-wise Distribution

| Source | Records |
|---|---:|
| boAt Official Website | 18 |
| Flipkart | 13 |

### Output Files

- `data/final_master_reviews.csv`
- `data/reviews_2026.csv`
- `data/final_quality_report.txt`

### Limitations

- Only individual reviews available in the downloaded HTML were extracted.
- Some review fields were unavailable.
- Flipkart records have missing ratings and reviewer information.
- Duplicate checking was performed using product, title, review text and date.
- The dataset does not represent all reviews available on the websites.
