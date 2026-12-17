# The figures

The banner and the four figures in the README, each drawn by a script that reads this repository's own files and writes a
vector PDF and a PNG. Captions and alt text are in [`captions.md`](captions.md).

    ./make_all.sh PATH_TO_hidden-state-bench [OUT_DIR]

The scripts are `uv run --script` files: each carries its own dependencies in a PEP 723 header (matplotlib 3.11.2,
numpy, scipy, fontTools, pyoxipng; Figure 3 adds scikit-learn), so nothing is installed by hand. They need the release
zips in `release/`; each dataset is checked against the manifest's sha256 before it is used. Two builds of the same
repository with the same fonts are byte-identical.

| Script | Picture | Reads |
|---|---|---|
| `banner.py` | `banner`, 1280 × 640 px: the title, the one-line description, the version, and a cropped ground-truth strip | `CITATION.cff`, one main-set dataset |
| `fig1_ladder.py` | `fig1-ladder`: the oracle ARI of every dataset across the 24 settings, grouped by factor | `manifest.csv` |
| `fig2_data.py` | `fig2-data`: eleven channels of one recording, the true states behind them | one main-set dataset |
| `fig3_score.py` | `fig3-score`: four labellings of one dataset and the score each gets | the dataset, and runs `score/score.py` |
| `fig4_pipeline.py` | `fig4-pipeline`: what a dataset file holds, what the method sees, what the scorer reads | one dataset |

`hsb_common.py` holds what they share: the palette, the type, the page and the metadata writer.

## Figure 3 is computed, not typed

Every number on Figure 3 is printed by `score/score.py`, run on the dataset file and a labels file. The build stops if
the oracle row does not score the file's stored `oracle_ari`, if the one-state row does not score 0, or if the k-means
row differs from its row in `baselines/results/kmeans.csv`.

## How they are drawn

- Every font is embedded, and none is Type 3. Nothing is smaller than 8 pt at the printed width of 16 cm.
- The figures are 1890 px wide, a 2× PNG of a 16 cm page. The banner is exactly 1280 × 640.
- The five state colours mean states and nothing else. States 3 and 4 are close in grey, so each run carries its digit.

## Fonts

P052 (URW Palatino, from the `urw-base35` or `gsfonts` package) for words, and IBM Plex Mono for field names and numbers.
The scripts look in the system font folders and in `$HSB_FONT_DIR`. Without P052 they fall back to DejaVu Serif, and
without Plex Mono to DejaVu Sans Mono; each prints a note, and the pictures then differ from the shipped ones. Font
licences are listed in [`LICENSES.md`](../../LICENSES.md).
