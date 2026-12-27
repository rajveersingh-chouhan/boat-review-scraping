# boAt Product Reviews — Scraping, Sentiment Analysis & ABSA Dashboard

An end-to-end product review analytics project that collects and processes customer reviews of boAt products, performs sentiment analysis and Aspect-Based Sentiment Analysis (ABSA), and presents the findings through an interactive web dashboard.

## Project Overview

The project analyzes customer feedback for three boAt products:

- boAt Airdopes 141
- boAt Rockerz 450
- boAt Stone 350

The objective is to identify customer satisfaction patterns, product strengths, recurring complaints, and areas for improvement.

## Key Features

- Review collection and extraction using Python.
- Data cleaning and duplicate validation.
- Sentiment classification: Positive, Negative, Neutral and Mixed.
- Aspect-Based Sentiment Analysis across 16 product aspects.
- Product-wise and aspect-wise sentiment comparisons.
- Interactive dashboard with KPIs, charts, filters and review explorer.

## Dataset Overview

| Metric | Records |
|---|---:|
| Original customer reviews | 314 |
| Aspect-review records | 336 |
| Unique reviews analyzed in ABSA | 183 |
| Products | 3 |
| Product aspects | 16 |

Review sources include Amazon, Flipkart and the boAt official website.

## ABSA Methodology

The ABSA pipeline uses a combination of:

- Rule-based aspect and context extraction.
- VADER-based sentiment analysis.
- Aspect-level sentiment classification.
- Manual audit overrides for selected records.

The final dataset contains:

| Sentiment | Aspect-review records |
|---|---:|
| Positive | 207 |
| Negative | 84 |
| Neutral | 37 |
| Mixed | 8 |
| **Total** | **336** |

This is a rule-based analytical approach, not a trained machine-learning model. The sentiment labels should be interpreted as analytical estimates rather than ground-truth classifications.

## Dashboard

The interactive dashboard includes:

- Total review and product KPIs.
- Product-wise review distribution.
- Source contribution and rating distribution.
- Overall sentiment distribution.
- Sentiment comparison by product.
- Aspect-level sentiment analysis.
- Aspect Review Explorer with review context and sentiment scores.
- Product, source, rating and search filters.

## Technology Stack

**Data Collection & Processing**
- Python
- Requests
- BeautifulSoup
- Pandas
- python-dateutil

**Analysis**
- VADER Sentiment
- Rule-based ABSA
- Manual validation

**Dashboard**
- HTML
- CSS
- JavaScript
- Chart.js
- PapaParse

## Project Structure

```text
boat-review-scraping/
│
├── data/
│   ├── public_master_reviews.csv
│   ├── absa_results_v5_candidate.csv
│   └── absa_summary_v5_candidate.csv
│
├── dashboard_absa.html
├── dashboard.html
├── absa_dashboard.js
├── scraper.py
├── absa_analysis_v5.py
├── sentiment_analysis.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Run the Dashboard Locally

1. Clone or download the repository.
2. Install Python dependencies:

```bash
pip install -r requirements.txt
```

3. Start a local server from the project directory:

```bash
python -m http.server 8000
```

4. Open the dashboard:

```text
http://localhost:8000/dashboard_absa.html
```

A local server is required because the dashboard loads CSV files using PapaParse.

## Limitations

- The dataset is a collected sample and does not represent every boAt customer review.
- Rule-based sentiment classification can misinterpret sarcasm, complex wording and context.
- Mixed sentiment represents reviews containing conflicting opinions about an aspect.
- Manual audit overrides are used for selected classifications.
- Results are intended for exploratory product feedback analysis, not as a definitive measure of customer satisfaction.

## Future Improvements

- Improve sentiment classification using transformer-based NLP models.
- Expand the review dataset across more products and sources.
- Add automated review collection and scheduled data updates.
- Add further product comparison and trend analysis.

---

**Project Focus:** Web Scraping | Data Cleaning | NLP | Sentiment Analysis | Aspect-Based Sentiment Analysis | Data Visualization