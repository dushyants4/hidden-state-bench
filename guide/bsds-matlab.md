# Run BSDS on the benchmark, in your own MATLAB

BSDS (Bayesian switching dynamical systems) is the method from Taghia, Cai and colleagues (2018). This guide runs your
own copy of their code on one benchmark dataset and scores the labels it gives. It holds no line of their code. It names
their function, so you can call it from your copy.

## What you need

- **MATLAB.** The repository names no MATLAB release and no toolbox. In its code, the fit calls `kmeans` inside a
  `parfor` loop, so see the toolbox note below.
- **Your own clone of the lab's repository** at commit `259c5871681e050021e6494db180500ee1f2f087`. It carries no licence
  file, so this benchmark copies none of it, and you get it from the lab yourself.
- **This benchmark**, with at least the small datasets. Start with `sets/checks/ar-easy-s301.mat`.

## Steps

**1. Get the code at that commit.**

```
git clone https://github.com/scsnl/Taghia_Cai_NatureComm_2018
cd Taghia_Cai_NatureComm_2018
git checkout 259c5871681e050021e6494db180500ee1f2f087
```

Its usage notes are in `ReadMe.txt`. The `README.md` beside it holds only the title.

**2. Load a dataset and turn each recording round.** BSDS takes a cell array with one matrix per recording, channels as
rows and time points as columns. The benchmark's `y` is recordings x time points x channels, so take out each recording,
squeeze it, and transpose it. From the repository's top folder:

```matlab
load('sets/checks/ar-easy-s301.mat');      % y, states, oracle_ari and the rest
S = size(y, 1);
data = cell(1, S);
for s = 1:S
  data{s} = squeeze(y(s, :, :)).';         % 11 channels x 405 time points
end
```

Only `data` goes to the method. `states` waits for the scorer.

**3. Run the fit.**

```matlab
addpath(genpath('path/to/Taghia_Cai_NatureComm_2018'));
rng(1);                                    % the code sets no seed of its own
model = BayesianSwitchingDynamicalSystems(data, 20);
```

The second argument is the most states the fit may use. It has no default, so set it above the number of states you
expect. The repository's test script uses 20. With two arguments, every other setting keeps the code's default.

**4. Collect the labels.** The fit leaves one row of labels per recording in `model.temporal_evolution_of_states`. Stack
them into a grid of recordings x time points:

```matlab
labels = zeros(size(states));
for s = 1:S
  labels(s, :) = model.temporal_evolution_of_states{s};
end
```

**5. Score them.**

```matlab
addpath score; ari = score_ari(states, labels); share = ari / oracle_ari
```

For the Python scorer instead, write the grid with `dlmwrite('my_labels.csv', labels)`, then run
`python score/score.py sets/checks/ar-easy-s301.mat my_labels.csv`.

## What to watch for

- **Options replace every default.** If you pass the third and fourth arguments, the code reads five fields from `opt`,
  so give all five: `n_iter` 100, `n_init_iter` 10, `tol` 1e-3, `noise` 0 and `n_init_learning` 10, which are the
  code's own defaults. A comment in the file spells one of them `i_init_iter`, but the code reads `n_init_iter`. The
  third argument, the largest hidden size, defaults to the number of channels minus 1, so 10 for 11 channels.
- **Label numbers start at 1 and may have gaps.** In the code at that commit, labels run from 1 up to the second
  argument, and the numbers the fit stopped using are not renumbered. The score ignores label names, so leave them as
  they come.
- **A run you can repeat.** The starting values are random and the code sets no seed, so call `rng` before the fit. If
  a parallel pool is open, the `kmeans` calls inside `parfor` run on the pool's workers, and `rng` in your own session
  does not set their random numbers. Closing the pool is not enough, because `parfor` starts a new one by itself. To
  repeat a run, switch off automatic pool starting in the parallel settings, or run without the Parallel Computing
  Toolbox, so the loop runs in your own session, and then call `rng`. Repeating a run on a pool takes more setup, which
  MathWorks explains under "Repeat Random Numbers in parfor-Loops".
- **Toolboxes.** `kmeans` comes with the Statistics and Machine Learning Toolbox. `parfor` runs in parallel with the
  Parallel Computing Toolbox, and as an ordinary loop without it.
- **Every recording the same size.** In the code, all recordings need the same number of channels and, as MATLAB runs
  it, the same number of time points. Every benchmark dataset already meets this.
