# ArticleInsights

A data analysis and NLP project exploring ~2,000 Times Network news articles: editorial patterns (author productivity, keyword usage, article length), sentiment, and a full NLP pipeline (entity extraction, automated keyword extraction, summarization, topic modeling, and semantic clustering), with keyword extraction and summarisation checked against the article dataset's own ground truth (`Keywords`, `Synopsis`) wherever possible.

## Overview

The project scrapes article JSON from Times Network's S3-hosted content store, flattens it into a tabular dataset, and runs two layers of analysis on top:

1. **Descriptive analytics**: who writes the most, what gets tagged, how article length varies by author/keyword.
2. **NLP pipeline**: sentiment scoring, named entity recognition, automated keyword extraction, extractive summarization, topic modeling, and embedding-based clustering, each evaluated where possible against the dataset's real editorial metadata rather than treated as a black box.

All analysis lives in `index.ipynb`; every cell has been executed against the real data, so the notebook's outputs (tables, charts, printed metrics) are genuine results, not placeholders.

## Project Structure

```
index.ipynb          # Cleaning, analysis and export
build_dashboard.py   # Builds the interactive web dashboard from the notebook's exports
main.py              # Small FastAPI app over the cleaned data
new.ipynb            # Alternative data collection notebook with retries
file.csv             # Scraped data: 2,000 rows
outputs/             # articles_clean.csv, summary.json, dashboard.html
requirements.txt
```

## Setup and run

```bash
python3 -m venv virtualenv && source virtualenv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python -c "import nltk; nltk.download('punkt_tab'); nltk.download('stopwords')"

jupyter execute index.ipynb --inplace   # analysis and exports
python build_dashboard.py               # web dashboard -> outputs/dashboard.html
uvicorn main:app                        # optional API
```

Open `outputs/dashboard.html` in any browser (one self-contained file, no server or internet needed). Click any bar, slice, month or heatmap cell to filter every chart, KPI and the article table; selections combine, and there are also search and drop-down filters, light and dark themes, a detail view per article and CSV export of the filtered rows.

Scraping is skipped when `file.csv` exists. Re-scraping needs the URL list in the first code cell.

## Cleaning rules

- Markup, scripts, social embeds, "Also read" links and disclaimers are removed from text and synopses.
- Excluded: 665 rows with no text, 7 duplicates and 4 stub or test rows, leaving **1,324 articles**.
- Keywords are lower-cased and de-duplicated per article.

## Results

| Measure | Value |
|---|---|
| Bylines | 120 |
| Median / mean length (words) | 335 / 384 |
| Sentiment (positive / neutral / negative) | 822 / 168 / 334 |
| KeyBERT exact / shares a word with human keywords | 6.9% / 72.8% |
| ROUGE-1: TextRank / first two sentences | 0.32 / 0.40 |

TextRank scores below the first-two-sentences baseline.

## Limitations

- The sample is the first 2,000 of about 20,000 URLs, mostly from Dec 2023 to Mar 2024, so volume over time does not reflect publishing output.
- Only the first byline of each article is stored.
- Sentiment is VADER averaged over sentences: tone of wording, not editorial stance.
- Entity types come from a small spaCy model and are approximate.
- Topic and cluster names in the dashboard are hand-written; re-check them if the data or model settings change.
