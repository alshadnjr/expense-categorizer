import io
import os
import sys
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import main as server_main


@pytest.fixture
def client():
    with TestClient(server_main.app) as c:
        yield c


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_missing_model_gives_clear_error(monkeypatch, tmp_path):
    missing_path = str(tmp_path / "does_not_exist.pkl")
    monkeypatch.setattr(server_main, "MODEL_PATH", missing_path)
    with pytest.raises(RuntimeError, match="train_model.py"):
        with TestClient(server_main.app):
            pass


def test_categorize_single_valid(client):
    res = client.post("/categorize", json={"description": "STARBUCKS #1234"})
    assert res.status_code == 200
    data = res.json()
    assert data["description"] == "STARBUCKS #1234"
    assert "predicted_category" in data
    assert 0.0 <= data["confidence"] <= 1.0


def test_categorize_empty_or_whitespace_description(client):
    for bad in ["", "   ", "\t\n"]:
        res = client.post("/categorize", json={"description": bad})
        assert res.status_code == 400, f"Expected 400 for {bad!r}, got {res.status_code}"


def test_categorize_batch_empty_list(client):
    res = client.post("/categorize", json={"descriptions": []})
    assert res.status_code == 400


def test_categorize_batch_handles_empty_items(client):
    res = client.post("/categorize", json={"descriptions": ["STARBUCKS #1234", "", "   "]})
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 3
    assert data[0]["predicted_category"]
    assert data[1]["predicted_category"] == "Other"
    assert data[1]["confidence"] == 0.0
    assert data[2]["predicted_category"] == "Other"
    assert data[2]["confidence"] == 0.0


def test_categorize_csv_valid_and_empty_description(client):
    csv_bytes = b"description,amount,date\nSTARBUCKS #100,5.50,2026-01-01\n,10.00,2026-01-02\n"
    res = client.post(
        "/categorize-csv",
        files={"file": ("tx.csv", io.BytesIO(csv_bytes), "text/csv")},
    )
    assert res.status_code == 200
    text = res.text
    assert "predicted_category" in text
    assert "confidence" in text
    lines = [line for line in text.strip().splitlines() if line]
    assert len(lines) == 3
    assert "Other,0.0000" in lines[2]


def test_categorize_csv_size_limit(client):
    oversized = b"description\n" + (b"X" * 100 + b"\n") * 60000  # > 5 MB
    res = client.post(
        "/categorize-csv",
        files={"file": ("big.csv", io.BytesIO(oversized), "text/csv")},
    )
    assert res.status_code == 413


def test_categorize_csv_row_limit(client):
    header = "description\n"
    body = "".join(f"COFFEE SHOP {i}\n" for i in range(5001))
    res = client.post(
        "/categorize-csv",
        files={"file": ("many.csv", io.BytesIO((header + body).encode()), "text/csv")},
    )
    assert res.status_code == 413


def test_categorize_csv_missing_filename_or_non_csv(client):
    res = client.post(
        "/categorize-csv",
        files={"file": ("data.txt", io.BytesIO(b"description\nhi\n"), "text/plain")},
    )
    assert res.status_code == 400
