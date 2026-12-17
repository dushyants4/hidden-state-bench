# Datasets

Hidden State Bench 1.0.0 holds 308 datasets in three groups: the 24 settings of `grid` (270 datasets), the `fa-sets`
collection (31) and the `checks` collection (7). This page lists them, explains the manifest, and gives the steps to
download and verify the archives. The generative models are described in [DATASHEET.md](../DATASHEET.md). All figures
on this page are computed from `manifest.csv` and the release archives.

## The 24 settings

The main set, `anchor`, is the reference configuration. Each other setting changes one factor from it. Shape is
recordings × time points × channels. The oracle ARI columns give the mean, standard deviation and range over the
setting's datasets.

| Setting | Change from the main set | Shape | Datasets | Seeds | Oracle ARI, mean | SD | Range | Archive | MiB |
|---|---|---|---|---|---|---|---|---|---|
| `anchor` | none (the main set) | 122 × 405 × 11 | 20 | 100 to 119 | 0.799 | 0.043 | 0.703 to 0.899 | `grid-anchor.zip` | 85.2 |
| `D3` | channels: 3 | 122 × 405 × 3 | 10 | 100 to 109 | 0.260 | 0.055 | 0.183 to 0.360 | `grid-D3.zip` | 12.3 |
| `D6` | channels: 6 | 122 × 405 × 6 | 10 | 100 to 109 | 0.584 | 0.083 | 0.450 to 0.719 | `grid-D6.zip` | 23.6 |
| `D20` | channels: 20 | 122 × 405 × 20 | 10 | 100 to 109 | 0.906 | 0.019 | 0.861 to 0.930 | `grid-D20.zip` | 76.8 |
| `T100` | time points: 100 | 122 × 100 × 11 | 10 | 100 to 109 | 0.776 | 0.037 | 0.701 to 0.826 | `grid-T100.zip` | 10.6 |
| `T200` | time points: 200 | 122 × 200 × 11 | 10 | 100 to 109 | 0.783 | 0.035 | 0.707 to 0.835 | `grid-T200.zip` | 21.1 |
| `T800` | time points: 800 | 122 × 800 × 11 | 10 | 100 to 109 | 0.787 | 0.034 | 0.715 to 0.835 | `grid-T800.zip` | 83.9 |
| `S10` | recordings: 10 | 10 × 405 × 11 | 10 | 100 to 109 | 0.781 | 0.031 | 0.716 to 0.820 | `grid-S10.zip` | 3.6 |
| `S30` | recordings: 30 | 30 × 405 × 11 | 10 | 100 to 109 | 0.784 | 0.034 | 0.710 to 0.832 | `grid-S30.zip` | 10.6 |
| `S300` | recordings: 300 | 300 × 405 × 11 | 10 | 100 to 109 | 0.786 | 0.034 | 0.712 to 0.835 | `grid-S300.zip` | 104.5 |
| `L4` | long-state dwell: 4 | 122 × 405 × 11 | 10 | 100 to 109 | 0.468 | 0.061 | 0.335 to 0.541 | `grid-L4.zip` | 42.6 |
| `L8` | long-state dwell: 8 | 122 × 405 × 11 | 10 | 100 to 109 | 0.655 | 0.048 | 0.548 to 0.717 | `grid-L8.zip` | 42.6 |
| `L28` | long-state dwell: 28 | 122 × 405 × 11 | 10 | 100 to 109 | 0.890 | 0.022 | 0.841 to 0.923 | `grid-L28.zip` | 42.6 |
| `nu0.5` | noise scale: 0.5 | 122 × 405 × 11 | 10 | 100 to 109 | 0.894 | 0.025 | 0.834 to 0.924 | `grid-nu0.5.zip` | 42.6 |
| `nu2` | noise scale: 2 | 122 × 405 × 11 | 10 | 100 to 109 | 0.643 | 0.038 | 0.566 to 0.693 | `grid-nu2.zip` | 42.6 |
| `nu4` | noise scale: 4 | 122 × 405 × 11 | 10 | 100 to 109 | 0.497 | 0.034 | 0.443 to 0.565 | `grid-nu4.zip` | 42.6 |
| `clip3` | clipped at 3 SD | 122 × 405 × 11 | 10 | 100 to 109 | 0.785 | 0.036 | 0.703 to 0.833 | `grid-clip3.zip` | 42.6 |
| `clip2` | clipped at 2 SD | 122 × 405 × 11 | 10 | 100 to 109 | 0.778 | 0.037 | 0.694 to 0.828 | `grid-clip2.zip` | 42.6 |
| `clip1` | clipped at 1 SD | 122 × 405 × 11 | 10 | 100 to 109 | 0.668 | 0.065 | 0.566 to 0.759 | `grid-clip1.zip` | 42.6 |
| `type-level-only` | states differ in means only | 122 × 405 × 11 | 10 | 100 to 109 | 0.771 | 0.048 | 0.666 to 0.826 | `grid-type-level-only.zip` | 42.6 |
| `type-dynamics-only` | states differ in dynamics only | 122 × 405 × 11 | 10 | 100 to 109 | 0.806 | 0.038 | 0.734 to 0.859 | `grid-type-dynamics-only.zip` | 42.6 |
| `type-covariance-only` | states differ in noise covariance only | 122 × 405 × 11 | 10 | 100 to 109 | 0.627 | 0.057 | 0.563 to 0.724 | `grid-type-covariance-only.zip` | 42.6 |
| `gfa` | switching factor-Gaussian model | 122 × 405 × 11 | 20 | 100 to 119 | 0.808 | 0.028 | 0.762 to 0.851 | `grid-gfa.zip` | 85.0 |
| `null` | one-state VAR(1) model | 122 × 405 × 11 | 20 | 200 to 219 | none | none | none | `grid-null.zip` | 84.0 |

Notes on the table:

- Every setting except `gfa` and `null` uses the switching autoregressive model with five states. The short state's
  mean dwell is 4 time points throughout, so in `L4` all five states have the same mean dwell.
- Each regime type has its own state separation (`strength`), calibrated to the main set's band of oracle difficulty:
  0.1875 for `type-level-only`, 0.75 for `type-dynamics-only` and 1, the maximum, for `type-covariance-only`, which
  stays below the band ([DATASHEET.md](../DATASHEET.md), Section 3.2).
- The clipped settings are the main set's datasets with the same seeds, clipped; their oracle is approximate
  (`oracle_exact` is 0).
- The `null` setting has one state and no oracle. A method is scored there by the number of states it finds.

## The fa-sets collection

`fa-sets.zip` (30.1 MiB) holds 31 datasets outside the 24 settings: switching factor-Gaussian datasets at three sizes
and separations, and independent-noise datasets with no states.

| Name | Family | Shape | Datasets | Seeds | Strength | Oracle ARI, mean (range) |
|---|---|---|---|---|---|---|
| `fa-strong` | switching factor-Gaussian | 10 × 405 × 11 | 20 | 700000 to 700019 | 1.0 | 0.999 (0.997 to 1.000) |
| `fa-anchor` | switching factor-Gaussian | 122 × 405 × 11 | 5 | 710000 to 710004 | 0.1875 | 0.822 (0.795 to 0.884) |
| `iid-null` | independent standard normal | 10 × 405 × 11 | 5 | 720000 to 720004 | none | none |
| `fa-tiny` | switching factor-Gaussian | 4 × 100 × 11 | 1 | 730000 | 1.0 | 1.000 |

## The checks collection

The seven datasets in `sets/checks/` (1.9 MiB in all) are in the repository itself. They run in seconds and are meant
for setup checks and for trying a method before the full benchmark.

| Dataset | Family | Shape | Long-state dwell | Strength | Oracle ARI |
|---|---|---|---|---|---|
| `ar-easy-s301` | switching autoregressive | 10 × 405 × 11 | 14 | 1.0 | 1.000 |
| `ar-long-s301` | switching autoregressive | 10 × 405 × 11 | 60 | 1.0 | 0.999 |
| `ar-tiny-s301` | switching autoregressive | 4 × 100 × 11 | 14 | 0.1875 | 0.791 |
| `fa-small-s100` | switching factor-Gaussian | 4 × 100 × 11 | 14 | 1.0 | 1.000 |
| `fa-strong-s100` | switching factor-Gaussian | 10 × 405 × 11 | 14 | 1.0 | 1.000 |
| `fa-strong-s101` | switching factor-Gaussian | 10 × 405 × 11 | 14 | 1.0 | 1.000 |
| `iid-null-s300` | independent standard normal | 10 × 405 × 11 | none | none | none |

## The manifest

`manifest.csv` and `manifest.json` hold the same table: one row per dataset, 308 rows. Two column names differ from
the terms used elsewhere: `set` is the dataset's name and `cell` is its setting. They match the field names inside
each file's `info`, which cannot change without changing the released data, so they stay as released. The results
files use `dataset` and `setting`.

| Column | Meaning |
|---|---|
| `set` | the dataset's name, for example `anchor-s100` |
| `group` | the collection: `grid`, `fa-sets` or `checks` |
| `cell` | the setting, for example `anchor` or `nu2`; empty outside `grid` |
| `family` | the generative family: `switching-AR`, `switching-factor-Gaussian`, `one-state-VAR1` or `iid-standard-normal` |
| `regime_type` | which parameters differ between states: `mixed`, `level-only`, `dynamics-only` or `covariance-only`; empty for one-state datasets |
| `seed` | the seed every random draw of the dataset is keyed to |
| `S`, `T`, `D` | recordings, time points per recording, channels |
| `n_states` | the true number of states: 5, or 1 for the one-state datasets |
| `long_dwell`, `short_dwell` | mean dwell, in time points, of states 0 to 3 and of state 4 |
| `noise_scale` | the multiplier on the innovation covariances (switching autoregressive only) |
| `clip_sd` | the clipping threshold in standard deviations; empty when not clipped |
| `strength` | the state separation $\lambda$, from 0 (all states alike) to 1 |
| `level_scale` | $\delta_0$, the scale of the state means ($\mu_k = \lambda\,\delta_0\,z_k$); 1.5 in every dataset that has one |
| `oracle_ari` | the oracle ceiling; empty (NaN in the file) for one-state datasets |
| `oracle_exact` | 1 when the oracle is exact, 0 on the clipped settings |
| `bytes`, `sha256` | the dataset file's size and SHA-256 |
| `release_asset` | the archive that holds the file; empty for the `checks` datasets in the repository |
| `path` | where the file sits once extracted, relative to the repository's top folder |

## Download and verify

The repository's own files are checked from its top folder:

```bash
sha256sum -c SHA256SUMS          # on macOS: shasum -a 256 -c SHA256SUMS
```

This covers the two manifests and the seven `checks` datasets. The other 301 datasets come as 25 archives attached to
the repository's [release](https://github.com/dushyants4/hidden-state-bench/releases), 1,142.3 MiB in all; the largest
is `grid-S300.zip` at 104.5 MiB, and the main set's `grid-anchor.zip` is 85.2 MiB. To use one:

1. Download the archive and the release's own `SHA256SUMS` into a folder of their own. Keep that file apart from the
   repository's `SHA256SUMS`, which lists other files.
2. In that folder, check the archive: `sha256sum -c --ignore-missing SHA256SUMS`.
3. From the repository's top folder, extract it, for example `unzip path/to/grid-anchor.zip`. Its files land under
   `sets/`, where the manifest's `path` points.
4. Optionally, check each extracted file against the manifest's `sha256` column.
