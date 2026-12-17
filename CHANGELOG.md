# Changelog

Notable changes to Hidden State Bench are recorded here. The format follows [Keep a
Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [semantic versioning](https://semver.org/)
applied to the data, as the README's [Versioning and maintenance](README.md#versioning-and-maintenance) section
defines it.

**The rule for released data.** A MINOR or PATCH version never changes a byte of a released dataset. Any change to a
stored value (a label, an oracle value, a checksum) or to the metric is a MAJOR version. Errata are recorded here and
in an issue labelled `erratum`.

## [Unreleased]

Nothing yet.

## [1.0.0] - 2026-12-18

First public release.

### Added

- 308 synthetic datasets with ground-truth states: the main set and 23 one-factor settings (270 datasets, one release
  archive per setting), the `fa-sets` collection (31, in `fa-sets.zip`) and the `checks` collection (7, in the
  repository).
- An oracle ceiling for each of the 282 datasets with five states, stored with the oracle's path.
- `manifest.csv` and `manifest.json`, one row per dataset, with each file's SHA-256; `SHA256SUMS` for the repository's
  files and for the release archives.
- The scorer in Python (`score/score.py`) and in MATLAB or Octave (`score/score_ari.m`, `score/score_check.m`), each
  with a self-test.
- Reference baselines for the main set: `baselines/run_baselines.py` (k-means and a Gaussian mixture from
  scikit-learn, with the oracle and the one-state guess), its `requirements.txt`, and the per-dataset results and
  summary in `baselines/results/`.
- `score/summarise.py`, which turns a folder of results files into per-setting tables in Markdown and LaTeX, and
  `results-template.csv`.
- `requirements.txt` with the tested versions of numpy and scipy.
- `DATASHEET.md`, and the dataset list, reporting protocol and labels contract in `docs/`.
- Recipes for BSDS in MATLAB and an autoregressive hidden Markov model in Python, in `guide/`.
- Figures 1 to 4 and the banner, each as PNG and vector PDF with the script that draws it; the explainer film with
  captions and a transcript.
- `CITATION.cff`, issue forms, and a workflow that runs the self-tests and checksums on every push.
