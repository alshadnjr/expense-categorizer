import io
import os
import sqlite3
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import main as server_main


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("CORRECTIONS_DB", str(tmp_path / "corrections.db"))
    with TestClient(server_main.app) as c:
        yield c


def learn(client, *items):
    return client.post(
        "/corrections",
        json={"items": [{"description": d, "category": c} for d, c in items]},
    )


def categorize(client, description):
    return client.post("/categorize", json={"description": description}).json()


def test_a_correction_applies_to_later_transactions_from_the_same_merchant(client):
    before = categorize(client, "BLUE TOKAI #11")
    assert before["source"] == "model"

    assert learn(client, ("BLUE TOKAI #11", "Food")).status_code == 200
    after = categorize(client, "blue tokai #982")
    assert after["predicted_category"] == "Food"
    assert after["source"] == "learned"
    assert after["needs_review"] is False
    assert categorize(client, "BLUE TOKAI ROASTERY")["source"] == "model"


def test_corrections_survive_a_restart(monkeypatch, tmp_path):
    monkeypatch.setenv("CORRECTIONS_DB", str(tmp_path / "corrections.db"))
    with TestClient(server_main.app) as first:
        learn(first, ("BLUE TOKAI #11", "Food"))
    with TestClient(server_main.app) as second:
        assert categorize(second, "BLUE TOKAI #5")["source"] == "learned"


def test_correcting_again_replaces_the_old_category(client):
    learn(client, ("BLUE TOKAI", "Food"))
    learn(client, ("BLUE TOKAI #3", "Shopping"))
    saved = client.get("/corrections").json()
    assert [(c["merchant"], c["category"]) for c in saved] == [("BLUE TOKAI", "Shopping")]


def test_a_correction_can_be_removed(client):
    learn(client, ("BLUE TOKAI", "Food"))
    correction_id = client.get("/corrections").json()[0]["id"]
    assert client.delete(f"/corrections/{correction_id}").status_code == 204
    assert client.delete(f"/corrections/{correction_id}").status_code == 404
    assert categorize(client, "BLUE TOKAI")["source"] == "model"


def test_only_the_merchant_name_is_stored(client, tmp_path):
    learn(client, ("BLUE TOKAI #4821", "Food"))
    with sqlite3.connect(tmp_path / "corrections.db") as db:
        assert "4821" not in "\n".join(db.iterdump())


@pytest.mark.parametrize(
    "items",
    [
        [],
        [{"description": "X", "category": "Not a category"}],
        [{"description": "   ", "category": "Food"}],
        [{"description": "X" * 501, "category": "Food"}],
        [{"description": "SHOP #1", "category": "Food"}, {"description": "SHOP #2", "category": "Rent"}],
    ],
)
def test_bad_corrections_are_rejected_and_nothing_is_saved(client, items):
    assert client.post("/corrections", json={"items": items}).status_code in (400, 422)
    assert client.get("/corrections").json() == []


def test_sql_in_a_description_is_just_text(client):
    learn(client, ("X'); DROP TABLE corrections;--", "Other"))
    assert len(client.get("/corrections").json()) == 1


def test_low_confidence_and_empty_rows_need_review(client):
    unknown = categorize(client, "ZXQ VWK")
    assert unknown["confidence"] < server_main.REVIEW_THRESHOLD
    assert unknown["needs_review"] is True
    known = categorize(client, "STARBUCKS #1234")
    assert known["confidence"] >= server_main.REVIEW_THRESHOLD
    assert known["needs_review"] is False
    batch = client.post("/categorize", json={"descriptions": [""]}).json()
    assert batch[0]["needs_review"] is True


def test_csv_uses_corrections_and_marks_rows_for_review(client):
    learn(client, ("BLUE TOKAI", "Food"))
    csv_bytes = b'description,amount\nBLUE TOKAI #7,5\n"ZXQ, VWK",9\n'
    res = client.post("/categorize-csv", files={"file": ("t.csv", io.BytesIO(csv_bytes), "text/csv")})
    lines = res.text.splitlines()
    assert lines[0] == "description,amount,predicted_category,confidence,source,needs_review"
    assert lines[1] == "BLUE TOKAI #7,5,Food,1.0000,learned,false"
    assert lines[2].startswith('"ZXQ, VWK",9,') and lines[2].endswith(",model,true")


def test_csv_rows_with_too_many_columns_do_not_crash(client):
    csv_bytes = b"description,amount\nSTARBUCKS #1,5,surprise,extra\n"
    res = client.post("/categorize-csv", files={"file": ("t.csv", io.BytesIO(csv_bytes), "text/csv")})
    assert res.status_code == 200
    assert "surprise" not in res.text


def test_csv_that_was_already_categorized_can_be_uploaded_again(client):
    csv_bytes = b"description,predicted_category,confidence\nSTARBUCKS #1,Rent,0.1\n"
    res = client.post("/categorize-csv", files={"file": ("t.csv", io.BytesIO(csv_bytes), "text/csv")})
    assert res.text.splitlines()[0].count("confidence") == 1
