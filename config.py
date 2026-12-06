"""All settings for the project, in one place.

Data location: in Google Colab the raw files live in
``/content/drive/MyDrive/skripsi/data`` (after mounting Drive), locally
they live in ``data/raw`` next to this file. ``DATA_DIR`` picks the first
location that exists, so the same code runs in both places. Set the
``SKRIPSI_DATA_DIR`` environment variable to override it.
"""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

COLAB_DATA_DIR = Path("/content/drive/MyDrive/skripsi/data")


def resolve_data_dir() -> Path:
    """Return the folder that holds the raw CSV/XLSX files."""
    env_dir = os.environ.get("SKRIPSI_DATA_DIR")
    if env_dir:
        return Path(env_dir)
    if (COLAB_DATA_DIR / "klikindomaret_marsep26.csv").exists():
        return COLAB_DATA_DIR
    local_dir = PROJECT_ROOT / "data" / "raw"
    if (local_dir / "klikindomaret_marsep26.csv").exists():
        return local_dir
    return local_dir


DATA_DIR = resolve_data_dir()
OUTPUT_DIR = PROJECT_ROOT / "outputs"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

RAW_FILES = [
    "klikindomaret_marsep26.csv",
    "nasalsabila-colloquial-indonesian-lexicon.csv",
    "okkyibrohim-kamusalay.csv",
    "raflya16-curated-indonesia-lexicon.xlsx",
    "slangcj.csv",
    "fmjawahir-inset-negatif.csv",
    "fmjawahir-inset-positif.csv",
    "fajri91-inset-negatif.csv",
    "fajri91-inset-positif.csv",
]

# InSet lexicon files (columns: word, weight). All four are combined into
# one word -> weight dictionary in src/labelling.py.
INSET_FILES = [
    "fmjawahir-inset-negatif.csv",
    "fmjawahir-inset-positif.csv",
    "fajri91-inset-negatif.csv",
    "fajri91-inset-positif.csv",
]

# The thesis compares two labellings and two resampling conditions:
# 2 labellings (Rating, InSet) x 2 SMOTE options = 4 runs, same model.
LABELINGS = ["rating", "inset"]
SMOTE_OPTIONS = [True, False]

# Split and labels
RANDOM_STATE = 42
TEST_SIZE = 0.20
CLASSES = ["negatif", "positif"]

# TF-IDF + MultinomialNB + SMOTE (the only model in this project)
TFIDF_PARAMS = {
    "ngram_range": (1, 3),
    "min_df": 2,
    "max_df": 0.75,
    "sublinear_tf": True,
    "norm": "l2",
}
NB_ALPHA = 2.0
SMOTE_PARAMS = {"k_neighbors": 3, "sampling_strategy": 1.0}

# Negation marking (applied AFTER stemming, see src/preprocessing.py)
NEG_TRIGGERS = {"tidak", "tak", "bukan", "jangan", "belum", "enggak", "tanpa", "kurang"}
NEG_SCOPE = 2

# Slang normalisation: these words are removed from the slang dictionary
# (they are ordinary words, not slang) and these replacements always win.
SLANG_BLACKLIST = {"it", "si", "in"}
SLANG_OVERRIDES = {
    "d": "di",
    "k": "ke",
    "co": "checkout",
    "bgt": "sangat",
    "banget": "sangat",
    "ke2": "kedua",
}

# Stopword removal: Sastrawi's list, minus these words (they carry
# sentiment, so they are kept), plus these domain words (removed).
STOPWORD_KEEP = {
    "tidak", "tak", "belum", "bukan", "jangan", "tanpa", "enggak", "kurang",
    "masalah", "terlalu", "betul", "percuma", "keterlaluan", "berlebihan",
    "malah", "padahal", "sepihak", "tibatiba", "tiba", "lama", "baik",
    "enak", "jelas", "usah", "guna", "masuk", "meminta", "jawab",
    "jawaban", "entah", "segera", "kali", "berkalikali", "sangat",
    "amat", "sekali", "paling", "selalu",
}
DOMAIN_STOPWORDS = {
    "aplikasi", "aplikasinya", "apk", "apknya", "app", "apps", "appnya",
    "applikasi", "applikasinya", "indomart", "indomartnya", "klikindomart",
    "indomaret", "indomaretnya", "diindomaret", "klikindomaret", "klik",
    "dialfagift", "dialfa", "dialfamart", "dialfamaret", "alfagift", "alfa",
    "alfamart", "alfamaret", "alfamartnya", "alfamaretnya", "tolong", "sih",
    "deh", "mah", "noh", "eh", "ah", "ih", "lho", "nya", "kak", "kakak",
    "min", "mas", "mbak", "bang", "abang", "bro", "guys",
}
