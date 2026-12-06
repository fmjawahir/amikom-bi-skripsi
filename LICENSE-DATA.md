# Data License

## CC BY-NC-SA 4.0

All data in this repository is licensed under the Creative Commons
Attribution-NonCommercial-ShareAlike 4.0 International License
(CC BY-NC-SA 4.0).

This covers `data/raw/`, `data/processed/dataset.csv`, and the files in
`outputs/` that are derived from the data. The code in this repository is
not covered by this license. The code is licensed under the MIT License,
see the file `LICENSE`.

Full legal text of the license:
https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode

### What the license allows

- Share. Copy and redistribute the data in any medium or format.
- Adapt. Remix, transform, and build upon the data.
- Attribution. Give appropriate credit, provide a link to the license,
  and indicate if changes were made.
- NonCommercial. Do not use the data for commercial purposes.
- ShareAlike. If you remix or build upon the data, distribute your
  contributions under the same license.
- No additional restrictions. Do not apply legal terms or technological
  measures that legally restrict others from doing anything the license
  permits.

### Why this license

One source of the data in this repository, the slang dictionary
(kamus alay) by okkyibrohim,
is already licensed CC BY-NC-SA 4.0. Data in this repository therefore
cannot be relicensed under more permissive terms. A single MIT license
for the whole repository would violate the non-commercial and share-alike
terms of that source. Creative Commons licenses are not designed for
program code, so the code uses MIT instead. With the two licenses kept
separate, no part of this repository grants rights that its author does
not have.

## Files compiled by the author

Two groups of files in `data/raw/` were compiled by the author
(fmjawahir) for this thesis.

- `fmjawahir-inset-negatif.csv` (158 words) and
  `fmjawahir-inset-positif.csv` (74 words). A sentiment lexicon compiled
  by the author following the InSet pattern. The InSet weight scale runs
  from -5 to +5, and the weights follow InSet weight tendencies. InSet
  weights are used directly for words whose valence matches the review
  context. Verified from the files: negative weights run from -5 to -2,
  positive weights run from +1 to +5.
- `slangcj.csv` (2,230 entries, columns `slang` and `formal`). A slang
  dictionary compiled by the author. The standard form of each entry was
  decided from the author's own knowledge and from reference lists
  (InSet and the `In-dictionary` column of the nasalsabila lexicon), so
  some equivalents are debatable. This note is written as it is on
  purpose. The equivalents in this file are the author's decisions, not
  validated standard forms.

## Third-party data

| File | Source | License | Citation and notes |
|---|---|---|---|
| `nasalsabila-colloquial-indonesian-lexicon.csv` | https://github.com/nasalsabila/kamus-alay | No license file in the repository (checked 7 December 2026) | Salsabila, Winatmoko, Septiandri and Jamal, "Colloquial Indonesian Lexicon", 2018 International Conference on Asian Language Processing (IALP), DOI: 10.1109/IALP.2018.8629151 |
| `okkyibrohim-kamusalay.csv` | https://github.com/okkyibrohim/id-abusive-language-detection | CC BY-NC-SA 4.0 (Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International) | Ibrohim, M.O. and Budi, I., "A Dataset and Preliminaries Study for Abusive Language Detection in Indonesian Social Media", Procedia Computer Science 2018, volume 135, pages 222-229, DOI: 10.1016/j.procs.2018.08.169. The authors write that the dataset can be used for free, but publications using it must cite this paper. |
| `raflya16-curated-indonesia-lexicon.xlsx` | https://data.mendeley.com/datasets/mrfc9mb2yt/1 | CC BY 4.0 (Creative Commons Attribution 4.0 International, verified through DataCite metadata for DOI 10.17632/mrfc9mb2yt.1) | "Indonesian Regional Slang", Raflya16, Mendeley Data, 21 January 2026, DOI: 10.17632/mrfc9mb2yt.1 |
| `fajri91-inset-negatif.csv`, `fajri91-inset-positif.csv` | https://github.com/fajri91/InSet | No license file in the repository (checked 7 December 2026) | Fajri Koto and Gemala Y. Rahmaningtyas, "InSet Lexicon: Evaluation of a Word List for Indonesian Sentiment Analysis in Microblogs", 21st International Conference on Asian Language Processing (IALP), Singapore, December 2017, DOI: 10.1109/IALP.2017.8300625. The InSet lexicon holds 3,609 positive words and 6,609 negative words, with weights from -5 to +5. |
| `klikindomaret_marsep26.csv` | KlikIndomaret app reviews collected by the author with google-play-scraper (pypi.org/project/google-play-scraper), covering 1 March 2026 to 30 September 2026 (6,192 rows with `ulasan`, `rating`, and `tglwkt`, verified in the file: earliest review 2026-03-01 02:09:12, latest 2026-09-30 23:25:39) | Not applicable | User review data, used for this thesis research. |

## Notes on reuse

- One source, the okkyibrohim slang dictionary, is CC BY-NC-SA 4.0. Its
  terms are non-commercial use, attribution, and share-alike for
  redistributed derivatives. This repository is used for non-commercial
  purposes (a thesis), and attribution is given above. If data derived
  from that dictionary is shared outside this repository, check the
  share-alike obligation first.
- Two other sources (nasalsabila and fajri91/InSet) state no explicit license at their origin. That means there is no written permission for reuse. Those files are used here with attribution and citation, for this thesis research. Before publishing them again or using this repository outside the thesis, contact the data owners or confirm permission. The Mendeley Raflya16 dataset is CC BY 4.0, so it only requires attribution.
- The author-compiled files (`fmjawahir-inset-*.csv` and `slangcj.csv`)
  are the author's work. Their reuse follows the data license of this
  repository (CC BY-NC-SA 4.0, stated above).
