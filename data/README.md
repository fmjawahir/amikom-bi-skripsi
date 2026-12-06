# Data

The raw files in `raw/` are the only data this project needs. They come
from the original dataset (Google Drive, folder `skripsi/data`).

| File | Contents | Used for |
|---|---|---|
| `klikindomaret_marsep26.csv` | 6,192 KlikIndomaret app reviews: `ulasan` (review text), `rating` (1-5 stars), `tglwkt` (date) | Reviews and Rating labelling |
| `nasalsabila-colloquial-indonesian-lexicon.csv` | Slang -> formal Indonesian lexicon | Slang normalisation |
| `okkyibrohim-kamusalay.csv` | Slang -> formal Indonesian lexicon | Slang normalisation |
| `raflya16-curated-indonesia-lexicon.xlsx` | Slang -> formal Indonesian lexicon | Slang normalisation |
| `slangcj.csv` | Slang -> formal Indonesian lexicon | Slang normalisation |
| `fmjawahir-inset-negatif.csv` | InSet lexicon, negative words: `word`, `weight` (negative) | InSet labelling |
| `fmjawahir-inset-positif.csv` | InSet lexicon, positive words: `word`, `weight` (positive) | InSet labelling |
| `fajri91-inset-negatif.csv` | InSet lexicon, negative words: `word`, `weight` (negative) | InSet labelling |
| `fajri91-inset-positif.csv` | InSet lexicon, positive words: `word`, `weight` (positive) | InSet labelling |

The four slang lexicons are combined into one slang dictionary in
`src/preprocessing.py` (`load_slang_dict`). The four InSet lexicons are
combined into one word -> weight dictionary in `src/labelling.py`
(`load_inset_lexicon`): a word's weight is the sum of its weights when
it has both positive and negative weights, otherwise the rounded mean.

`data/processed/` holds the processed dataset written by `main.py`
(`dataset.csv`, one row per processed review, with `rating_label`,
`inset_score`, `inset_label`, `text_stemmed` and `text`). It is
generated, not stored in version control — delete it and re-run
`python main.py` to recreate it.
