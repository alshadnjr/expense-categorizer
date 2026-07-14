# Expense Categorizer

Full-stack app that classifies bank transaction descriptions into spending categories using a trained ML model.

## Tech Stack

- **ML/API:** Python + FastAPI + scikit-learn
- **Frontend:** React (Vite) + Tailwind + Chart.js
- **Data:** In-memory session (no persistence yet)

## Project Structure

```
├── ml/                      # ML model
│   ├── generate_data.py     # creates synthetic training CSV
│   ├── transactions_train.csv
│   ├── train_model.py       # trains TF-IDF + Logistic Regression
│   ├── model.pkl            # trained pipeline
│   └── requirements.txt
├── server/                  # FastAPI backend
│   ├── main.py
│   └── requirements.txt
├── client/                  # React frontend
│   ├── src/
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Setup

### 1. ML / Training

```bash
cd ml
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 generate_data.py
python3 train_model.py
```

### 2. FastAPI Server

```bash
cd server
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

The server loads `../ml/model.pkl` at startup.

### 3. Frontend

```bash
cd client
npm install
npm run dev
```

The Vite dev server proxies `/categorize*` requests to `localhost:8000`.

## Usage

1. Open `http://localhost:5173` in your browser
2. **Upload CSV** — drop or select a CSV with at least a `description` column (optional: `amount`, `date`)
3. **Table** — review predictions; correct any via the dropdown
4. **Dashboard** — donut chart (spending by category), bar chart (spending by month), total spend card
5. **Manual Entry** — type a single description to categorize on the fly
6. **Save Corrections** — logs corrections to console (retraining pipeline not yet built)

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/categorize` | Single: `{"description": "..."}` or batch: `{"descriptions": ["...", "..."]}` |
| POST | `/categorize-csv` | Upload CSV file → returns categorized CSV |
| GET  | `/health` | Health check |

## Categories

Food, Rent, Transport, Subscriptions, Shopping, Utilities, Entertainment, Health, Income, Other
