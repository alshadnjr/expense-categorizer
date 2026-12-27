import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import train_model
from merchants import merchant_key


def test_evaluation_never_tests_on_a_merchant_it_trained_on():
    df = pd.read_csv(train_model.DATA_PATH)
    groups = df["description"].map(merchant_key)
    folds = list(train_model.merchant_folds(df))
    assert len(folds) == 5
    for train, test in folds:
        assert set(groups.iloc[train]).isdisjoint(groups.iloc[test])


def test_corrections_are_added_to_the_training_data(tmp_path):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "server"))
    from corrections import CorrectionStore

    path = str(tmp_path / "corrections.db")
    CorrectionStore(path).save([("BLUE TOKAI #12", "Food")])
    base = train_model.load_data()
    merged = train_model.load_data(path)
    assert len(merged) == len(base) + 1
    assert merged.iloc[-1].to_dict() == {"description": "BLUE TOKAI", "category": "Food"}
