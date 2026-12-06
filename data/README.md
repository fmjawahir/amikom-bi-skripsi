# Data

The raw files in `raw/` are the only data this project needs. They come
from the original dataset (Google Drive, folder `skripsi/data`).

| File | Contents | Used for | Source |
|---|---|---|---|
| `klikindomaret_marsep26.csv` | 6,192 KlikIndomaret app reviews: `ulasan` (review text), `rating` (1-5 stars), `tglwkt` (date) | Reviews and Rating labelling | Collected by the author with google-play-scraper (pypi.org/project/google-play-scraper), 1 March 2026 to 30 September 2026 (verified in the file: earliest review 2026-03-01 02:09:12, latest 2026-09-30 23:25:39) |
| `nasalsabila-colloquial-indonesian-lexicon.csv` | Slang -> formal Indonesian lexicon | Slang normalisation | nasalsabila/kamus-alay (no licence stated) |
| `okkyibrohim-kamusalay.csv` | Slang -> formal Indonesian lexicon | Slang normalisation | okkyibrohim/id-abusive-language-detection (CC BY-NC-SA 4.0) |
| `raflya16-curated-indonesia-lexicon.xlsx` | Slang -> formal Indonesian lexicon | Slang normalisation | Raflya16, Mendeley Data (DOI 10.17632/mrfc9mb2yt.1, CC BY 4.0) |
| `slangcj.csv` | Slang -> formal Indonesian lexicon | Slang normalisation | **Compiled by the author (fmjawahir)** - see Provenance below |
| `fmjawahir-inset-negatif.csv` | InSet lexicon, negative words: `word`, `weight` (negative) | InSet labelling | **Compiled by the author (fmjawahir)** - see Provenance below |
| `fmjawahir-inset-positif.csv` | InSet lexicon, positive words: `word`, `weight` (positive) | InSet labelling | **Compiled by the author (fmjawahir)** - see Provenance below |
| `fajri91-inset-negatif.csv` | InSet lexicon, negative words: `word`, `weight` (negative) | InSet labelling | fajri91/InSet (no licence stated) |
| `fajri91-inset-positif.csv` | InSet lexicon, positive words: `word`, `weight` (positive) | InSet labelling | fajri91/InSet (no licence stated) |

## Provenance

Full attribution and licence notes live in `../LICENSE-DATA.md`.

- **Author-compiled files.** `fmjawahir-inset-negatif.csv` (158 words) and
  `fmjawahir-inset-positif.csv` (74 words) were compiled by the author
  following the InSet pattern: the InSet weight scale (-5 to +5) and
  InSet's weight tendencies. InSet weights are used directly for words
  whose valence matches the review context. `slangcj.csv` (2,230 entries)
  was also compiled by the author: the standard form for each slang entry
  was decided from the author's own knowledge and from reference lists
  (InSet and the `In-dictionary` column of the nasalsabila lexicon), so
  some equivalents are debatable.
- **Third-party files.** `okkyibrohim-kamusalay.csv` is CC BY-NC-SA 4.0
  (attribution, non-commercial, share-alike), the nasalsabila and fajri91
  InSet sources state no explicit licence, the Mendeley Raflya16 source
  is CC BY 4.0, so they are used here with attribution and citation for
  this thesis - check permissions before redistributing them outside it.

The four slang lexicons are combined into one slang dictionary in
`src/preprocessing.py` (`load_slang_dict`). The four InSet lexicons are
combined into one word -> weight dictionary in `src/labelling.py`
(`load_inset_lexicon`): a word's weight is the sum of its weights when
it has both positive and negative weights, otherwise the rounded mean.

`data/processed/` holds the processed dataset written by `main.py`
(`dataset.csv`, one row per processed review, with `rating_label`,
`inset_score`, `inset_label`, `text_stemmed` and `text`). It is generated,
but it is committed to version control (an exception in `.gitignore`)
because `app.py` reads it at startup - delete it and re-run
`python main.py` to recreate it.
