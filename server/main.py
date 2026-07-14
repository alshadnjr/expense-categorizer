import os
import io
import csv
from contextlib import asynccontextmanager
from typing import List

import joblib
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "ml", "model.pkl")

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
    probs = pipeline.predict_proba(descriptions)
    pred_indices = np.argmax(probs, axis=1)
    classes = pipeline.named_steps["clf"].classes_
    results = []
    for i, desc in enumerate(descriptions):
        idx = pred_indices[i]
        results.append({
            "description": desc,
            "predicted_category": classes[idx],
            "confidence": float(probs[i][idx]),
        })
    return results

@app.post("/categorize")
def categorize(input_data: CategorizeInput):
    if input_data.description:
        results = predict([input_data.description])
        return results[0]
    if input_data.descriptions:
        return predict(input_data.descriptions)
    raise HTTPException(status_code=400, detail="Provide 'description' (string) or 'descriptions' (list)")

@app.post("/categorize-csv")
async def categorize_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted")

    content = await file.read()
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("latin-1")

    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)

    if not rows:
        raise HTTPException(status_code=400, detail="CSV file is empty")

    if "description" not in rows[0]:
        raise HTTPException(status_code=400, detail="CSV must contain a 'description' column")

    descriptions = [r["description"] for r in rows]
    predictions = predict(descriptions)

    out_buf = io.StringIO()
    fieldnames = list(rows[0].keys()) + ["predicted_category", "confidence"]
    writer = csv.DictWriter(out_buf, fieldnames=fieldnames)
    writer.writeheader()

    for row, pred in zip(rows, predictions):
        row["predicted_category"] = pred["predicted_category"]
        row["confidence"] = f"{pred['confidence']:.4f}"
        writer.writerow(row)

    from fastapi.responses import StreamingResponse
    out_buf.seek(0)
    return StreamingResponse(
        iter([out_buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=categorized_transactions.csv"},
    )

@app.get("/health")
def health():
    return {"status": "ok"}
