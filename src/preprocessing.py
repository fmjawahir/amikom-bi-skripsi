"""Text preprocessing for KlikIndomaret reviews, in order:

1. clean the raw review text
2. drop duplicate cleaned reviews
3. normalise slang (Indonesian colloquial -> formal) using four lexicons
4. remove stopwords (Sastrawi, keeping sentiment-bearing words)
5. stem with Sastrawi
6. drop empty texts and texts whose rating labels conflict, keeping the
   earliest review of each remaining duplicate
7. mark negation AFTER stemming (scope 2): the next two tokens after a
   negation word get a ``NEG_`` prefix, e.g. ``tidak bagus`` becomes
   ``tidak NEG_bagus`` so the classifier can tell it apart from ``bagus``.
"""

import re
from pathlib import Path

import pandas as pd
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

from config import (
    DOMAIN_STOPWORDS,
    NEG_SCOPE,
    NEG_TRIGGERS,
    SLANG_BLACKLIST,
    SLANG_OVERRIDES,
    STOPWORD_KEEP,
)
from src.labelling import label_rating

# --- step 1: cleaning -------------------------------------------------------

_URL_RE = re.compile(r"http\S+")


def clean_text(text):
    """Lowercase, remove URLs and non-ASCII characters, replace any other
    non-alphanumeric character with a space, collapse whitespace."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = _URL_RE.sub("", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


# --- step 3: slang normalisation --------------------------------------------

_SLANG_FILES = [
    ("raflya16-curated-indonesia-lexicon.xlsx", "excel"),
    ("nasalsabila-colloquial-indonesian-lexicon.csv", "csv"),
    ("okkyibrohim-kamusalay.csv", "csv-latin1"),
    ("slangcj.csv", "csv"),
]


def load_slang_dict(data_dir):
    """Combine the four slang lexicons into one slang -> formal dictionary.

    The first lexicon wins when the same slang word appears twice.
    Chained entries are resolved (``pengen -> pengin -> ingin`` becomes
    ``pengen -> ingin``), up to 5 hops, so a slang word always maps
    straight to its final formal word.
    """
    frames = []
    for filename, kind in _SLANG_FILES:
        path = Path(data_dir) / filename
        if kind == "excel":
            frame = pd.read_excel(path, usecols="A:B")
        elif kind == "csv-latin1":
            frame = pd.read_csv(path, encoding="latin-1", header=None)
        else:
            frame = pd.read_csv(path, usecols=[0, 1])
        frame.columns = ["slang", "formal"]
        frames.append(frame)

    combined = pd.concat(frames, ignore_index=True).dropna(subset=["slang", "formal"])
    combined["slang"] = combined["slang"].astype(str).str.lower().str.strip()
    combined["formal"] = combined["formal"].astype(str).str.lower().str.strip()
    combined = combined[
        (combined["slang"] != "")
        & (combined["formal"] != "")
        & (combined["slang"] != combined["formal"])
    ]
    combined = combined.drop_duplicates(subset=["slang"], keep="first")
    raw = dict(zip(combined["slang"], combined["formal"]))

    def resolve(word, max_hops=5):
        seen = {word}
        for _ in range(max_hops):
            nxt = raw.get(word)
            if nxt is None or nxt in seen:
                break
            seen.add(nxt)
            word = nxt
        return word

    slang = {key: resolve(value) for key, value in raw.items()}
    for word in SLANG_BLACKLIST:
        slang.pop(word, None)
    slang.update(SLANG_OVERRIDES)
    return slang


_RE_ELONGATED = re.compile(r"([a-z])\1{2,}")
_RE_ALL_DUPES = re.compile(r"([a-z])\1+")
_RE_REDUP = re.compile(r"^([a-z]{2,})2([a-z]*)$")


def _normalize_token(word, slang_dict, known_formal):
    """Normalise one token: slang lookup, reduplication (``buku2``),
    then collapsing elongated letters (``lamaaa`` -> ``lama``)."""
    if word in slang_dict:
        return slang_dict[word]

    match = _RE_REDUP.match(word)
    if match:
        base, suffix = match.group(1), match.group(2)
        base = slang_dict.get(base, base)
        if "-" in base or " " in base:
            return f"{base.replace('-', ' ')}{suffix}"
        return f"{base} {base}{suffix}"

    if _RE_ELONGATED.search(word):
        doubled = _RE_ELONGATED.sub(r"\1\1", word)
        if doubled in slang_dict:
            return slang_dict[doubled]
        if doubled in known_formal:
            return doubled
        single = _RE_ELONGATED.sub(r"\1", word)
        return slang_dict.get(single, single)

    deduped = _RE_ALL_DUPES.sub(r"\1", word)
    if deduped != word:
        if deduped in slang_dict:
            return slang_dict[deduped]
        if deduped in known_formal:
            return deduped
    return word


def normalize_text(text, slang_dict):
    """Normalise a whole review: ``log in`` -> ``login`` and one slang /
    elongated / reduplicated token at a time."""
    if not isinstance(text, str):
        return ""
    text = re.sub(r"\blog\s+in\b", "login", text)
    text = re.sub(r"\blog\s+out\b", "logout", text)
    known_formal = set(slang_dict.values())
    return " ".join(_normalize_token(w, slang_dict, known_formal) for w in text.split())


# --- step 4: stopwords ------------------------------------------------------

def load_stopwords():
    """Sastrawi stopwords, minus the words in STOPWORD_KEEP, plus the
    domain words in DOMAIN_STOPWORDS."""
    base = set(StopWordRemoverFactory().get_stop_words())
    return (base - STOPWORD_KEEP).union(DOMAIN_STOPWORDS)


def remove_stopwords(text, stopwords):
    """Split on whitespace and drop every token in ``stopwords``."""
    if not isinstance(text, str):
        return []
    return [word for word in text.split() if word not in stopwords]


# --- step 5: stemming -------------------------------------------------------

def stem_tokens(tokens, stemmer=None, cache=None):
    """Stem a token list with Sastrawi and join it back into a string.

    Pass one shared ``stemmer`` and ``cache`` when stemming many reviews
    so each unique token is stemmed only once.
    """
    if stemmer is None:
        stemmer = StemmerFactory().create_stemmer()
    if cache is None:
        cache = {}
    stemmed = []
    for word in tokens:
        if word not in cache:
            cache[word] = stemmer.stem(word)
        stemmed.append(cache[word])
    return " ".join(stemmed)


# --- step 7: negation marking -----------------------------------------------

def mark_negation(text, triggers=NEG_TRIGGERS, scope=NEG_SCOPE):
    """Prefix ``NEG_`` to the next ``scope`` tokens after a negation word.

    The negation word itself is kept unmarked, and a negation word inside
    the scope re-arms it. Must be applied AFTER stemming: Sastrawi turns
    ``NEG_masuk`` into ``neg masuk`` and destroys the marker.
    """
    out, remaining = [], 0
    for word in text.split():
        if word in triggers:
            out.append(word)
            remaining = scope
            continue
        out.append(("NEG_" + word) if remaining > 0 else word)
        remaining = max(0, remaining - 1)
    return " ".join(out)


# --- the full pipeline ------------------------------------------------------

def preprocess_reviews(df, data_dir):
    """Run steps 1-7 on the raw reviews frame (columns ``ulasan``,
    ``rating``, ``tglwkt``) and return it with ``cleaned``, ``normalized``,
    ``stemmed``, ``text`` (the final, NEG-marked text) and ``rating_label``.
    """
    df = df.copy()
    df["cleaned"] = df["ulasan"].apply(clean_text)
    print(f"Reviews: {len(df)}")
    df = df.drop_duplicates(subset=["cleaned"]).reset_index(drop=True)
    print(f"After dropping duplicate cleaned reviews: {len(df)}")

    slang_dict = load_slang_dict(data_dir)
    print(f"Slang dictionary entries: {len(slang_dict)}")
    df["normalized"] = df["cleaned"].apply(lambda x: normalize_text(x, slang_dict))

    stopwords = load_stopwords()
    tokens = df["normalized"].apply(lambda x: remove_stopwords(x, stopwords))
    stemmer = StemmerFactory().create_stemmer()
    stem_cache = {}
    df["stemmed"] = tokens.apply(lambda ws: stem_tokens(ws, stemmer, stem_cache))

    df["rating_label"] = df["rating"].apply(label_rating)
    df["tglwkt"] = pd.to_datetime(df["tglwkt"])

    df = df[df["stemmed"].fillna("").str.strip() != ""].copy()
    # A stemmed text that carries both labels cannot be trusted: drop it.
    conflicts = df.groupby("stemmed")["rating_label"].transform("nunique")
    df = df[conflicts == 1].copy()
    # Of the remaining duplicates, keep the earliest review.
    df = (
        df.sort_values("tglwkt")
        .drop_duplicates(subset=["stemmed"], keep="first")
        .sort_index()
        .reset_index(drop=True)
    )
    print(f"After stemming, empty/conflict/dup removal: {len(df)}")

    df["text"] = df["stemmed"].apply(mark_negation)
    return df
