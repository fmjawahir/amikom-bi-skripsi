"""Sentiment analysis of KlikIndomaret app reviews with Naive Bayes.

Run from the project root:  python main.py

The thesis compares two labellings and two resampling conditions, with
the same model throughout: 2 labellings (Rating, InSet) x 2 SMOTE
options (with SMOTE, without SMOTE) = 4 runs.

Pipeline: load reviews -> preprocess (clean, slang, stopwords, stem,
NEG-marking) -> label by rating AND by InSet lexicon -> for each
labelling, drop its neutral reviews -> 80:20 stratified split ->
TF-IDF + MultinomialNB, with or without SMOTE -> 5-fold CV on train
-> evaluate on test.

Outputs are written to ``outputs/`` and the processed dataset to
``data/processed/dataset.csv``. After the four runs, the audited
rating-4 labels in ``data/processed/rating4_audit_labels.csv`` are
applied to the Rating+SMOTE test predictions, and the revised test
metrics are written to ``outputs/revised_test_metrics.json``. Only
the test labels change, the model is not retrained.
"""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

import config
from config import (
    CLASSES,
    LABELINGS,
    OUTPUT_DIR,
    PROCESSED_DIR,
    RANDOM_STATE,
    SMOTE_OPTIONS,
    TEST_SIZE,
)
from src.labelling import (
    apply_rating4_audit,
    inset_score,
    label_inset,
    load_inset_lexicon,
)
from src.model import cross_val_f1, train_and_evaluate
from src.preprocessing import preprocess_reviews


def plot_confusion_matrix(confusion_matrix, title, path):
    """Save the confusion matrix as a PNG."""
    fig, ax = plt.subplots(figsize=(5, 4))
    image = ax.imshow(confusion_matrix, cmap="Blues")
    fig.colorbar(image, ax=ax)
    ax.set_xticks(range(len(CLASSES)))
    ax.set_yticks(range(len(CLASSES)))
    ax.set_xticklabels(CLASSES)
    ax.set_yticklabels(CLASSES)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title(title)
    for i in range(len(CLASSES)):
        for j in range(len(CLASSES)):
            ax.text(j, i, confusion_matrix[i][j], ha="center", va="center")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def run_experiment(df, label_column, use_smote):
    """Run one labelling x SMOTE combination.

    ``df`` is the full processed frame, the binary dataset for this
    labelling is built here (neutral reviews dropped), then split
    stratified 80:20 with the same seed as every other run.
    Returns (metrics dict, predictions frame).
    """
    labelling = "rating" if label_column == "rating_label" else "inset"
    tag = f"{labelling}_{'smote' if use_smote else 'nosmote'}"
    binary = df[df[label_column] != "netral"].copy().reset_index(drop=True)
    print(f"\n[{tag}] Binary dataset: {len(binary)} reviews")
    print(binary[label_column].value_counts().to_string())

    X = binary["text"].fillna("").astype(str).to_numpy()
    y = binary[label_column].astype(str).to_numpy()
    # Split the row indices together with X and y, so each test row keeps
    # its original star rating for the error analysis in predictions.csv.
    X_train, X_test, y_train, y_test, _, test_idx = train_test_split(
        X, y, np.arange(len(binary)), test_size=TEST_SIZE,
        random_state=RANDOM_STATE, stratify=y,
    )
    print(f"[{tag}] Train: {len(X_train)} | Test: {len(X_test)}")

    cv5_mean, cv5_std = cross_val_f1(X_train, y_train, n_splits=5, use_smote=use_smote)
    print(f"[{tag}] CV 5-fold F1-macro: {cv5_mean:.4f} +/- {cv5_std:.4f}")

    result = train_and_evaluate(X_train, y_train, X_test, y_test, use_smote=use_smote)
    print(f"[{tag}] Test accuracy: {result['accuracy']:.4f}")
    print(f"[{tag}] Test F1-macro: {result['f1_macro']:.4f}")

    metrics = {
        "labelling": labelling,
        "smote": use_smote,
        "model": "TF-IDF + MultinomialNB(alpha=2.0)"
        + (" + SMOTE(k=3)" if use_smote else ""),
        "n_total": int(len(binary)),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "cv5_f1_macro_mean": cv5_mean,
        "cv5_f1_macro_std": cv5_std,
        "accuracy": result["accuracy"],
        "precision_macro": result["precision_macro"],
        "recall_macro": result["recall_macro"],
        "f1_macro": result["f1_macro"],
        "precision_negatif": result["per_class"]["negatif"]["precision"],
        "recall_negatif": result["per_class"]["negatif"]["recall"],
        "f1_negatif": result["per_class"]["negatif"]["f1"],
        "precision_positif": result["per_class"]["positif"]["precision"],
        "recall_positif": result["per_class"]["positif"]["recall"],
        "f1_positif": result["per_class"]["positif"]["f1"],
        "per_class": result["per_class"],
        "confusion_matrix": result["confusion_matrix"],
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_DIR / f"classification_report_{tag}.txt", "w", encoding="utf-8") as f:
        f.write(result["report"])
    plot_confusion_matrix(
        result["confusion_matrix"],
        f"{labelling} {'+ SMOTE' if use_smote else '(no SMOTE)'}",
        OUTPUT_DIR / f"confusion_matrix_{tag}.png",
    )

    predictions = pd.DataFrame(
        {
            "text": X_test,
            "rating": binary.loc[test_idx, "rating"].to_numpy(),
            "actual": y_test,
            "predicted": result["y_pred"],
        }
    )
    predictions.to_csv(OUTPUT_DIR / f"predictions_{tag}.csv", index=False)
    return metrics, predictions


def main():
    print(f"Data directory: {config.DATA_DIR}")
    raw = pd.read_csv(config.DATA_DIR / "klikindomaret_marsep26.csv")
    df = preprocess_reviews(raw, config.DATA_DIR)

    # InSet labelling: score the STEMMED text (no NEG_ prefixes) against
    # the lexicon, then label the score. Rating labelling was already
    # done inside preprocess_reviews.
    lexicon = load_inset_lexicon(config.DATA_DIR)
    print(f"InSet lexicon entries: {len(lexicon)}")
    df["inset_score"] = df["stemmed"].apply(lambda x: inset_score(x, lexicon))
    df["inset_label"] = df["inset_score"].apply(label_inset)
    print(f"Processed reviews: {len(df)}")
    print("Rating labels:\n" + df["rating_label"].value_counts().to_string())
    print("InSet labels:\n" + df["inset_label"].value_counts().to_string())

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_DIR / "dataset.csv", index=False)

    label_columns = {"rating": "rating_label", "inset": "inset_label"}
    runs = []
    metrics_by_run = {}
    rating_smote_predictions = None
    for labelling in LABELINGS:
        for use_smote in SMOTE_OPTIONS:
            metrics, predictions = run_experiment(
                df, label_columns[labelling], use_smote
            )
            runs.append(metrics)
            tag = f"{labelling}_{'smote' if use_smote else 'nosmote'}"
            metrics_by_run[tag] = metrics
            if labelling == "rating" and use_smote:
                rating_smote_predictions = predictions

    comparison = pd.DataFrame(runs)[
        [
            "labelling", "smote", "n_total", "n_train", "n_test",
            "cv5_f1_macro_mean", "cv5_f1_macro_std", "accuracy",
            "precision_negatif", "recall_negatif", "f1_negatif",
            "precision_positif", "recall_positif", "f1_positif",
            "precision_macro", "recall_macro", "f1_macro",
        ]
    ]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    comparison.to_csv(OUTPUT_DIR / "comparison.csv", index=False)
    with open(OUTPUT_DIR / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(
            {"model": "TF-IDF + MultinomialNB(alpha=2.0)", "runs": metrics_by_run},
            f, indent=2, ensure_ascii=False,
        )

    print("\nComparison (labelling x SMOTE):")
    print(
        comparison[
            ["labelling", "smote", "n_total", "cv5_f1_macro_mean",
             "accuracy", "f1_macro"]
        ].to_string(index=False)
    )
    print(f"Saved comparison, metrics, reports and predictions to {OUTPUT_DIR}")

    # Audit revision: apply the audited rating-4 labels to the
    # Rating+SMOTE test predictions and recompute the test metrics.
    # The model is not retrained, only the test labels change.
    audit_path = PROCESSED_DIR / "rating4_audit_labels.csv"
    if audit_path.exists() and rating_smote_predictions is not None:
        audit_labels = pd.read_csv(audit_path)
        audit_metrics = apply_rating4_audit(
            rating_smote_predictions, audit_labels
        )
        with open(OUTPUT_DIR / "revised_test_metrics.json", "w", encoding="utf-8") as f:
            json.dump(audit_metrics, f, indent=2, ensure_ascii=False)
        revised = audit_metrics["revised_all30"]
        biased = audit_metrics["biased_19only"]
        print("\nAudit label rating 4 (Rating+SMOTE test):")
        print(f"  F1-macro: {audit_metrics['original']['f1_macro']:.4f} "
              f"-> {revised['f1_macro']:.4f}")
        print(f"  Accuracy: {audit_metrics['original']['accuracy']:.4f} "
              f"-> {revised['accuracy']:.4f}")
        print(f"  Biased version (audit only the 19 errors): "
              f"F1-macro {biased['f1_macro']:.4f}")
        print("  Saved revised metrics to "
              f"{OUTPUT_DIR / 'revised_test_metrics.json'}")
    else:
        print("\nAudit labels file not found, skipping the audit revision.")


if __name__ == "__main__":
    main()
