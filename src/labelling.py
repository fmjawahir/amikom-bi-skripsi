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
