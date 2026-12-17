# Datasheet: Hidden State Bench 1.0.0

This datasheet answers the questions of *Datasheets for Datasets* (reference 5 in the [README](README.md#references))
for the 308 datasets of version 1.0.0. Every count and value below is computed from `manifest.csv` and the dataset
files; the generating models in Section 3 are described from the generating program.

## 1. Motivation

**Purpose.** To score methods that infer discrete hidden states from multichannel time series against known ground
truth, which real recordings do not provide, and to show how a method's score changes when one factor of the data
changes.

**Creator.** Dushyant Sharma. For affiliation and competing interests, see [About and
contact](README.md#about-and-contact) in the README.

**Funding.** No external funding.

## 2. Composition

**Instances.** Each instance is a dataset: S recordings of T time points in D channels, with the true state at every
time point. The 308 datasets fall into three groups, given in the manifest's `group` column:

| Group | Datasets | What it holds | Where |
|---|---|---|---|
| `grid` | 270 | the main set and the 23 one-factor settings, 24 settings in all | 24 release archives |
| `fa-sets` | 31 | switching factor-Gaussian datasets at three sizes, and independent-noise datasets | `fa-sets.zip` |
| `checks` | 7 | small datasets for setup checks | the repository, `sets/checks/` |

By generative family, 233 datasets are switching autoregressive, 49 switching factor-Gaussian, 20 one-state VAR(1) and
6 independent standard normal. 282 datasets have five states and an oracle ceiling; the 26 one-state datasets have
neither. [docs/DATASETS.md](docs/DATASETS.md) lists every setting and collection.

**Fields.** Each dataset is one MAT file, version 5, readable by MATLAB, Octave and `scipy.io.loadmat`:

| Field | Type and shape | Contents |
|---|---|---|
| `y` | double, S × T × D | the recordings |
| `states` | int8, S × T | the true state at each time point (the ground truth) |
| `oracle_states` | int8, S × T; empty for one-state datasets | the oracle's path |
| `oracle_ari` | double scalar; NaN for one-state datasets | the ARI of `oracle_states` against `states` (the oracle ceiling) |
| `info` | struct | the dataset's name, group, setting, family, regime type, seed, sizes, dwells, noise scale, clipping, strength, state coding and oracle method |
| `settings` | struct | the true parameters of the generating model (Section 3) |

**State coding.** In five-state datasets, states 0 to 3 are the long states and state 4 is the short state. The
numbers are names only; the ARI ignores them.

**Labels.** Every time point of every recording has a true state. No value is missing, and every value of `y` is
finite in all 308 datasets.

**Relationships between datasets.** Datasets with the same seed in different settings are not independent draws. A
seed's random draws (the components of the parameters, the state sequences and the noise) are shared across the
settings that change the separation, the regime type, the noise scale or the clipping (Section 3). So each clipped
dataset is the main-set dataset with the same seed, clipped, with identical states (checked for all 30), and
`nu2-s100` has the same state sequences as `anchor-s100`. The recordings of `S10-s100` are the first 10 recordings of
`anchor-s100`, while `T100-s100` is not a truncation of it. A comparison across settings should treat datasets with a
shared seed as paired.

**Splits.** None. Each dataset is analysed on its own, without labels; there is no training set.

**Errors and noise.** The oracle ceiling is approximate on the 30 clipped datasets (Section 3.6). No other error is
known.

**External resources.** None. The datasets are self-contained.

**Personal or sensitive information.** None. The data are fully synthetic; no data from people or animals were used.

## 3. Generation process

The program that generated the datasets is not part of this release. This section describes its models in full, and
every parameter of each dataset is stored in its `settings` field, so the models can be reimplemented and sampled. A
byte-for-byte copy of a released file needs the original program and its random number streams.

### 3.1 The state process

All five-state datasets share one state process: a Markov chain over $K = 5$ states. State $k$ has mean dwell $L_k$:
`long_dwell` for states 0 to 3 (14 time points in the main set) and `short_dwell` for state 4 (4 time points
throughout). A state persists with probability $P_{kk} = 1-1/L_k$ and otherwise moves to one of the other four states
with equal probability, $P_{kj} = 1/(4L_k)$ for $j \ne k$. The first state of each recording is drawn from the
stationary distribution, $p_{0,k} = L_k / \sum_j L_j$; in the main set the short state's share is 4/60, or 6.7%.
Recordings are independent given the parameters. `settings.P` and `settings.p0` hold the values.

### 3.2 Switching autoregressive (`switching-AR`)

Given the state $s_t = k$,

$$y_t = \mu_k + A_k\,(y_{t-1}-\mu_k) + \varepsilon_t, \qquad \varepsilon_t \sim \mathcal{N}(0, \Sigma_k),$$

with independent innovations. The first time point is drawn from $\mathcal{N}(\mu_k, \Sigma^{\mathrm{start}}_k)$,
where $\Sigma^{\mathrm{start}}_k$ is the stationary covariance of state $k$'s process, the solution of
$\Sigma^{\mathrm{start}}_k = A_k \Sigma^{\mathrm{start}}_k A_k^\top + \Sigma_k$. The stored parameters are `mu` (K ×
D), `A`, `Sigma` and `Sigma_start` (each K × D × D).

**The parameters.** Each seed draws, once: a vector $z_k \sim \mathcal{N}(0, I_D)$ for each state; random orthogonal D
× D matrices $Q_0$ and $Q_k$ (the QR decomposition of a standard normal matrix, with signs fixed); a radius $\rho_k
\sim \mathcal{U}(0.3, 0.7)$ for each state; and D × 2 standard normal matrices $F_0$ and $F_k$. With the separation
$\lambda \in [0, 1]$ (`strength`), the scale of the state means $\delta_0$ (`level_scale`, 1.5 in every dataset) and
the noise scale $\nu$ (`noise_scale`),

$$\mu_k = \lambda\,\delta_0\,z_k, \qquad A_k = (1-\lambda)\,0.5\,Q_0 + \lambda\,\rho_k\,Q_k,$$

$$\Sigma_k = \nu\Big[(1-\lambda)\Big(\tfrac{1}{D}F_0F_0^\top + 0.5\,I\Big) + \lambda\Big(\tfrac{1}{D}F_kF_k^\top + 0.5\,I\Big)\Big].$$

At $\lambda = 0$ every state has mean 0, dynamics $0.5\,Q_0$ and one innovation covariance, so the states cannot be
told apart; at $\lambda = 1$ each state has its own values.

**Regime types** (`regime_type`):

- `mixed` (the main set and every other switching-autoregressive setting): $\mu_k$, $A_k$ and $\Sigma_k$ as above.
- `level-only`: $A_k = 0.5\,Q_0$ and $\Sigma_k = \nu\big(\tfrac{1}{D}F_0F_0^\top + 0.5\,I\big)$ for every state; only
  the means differ.
- `dynamics-only`: $\mu_k = 0$, $A_k$ as above and $\Sigma_k = \nu\,(I-A_kA_k^\top)$, so with $\nu = 1$ every state
  has zero mean and identity stationary covariance, and the states differ only in temporal dependence.
- `covariance-only`: $\mu_k = 0$ and $A_k = 0.5\,Q_0$; $\Sigma_k$ as above.

**Calibration.** For each regime type, $\lambda$ was set before any method was run, by bisection on [0, 1] with
$\lambda = 1$ tried first, until the mean oracle ARI over calibration seeds 0 to 9 fell between 0.75 and 0.85. The
results are 0.1875 for `mixed` and `level-only`, 0.75 for `dynamics-only`, and 1 for `covariance-only`, whose oracle
stays below 0.75 even at $\lambda = 1$. The calibration seeds are not in the release.

**Shared draws.** A seed's draws (the components above, the state sequences and the noise) are shared across
$\lambda$, the regime types, the noise scales and the clipping, so these settings differ from the main set only in the
factor they name.

**Noise scale.** In the `nu` settings, $\nu$ is 0.5, 2 or 4. It scales $\Sigma_k$, and with it
$\Sigma^{\mathrm{start}}_k$; $\mu$, $A$ and $P$ are unchanged.

**Clipping.** In the `clip` settings, each channel of the main-set dataset with the same seed is clipped at its mean
plus or minus `clip_sd` standard deviations, with the mean and the population standard deviation taken over all
recordings and time points of the unclipped channel. The states are unchanged.

### 3.3 Switching factor-Gaussian (`switching-factor-Gaussian`)

The same state process; given $s_t = k$, the time points are independent and

$$y_t \sim \mathcal{N}(\mu_k, C_k), \qquad C_k = W_kW_k^\top + 0.5\,I, \qquad W_k = (1-\lambda)\,W_0 + \lambda\,W'_k,$$

where $W_0$ and $W'_k$ are D × 4 matrices with entries drawn from $\mathcal{N}(0, 0.5)$, and $\mu_k =
\lambda\,\delta_0\,z_k$ with $\delta_0 = 1.5$ as above. Each state's covariance is therefore a rank-4 structure above
isotropic noise (checked on all 49). The stored parameters are `mu` and `Cov` ($C_k$). The separation was calibrated
in the same way: the `gfa` setting and `fa-anchor` use $\lambda = 0.1875$, and `fa-strong`, `fa-tiny`,
`fa-small-s100`, `fa-strong-s100` and `fa-strong-s101` use $\lambda = 1$, which separates the states almost
completely.

### 3.4 One-state VAR(1) (`one-state-VAR1`, the `null` setting)

$$y_t = \mu + A\,(y_{t-1}-\mu) + \varepsilon_t, \qquad \varepsilon_t \sim \mathcal{N}(0, \Sigma).$$

The parameters come from a VAR(1) with intercept, fitted by least squares to calibration seed 0, which is held out of
the release: a switching autoregressive dataset of the main set's shape, regime type and separation. $\Sigma$ is the
residual covariance divided by the number of residuals, and $\mu$ is the fitted process's mean. The first time point
is drawn from the process's own stationary distribution. These datasets therefore match a main-set dataset's mean,
covariance and lag-1 dependence with a single state. The stored parameters are `mu`, `A` and `Sigma`.

### 3.5 Independent standard normal (`iid-standard-normal`)

Every value is drawn independently from $\mathcal{N}(0, 1)$, as `settings.distribution` states.

### 3.6 The oracle

For each recording, the oracle path is the Viterbi path, the most probable state sequence, under the dataset's true
`P`, `p0` and emission densities from `settings`, including the density of the first time point. The paths of all
recordings are stored in `oracle_states`, pooled and scored against `states` with the ARI, and the result is stored in
`oracle_ari`; `info.oracle` names the method. On the clipped settings the oracle applies the unclipped model to the
clipped data, so the ceiling is approximate and `oracle_exact` is 0. The one-state datasets have no oracle. Scoring
`oracle_states` with `score/score.py` reproduces all 282 stored values to within 1.1 × 10⁻¹⁶.

### 3.7 Seeds and determinism

Every random draw of a dataset is keyed to its seed (`seed` in the manifest and in `info`). The seeds are 100 to 119
for the main set and `gfa`, 100 to 109 for the other one-factor settings, 200 to 219 for `null`, 700000 to 700019 for
`fa-strong`, 710000 to 710004 for `fa-anchor`, 720000 to 720004 for `iid-null`, 730000 for `fa-tiny`, and 100, 101,
300 and 301 in `checks`. The files were written by scipy with a fixed header, so regenerating a dataset gives
identical bytes. Before release, all 308 datasets were generated a second time from their seeds and matched byte for
byte.

## 4. Preprocessing, cleaning and labelling

None. The labels are the states that generated the data, not annotations, and the released values are the generated
values. Clipping belongs to the design of the clipped settings; no other filtering, normalisation or detrending was
applied.

## 5. Uses

**Earlier use.** The datasets were made for the author's own tests of state-inference methods. No results from those
tests are part of this release.

**Intended use.** Scoring hidden-state inference methods against ground truth under the reporting protocol in
[docs/PROTOCOL.md](docs/PROTOCOL.md), and studying how a method responds as one factor of the data changes.

**Out-of-scope use.** Claims about real recordings, real systems or any population; rankings of methods that do not
follow the reporting protocol.

**What a user should know.**

- A method of the same class as a generator, such as a switching autoregressive model on the `switching-AR` datasets,
  starts with an advantage.
- The dwell times (14 and 4 time points in the main set), the oracle band of 0.75 to 0.85 that sets the separation,
  and the distributions the parameters are drawn from are design choices of this benchmark, not values taken from any
  source.
- Each regime type has its own calibrated separation, so the regime-type settings are matched in difficulty rather
  than in $\lambda$; `covariance-only` stays harder than that band even at $\lambda = 1$.
- The main set's dimensions (122 recordings, 405 time points, 11 channels) follow the public sample data released with
  reference 1 in the README; none of that data is included.

## 6. Distribution

**Where.** The repository holds the 7 `checks` datasets, `manifest.csv`, `manifest.json` and `SHA256SUMS`. The other
301 datasets are in 25 archives attached to the GitHub release, with their own `SHA256SUMS`.
[docs/DATASETS.md](docs/DATASETS.md) gives the download and verification steps. A DOI follows the first public
release.

**When.** Version 1.0.0, released 2026-12-18.

**Licence.** The datasets are under CC BY 4.0 and the scripts under the Apache License 2.0; [LICENSES.md](LICENSES.md)
gives the split. No third party holds rights in the data.

## 7. Maintenance

**Maintainer.** The author. Questions go to the repository's issues; the README's About section gives the one contact
address.

**Errata.** Recorded in [CHANGELOG.md](CHANGELOG.md) and in an issue labelled `erratum`.

**Updates.** Versions follow semantic versioning, applied to the data: a MAJOR version changes a stored value or the
metric, a MINOR version adds datasets or settings, and a PATCH version changes no stored value. Released datasets are
never modified.

**Older versions.** Each version stays available as a tagged release with its archives and checksums.

**Extensions.** New settings can be requested through the setting-request issue form;
[CONTRIBUTING.md](CONTRIBUTING.md) explains how requests are reviewed.

## Known issues

- In the `L4` setting, the long states' mean dwell equals the short state's (4 time points), so state 4 is short only
  by name there.
