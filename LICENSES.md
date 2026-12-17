# Licences

The repository uses two licences: one for code and one for everything else.

| Part | Licence |
|---|---|
| Scripts: `score/`, the scripts in `baselines/`, the figure scripts in `docs/figures/`, and `.github/workflows/` | Apache License 2.0, in [`LICENSE`](LICENSE) |
| Datasets: `sets/`, the release archives, `manifest.csv` and `manifest.json` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Figures and the banner (PNG and PDF), the explainer film, its preview, captions and transcript | CC BY 4.0 |
| Documentation and results: the README, `DATASHEET.md`, `docs/`, `guide/`, `results-template.csv` and `baselines/results/` | CC BY 4.0 |

**Credit line.** When reusing the data, figures, film or text, credit "Hidden State Bench, by Dushyant Sharma (2026),
https://github.com/dushyants4/hidden-state-bench, CC BY 4.0", and say what was changed. In a paper, the BibTeX entry
in the README serves the same purpose.

**Figures.** Each figure ships as a vector PDF beside its PNG, so it can go into a talk or a paper at any size. Credit
it with the line above. The PDFs embed subsets of two fonts, P052 (URW base35, under the AGPL with its font-embedding
exception) and IBM Plex Mono (SIL Open Font License); no font file is shipped.

**Music.** The film's music is Erik Satie's Gymnopédie No. 1, played by Robin Alciatore and published by Musopen. The
recording is in the public domain.

**Methods.** The repository contains no code from other projects. The methods the recipes run, such as BSDS and the
autoregressive hidden Markov model built on dynamax, keep their own licences; each recipe uses the user's own copy.
