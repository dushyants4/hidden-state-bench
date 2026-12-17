# Reporting protocol

A score on this benchmark is comparable with another only when both were produced and reported the same way. This page
sets out the seven rules, the statistics they call for, the one-sentence results line, and the results file. The
README gives the rules in short; this page is the full statement.

The protocol is a reporting standard. Results are not verified by the maintainer, and no ranking is kept.

## The seven rules

**1. Name the version and the data.** Give the benchmark version and the SHA-256 of the main set's archive. For
version 1.0.0, `grid-anchor.zip` has SHA-256 `4d58b2a99dc083a3ae994861ba8c9caa21aaa3b7ddae55ef8c8b9b4e76572581`. For
other settings, name each archive.

**2. The method sees `y` only.** No other field of a dataset file (`states`, `oracle_states`, `oracle_ari`, `settings`
or `info`) and no manifest column other than the shape may be used in fitting, model selection, initialisation,
stopping or post-processing. The one exception is the number of states: a method may be given the true count, if the
report declares it (rule 3). This is the integrity rule, drawn as the dashed line in Figure 4 of the README.

**3. State how the number of states was set.** Either fixed at the true count (5, or 1 on the one-state datasets), or
chosen by a named criterion computed from `y` alone, such as an information criterion or held-out likelihood. It is
never chosen by agreement with the ground truth. Report which, and with a selected number, report the number chosen on
each dataset.

**4. Headline the main set.** For each of the main set's 20 datasets, compute the normalised ARI: the method's ARI
divided by that dataset's `oracle_ari`. Report the mean of these 20 values, their standard deviation (with n − 1 in
the denominator), their minimum and maximum, and n. The dataset is the unit of replication: recordings within a
dataset are pooled before scoring and are not treated as replicates. A bootstrap interval over datasets may be added;
if so, state the number of resamples and the interval type.

**5. Name the settings run.** Report either all 24 settings or a subset fixed before any score was seen, and say
which. Report each setting the same way as the main set. On the one-state datasets, report the number of states found
on each dataset (the number of distinct labels), with their mean and range. `score/score.py` also prints how many
labels cover at least 5% of time points, which may be reported beside it.

**6. Report stochastic methods in full.** Give the number of restarts and the seeds used. Choose the reported fit on
each dataset by the model's own criterion, such as the highest likelihood or evidence bound, never by its score
against the ground truth. Report the number of runs that failed or did not converge.

**7. Report the environment.** Give the software and the versions of every package that affects the result, the run
time per dataset, and the hardware class (for example, "an 8-thread laptop CPU").

## Notes on the statistics

- **Paired comparisons.** Two methods run on the same datasets are paired by dataset; a comparison between them should
  use the per-dataset differences. Datasets with the same seed in different settings are also related
  ([DATASHEET.md](../DATASHEET.md), Section 2), so a comparison across settings is paired by seed.
- **The mean of ratios.** The headline is the mean of per-dataset normalised ARIs, not the mean ARI divided by the
  mean oracle ceiling.
- **Values above 1.** A normalised ARI above 1 is possible: the oracle's Viterbi path is the most probable path, which
  need not have the highest ARI. Report such values as they are; do not cap them.
- **Clipped settings.** Their oracle ceiling is approximate (`oracle_exact` is 0). Report them like the others, and
  mark them as clipped in any table.

## The results line

A paper can report a headline result in one sentence:

> On Hidden State Bench 1.0.0 (main set, n = 20 datasets), METHOD reached a normalised ARI of M (SD S; range A to B),
> with the number of states fixed at 5 [or: selected by CRITERION]; no ground-truth field was used. Code: URL.

Replace the capitals with the method's name, the four statistics from rule 4 (three decimal places), the criterion if
the number was selected, and a link to the code that produced the labels.

## The results file

Per-dataset results go in a CSV file with the columns of `results-template.csv`, one row per dataset and method:

| Column | Meaning |
|---|---|
| `version` | the benchmark version, for example `1.0.0` |
| `setting` | the setting, for example `anchor`, or the collection, `fa-sets` or `checks` |
| `dataset` | the dataset's name, for example `anchor-s100` |
| `method` | a short name for the method and its configuration |
| `ari` | the method's ARI against `states` on this dataset |
| `oracle_ari` | the dataset's oracle ceiling, copied from the file; empty for one-state datasets |
| `share` | the normalised ARI, `ari / oracle_ari`; empty for one-state datasets |
| `states_found` | the number of distinct labels the method used on this dataset |
| `seconds` | the run time for fitting and labelling this dataset, in seconds |
| `seed` | the method's seed for the reported fit; empty for a deterministic method. This is not the dataset's seed |

`score/summarise.py` reads a folder of such files and prints one row per method and setting, with the statistics of
rule 4: n, the mean, the SD (with n − 1), the minimum and the maximum, the dataset being the unit.

```bash
python score/summarise.py results/            # Markdown
python score/summarise.py results/ --latex    # LaTeX (booktabs)
```

For the reference baselines, `python score/summarise.py baselines/results/` prints:

```text
| Method | Setting | n | Normalised ARI, mean | SD | Min | Max |
|---|---|---:|---:|---:|---:|---:|
| gmm | anchor | 20 | 0.092 | 0.034 | 0.044 | 0.181 |
| kmeans | anchor | 20 | 0.079 | 0.029 | 0.039 | 0.152 |
| one-state | anchor | 20 | 0.000 | 0.000 | 0.000 | 0.000 |
| oracle | anchor | 20 | 1.000 | 0.000 | 1.000 | 1.000 |
```

## A worked example

The reference baselines in `baselines/` follow the whole protocol on the main set.

1. **Data.** Download `grid-anchor.zip` from the release, check it against the release's `SHA256SUMS`, and extract it
   at the repository's top folder ([DATASETS.md](DATASETS.md)).
2. **Labels and scores.** Each method sees `y` and the number of states; `states` and `oracle_ari` are read only after
   its labels exist. One results file is written per method.

   ```bash
   python -m pip install -r baselines/requirements.txt
   python baselines/run_baselines.py sets/grid/anchor/*.mat --states 5 --out results/
   ```

3. **Summary.** `python score/summarise.py results/` prints the table above.
4. **Results line.** On Hidden State Bench 1.0.0 (main set, n = 20 datasets), k-means reached a normalised ARI of
   0.079 (SD 0.029; range 0.039 to 0.152), with the number of states fixed at 5; no ground-truth field was used. Code:
   `baselines/run_baselines.py`.
5. **Rules 6 and 7.** k-means kept the lowest-inertia fit of 10 initialisations, and the Gaussian mixture the
   highest-likelihood fit of 5, both with `random_state` 0. Every fit used all 5 states, and a repeat run of two
   datasets gave identical scores. The run used Python 3.13.15, numpy 2.5.5, scipy 1.18.1 and scikit-learn 1.10.0 on
   Linux x86_64, with an 8-thread laptop CPU (11th-generation Intel Core i5). All four methods on the 20 datasets took
   4 min 17 s; the `seconds` column gives each dataset's time.

The results files of this run are in `baselines/results/`.

## Reporting a result here

A result can be reported through the result-report issue form. A report is the submitter's own statement: it is not
verified, and it is not a ranking. Reports that follow this protocol can be compared with each other; the maintainer
does not compare them.
