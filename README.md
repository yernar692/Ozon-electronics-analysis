# Ozon Electronics Analysis: From Scraping to Price Prediction

An end-to-end data project on the **Ozon** (ozon.kz) marketplace. It covers collecting product data for laptops, smartphones and tablets, cleaning it, engineering features, exploring price drivers, and building models that predict price from hardware specifications.

![Price vs. features](price_vs_features.png)

> **Disclaimer:** This project was made for educational and portfolio purposes. The data was collected from publicly visible product pages. Please read the marketplace's terms of use before running the scraper yourself.

## Tech Stack

* **Data sourcing:** Python, Selenium, `undetected-chromedriver`, `requests`
* **Data processing:** Pandas, NumPy
* **Feature engineering and modeling:** Scikit-learn, XGBoost, Random Forest
* **Visualization:** Matplotlib, Seaborn

## Project Documents

* [`rocky_road_report.pdf`](rocky_road_report.pdf): written report with methodology and results
* [`rocky_road_presentation.pdf`](rocky_road_presentation.pdf): presentation slides
* [`rocky_road_code.ipynb`](rocky_road_code.ipynb): the full analysis notebook

## Repository Structure

```
.
├── data/
│   ├── raw/
│   │   ├── url/             # collected product links
│   │   └── categories/      # raw JSON responses from Ozon's internal API
│   └── processing/          # cleaned datasets (CSV and JSON) per category
├── src/
│   └── parser/
│       ├── get_links.py     # collects product URLs
│       └── fetch_cards.py   # fetches product specifications
├── rocky_road_code.ipynb    # cleaning, feature engineering, EDA, modeling
├── rocky_road_dataset.csv   # final combined dataset
├── price_vs_features.png
├── requirements.txt
└── README.md
```

## Quick Start

### 1. Install dependencies

Python 3.9+ is required.

```bash
pip install -r requirements.txt
```

### 2. Parser configuration

The product-data requests need valid session values from your own browser. **The repository contains no cookies or tokens**, so you have to add yours locally:

1. Open [Ozon](https://www.ozon.kz) in your browser.
2. Open Developer Tools (**F12**) and go to the **Network** tab.
3. Filter requests by **XHR**.
4. Find a request whose URL contains `pixis` (Ozon's internal API for product data).
5. Right-click the request, then **Copy** and **Copy as cURL (bash)**.
6. Paste the cURL command into [convertcurl.com](https://convertcurl.com/) to convert it to Python.
7. Copy the `cookies` and `headers` from the output into the matching dictionaries in `src/parser/fetch_cards.py`.

> **Never commit your real cookies.** They give access to your session and expire after a while, so you will need to refresh them if requests start failing. Before every commit, check that the cookie values in `fetch_cards.py` and the notebook are empty again.

### 3. Why `undetected-chromedriver`?

Standard Selenium exposes automation flags (such as the `webdriver` property) that the site's bot protection detects. `undetected-chromedriver` patches the Chrome driver to avoid these flags, which allows the link-collection step to run through paginated category pages.

## Data Pipeline

### Stage 1: Data collection

Located in `src/parser/`:

1. **`get_links.py`** opens the category pages (Laptops, Smartphones, Tablets) with `undetected_chromedriver`, scrolls through the paginated results and saves the product URLs to `data/raw/url/`.
2. **`fetch_cards.py`** iterates over the collected URLs and uses `requests` to call Ozon's internal JSON API, which returns structured hardware specifications (`webCharacteristics`). Parsing JSON is much lighter than parsing HTML. The responses are saved to `data/raw/categories/`.

### Stage 2: Data cleaning

In `rocky_road_code.ipynb`:

* Flattens the nested JSON responses into tables.
* Drops rows with a missing target variable (price).
* Cleans text values, for example removing the "ГБ" or "Гц" units from numeric strings and converting them to numbers.
* Fills missing secondary specifications with median values.

### Stage 3: Feature engineering

* Maps Russian specification titles to unified English column names (`cpu_freq`, `ram`, `storage_ssd`, and so on).
* Applies One-Hot and Label Encoding to categorical features (brand, processor, operating system).
* Scales continuous variables with `StandardScaler`.

### Stage 4: Exploratory analysis and hypothesis testing

* Visualizes price distributions across the three categories.
* Plots correlation matrices to show relationships between specifications and price (for example, RAM size vs. price).
* Runs hypothesis tests (for example, two-sample t-tests) to check for statistically significant price differences between brands.

### Stage 5: Predictive modeling

* Splits the data into training and test sets.
* Trains a baseline **Random Forest Regressor**.
* Trains an **XGBoost Regressor** with tuned hyperparameters (`n_estimators=200`, `learning_rate=0.1`, `max_depth=6`).
* Compares the models with MAE, RMSE and R².

## Data Storage

* `data/raw/url/`: JSON files with the collected product links.
* `data/raw/categories/`: raw JSON responses from Ozon's internal API with unprocessed product specifications.
* `data/processing/`: cleaned datasets per category (`laptops`, `smartphones`, `tablets`) and the combined `rocky_road_dataset`, in CSV and JSON formats.