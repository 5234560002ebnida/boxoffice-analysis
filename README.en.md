[한국어](README.md) | [日本語](README.ja.md) | **English**

# 🎬 Korean Box Office Data Collection and Analysis (Cine21 × KOBIS)

I scraped the box office Top 10 and critics' 20-character reviews from Cine21, a Korean film magazine site, collected 28 days of daily box office data through the KOBIS Open API of the Korean Film Council, and analyzed them together.

- **Collected on**: 2026-12-04 (KOBIS period 2026-11-06 – 2026-12-03)
- **Analysis**: EDA (Q1–Q4), text analysis of the 20-character reviews, time-series analysis of daily admissions

## Folder structure

```
.
├── data/                       # collected CSVs (the notebook reads these from chapter 3)
│   ├── cine21_movies.csv       # Cine21 Top 10 + details
│   ├── cine21_reviews.csv      # critics' ratings and 20-character reviews (26)
│   ├── kobis_daily.csv         # KOBIS daily box office (28 days × Top 10)
│   ├── kobis_nation_daily.csv  # daily admissions and revenue, Korean vs foreign films
│   └── kobis_movie_info.csv    # details for 39 films in the period
├── notebooks/
│   └── boxoffice_analysis.ipynb  # collection → EDA → text → time series → conclusions (outputs included)
├── src/                        # the collection code as scripts
│   ├── config.py               # paths and settings; reads the KOBIS key from .env
│   ├── cine21.py               # Cine21 scraping
│   ├── kobis.py                # KOBIS API calls
│   └── collect.py              # run: python -m src.collect
├── .env.example                # template for API keys (real keys go in .env, which is not uploaded)
├── .gitignore
└── requirements.txt
```

## How to run

```bash
# 1) Install packages
pip install -r requirements.txt

# 2) Set the API key: copy .env.example to .env and enter your key
cp .env.example .env
#    in .env:  KOBIS_KEY=your_issued_key

# 3) (Optional) Collect fresh data → overwrites the CSVs in data/
python -m src.collect               # everything
python -m src.collect --only cine21 # Cine21 only
python -m src.collect --only kobis  # KOBIS only

# 4) Run the analysis notebook
jupyter notebook notebooks/boxoffice_analysis.ipynb
```

> The collected data is already in `data/`, so you can run the notebook **from chapter 3 (EDA)** without a key.
> A KOBIS key can be issued at the [KOBIS Open API](https://www.kobis.or.kr/kobisopenapi/homepg/main/main.do).

## Collection

| Source | Method | Content |
|---|---|---|
| Cine21 | `requests` + `BeautifulSoup` | Box office Top 10 on the main page → genre, rating, runtime, country, director, critic and audience ratings, and critics' 20-character reviews from each detail page |
| KOBIS | Open API (JSON) | 28 days of daily box office, box office split by Korean/foreign films, film details — 123 calls in total |

Crawling etiquette: checked `robots.txt`, set a User-Agent, waited 1 second between requests (0.3 seconds for the API), and retried at most twice.

## Key results

| Question | Result |
|---|---|
| **Q1.** What do top films have in common? | Animation is the most common genre in the Cine21 Top 10 (4 films), but mystery has the largest share of 28-day admissions (39.3%) → "genres released most" and "genres audiences flock to" differ |
| **Q2.** Critics' ratings vs box office | Spearman ρ = −0.54 (n=7). Re-releases and long runs have a big influence, so this is read only as a tendency |
| **Q3.** Screens vs box office | Log correlation between screens and admissions r = 0.62. The #1 film takes 35% of Top 10 admissions on average. Admissions per screening are highest for a concert film (Lim Young-woong) |
| **Q4.** Korean vs foreign films | Korean films' share averaged 44.6% (18.1%–66.5%) and overtook foreign films after the Korean film *폭설* was released on 11/18 |
| Text | Extracted distinctive keywords for each film with TF-IDF (e.g., Chiikawa → brutal, dark, fairy tale) |
| Time series | Weekend admissions are 2.6× weekdays. A "same weekday last week" baseline (MAPE 19.7%) beat SARIMA (26.6%) |

## Limitations

- The Cine21 Top 10 is a single snapshot of 10 films, so correlations only indicate tendencies.
- The first number on Cine21's main cards (`daily_audience`) is much larger than KOBIS daily admissions and is **likely weekly admissions**; cumulative admissions were used in the analysis.
- The days-since-release adjustment in Q2 is distorted for re-releases, which are counted from the original release date (e.g., *Eternal Sunshine*).
- KOBIS daily box office covers only the Top 10, so total admissions are the sum of the top 10 films, not the whole market.
- The 28-day series observes the weekly pattern only four times, so forecasts are highly uncertain.
- If the sites change their structure, the scraping selectors need to be checked again.

## Data sources

- [Cine21](https://www.cine21.com)
- [Korean Film Council KOBIS Open API](https://www.kobis.or.kr/kobisopenapi/homepg/main/main.do)
