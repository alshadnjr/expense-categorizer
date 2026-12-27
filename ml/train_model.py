import argparse
import os
import sqlite3
from contextlib import closing

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import FeatureUnion, Pipeline

from merchants import merchant_key

RANDOM_STATE = 42
REVIEW_THRESHOLD = 0.7
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "transactions_train.csv")
MODEL_PATH = os.path.join(HERE, "model.pkl")


def load_data(corrections_db=None):
    df = pd.read_csv(DATA_PATH)
    if corrections_db:
        if not os.path.isfile(corrections_db):
            raise SystemExit(f"No corrections database at {corrections_db}")
        with closing(sqlite3.connect(corrections_db)) as db:
            rows = db.execute("SELECT merchant, category FROM corrections ORDER BY id").fetchall()
        learned = pd.DataFrame(rows, columns=["description", "category"])
        df = pd.concat([df, learned], ignore_index=True)
    return df


def build_pipeline():
    return Pipeline([
        ("tfidf", FeatureUnion([
            ("chars", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)),
            ("words", TfidfVectorizer(sublinear_tf=True)),
        ])),
        ("clf", LogisticRegression(C=10, max_iter=2000, random_state=RANDOM_STATE)),
    ])


def merchant_folds(df):
    """Folds that keep all rows of one merchant together.

    A plain random split puts "STARBUCKS #12" in training and "STARBUCKS #98" in
    the test set, which measures memory instead of how the model handles new names.
    """
    groups = df["description"].map(merchant_key)
    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    return folds.split(df["description"], df["category"], groups)


def evaluate(df):
    predicted = np.empty(len(df), dtype=object)
    confidence = np.zeros(len(df))
    for train, test in merchant_folds(df):
        model = build_pipeline().fit(df["description"].iloc[train], df["category"].iloc[train])
        probs = model.predict_proba(df["description"].iloc[test])
        predicted[test] = model.classes_[probs.argmax(axis=1)]
        confidence[test] = probs.max(axis=1)
    return predicted, confidence


def main():
    parser = argparse.ArgumentParser(description="Evaluate and train the expense model.")
    parser.add_argument("--corrections", metavar="DB", help="also train on corrections saved by the server")
    args = parser.parse_args()

    base = load_data()
    predicted, confidence = evaluate(base)
    actual = base["category"].to_numpy()
    correct = predicted == actual
    sure = confidence >= REVIEW_THRESHOLD

    print(f"{len(base)} rows, {base['description'].map(merchant_key).nunique()} merchants")
    print("5-fold evaluation, tested only on merchants the model has not seen:")
    print(f"  Accuracy: {accuracy_score(actual, predicted):.4f}")
    print(f"  Macro F1: {f1_score(actual, predicted, average='macro'):.4f}")
    print(f"  Confidence >= {REVIEW_THRESHOLD}: {sure.mean():.1%} of rows, {correct[sure].mean():.1%} correct")
    print(f"  Sent to review: {(~sure).mean():.1%} of rows\n")
    print(classification_report(actual, predicted, zero_division=0))

    training = load_data(args.corrections)
    joblib.dump(build_pipeline().fit(training["description"], training["category"]), MODEL_PATH)
    print(f"Final model trained on {len(training)} rows -> {MODEL_PATH}")


if __name__ == "__main__":
    main()
