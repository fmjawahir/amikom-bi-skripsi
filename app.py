"""Streamlit demo for the KlikIndomaret sentiment thesis.

Run from the project root:
    streamlit run app.py

The app reuses the project's own code (src/preprocessing.py and
src/model.py), so the demo can never drift from the thesis pipeline:
clean -> slang -> stopwords -> stemming -> NEG marking -> TF-IDF ->
[SMOTE] -> MultinomialNB(alpha=2.0). The model is trained on the
training split only, the test metrics shown are the verified numbers
from outputs/comparison.csv.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from sklearn.model_selection import train_test_split

import config
from config import DATA_DIR, PROCESSED_DIR, RANDOM_STATE, TEST_SIZE
from src.model import build_pipeline
from src.preprocessing import (
    clean_text,
    load_slang_dict,
    load_stopwords,
    mark_negation,
    normalize_text,
    remove_stopwords,
    stem_tokens,
)

PROJECT_ROOT = Path(__file__).resolve().parent
EXAMPLES = {
    "Positif (bintang 5)": "bagus sangat membantu, paketnya sesuai dan banyak promo",
    "Negatif (bintang 1)": "pengiriman lambat banget, pesanan dibatalkan tanpa konfirmasi",
    "Negasi (bintang 1)": "tidak bagus, pelayanannya tidak informatif dan tidak jelas",
}

LABEL_COLUMNS = {"Rating / star": "rating_label", "InSet lexicon": "inset_label"}


@st.cache_resource
def load_resources():
    """Load the processed dataset, slang dict, stopwords and stemmer once."""
    df = pd.read_csv(PROCESSED_DIR / "dataset.csv")
    slang_dict = load_slang_dict(DATA_DIR)
    stopwords = load_stopwords()
    stemmer = StemmerFactory().create_stemmer()
    return df, slang_dict, stopwords, stemmer


@st.cache_resource
def train_model(label_column, use_smote):
    """Train one labelling x SMOTE model on the training split only."""
    df, _, _, _ = load_resources()
    binary = df[df[label_column] != "netral"].copy().reset_index(drop=True)
    X = binary["text"].fillna("").astype(str).to_numpy()
    y = binary[label_column].astype(str).to_numpy()
    X_train, _, y_train, _ = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )
    pipeline = build_pipeline(use_smote=use_smote)
    pipeline.fit(X_train, y_train)
    return pipeline


def preprocess_one(raw_text, slang_dict, stopwords, stemmer):
    """Run the project's preprocessing on a single raw review."""
    cleaned = clean_text(raw_text)
    normalized = normalize_text(cleaned, slang_dict)
    tokens = remove_stopwords(normalized, stopwords)
    stemmed = stem_tokens(tokens, stemmer, cache={})
    return stemmed, mark_negation(stemmed)


def main():
    st.set_page_config(page_title="KlikIndomaret Sentiment Demo", layout="centered")
    st.title("KlikIndomaret - Analisis Sentimen")
    st.write(
        "Demo klasifikasi ulasan aplikasi KlikIndomaret dengan "
        "Multinomial Naive Bayes (TF-IDF (1,3), alpha = 2.0). "
        "Pilih pelabelan dan kondisi SMOTE, tulis ulasan, lalu prediksi."
    )

    with st.sidebar:
        st.header("Model")
        labelling_name = st.selectbox("Pelabelan", list(LABEL_COLUMNS))
        use_smote = st.checkbox("Dengan SMOTE (k=3)", value=True)
        st.caption(
            "Model dilatih pada data train (80%) saja. "
            "Angka evaluasi di bawah adalah hasil terverifikasi dari main.py."
        )

    label_column = LABEL_COLUMNS[labelling_name]
    pipeline = train_model(label_column, use_smote)
    _, slang_dict, stopwords, stemmer = load_resources()

    example = st.selectbox("Coba contoh ulasan", ["(tulis sendiri)"] + list(EXAMPLES))
    default_text = EXAMPLES.get(example, "")
    raw_text = st.text_area("Tulis ulasan (Bahasa Indonesia)", value=default_text, height=110)

    if st.button("Prediksi sentimen", type="primary"):
        if not raw_text.strip():
            st.warning("Tulis dulu ulasannya.")
            return
        stemmed, processed = preprocess_one(raw_text, slang_dict, stopwords, stemmer)
        prediction = pipeline.predict([processed])[0]
        proba = pipeline.predict_proba([processed])[0]
        classes = list(pipeline.classes_)
        prob = {cls: float(proba[i]) for i, cls in enumerate(classes)}

        if prediction == "positif":
            st.success(f"**Positif** - probabilitas {prob['positif']:.2%}")
        else:
            st.error(f"**Negatif** - probabilitas {prob['negatif']:.2%}")
        st.progress(prob[prediction])
        st.write(f"Probabilitas negatif: {prob['negatif']:.2%} | positif: {prob['positif']:.2%}")

        with st.expander("Lihat teks yang diproses model"):
            st.code(f"stemmed : {stemmed}\nmodel   : {processed}", language="text")

    st.divider()
    st.subheader("Hasil terverifikasi - 4 run")
    comparison = pd.read_csv(PROJECT_ROOT / "outputs" / "comparison.csv")
    comparison = comparison.rename(
        columns={"labelling": "Pelabelan", "smote": "SMOTE",
                 "accuracy": "Akurasi", "f1_macro": "F1-macro",
                 "cv5_f1_macro_mean": "CV5 F1-macro"}
    )
    st.dataframe(
        comparison[["Pelabelan", "SMOTE", "Akurasi", "F1-macro", "CV5 F1-macro"]],
        hide_index=True, width="stretch",
    )
    st.caption(
        "Rating menang pada kedua kondisi SMOTE, SMOTE menaikkan F1-macro "
        "+0,175 (Rating) dan +0,244 (InSet)."
    )


if __name__ == "__main__":
    main()
