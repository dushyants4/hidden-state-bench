![Hidden State Bench, version 1.0.0: a benchmark for hidden-state inference in multichannel time series. Below the title, a cropped strip of one synthetic recording: eleven channels over time, with its ground-truth state strip.](docs/figures/banner.png)

# Hidden State Bench

**A benchmark for hidden-state inference in multichannel time series: synthetic datasets with ground-truth state
labels, a per-dataset oracle ceiling, and a scorer in Python and MATLAB.**

[![Licence: Apache-2.0 for scripts, CC BY 4.0 for data](https://img.shields.io/badge/licence-Apache--2.0%20%7C%20CC%20BY%204.0-lightgrey)](LICENSES.md)
[![Version 1.0.0](https://img.shields.io/badge/version-1.0.0-lightgrey)](CHANGELOG.md)
[![Checks](https://github.com/dushyants4/hidden-state-bench/actions/workflows/check.yml/badge.svg)](https://github.com/dushyants4/hidden-state-bench/actions/workflows/check.yml)

[Quick start](#quick-start) · [Benchmark](#the-benchmark) · [Reporting](#reporting-protocol) · [Cite](#how-to-cite) ·
[Data card](#data-card) · [Limits](#limitations)

## Motivation

Real recordings rarely come with ground truth, so a method that infers discrete hidden states from multichannel time
series, such as a hidden Markov model or a switching dynamical system, cannot be scored on them. This benchmark
supplies synthetic datasets in which every state is planted and stored, following parameter recovery on simulated data
[6] and ground-truth validation of spike sorters [8]. It complements benchmarks built on real recordings, such as the
Neural Latents Benchmark [7], and is meant for researchers who develop or apply state-inference methods.

[![A 12-second preview of the explainer film: eleven grey traces scroll past, a pin marks a guessed switch, then five state colours fill in behind the traces and settle into the ground-truth strip. Select it to play the film.](docs/hidden-state-bench-preview.gif)](docs/hidden-state-bench-explainer.mp4)

The preview opens the 78-second explainer film; its captions and transcript are in `docs/`. Narrated by an AI voice,
from my own script. Music: Erik Satie, Gymnopédie No. 1, played by Robin Alciatore (Musopen), public domain. The film
says "made up" for synthetic, "answer key" for the ground truth and "best possible" for the oracle ceiling.

![Figure 1: a strip plot of the oracle ARI of every dataset, one row per setting, grouped by the factor that changes from the main set.](docs/figures/fig1-ladder.png)

**Figure 1. The benchmark at a glance.** One row per setting, grouped by the factor changed from the main set
(shaded). Dots are datasets and ticks are setting means; the dotted line is the main set's mean, 0.799. Open circles
mark the clipped settings, whose oracle is approximate.

## Quick start

Requires Python 3 with numpy and scipy, or MATLAB or Octave with no toolbox. The clone includes seven small datasets;
the full set is in the release ([docs/DATASETS.md](docs/DATASETS.md)).

```bash
git clone https://github.com/dushyants4/hidden-state-bench && cd hidden-state-bench
python -m pip install -r requirements.txt                       # numpy and scipy, tested versions
python score/score.py sets/checks/ar-easy-s301.mat --check      # setup check
python score/score.py sets/checks/ar-easy-s301.mat labels.npy   # score a method's labels
```

The setup check prints:

```text
the ground truth against itself:    1.000 (must be 1)
one state guessed everywhere:       0.000 (must be 0)
your setup works
```

and the score command prints, for a method's labels:

```text
adjusted Rand index (ARI):  0.xxx
normalised ARI:             0.xxx (oracle ceiling 1.000)
```

Both check values hold by definition, so any other output means the files or the environment are not as expected.
`labels.npy` holds a method's labels for the dataset, an S × T integer array ([docs/FORMAT.md](docs/FORMAT.md)). Each
step takes well under a second on a laptop. In MATLAB or Octave, with a method's labels in `labels`:

```matlab
load('sets/checks/ar-easy-s301.mat'); addpath score
score_check(states)                                    % setup check
ari = score_ari(states, labels); share = ari / oracle_ari
```

## The benchmark

### Task

Each dataset holds S recordings of T time points in D channels, stored as `y` with shape S × T × D. A method receives
`y` only and returns one integer label per time point per recording, as an S × T array in the order of `y`. Label
values are arbitrary, and their number need not match the true number of states. The recordings of a dataset are
scored as one pooled labelling, so a state must carry the same label in every recording.

### Datasets

The release holds 308 datasets: 24 settings and two small extra collections ([docs/DATASETS.md](docs/DATASETS.md)).
The **main set** has 20 datasets of 122 recordings, each 405 time points in 11 channels, drawn from a switching
autoregressive model with five states: four with a mean dwell of 14 time points and one with 4. Its dimensions follow
the public sample data of [1], none of which it contains. Each other setting changes one factor (Table 1), and
[DATASHEET.md](DATASHEET.md) gives the models.

| Factor | Levels (main set in bold) | Mean oracle ARI per level |
|---|---|---|
| Channels | 3, 6, **11**, 20 | 0.260, 0.584, **0.799**, 0.906 |
| Time points per recording | 100, 200, **405**, 800 | 0.776, 0.783, **0.799**, 0.787 |
| Recordings per dataset | 10, 30, **122**, 300 | 0.781, 0.784, **0.799**, 0.786 |
| Mean dwell of the long states | 4, 8, **14**, 28 | 0.468, 0.655, **0.799**, 0.890 |
| Noise covariance scale | 0.5, **1**, 2, 4 | 0.894, **0.799**, 0.643, 0.497 |
| Clipping threshold (SD) | **none**, 3, 2, 1 | **0.799**, 0.785, 0.778, 0.668 |
| Parameters that differ between states | **all**, means, dynamics, noise covariance | **0.799**, 0.771, 0.806, 0.627 |
| Generative model | **switching autoregressive**, switching factor-Gaussian, one-state VAR(1) | **0.799**, 0.808, no oracle |

**Table 1. The settings.** Each mean is over a setting's datasets: 20 for the main, factor-Gaussian and one-state
settings, 10 for the rest. Each regime type has its own state separation (the manifest's `strength`), calibrated to
the same band of oracle ARI as the main set; the noise-covariance-only type stays below that band even at full
separation.

![Figure 2: eleven channels of one main-set recording drawn as offset traces, the state colours tinted behind them, and the ground-truth state strip directly below.](docs/figures/fig2-data.png)

**Figure 2. One recording of the main set** (`anchor-s100`, recording 1). Eleven channels in arbitrary units, the true
state tinted behind them and the ground-truth strip below. Dotted lines mark the switches; brackets mark one long and
one short dwell.

### Metric

Agreement between a method's labels $\hat s$ and the ground truth $s$ is the adjusted Rand index (ARI) [4], computed
over all $n = ST$ time points of a dataset pooled:

$$\mathrm{ARI}(\hat s, s) = \frac{\sum_{ij}\binom{n_{ij}}{2} - \sum_i\binom{a_i}{2}\sum_j\binom{b_j}{2}\Big/\binom{n}{2}}{\frac{1}{2}\Big[\sum_i\binom{a_i}{2} + \sum_j\binom{b_j}{2}\Big] - \sum_i\binom{a_i}{2}\sum_j\binom{b_j}{2}\Big/\binom{n}{2}}$$

where $n_{ij}$ counts the time points with true state $i$ and label $j$, and $a_i$ and $b_j$ are the row and column
sums. The ARI is 1 for identical partitions under any relabelling and 0 in expectation for random labels.

The **oracle ceiling** `oracle_ari` is the ARI of the Viterbi path of each recording under the true parameters
(`settings`), pooled the same way. Overlapping states keep it below 1 on most datasets. The reported score is the
**normalised ARI**, $\mathrm{ARI}(\hat s, s) / \mathrm{ARI}(s^{*}, s)$, with $s^{*}$ the oracle's path
(`oracle_states`). It is 0 at chance and 1 at the accuracy of exact decoding. It can exceed 1: the Viterbi path is the
most probable path, which need not be the path with the highest ARI. On clipped settings the oracle ignores the
clipping and is approximate (`oracle_exact` is 0). One-state datasets have no oracle; they are scored by the number of
states found.

![Figure 3: four label strips for one recording, the ground truth highlighted in the middle, with each row's normalised ARI at the right.](docs/figures/fig3-score.png)

**Figure 3. How a labelling is scored.** Top to bottom: the oracle, the ground truth (highlighted), the k-means
baseline (k = 5), and one state everywhere. Hatching marks disagreement with the ground truth. The normalised ARI of
each compared row, at the right, comes from `score/score.py` over all recordings of `anchor-s100`; the strips show
recording 1.

### Reporting protocol

A result is comparable when it follows seven rules, set out in [docs/PROTOCOL.md](docs/PROTOCOL.md):

1. Name the benchmark version and the SHA-256 of the main set's archive.
2. The method sees `y` only, in fitting, model selection, initialisation and stopping (Figure 4). The one exception is
   the number of states, if the report declares it (rule 3).
3. Fix the number of states at the true count, or choose it by a named criterion, never by agreement with the ground
   truth.
4. Headline the main set: the mean normalised ARI over its 20 datasets, with SD, range and n. The dataset is the unit
   of replication; a bootstrap interval is optional.
5. Name the settings run (all 24, or a subset fixed before seeing any score) and report each the same way. One-state
   settings are reported by the number of states found.
6. For a stochastic method, give the restarts and seeds, and pick the reported fit by the model's own criterion, never
   by the score.
7. Give the software versions, run time and hardware class.

![Figure 4: the evaluation pipeline. y enters the method; labels leave it; the ground truth s is withheld behind a dashed barrier and joins only at the scorer.](docs/figures/fig4-pipeline.png)

**Figure 4. The evaluation pipeline.** The ground truth $s$ is withheld from the method and joins only at the scorer,
which divides the ARI by the stored oracle ceiling. The dashed line is rule 2.

A paper can report a result in one sentence:

> On Hidden State Bench 1.0.0 (main set, n = 20 datasets), METHOD reached a normalised ARI of M (SD S; range A to B),
> with the number of states fixed at 5 [or: selected by CRITERION]; no ground-truth field was used. Code: URL.

Per-dataset results go in a CSV with the columns of `results-template.csv`, and `score/summarise.py` turns a folder of
them into a per-setting table in Markdown and LaTeX.

### Reference baselines

| Method | Mean | SD | Min to max |
|---|---|---|---|
| Oracle: exact decoding under the true parameters | 1.000 | 0.000 | 1.000 to 1.000 |
| Gaussian mixture on the time points | 0.092 | 0.034 | 0.044 to 0.181 |
| k-means on the time points | 0.079 | 0.029 | 0.039 to 0.152 |
| One state at every time point | 0.000 | 0.000 | 0.000 to 0.000 |

**Table 2. Reference baselines on the main set** (normalised ARI, n = 20 datasets). The oracle and the one-state guess
score 1 and 0 by definition. The two fitted methods treat each time point as an 11-channel vector, with no temporal
model, and are given the true number of states (5). k-means keeps the lowest-inertia fit of 10 initialisations, and
the Gaussian mixture (full covariances) the highest-likelihood fit of 5; both use scikit-learn 1.10.0 with
`random_state` 0. They are untuned, calibrate the scale, and are not a ranking. Scripts, per-dataset results and the
commands to rerun them are in `baselines/` and [docs/PROTOCOL.md](docs/PROTOCOL.md).

## Evaluating your own method

The labels contract, in full in [docs/FORMAT.md](docs/FORMAT.md):

- Read `y` only (MAT version 5; MATLAB, Octave and `scipy.io.loadmat` read it).
- Return an S × T integer array, one row per recording, in the order of `y`.
- Give a state the same label in every recording.
- Label every time point; a windowed method fills the edges it leaves.
- Save it as `.npy`, `.csv`, `.txt` or `.mat` (one array, or one named `labels`).
- Score it with `score/score.py` or `score/score_ari.m`.

Two recipes run the user's own copy of a published method: BSDS [1] in MATLAB
([guide/bsds-matlab.md](guide/bsds-matlab.md)), and the autoregressive hidden Markov model of [2], built on dynamax
[3], in Python ([guide/arhmm-python.md](guide/arhmm-python.md)). The repository contains no code from either source.

## How to cite

```bibtex
@misc{sharma2026hiddenstatebench,
  author       = {Sharma, Dushyant},
  title        = {Hidden State Bench: A Benchmark for Hidden-State Inference in Multichannel Time Series},
  year         = {2026},
  howpublished = {\url{https://github.com/dushyants4/hidden-state-bench}},
  note         = {Version 1.0.0}
}
```

GitHub's "Cite this repository" button gives the same entry from `CITATION.cff`. A DOI follows the first public
release. When evaluating a published method here, cite its source too.

## Data card

A summary of [DATASHEET.md](DATASHEET.md), which follows the datasheet form of [5].

| | |
|---|---|
| Families | Switching autoregressive (233 datasets), switching factor-Gaussian (49), one-state VAR(1) (20), independent standard normal (6) |
| Size | 308 datasets, 1,144 MiB: 7 in the repository and 301 in 25 release archives |
| Format | One MAT version 5 file per dataset |
| Reproducibility | Seed, settings and SHA-256 of each dataset in `manifest.csv`; the generating program is not part of this release |
| Licence | CC BY 4.0 for the data, figures and text; Apache-2.0 for the scripts |
| Intended use | Scoring hidden-state inference against ground truth, one factor at a time |
| Out of scope | Claims about real recordings or real systems; rankings outside the reporting protocol |
| Limitations | Below, and in the datasheet |

## Limitations

- The data are synthetic. A high score shows recovery of planted states under these models; whether a method works on
  real recordings is a separate question.
- A method of the generator's own class, such as a switching autoregressive model, starts with an advantage.
- The oracle is approximate on the clipped settings and absent on the one-state datasets.
- The dwell times (14 and 4 time points in the main set) are a design choice, not values taken from any source.
- Only state labels are scored; switch timing has no separate score.
- No ranking of methods is offered, and no results are held beyond the reference baselines.

## Validation

- **Self-tests.** `python score/selftest.py` runs 7 hand-derived checks and `selftest` in MATLAB or Octave runs 6. A
  fault planted in the formula made four fail in each.
- **Oracle values.** `score/score.py` reproduces all 282 stored `oracle_ari` values from `oracle_states`, to within
  1.1 × 10⁻¹⁶.
- **Two scorers.** The Python and Octave scorers agree to 12 decimal places on the main set.
- **Regeneration.** Before release, all 308 datasets were generated a second time from their seeds and matched byte
  for byte. Without the generator, this cannot be repeated from the repository.
- **Checksums.** `sha256sum -c SHA256SUMS` checks the repository's files, the release's own `SHA256SUMS` checks the
  archives, and `manifest.csv` holds each dataset's SHA-256. The `check.yml` workflow runs the self-test, a setup
  check and the checksums on every push.

## Versioning and maintenance

Versions follow semantic versioning, applied to the data. MAJOR changes a stored value (a label, an oracle value, a
checksum) or the metric; MINOR adds datasets or settings without changing a byte; PATCH changes documentation,
packaging or a scorer bug that moves no stored value. Released datasets are never modified, and errata go in
[CHANGELOG.md](CHANGELOG.md) and an issue labelled `erratum`. I maintain the benchmark alone and answer issues on a
best-effort basis. If I stop, this page will say so, and the released versions will stay available.

## Contributing

Bug reports, setting requests and result reports go through the issue forms; [CONTRIBUTING.md](CONTRIBUTING.md) says
what is welcome and how it is reviewed.

## Licence

The scripts (`score/`, `baselines/` and the figure scripts in `docs/figures/`) are under the Apache License 2.0, in
`LICENSE`. The datasets, figures, film and text are under CC BY 4.0. Every figure ships as a vector PDF and may be
reused with credit; [LICENSES.md](LICENSES.md) gives the credit line.

## References

1. Taghia, J., Cai, W., Ryali, S., Kochalka, J., Nicholas, J., Chen, T., & Menon, V. (2018). Uncovering hidden brain
   state dynamics that regulate performance and decision-making during cognition. *Nature Communications*, 9(1), 2505.
   https://doi.org/10.1038/s41467-018-04723-6
2. Branigan, N. K., Nghiem, T.-A. E., Chao, T.-H. H., Varghese, A., Kumar, A., Linderman, S., Shih, Y.-Y. I., & Menon,
   V. (2026). Excitation-inhibition balance dynamics across brain networks during naturalistic behavior. *bioRxiv*
   (preprint, not peer reviewed). https://doi.org/10.64898/2026.08.22.746465
3. Linderman, S. W., Chang, P., Harper-Donnelly, G., Kara, A., Li, X., Duran-Martin, G., & Murphy, K. (2025). Dynamax:
   A Python package for probabilistic state space modeling with JAX. *Journal of Open Source Software*, 10(108), 7069.
   https://doi.org/10.21105/joss.07069
4. Hubert, L., & Arabie, P. (1985). Comparing partitions. *Journal of Classification*, 2(1), 193-218.
   https://doi.org/10.1007/BF01908075
5. Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daumé III, H., & Crawford, K. (2021).
   Datasheets for datasets. *Communications of the ACM*, 64(12), 86-92. https://doi.org/10.1145/3458723
6. Wilson, R. C., & Collins, A. G. E. (2019). Ten simple rules for the computational modeling of behavioral data.
   *eLife*, 8, e49547. https://doi.org/10.7554/eLife.49547
7. Pei, F., Ye, J., Zoltowski, D., Wu, A., Chowdhury, R. H., Sohn, H., O'Doherty, J. E., Shenoy, K. V., Kaufman, M.
   T., Churchland, M., Jazayeri, M., Miller, L. E., Pillow, J., Park, I. M., Dyer, E. L., & Pandarinath, C. (2021).
   Neural Latents Benchmark '21: Evaluating latent variable models of neural population activity. NeurIPS 2021
   Datasets and Benchmarks Track. arXiv:2109.04463.
8. Magland, J., Jun, J. J., Lovero, E., Morley, A. J., Hurwitz, C. L., Buccino, A. P., Garcia, S., & Barnett, A. H.
   (2020). SpikeForest, reproducible web-facing ground-truth validation of automated neural spike sorters. *eLife*, 9,
   e55167. https://doi.org/10.7554/eLife.55167

## About and contact

I am Dushyant Sharma, and I build software at Gubernaut. Before borrowing any method for finding hidden state
switches, I wanted to test it where the answer is known; this benchmark is that test, released for anyone to reuse.
Questions and suggestions are welcome: open an issue, or write to dushyant@gubernaut.com.
