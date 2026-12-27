# Verification Report: expense-categorizer

Branch: `chore/pro-readme`

## Summary of Changes

1. **Client dependency audit:** Ran `npm audit fix` (without `--force`) in `client/`. Vulnerabilities dropped from 8 (4 moderate, 3 high, 1 critical) to 0.
2. **Server validation & error handling (`server/main.py`):**
   - Added explicit `MODEL_PATH` existence check in FastAPI `lifespan` raising a clear `RuntimeError` pointing to `cd ml && python3 train_model.py`.
   - Added `pipeline is None` guard in `predict()` returning HTTP 503.
   - Handled empty/whitespace descriptions: HTTP 400 for empty single `description` or empty `descriptions: []` list; blank items inside batches or CSV rows receive `predicted_category: "Other"` and `confidence: 0.0` instead of feeding empty strings into `TfidfVectorizer`.
   - Added CSV size limit (`MAX_CSV_BYTES = 5 MB`, HTTP 413) and row limit (`MAX_CSV_ROWS = 5000`, HTTP 413).
   - Guarded `file.filename` against `None` and validated `reader.fieldnames` before reading rows.
3. **Tests (`server/tests/test_api.py`):** Added 10 pytest tests (written failing first, then fixed to pass).
4. **Hygiene & CI:** Added `.gitignore` and `.github/workflows/ci.yml`.
5. **Demo:** Recorded 62.56s real browser walkthrough via Playwright (`demo/demo.mp4` 1.2 MB, `demo/demo.gif` 2.8 MB).
6. **README:** Rewritten with CI badge, demo, features, Mermaid architecture diagram, measured model metrics, quick start, API table, tech stack, test commands, limitations, roadmap, and author.

## Verification Results

- **Model training:** `cd ml && .venv/bin/python train_model.py` -> 798 samples (`ml/transactions_train.csv`), 80/20 stratified split (160 test samples), accuracy `0.9062` (`90.62%`).
- **Server tests:** `cd server && .venv/bin/pytest -v` -> 10 passed (with deprecation warnings from `joblib`/`numpy` 2.5 and `starlette`/`httpx`).
- **Client audit:** `cd client && npm audit` -> `found 0 vulnerabilities`.
- **Client build:** `cd client && npm run build` -> succeeded (`dist/assets/index-Gj8kk2XI.js` 372.12 kB).
- **Playwright UI check:** Uploaded `sample_transactions.csv` (17 rows rendered), scrolled charts, applied inline category correction, clicked Save Corrections, switched to Manual Entry, categorized two entries. 1 console 404 (missing `favicon.ico`).
- **Secret scan:** No API keys, tokens, or private keys matched in tracked files.

## What Is Unverified

- **Real-world bank statement accuracy:** Only synthetic template data (`ml/transactions_train.csv`) exists in the repo.
- **No ESLint/TypeScript configured:** Frontend is plain JSX with no linter or type-checker script.
- **CSV quoted-field edge cases:** Frontend `parseCSV` splits on `,` naively; not tested with quoted commas.
- **CI badge rendering:** Will reflect live status once PR is pushed and GitHub Actions runs on `main`/PR.
- **Favicon 404:** Minor browser console 404 for `/favicon.ico` (no UI change made without `DESIGN.md`).

---

# Learning from corrections

Branch: `feat/learn-from-corrections`

## Changes

- Corrections are saved per merchant in SQLite and applied to later transactions.
- Results below 0.7 confidence are flagged for review. The threshold was chosen from the unseen-merchant evaluation.
- Evaluation is now grouped by merchant, and the README reports that number instead of 90.62%.
- New features and regularisation for the model: 55.9% to 62.0% on unseen merchants with the same folds.

## Bugs fixed

- "Save Corrections" only wrote to the browser console.
- Adding a manual entry moved unsaved corrections to a different row.
- "Spending by Month" counted salary as spending.
- A CSV row with more columns than the header caused a server error.
- Quoted commas in a CSV broke the table.
- Uploading an already categorized file produced duplicate columns.

## Checked

- `pytest ml/tests` (14) and `pytest server/tests` (25), `npm test` (3), Playwright (2) against the real server and model.
- Demo re-recorded from the running app.

## Unverified

- Accuracy on real bank statements.
- Whether retraining with `--corrections` improves results on real data.
- The threshold and the model settings were chosen on the same synthetic data they are reported on, so the figures may be slightly optimistic.
