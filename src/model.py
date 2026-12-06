"""The model: TF-IDF -> MultinomialNB, with or without SMOTE.

The model is identical for every run in the comparison (Rating vs InSet
labelling, with vs without SMOTE) — only the labels and the SMOTE step
change. SMOTE sits inside the pipeline, so in cross-validation it is
fitted on each training fold only — the validation fold never leaks
into the synthetic samples. The same pipeline is used for
cross-validation and for the final fit on the full training set.
"""

import numpy as np
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbalancedPipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.naive_bayes import MultinomialNB

from config import CLASSES, NB_ALPHA, RANDOM_STATE, SMOTE_PARAMS, TFIDF_PARAMS


def build_pipeline(use_smote=True):
    """TF-IDF (word 1-3 grams) -> [SMOTE] -> MultinomialNB.

    The SMOTE step is included only when ``use_smote`` is True; the
    TF-IDF and MultinomialNB steps are the same either way.
    """
    steps = [("tfidf", TfidfVectorizer(**TFIDF_PARAMS))]
    if use_smote:
        steps.append(("smote", SMOTE(random_state=RANDOM_STATE, **SMOTE_PARAMS)))
    steps.append(("nb", MultinomialNB(alpha=NB_ALPHA)))
    return ImbalancedPipeline(steps)


def cross_val_f1(X_train, y_train, n_splits=10, use_smote=True):
    """Stratified cross-validated F1-macro on the training set only.

    Returns (mean, std). A fresh pipeline is built for every fold.
    """
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=RANDOM_STATE)
    scores = cross_val_score(
        build_pipeline(use_smote), X_train, y_train, cv=cv, scoring="f1_macro"
    )
    return float(scores.mean()), float(scores.std())


def train_and_evaluate(X_train, y_train, X_test, y_test, use_smote=True):
    """Fit the pipeline on the training set, predict the test set, and
    return a dict with accuracy, per-class and macro precision / recall /
    F1, the confusion matrix (as nested lists), the classification report
    text, and the test predictions."""
    pipeline = build_pipeline(use_smote)
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_test, y_pred, labels=CLASSES, average=None, zero_division=0
    )
    precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
        y_test, y_pred, labels=CLASSES, average="macro", zero_division=0
    )
    per_class = {
        label: {
            "precision": float(precision[i]),
            "recall": float(recall[i]),
            "f1": float(f1[i]),
            "support": int((np.asarray(y_test) == label).sum()),
        }
        for i, label in enumerate(CLASSES)
    }
    return {
        "accuracy": float(accuracy),
        "precision_macro": float(precision_macro),
        "recall_macro": float(recall_macro),
        "f1_macro": float(f1_macro),
        "per_class": per_class,
        "confusion_matrix": confusion_matrix(
            y_test, y_pred, labels=CLASSES
        ).tolist(),
        "report": classification_report(
            y_test, y_pred, labels=CLASSES, digits=4, zero_division=0
        ),
        "y_pred": [str(p) for p in y_pred],
    }
