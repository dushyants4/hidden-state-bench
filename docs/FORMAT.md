# The labels contract and file formats

Any method that returns one label per time point can be scored on this benchmark, in any language. This page states
what a method receives, what it must return, and how the result is scored.

## What a method receives

Each dataset is one MAT file, version 5. MATLAB, Octave and `scipy.io.loadmat` all read it. A method receives one
field:

- `y`: the recordings, double precision, shaped S × T × D (recordings × time points × channels).

The same file holds the ground truth and the oracle. These fields are **withheld** from the method, in fitting, model
selection, initialisation, stopping and post-processing ([PROTOCOL.md](PROTOCOL.md), rule 2):

| Field | Why it is withheld |
|---|---|
| `states` | the ground truth |
| `oracle_states` | the oracle's path, which is close to the ground truth |
| `oracle_ari` | the oracle ceiling, which reveals how separable the states are |
| `settings` | the true parameters, including the transition matrix and the state means |
| `info` | the dataset's design, including the true number of states and the dwell times |

The only exception is the true number of states, which a method may be given if the report says so (rule 3).

## What a method returns

- **One integer for every time point of every recording,** as an S × T array. A dataset of 10 recordings of 405 time
  points needs 4,050 labels, in a 10 × 405 array.
- **In the order of `y`.** Row 1 is recording 1, and column 1 is its first time point.
- **The same label for the same state in every recording.** The scorer pools all recordings into one labelling, so
  label 2 in recording 1 and label 2 in recording 7 count as one state. A method that fits each recording separately
  must align its labels across recordings before scoring.
- **A label at every time point.** A method that leaves the first or last time points unlabelled, such as a windowed
  method, must fill them before scoring.
- **Any label values, and any number of them.** Labels are names: values such as 1 and 7 give the same score, gaps do
  not matter, and the number of distinct labels need not equal the true number of states.

## How the labels are scored

The ARI is computed once per dataset, pooled over all its recordings: the labels are compared with `states` time point
by time point, with the recordings concatenated in the order of `y`. The oracle ceiling is pooled the same way, so the
normalised ARI compares like with like.

## Label file formats

`score/score.py` reads the labels from any of these files:

| Format | Contents |
|---|---|
| `.npy` | one integer array, S × T |
| `.csv` | integers separated by commas, one row per recording |
| `.txt` | integers separated by spaces, one row per recording |
| `.mat` | one array, or an array named `labels` among others |

A 2-D array is read row by row, so a flat array of S·T labels in the same order also works. The MATLAB and Octave
scorer, `score/score_ari.m`, takes the array from memory.

## Example: Python

With `my_method` standing in for the method, here applied to one recording at a time:

```python
import numpy as np
from scipy.io import loadmat

d = loadmat("sets/checks/ar-easy-s301.mat", simplify_cells=True)
y = d["y"]                                # (10, 405, 11); use no other field
S, T, D = y.shape
labels = np.zeros((S, T), dtype=int)
for s in range(S):
    labels[s] = my_method(y[s])           # one recording, T × D in, T labels out
np.save("labels.npy", labels)
```

Then score the labels against the dataset file, which supplies `states` and `oracle_ari`:

```bash
python score/score.py sets/checks/ar-easy-s301.mat labels.npy
```

## Example: MATLAB or Octave

```matlab
load('sets/checks/ar-easy-s301.mat');     % pass only y to the method
[S, T, D] = size(y);
labels = zeros(S, T);
for s = 1:S
  labels(s, :) = my_method(squeeze(y(s, :, :)));   % T × D in, T labels out
end
addpath score
ari = score_ari(states, labels); share = ari / oracle_ari
```

`share` is the normalised ARI. Before the first run, `score_check(states)` checks the setup: it prints the ARI of the
ground truth against itself, which must be 1, and against a single label, which must be 0.

## One-state datasets

The `null` setting, the `iid-null` datasets in `fa-sets` and `iid-null-s300` in `checks` have one true state and no
oracle. The ARI does not apply there. `score/score.py` reports instead how many distinct labels the method used and
how many of them cover at least 5% of time points; the correct number is 1.

## Recipes for published methods

Two guides run published methods on the benchmark, each with the user's own copy of the method's code; this repository
contains no code from either source:

- [guide/bsds-matlab.md](../guide/bsds-matlab.md): BSDS, in MATLAB.
- [guide/arhmm-python.md](../guide/arhmm-python.md): an autoregressive hidden Markov model built on dynamax, in
  Python.
