"""Labelling: from the star rating, and from the InSet lexicon.

Rating labelling uses the stars the reviewer gave. InSet labelling
ignores the stars and scores the review text against a sentiment
lexicon (InSet): each word in the lexicon carries a weight, positive
words weigh > 0, negative words weigh < 0, and the review score is
the sum of the weights of its words.
"""


def label_rating(rating):
    """Map a 1-5 star rating to a sentiment label.

    1-2 -> negatif, 3 -> netral, 4-5 -> positif. Neutral reviews are
    dropped before modelling, so the final task is binary.
    """
    if rating <= 2:
        return "negatif"
    if rating == 3:
        return "netral"
    return "positif"


def load_inset_lexicon(data_dir):
    """Combine the four InSet lexicon files into one word -> weight dict.

    A word can appear in several files with different weights. All its
    weights are collected first. If a word has both a positive and a
    negative weight anywhere, its weight is the sum of all of them,
    otherwise it is the (rounded) mean of its weights.
    """
    from pathlib import Path

    import pandas as pd

    weight_lists = {}
    for filename in (
        "fmjawahir-inset-negatif.csv",
        "fmjawahir-inset-positif.csv",
        "fajri91-inset-negatif.csv",
        "fajri91-inset-positif.csv",
    ):
        frame = pd.read_csv(Path(data_dir) / filename)
        for row in frame.itertuples(index=False):
            word = str(row.word).strip().lower()
            weight_lists.setdefault(word, []).append(int(row.weight))

    lexicon = {}
    for word, weights in weight_lists.items():
        has_pos = any(w > 0 for w in weights)
        has_neg = any(w < 0 for w in weights)
        if has_pos and has_neg:
            lexicon[word] = sum(weights)
        else:
            lexicon[word] = round(sum(weights) / len(weights))
    return lexicon


def inset_score(text, lexicon):
    """Sum the InSet weights of the words in ``text``.

    Score on the stemmed text, without NEG_ prefixes: ``NEG_bagus``
    must not count as ``bagus``. Lexicon words are not stemmed.
    """
    if not isinstance(text, str):
        return 0
    return sum(lexicon.get(word, 0) for word in text.lower().split())


def label_inset(score):
    """Map an InSet score to a sentiment label.

    score > 0 -> positif, score < 0 -> negatif, score == 0 -> netral.
    Neutral reviews are dropped before modelling.
    """
    if score > 0:
        return "positif"
    if score < 0:
        return "negatif"
    return "netral"


def _metrics_for(y_true, y_pred):
    """Accuracy, F1-macro, per-class precision / recall / F1, and the
    confusion matrix for one (true, predicted) pair, rounded to 4
    decimals. Labels are ordered [negatif, positif]."""
    from sklearn.metrics import (
        accuracy_score,
        confusion_matrix,
        f1_score,
        precision_recall_fscore_support,
    )

    labels = ["negatif", "positif"]
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average=None, zero_division=0
    )
    per_class = {
        label: {
            "precision": round(float(precision[i]), 4),
            "recall": round(float(recall[i]), 4),
            "f1": round(float(f1[i]), 4),
        }
        for i, label in enumerate(labels)
    }
    return {
        "n": int(len(y_true)),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "f1_macro": round(float(f1_score(y_true, y_pred, average="macro")), 4),
        "per_class": per_class,
        "confusion_matrix": confusion_matrix(
            y_true, y_pred, labels=labels
        ).tolist(),
    }


def apply_rating4_audit(predictions, audit_labels):
    """Apply the audited rating-4 labels to the Rating+SMOTE test
    predictions and recompute the test metrics.

    ``predictions`` is the test frame with columns ``text`` (the
    NEG-marked text), ``actual`` and ``predicted``. ``audit_labels``
    holds one row per audited test rating-4 review, with columns
    ``text_neg_marked`` and ``audit_label`` (negatif, positif, or
    drop). The join is on the NEG-marked text, which is the same text
    the model saw.

    Returns a dict with three metric sets, all computed the same way:
    ``original`` (labels as they were), ``revised_all30`` (all 30
    audited reviews applied: 19 relabelled negatif, 8 kept positif,
    3 dropped), and ``biased_19only`` (the audit applied only to the
    reviews the model got wrong, which is the biased version the
    audit was designed to avoid).

    Only the test labels change. The model is not retrained, and the
    training labels are untouched.
    """
    merged = predictions.merge(
        audit_labels[["text_neg_marked", "audit_label"]],
        left_on="text",
        right_on="text_neg_marked",
        how="left",
    )
    audited = merged[merged["audit_label"].notna()].copy()
    if len(audited) != 30:
        raise ValueError(
            f"Expected 30 audited test reviews, found {len(audited)}"
        )
    counts = audited["audit_label"].value_counts().to_dict()
    if counts != {"negatif": 19, "positif": 8, "drop": 3}:
        raise ValueError(f"Unexpected audit counts: {counts}")

    original = _metrics_for(merged["actual"], merged["predicted"])

    revised_rows = merged[merged["audit_label"] != "drop"].copy()
    revised_rows["actual"] = revised_rows.apply(
        lambda row: row["audit_label"]
        if row["audit_label"] in ("negatif", "positif")
        else row["actual"],
        axis=1,
    )
    revised = _metrics_for(revised_rows["actual"], revised_rows["predicted"])

    biased_rows = merged.copy()
    wrong = biased_rows["actual"] != biased_rows["predicted"]
    apply_audit = wrong & biased_rows["audit_label"].notna()
    biased_rows.loc[apply_audit, "actual"] = biased_rows.loc[
        apply_audit, "audit_label"
    ]
    biased_rows = biased_rows[
        ~((biased_rows["audit_label"] == "drop") & apply_audit)
    ]
    biased = _metrics_for(biased_rows["actual"], biased_rows["predicted"])

    return {
        "original": original,
        "revised_all30": revised,
        "biased_19only": biased,
    }
