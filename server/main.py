import os
import io
import csv
from contextlib import asynccontextmanager
from typing import List, Literal, get_args

import joblib
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, field_validator

from corrections import ConflictingCorrections, CorrectionStore, merchant_key

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "ml", "model.pkl")
MAX_CSV_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_CSV_ROWS = 5000
MAX_CORRECTIONS = 5000
EMPTY_CATEGORY = "Other"
# Below this, tests on unseen merchants show too many mistakes to accept silently
REVIEW_THRESHOLD = 0.7
DEFAULT_CORRECTIONS_DB = os.path.join(os.path.dirname(__file__), "data", "corrections.db")
RESULT_FIELDS = ["predicted_category", "confidence", "source", "needs_review"]

Category = Literal[
    "Food", "Rent", "Transport", "Subscriptions", "Shopping",
    "Utilities", "Entertainment", "Health", "Income", "Other",
]

pipeline = None
store: CorrectionStore | None = None


class CategorizeInput(BaseModel):
    description: str | None = None
    descriptions: List[str] | None = None


class CorrectionIn(BaseModel):
    description: str = Field(max_length=500)
    category: Category

    @field_validator("description")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Description must not be empty")
        return value


class CorrectionsInput(BaseModel):
    items: List[CorrectionIn] = Field(min_length=1, max_length=MAX_CORRECTIONS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global pipeline, store
    if not os.path.isfile(MODEL_PATH):
        raise RuntimeError(
            f"Model file not found at {MODEL_PATH}. "
            "Train it first by running: cd ml && python3 train_model.py"
        )
    pipeline = joblib.load(MODEL_PATH)
    unknown = set(pipeline.named_steps["clf"].classes_) - set(get_args(Category))
    if unknown:
        raise RuntimeError(f"Model predicts categories the API does not know: {sorted(unknown)}")
    store = CorrectionStore(os.environ.get("CORRECTIONS_DB", DEFAULT_CORRECTIONS_DB))
    print(f"Model loaded from {MODEL_PATH}")
    print(f"Classes: {pipeline.named_steps['clf'].classes_}")
    yield


app = FastAPI(title="Expense Categorizer API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def predict(descriptions: List[str]):
    if pipeline is None:
        raise HTTPException(
            status_code=503,
            detail="Model is not loaded. Run 'cd ml && python3 train_model.py' and restart the server.",
        )

    learned = store.as_lookup()
    results = [None] * len(descriptions)
    for_model = []

    for i, raw in enumerate(descriptions):
        text = (raw or "").strip()
        if not text:
            results[i] = make_result(raw or "", EMPTY_CATEGORY, 0.0, "empty")
        elif category := learned.get(merchant_key(text)):
            results[i] = make_result(raw, category, 1.0, "learned")
        else:
            for_model.append((i, text))

    if for_model:
        probs = pipeline.predict_proba([text for _, text in for_model])
        classes = pipeline.named_steps["clf"].classes_
        for (i, _), row in zip(for_model, probs):
            best = int(np.argmax(row))
            results[i] = make_result(descriptions[i], str(classes[best]), float(row[best]), "model")

    return results


def make_result(description, category, confidence, source):
    return {
        "description": description,
        "predicted_category": category,
        "confidence": confidence,
        "source": source,
        "needs_review": confidence < REVIEW_THRESHOLD,
    }


@app.post("/categorize")
def categorize(input_data: CategorizeInput):
    if input_data.description is not None:
        if not input_data.description.strip():
            raise HTTPException(status_code=400, detail="Description must not be empty")
        return predict([input_data.description.strip()])[0]

    if input_data.descriptions is not None:
        if len(input_data.descriptions) == 0:
            raise HTTPException(status_code=400, detail="Descriptions list must not be empty")
        return predict(input_data.descriptions)

    raise HTTPException(
        status_code=400,
        detail="Provide 'description' (string) or 'descriptions' (list)",
    )


@app.post("/categorize-csv")
async def categorize_csv(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted")

    content = await file.read(MAX_CSV_BYTES + 1)
    if len(content) > MAX_CSV_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"CSV file exceeds maximum allowed size of {MAX_CSV_BYTES // (1024 * 1024)} MB",
        )

    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("latin-1")

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or "description" not in reader.fieldnames:
        raise HTTPException(status_code=400, detail="CSV must contain a 'description' column")

    rows = []
    for row in reader:
        if len(rows) >= MAX_CSV_ROWS:
            raise HTTPException(
                status_code=413,
                detail=f"CSV file exceeds maximum allowed row count of {MAX_CSV_ROWS}",
            )
        rows.append(row)

    if not rows:
        raise HTTPException(status_code=400, detail="CSV file is empty")

    descriptions = [r.get("description") or "" for r in rows]
    predictions = predict(descriptions)

    out_buf = io.StringIO()
    fieldnames = [name for name in reader.fieldnames if name not in RESULT_FIELDS] + RESULT_FIELDS
    # Rows with more columns than the header carry extras that have no name
    writer = csv.DictWriter(out_buf, fieldnames=fieldnames, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()

    for row, pred in zip(rows, predictions):
        writer.writerow({
            **row,
            "predicted_category": pred["predicted_category"],
            "confidence": f"{pred['confidence']:.4f}",
            "source": pred["source"],
            "needs_review": str(pred["needs_review"]).lower(),
        })

    out_buf.seek(0)
    return StreamingResponse(
        iter([out_buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=categorized_transactions.csv"},
    )


@app.get("/corrections")
def list_corrections():
    return store.all()


@app.post("/corrections")
def save_corrections(body: CorrectionsInput):
    try:
        saved = store.save([(item.description, item.category) for item in body.items])
    except ConflictingCorrections as err:
        raise HTTPException(status_code=400, detail=str(err)) from err
    return {"saved": saved}


@app.delete("/corrections/{correction_id}", status_code=204)
def delete_correction(correction_id: int):
    if not store.delete(correction_id):
        raise HTTPException(status_code=404, detail="Correction not found")


@app.get("/health")
def health():
    return {"status": "ok"}
