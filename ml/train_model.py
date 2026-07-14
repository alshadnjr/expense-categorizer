import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.pipeline import Pipeline
import joblib

RANDOM_STATE = 42

def main():
    df = pd.read_csv("transactions_train.csv")
    print(f"Loaded {len(df)} samples")
    print(f"Categories: {df['category'].value_counts().to_dict()}\n")

    X = df["description"]
    y = df["category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            analyzer="char",
            ngram_range=(2, 4),
            max_features=5000,
            sublinear_tf=True,
        )),
        ("clf", LogisticRegression(
            max_iter=1000,
            random_state=RANDOM_STATE,
        )),
    ])

    print("Training model...")
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\nTest Accuracy: {acc:.4f} ({acc*100:.2f}%)\n")

    print("Classification Report:")
    print(classification_report(y_test, y_pred))

    print("Confusion Matrix:")
    labels = pipeline.named_steps["clf"].classes_
    cm = confusion_matrix(y_test, y_pred, labels=labels)
    print("Rows=true, Cols=predicted")
    header = f"{'':>16}" + "".join(f"{l:>14}" for l in labels)
    print(header)
    for i, row in enumerate(cm):
        row_str = f"{labels[i]:>16}" + "".join(f"{v:>14}" for v in row)
        print(row_str)

    # Per-class accuracy
    print("\nPer-class accuracy:")
    for i, label in enumerate(labels):
        correct = cm[i, i]
        total = cm[i, :].sum()
        print(f"  {label:>16}: {correct}/{total} = {correct/total*100:.1f}%")

    joblib.dump(pipeline, "model.pkl")
    print("\nModel saved → model.pkl")

if __name__ == "__main__":
    main()
