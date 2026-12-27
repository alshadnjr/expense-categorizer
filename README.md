# Expense Categorizer

![CI](https://github.com/alshadnjr/expense-categorizer/actions/workflows/ci.yml/badge.svg)

Full-stack web application that classifies bank transaction descriptions into spending categories, flags the ones it is unsure about, and learns from your corrections. Built with scikit-learn, FastAPI, and React.

## Demo

![Uploading a bank export, reviewing uncertain rows, saving corrections, and seeing the merchant recognised next time](demo/demo.gif)

[Watch full MP4 demo](demo/demo.mp4)

## Features

- **Learns from corrections:** fix a merchant once and every later transaction from it gets your category, even with a different store number. Saved in a local SQLite file and kept across restarts.
- **Review list:** results the model is unsure about are flagged, so you check those rows instead of every row. Confirm a guess in one click or change it.
- **Learned merchants panel:** see everything the app has learned and remove any of it.
- **CSV upload:** drag and drop, with quoted commas supported and limits of 5 MB and 5,000 rows.
- **Manual entry** for single transactions.
- **Dashboard:** total spend, spending by category, and spending by month. Income is not counted as spending.
- **Private by default:** runs on your machine, and only merchant names are stored, never full descriptions or amounts.

## Architecture

```mermaid
flowchart LR
    U[Browser: React + Vite] -->|CSV or text| API[FastAPI]
    API --> K{Merchant already learned?}
    K -->|Yes| R[Saved category]
    K -->|No| M[TF-IDF + Logistic Regression]
    M --> C{Confidence at least 0.7?}
    C -->|Yes| A[Accepted]
    C -->|No| Q[Needs review]
    Q -->|User saves| DB[(SQLite corrections)]
    DB --> K
    DB -.->|optional retraining| T[ml/train_model.py]
    T --> M
```

## Model Evaluation

Run it yourself with `cd ml && python3 train_model.py`. It uses 798 synthetic rows from 264 merchants, and tests only on merchants the model was **not** trained on (5-fold, grouped by merchant).

| Measure | Result |
| --- | --- |
| Accuracy on unseen merchants | 62.0% |
| Macro F1 | 0.62 |
| Results with confidence of 0.7 or more | 39.7% of rows, 84.2% correct |
| Sent to review | 60.3% of rows |

**Why this is lower than before.** An earlier version of this README reported 90.62%. That came from a random split in which 96% of test rows belonged to merchants also in the training data, so it mostly measured memory. Measured the new way, that earlier model scored 55.9%. Results move by a few points depending on how merchants are divided into folds.

This is why the app flags uncertain results and learns from corrections: merchants you have corrected are looked up directly, and no longer depend on the model's guess. Accuracy on real bank statements has not been measured.

## Quick Start

### 1. Train the ML model

```bash
cd ml
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 train_model.py
```

This creates `ml/model.pkl` from `ml/transactions_train.csv`. To regenerate the synthetic dataset first, run `python3 generate_data.py`.

To also train on the corrections you have saved, so the model gets better at similar names:

```bash
python3 train_model.py --corrections ../server/data/corrections.db
```

### 2. Start the FastAPI server

```bash
cd server
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

The server loads `../ml/model.pkl` at startup and exposes `http://localhost:8000`.

### 3. Start the frontend

```bash
cd client
npm install
npm run dev
```

Open `http://localhost:5173`. The Vite dev server proxies `/categorize`, `/categorize-csv`, `/corrections`, and `/health` requests to `http://localhost:8000`.

### Try with sample data

Upload `sample_transactions.csv` from the repository root and open **Needs review**, or switch to the **Manual Entry** tab and enter a description such as `NETFLIX.COM` or `STARBUCKS #4521`.

## API Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/categorize` | Single `{"description": "..."}` or batch `{"descriptions": ["...", "..."]}` prediction |
| `POST` | `/categorize-csv` | Upload a `.csv` file (max 5 MB, 5,000 rows) with a `description` column; returns categorized CSV with `source` and `needs_review` columns |
| `GET` | `/corrections` | List learned merchants |
| `POST` | `/corrections` | Save `{"items": [{"description": "...", "category": "..."}]}` |
| `DELETE` | `/corrections/{id}` | Forget a learned merchant |
| `GET` | `/health` | Health check |

## Categories

Food, Rent, Transport, Subscriptions, Shopping, Utilities, Entertainment, Health, Income, Other

## Tech Stack

- **ML:** Python, scikit-learn, pandas, NumPy, joblib
- **Backend:** FastAPI, Uvicorn, Pydantic, python-multipart, SQLite
- **Frontend:** React 19, Vite 6, Tailwind CSS 3, Chart.js (`react-chartjs-2`)
- **Testing / CI:** pytest, httpx, `node:test`, Playwright, GitHub Actions

## Tests and Verification

Backend and ML tests (requires `ml/model.pkl` to exist), from the repository root with the server environment active:

```bash
pip install pytest httpx pandas
pytest ml/tests
pytest server/tests
```

Client tests, build, and dependency audit:

```bash
cd client
npm test
npm run build
npm audit --audit-level=high
```

Browser tests start the real server and model for you. Keep the server environment active:

```bash
npx playwright install chromium
npm run test:e2e
```

## Limitations

- **Synthetic training data:** `ml/transactions_train.csv` is generated from mostly US merchant templates, not real bank statements.
- **Merchant names are matched exactly** after removing trailing store numbers and ids. "BLUE TOKAI" and "BLUE TOKAI ROASTERY" are learned separately. A name that ends in a number of three or more digits, such as "MICROSOFT 365", is treated as "MICROSOFT".
- **Uploaded transactions are not stored,** so they are gone after a page reload. Only learned merchants are kept.
- **Fixed column names:** the CSV needs a `description` column, with optional `amount` and `date`.
- **Local use only:** there is no login, and the server allows `http://localhost:5173` and `http://localhost:3000` only.

## Roadmap

- Evaluate on an anonymized set of real transactions.
- Recognise the column layouts of common bank exports.
- Export corrected results to CSV from the UI.

## Author

- **S. Alshadh** ([alshadnjr](https://github.com/alshadnjr))
