"""Reference baselines for the main set: untuned, for scale only, not a ranking.

Each method sees the recordings `y` and the number of states, given as the true count
(--states). No other field of a dataset file is read before the labels are made. The
labels are then scored against `states` with the bench's scorer, pooled over all
recordings of a dataset, and divided by the dataset's oracle ceiling (`oracle_ari`).

Methods:
  one-state  one label everywhere (ARI 0 by definition)
  kmeans     k-means on the time points as feature vectors, no temporal model
             (scikit-learn KMeans, n_init=10, the fit with the lowest inertia)
  gmm        a Gaussian mixture on the same feature vectors, full covariances
             (scikit-learn GaussianMixture, n_init=5, the fit with the highest likelihood)
  oracle     the dataset's own `oracle_states`: the ceiling, shown for reference

Unzip the main set at the repository root first (unzip release/grid-anchor.zip), then:

    python baselines/run_baselines.py sets/grid/anchor/*.mat --states 5 --out results/

One results file per method is written in the form of results-template.csv.
Summarise them with: python score/summarise.py results/

Licence: Apache-2.0. Needs numpy and scipy; kmeans and gmm also need scikit-learn
(see baselines/requirements.txt).
"""

from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "score"))
from score import adjusted_rand_index, share_of_best  # noqa: E402

VERSION = "1.0.0"
METHODS = ("one-state", "kmeans", "gmm", "oracle")


def fit_labels(method: str, y: np.ndarray, k: int, seed: int) -> np.ndarray:
    """Labels of shape (recordings, time points) from y alone."""
    s, t, d = y.shape
    x = y.reshape(s * t, d)
    if method == "one-state":
        return np.zeros((s, t), dtype=int)
    if method == "kmeans":
        from sklearn.cluster import KMeans
        return KMeans(n_clusters=k, n_init=10, random_state=seed).fit_predict(x).reshape(s, t)
    if method == "gmm":
        from sklearn.mixture import GaussianMixture
        gm = GaussianMixture(n_components=k, covariance_type="full", n_init=5, random_state=seed)
        return gm.fit(x).predict(x).reshape(s, t)
    raise ValueError(method)


def setting_of(path: Path) -> str:
    return path.parent.name


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("datasets", nargs="+", type=Path, help="dataset .mat files")
    p.add_argument("--states", type=int, required=True,
                   help="number of states, given as the true count (declare it when reporting)")
    p.add_argument("--methods", default=",".join(METHODS),
                   help=f"comma-separated, from {', '.join(METHODS)}")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", type=Path, default=Path("results"))
    a = p.parse_args(argv)
    methods = [m.strip() for m in a.methods.split(",") if m.strip()]
    bad = [m for m in methods if m not in METHODS]
    if bad:
        raise SystemExit(f"unknown method(s): {', '.join(bad)}")
    a.out.mkdir(parents=True, exist_ok=True)
    writers = {}
    for m in methods:
        fh = (a.out / f"{m}.csv").open("w", newline="")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["version", "setting", "dataset", "method", "ari", "oracle_ari", "share",
                    "states_found", "seconds", "seed"])
        writers[m] = (fh, w)
    for path in sorted(a.datasets):
        y = loadmat(path, variable_names=["y"])["y"].astype(np.float64)
        for m in methods:
            t0 = time.perf_counter()
            if m == "oracle":
                labels = loadmat(path, variable_names=["oracle_states"])["oracle_states"]
            else:
                labels = fit_labels(m, y, a.states, a.seed)
            seconds = time.perf_counter() - t0
            # Scoring happens after the labels exist: only now are the truth fields read.
            truth = loadmat(path, variable_names=["states", "oracle_ari"])
            ari = adjusted_rand_index(truth["states"], labels)
            best = float(np.asarray(truth["oracle_ari"]).ravel()[0])
            share = share_of_best(ari, best)
            found = len(np.unique(labels))
            seed = "" if m in ("one-state", "oracle") else a.seed
            writers[m][1].writerow([VERSION, setting_of(path), path.stem, m, f"{ari:.6f}",
                                    f"{best:.6f}", f"{share:.6f}", found, f"{seconds:.2f}", seed])
        print(f"done {path.stem}", file=sys.stderr)
    for fh, _ in writers.values():
        fh.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
