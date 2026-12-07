# Sentiment Analysis of KlikIndomaret App Reviews with Naive Bayes

Thesis project: classify Indonesian app reviews of KlikIndomaret as
**positif** or **negatif** using Multinomial Naive Bayes - and compare
two ways of labelling the reviews and two resampling conditions.

**Thesis focus:** compare **InSet lexicon labelling** vs **Rating/star
labelling**, with and without **SMOTE**. The model is held constant
across all four runs, so any difference in the results comes from the
labelling or from SMOTE, not from the model.

## Method (one pipeline, end to end)

1. **Preprocessing:** lowercase → remove URLs / non-ASCII / punctuation
   → drop duplicate reviews → slang normalisation (4 Indonesian lexicons,
   chained resolution) → Sastrawi stopword removal (negation and
   sentiment words kept) → Sastrawi stemming → drop empty texts and
   texts whose rating labels conflict → **negation marking after
   stemming**: the next 2 tokens after `tidak / tak / bukan / jangan /
   belum / enggak / tanpa / kurang` get a `NEG_` prefix, e.g.
   `tidak bagus` becomes `tidak NEG_bagus`, so the classifier can tell
   it apart from `bagus`. After this step there are **5,579 reviews**.
2. **Labelling - Rating:** rating 1-2 → negatif, 3 → netral (dropped),
   4-5 → positif. Binary dataset: **5,276 reviews** (positif 962,
   negatif 4,314).
3. **Labelling - InSet lexicon:** four InSet lexicon files are combined
   into one word → weight dictionary (a word with both positive and
   negative weights takes their sum, otherwise their rounded mean).
   Each review is scored on its **stemmed text without `NEG_` prefixes**
   (so `NEG_bagus` is not counted as `bagus`): score > 0 → positif,
   score < 0 → negatif, score 0 → netral (dropped). Binary dataset:
   **5,377 reviews** (positif 939, negatif 4,438).
4. **Model (identical for all 4 runs):** TF-IDF word (1,3), min_df=2,
   max_df=0.75, sublinear, L2 → MultinomialNB (alpha=2.0). SMOTE (k=3,
   inside the pipeline, fitted on train only) is added for the two
   SMOTE runs and left out for the two no-SMOTE runs.
5. **Evaluation:** each binary dataset is split stratified 80:20
   (random_state=42) separately, and 5-fold cross-validated F1-macro is
   computed on the training set.

All settings live in `config.py`. The code is in `src/` (3 small
modules), `main.py` runs the four experiments in a loop, and
`notebooks/` has the same pipeline as a notebook.

## Results - 2 labellings x 2 SMOTE = 4 runs

| Labelling | SMOTE | n (test) | CV 5-fold F1-macro | Accuracy | F1-macro |
|---|---|---|---|---|---|
| Rating | with | 5,276 (1,056) | 0.8947 ± 0.0082 | **0.9403** | **0.8961** |
| Rating | without | 5,276 (1,056) | 0.6923 ± 0.0095 | 0.8788 | 0.7211 |
| InSet | with | 5,377 (1,076) | 0.8409 ± 0.0079 | 0.9126 | 0.8492 |
| InSet | without | 5,377 (1,076) | 0.5942 ± 0.0182 | 0.8550 | 0.6051 |

Per-class detail (best run, Rating + SMOTE): negatif precision /
recall / F1 = 0.9535 / 0.9745 / 0.9639, positif = 0.8736 / 0.7876 /
0.8283. Confusion matrix (rows = actual, columns = predicted,
[negatif, positif]): `[[841, 22], [41, 152]]`.

Two findings:

- **Rating labelling wins.** With SMOTE it beats InSet by 0.05
  F1-macro (0.8961 vs 0.8492), without SMOTE by 0.12 (0.7211 vs
  0.6051). The lexicon score often disagrees with the stars the
  reviewer gave - 298 reviews that are negatif by Rating are positif
  by InSet, and 304 that are positif by Rating are negatif by InSet -
  and many review words are not in the lexicon at all, or their stemmed
  form does not match the unstemmed lexicon word. So InSet labels carry
  noise that Rating labels do not.
- **SMOTE helps a lot, for both labellings.** Rating F1-macro rises
  from 0.7211 to 0.8961 (+0.175), InSet from 0.6051 to 0.8492 (+0.244).
  Without SMOTE, alpha=2.0 smooths so heavily that the model almost
  never predicts positif (recall positif 0.347 for Rating, 0.170 for
  InSet) - the minority class (962 / 939 positive reviews) is drowned
  out. Balancing the classes first lets the large alpha work.

### Audit label rating 4

Rating-4 reviews are the weak point: only 11 of 30 test rating-4
reviews are correct in the best run. A manual audit of all 30 test
rating-4 reviews (not only the 19 errors, to avoid selection bias)
relabels 19 as negatif, keeps 8 as positif, and drops 3. Applying the
audit to the test labels of the Rating + SMOTE run raises F1-macro
from 0.8961 to 0.9166 and accuracy from 0.9403 to 0.9544, still below
the 0.92 target (gap 0.0034). Auditing only the 19 errors would give
F1-macro 0.9227, which is why the audit covers all 30. The audit
decisions live in `data/processed/rating4_audit_labels.csv`, the
revision is section 9 of the notebook, and `main.py` reproduces it in
`outputs/revised_test_metrics.json`. Only test labels are revised, the
model is not retrained, and the 115 train rating-4 reviews are not yet
audited.

## Pipeline flowchart

The same 10-step pipeline as the figure in `outputs/flowchart.png`
(local-only, not committed), rendered here as Mermaid so it shows on
GitHub and stays in version control.

```mermaid
flowchart TD
    A["1 - Data collection<br/>6,192 KlikIndomaret reviews (ulasan, rating, tglwkt)<br/>google-play-scraper, 1 Mar to 30 Sep 2026<br/>plus 4 slang lexicons and 4 InSet lexicon files"]
    B["2 - Preprocessing<br/>lowercase, clean URLs and punctuation, dedup to 5,824<br/>slang normalisation, Sastrawi stopwords and stemming<br/>dedup and drop conflicting labels to 5,579 reviews<br/>NEG marking AFTER stemming (scope 2): tidak bagus to tidak NEG_bagus"]
    C["3 - Labelling - two schemes, same reviews"]
    R["Rating / star<br/>1-2 to negatif, 3 to netral (dropped), 4-5 to positif<br/>Binary: 5,276 (962 positif, 4,314 negatif)"]
    I["InSet lexicon<br/>score is the sum of word weights on stemmed text (no NEG_)<br/>above 0 to positif, below 0 to negatif, 0 to netral (dropped)<br/>Binary: 5,377 (939 positif, 4,438 negatif)"]
    D["4 - Train-test split<br/>Stratified 80:20, random_state 42, separately per dataset"]
    E["5 - Feature extraction - TF-IDF<br/>Word (1, 3), min_df 2, max_df 0.75, sublinear, L2 norm"]
    F["6 - Resampling - two conditions"]
    S1["With SMOTE<br/>SMOTE k=3, inside pipeline, fitted on train only"]
    S2["Without SMOTE<br/>No resampling, class imbalance kept as-is"]
    G["7 - Model - same for all 4 runs<br/>Multinomial Naive Bayes (alpha 2.0)"]
    H["8 - Evaluation<br/>Accuracy, Precision, Recall, F1-macro<br/>5-fold CV F1-macro (train), Confusion matrix (test)"]
    J["9 - Results - 4 runs<br/>Rating with SMOTE: 0.9403 accuracy, 0.8961 F1-macro (best)<br/>Rating without SMOTE: 0.8788 accuracy, 0.7211 F1-macro<br/>InSet with SMOTE: 0.9126 accuracy, 0.8492 F1-macro<br/>InSet without SMOTE: 0.8550 accuracy, 0.6051 F1-macro"]
    K["10 - Conclusion<br/>Rating labelling wins on both SMOTE conditions<br/>SMOTE helps both: Rating F1 plus 0.175, InSet F1 plus 0.244"]
    A --> B --> C
    C --> R
    C --> I
    R --> D
    I --> D
    D --> E --> F
    F --> S1
    F --> S2
    S1 --> G
    S2 --> G
    G --> H --> J --> K
    classDef rating fill:#dbeafe,stroke:#1d4ed8
    classDef inset fill:#ffedd5,stroke:#c2410c
    classDef smote fill:#dcfce7,stroke:#15803d
    classDef result fill:#fef3c7,stroke:#b45309
    class R rating
    class I inset
    class S1 smote
    class J,K result
```

## Limitations

Rating-4 reviews are hard for this model: only **36.7%** of the 30
rating-4 reviews in the Rating + SMOTE test set are classified
correctly (19 of the 63 errors). Their text reads like rating-1
complaints ("banyak promo sayangnya lemot parah"), so from text alone
the model cannot tell a 4-star complaint from a 1-star complaint. On
the Rating labelling, the F1-macro ceiling for this Naive Bayes setup
is about **0.90** - reaching higher would need a labelling revision
(audit the rating-4 reviews) or more positive training data, not more
model tuning.

## How to run

### In Google Colab

Upload this whole project folder to Drive, or mount Drive so the raw
files are at `/content/drive/MyDrive/thesis/data`, then:

```python
!pip install -r requirements.txt
!python main.py
```

Or open `notebooks/SKRIPSI-KLIKINDOMARET-NB.ipynb` and run all cells.

### Locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Outputs go to `outputs/`: `comparison.csv` (one row per run),
`metrics.json` (all four runs), `classification_report_<labelling>_<smote|nosmote>.txt`,
`confusion_matrix_<labelling>_<smote|nosmote>.png` (four files),
`confusion_matrix_comparison.png` (four panels, notebook only) and
`predictions_<labelling>_<smote|nosmote>.csv`. The processed dataset
(one row per review, with `rating_label`, `inset_score`, `inset_label`,
`text_stemmed` and `text`) is written to `data/processed/dataset.csv`.

## Project layout

```
.
├── README.md
├── LICENSE              # MIT, code license
├── LICENSE-DATA.md      # CC BY-NC-SA 4.0, data license and attribution
├── requirements.txt
├── config.py            # all settings in one place
├── main.py              # load -> preprocess -> label -> 4 runs -> evaluate
├── data/
│   ├── README.md
│   ├── raw/             # the 9 raw files (see data/README.md)
│   └── processed/      # dataset.csv + rating4_audit_labels.csv (committed)
├── src/
│   ├── preprocessing.py # cleaning, slang, stopwords, stemming, NEG-marking
│   ├── labelling.py     # rating labelling + InSet lexicon labelling
│   └── model.py         # TF-IDF + MultinomialNB, SMOTE optional
└── notebooks/
    └── SKRIPSI-KLIKINDOMARET-NB.ipynb
```

## License and data attribution

This repo uses two separate licenses. The code is under MIT
([`LICENSE`](LICENSE)). The data is under CC BY-NC-SA 4.0
([`LICENSE-DATA.md`](LICENSE-DATA.md)). Full attribution and citations
for every file in `data/raw/` are in `LICENSE-DATA.md`. The raw data
comes from four public sources and two files compiled by the author
(`fmjawahir-inset-*.csv` and `slangcj.csv`). The okkyibrohim kamus alay
is itself licensed CC BY-NC-SA 4.0 (non-commercial, attribution, and
share-alike). The Raflya16 dataset is licensed CC BY 4.0. Two other
sources (nasalsabila and fajri91/InSet) state no explicit license.

Source DOIs:

- nasalsabila: [10.1109/IALP.2018.8629151](https://doi.org/10.1109/IALP.2018.8629151)
- okkyibrohim: [10.1016/j.procs.2018.08.169](https://doi.org/10.1016/j.procs.2018.08.169)
- raflya16: [10.17632/mrfc9mb2yt.1](https://doi.org/10.17632/mrfc9mb2yt.1)
- fajri91: [10.1109/IALP.2017.8300625](https://doi.org/10.1109/IALP.2017.8300625)

## Deploy to Streamlit Community Cloud

1. Create a new repository on GitHub, then from this project folder:
   ```bash
   git remote add origin https://github.com/<username>/<repo>.git
   git push -u origin main
   ```
2. Open [share.streamlit.io](https://share.streamlit.io), sign in with GitHub,
   **New app** → choose the repository, branch `main`, main file `app.py`.
3. In **Advanced settings**, choose Python **3.12** (the version this project uses).
4. Click **Deploy**. The app gets an address at `https://<app>.streamlit.app`.

Note: `data/processed/dataset.csv` and `outputs/comparison.csv` are
committed on purpose (an exception in `.gitignore`) because `app.py`
reads them at startup. If preprocessing changes, rerun `python main.py`
and commit both files again.
