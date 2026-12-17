# Run the AR-HMM on the benchmark, in Python

The AR-HMM (autoregressive hidden Markov model) here is the fitting code from Branigan and colleagues' 2026 preprint,
built on dynamax, an open Python library. This guide runs your own copy of that code on one benchmark dataset and scores the
labels it gives. It holds no line of their code. It names their function, so you can call it from your copy.

## What you need

- **Python 3.10 with the lab's pins.** The repository's `0_setup/dyna.yml` pins python 3.10.2, dynamax 1.0.1, jax and
  jaxlib 0.6.1, and numpy 2.0.1. That file is a conda export that lists Linux-only packages, so `conda env create -f
  0_setup/dyna.yml` works as it stands on Linux. On Linux without conda (x86_64 or aarch64), on an Apple-silicon Mac or
  on 64-bit Windows, install the pins with pip:

  ```
  pip install dynamax==1.0.1 jax==0.6.1 jaxlib==0.6.1 numpy==2.0.1 optax==0.2.5 tensorflow-probability==0.25.0 scipy==1.15.3
  ```

  Each pin has a wheel on PyPI for those systems. An Intel Mac cannot install them, because jaxlib 0.6.1 has no wheel
  for it. The line pins seven packages and lets pip choose the rest, so a fresh install comes out a little newer than
  the lab's environment. Keep dynamax at 1.0.1 to match the lab. The latest release is 1.0.3.
- **Your own clone of the lab's repository** at commit `ddbaee43f2839bcab2235ca2f150ae9f4c30ab05`. It carries no licence
  file, so this benchmark copies none of it, and you get it from the lab yourself.
- **This benchmark**, with at least the small datasets. Start with `sets/checks/ar-easy-s301.mat`.

## Steps

**1. Get the code at that commit.**

```
git clone https://github.com/scsnl/branigan_EI_2026
cd branigan_EI_2026
git checkout ddbaee43f2839bcab2235ca2f150ae9f4c30ab05
```

Its own run scripts expect the authors' folders and a job scheduler, so call its fitting function directly, as below.

**2. Load a dataset.** The benchmark's `y` is already in the shape the fitting function takes: recordings x time points x
channels. From the repository's top folder:

```python
import sys
import numpy as np
from scipy.io import loadmat

sys.path.insert(0, "path/to/branigan_EI_2026/dynamax")    # the folder itself, as the lab's scripts do
import cv_tools
from dynamax.hidden_markov_model import LinearAutoregressiveHMM

d = loadmat("sets/checks/ar-easy-s301.mat", simplify_cells=True)
y = d["y"]                    # (10, 405, 11); the method gets this and nothing else
S, T, D = y.shape
```

**3. Fit one model to all the recordings.**

```python
K = 5                         # the number of states; choosing it is part of your method
model = LinearAutoregressiveHMM(K, D, num_lags=1)
params, props, lps = cv_tools.fit_model(y, model, key=0, init_method="kmeans", num_iters=100, num_inits=5)
```

The keyword values are the function's own defaults, written out. The number of states and the lags belong to the model,
not to `fit_model`. Here K is 5 to keep the example short. A complete configuration is at the end.

**4. Get one state per time point, one recording at a time, and save the grid.**

```python
labels = np.zeros((S, T), dtype=int)
for s in range(S):
    e = y[s]                  # one recording: time points x channels
    labels[s] = np.asarray(model.most_likely_states(params, e, model.compute_inputs(e)))
np.save("my_labels.npy", labels)
```

**5. Score them.**

```
python score/score.py sets/checks/ar-easy-s301.mat my_labels.npy
```

## What to watch for

- **One model for all the recordings, or one each.** `fit_model` fits one model to every recording in `y` together. In
  the lab's `fit.py` at that commit, each recording is fitted on its own. The benchmark scores all recordings as one list,
  so a state needs the same number in every recording, and one model for all of them gives you that.
- **The model class.** `fit_model` takes a `LinearAutoregressiveHMM`, a `GaussianHMM` or a `DiagonalGaussianHMM`, and
  stops on anything else.
- **Restarts and seeds.** `num_inits` is the number of random starts, and the one with the highest log likelihood is
  kept. The default is 5, and the lab's `fit.py` asks for 100. In the code, `key` seeds the random starts.
- **State numbers start at 0.** The repository's own code treats them as 0 up to K minus 1. The score ignores label
  names either way.
- **The `dynamax/` folder.** In the repository it has the same name as the installed dynamax library and no
  `__init__.py`, so `from dynamax import cv_tools` will not find it. Put the folder itself on the path, as above.
- **Python 3.10 or newer.** The code writes one type test with `|`, which older Python cannot read.

## A complete configuration

One configuration that runs end to end keeps the code's own settings: one lag, a k-means start, 100 iterations, the
best of the restarts, and JAX at its default 32-bit precision. The number of states is chosen by BIC from 1 to 8 over
all the recordings together, with 5 restarts on one CPU thread in a separate Python 3.10 environment. Only states that
fill at least 5% of the time points are counted. Under the [reporting protocol](../docs/PROTOCOL.md), each of these
choices goes in the report.
