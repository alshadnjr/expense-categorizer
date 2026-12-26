import os
import io
import csv
from contextlib import asynccontextmanager
from typing import List

import joblib
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "ml", "model.pkl")
MAX_CSV_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_CSV_ROWS = 5000
EMPTY_CATEGORY = "Other"

pipeline = None


class CategorizeInput(BaseModel):
    description: str | None = None
    descriptions: List[str] | None = None


class PredictionOut(BaseModel):
    description: str
    predicted_category: str
    confidence: float


@asynccontextmanager
async def lifespan(app: FastAPI):
    global pipeline
    if not os.path.isfile(MODEL_PATH):
        raise RuntimeError(
            f"Model file not found at {MODEL_PATH}. "
            "Train it first by running: cd ml && python3 train_model.py"
        )
    pipeline = joblib.load(MODEL_PATH)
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

    results = [None] * len(descriptions)
    non_empty_indices = []
    non_empty_texts = []

    for i, raw in enumerate(descriptions):
        text = "" if raw is None else str(raw).strip()
        if not text:
            results[i] = {
                "description": "" if raw is None else str(raw),
                "predicted_category": EMPTY_CATEGORY,
                "confidence": 0.0,
            }
        else:
            non_empty_indices.append(i)
            non_empty_texts.append(text)

    if non_empty_texts:
        probs = pipeline.predict_proba(non_empty_texts)
        pred_indices = np.argmax(probs, axis=1)
        classes = pipeline.named_steps["clf"].classes_
        for offset, orig_idx in enumerate(non_empty_indices):
            cls_idx = pred_indices[offset]
            results[orig_idx] = {
                "description": descriptions[orig_idx],
                "predicted_category": str(classes[cls_idx]),
                "confidence": float(probs[offset][cls_idx]),
            }

    return results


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
    fieldnames = list(reader.fieldnames) + ["predicted_category", "confidence"]
    writer = csv.DictWriter(out_buf, fieldnames=fieldnames)
    writer.writeheader()

    for row, pred in zip(rows, predictions):
        row["predicted_category"] = pred["predicted_category"]
        row["confidence"] = f"{pred['confidence']:.4f}"
        writer.writerow(row)

    out_buf.seek(0)
    return StreamingResponse(
        iter([out_buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=categorized_transactions.csv"},
    )

@app.get("/health")
def health():
    return {"status": "ok"}
