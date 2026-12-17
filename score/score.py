"""Score a state-inference method against the ground truth.

The score is the adjusted Rand index (Hubert and Arabie, 1985): how well two ways of
labelling the same time points agree, corrected for chance. It is 1 when the two agree
exactly (whatever names the labels have) and about 0 when they agree no better than chance.
Guessing one state everywhere scores exactly 0.

The normalised ARI divides your score by the oracle ceiling: the score that exact decoding
with the true generative settings reaches on the same dataset. The ceiling ships with each
dataset.

Use it from the command line with a dataset file of this benchmark and your labels (reading
.mat files needs scipy). The ground truth (`states`) and the oracle ceiling (`oracle_ari`)
are read from the dataset file:

    python score.py sets/checks/ar-easy-s301.mat your_labels.npy

Check your setup first, with the dataset file alone:

    python score.py sets/checks/ar-easy-s301.mat --check

Ground truth in a file of its own works too (.npy, .csv, .txt, or .mat with one array), with
the oracle ceiling given by hand:

    python score.py true_states.npy your_states.npy --best 0.91

Or from Python:

    from score import adjusted_rand_index, share_of_best
    ari = adjusted_rand_index(true_states, your_states)

Labels are compared time point by time point, so both inputs must hold one whole number per
time point, in the same order. A 2-D array (recordings x time points) is read row by row.

Licence: Apache-2.0. Needs only numpy.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np


def _pairs(counts: np.ndarray) -> float:
    """Number of unordered pairs, n choose 2, summed over an array of counts."""
    counts = counts.astype(np.float64)
    return float(np.sum(counts * (counts - 1.0) / 2.0))


def adjusted_rand_index(true_labels, guessed_labels) -> float:
    """Adjusted Rand index between two labellings of the same time points."""
    a = np.asarray(true_labels).ravel()
    b = np.asarray(guessed_labels).ravel()
    if a.shape != b.shape:
        raise ValueError(f"the two labellings differ in length: {a.size} and {b.size}")
    if a.size < 2:
        raise ValueError("need at least two time points")
    _, a_idx = np.unique(a, return_inverse=True)
    _, b_idx = np.unique(b, return_inverse=True)
    n_a, n_b = a_idx.max() + 1, b_idx.max() + 1
    table = np.bincount(a_idx * n_b + b_idx, minlength=n_a * n_b).reshape(n_a, n_b)

    index = _pairs(table)
    rows = _pairs(table.sum(axis=1))
    cols = _pairs(table.sum(axis=0))
    total = a.size * (a.size - 1) / 2.0
    expected = rows * cols / total
    best = (rows + cols) / 2.0
    if best == expected:
        # Both labellings put every point in one group, or every point in its own group:
        # they agree exactly, and the index is 1 by convention.
        return 1.0
    return (index - expected) / (best - expected)


def share_of_best(ari: float, best_ari: float) -> float:
    """The normalised ARI: your score divided by the oracle ceiling of the same dataset."""
    if best_ari <= 0:
        raise ValueError("the oracle ceiling must be above 0")
    return ari / best_ari


def _mat(path: Path) -> dict:
    try:
        from scipy.io import loadmat
    except ImportError:
        sys.exit("reading .mat needs scipy: pip install scipy")
    return {k: v for k, v in loadmat(path).items() if not k.startswith("__")}


def _load(path: str, role: str) -> tuple[np.ndarray, float | None]:
    """-> (labels, oracle ceiling or None). A dataset file gives its ground truth and its ceiling."""
    p = Path(path)
    if not p.is_file():
        sys.exit(f"no such file: {path}")
    suffix = p.suffix.lower()
    if suffix == ".npy":
        return np.load(p), None
    if suffix in (".csv", ".txt"):
        return np.loadtxt(p, delimiter="," if suffix == ".csv" else None, ndmin=1), None
    if suffix == ".mat":
        arrays = _mat(p)
        if role == "key" and "states" in arrays:
            best = arrays.get("oracle_ari")
            best = float(np.asarray(best).ravel()[0]) if best is not None and np.asarray(best).size else None
            return arrays["states"], (best if best is not None and np.isfinite(best) else None)
        if role == "labels" and "labels" in arrays:
            return arrays["labels"], None
        if len(arrays) != 1:
            want = "a dataset file of this benchmark (it holds `states`)" if role == "key" else "one array, or one named `labels`"
            sys.exit(f"{path} holds {len(arrays)} variables; expected {want}")
        return next(iter(arrays.values())), None
    sys.exit(f"unknown file type: {path} (use .npy, .csv, .txt or .mat)")


def _states_used(labels: np.ndarray, floor: float = 0.05) -> tuple[int, int]:
    """-> (labels used, labels that fill at least `floor` of the time points)."""
    _, counts = np.unique(np.asarray(labels).ravel(), return_counts=True)
    return counts.size, int(np.sum(counts >= floor * counts.sum()))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Score your state labels against the ground truth.")
    ap.add_argument("true_states", help="a dataset file of this benchmark, or ground truth: one whole "
                                        "number per time point")
    ap.add_argument("your_states", nargs="?", help="your method's labels, same shape and order")
    ap.add_argument("--best", type=float, help="the oracle ceiling for this dataset (read from the "
                                               "dataset file when not given)")
    ap.add_argument("--check", action="store_true",
                    help="check your setup: score the ground truth against itself (must be 1) and a "
                         "guess of one state everywhere (must be 0)")
    args = ap.parse_args(argv)

    key, file_best = _load(args.true_states, "key")
    one_state = np.unique(np.asarray(key)).size == 1
    if args.check:
        if one_state:
            print("this dataset has one true state, so it has no oracle ceiling:")
            print("the test is how many states your method finds, not the index")
            print("your setup works" if np.asarray(key).size >= 2 else "SETUP PROBLEM: the files are not what they seem")
            return 0
        same = adjusted_rand_index(key, key)
        flat = adjusted_rand_index(key, np.zeros_like(key))
        ok = same == 1.0 and abs(flat) < 1e-12
        print(f"the ground truth against itself:    {same:.3f} (must be 1)")
        print(f"one state guessed everywhere:       {flat:.3f} (must be 0)")
        print("your setup works" if ok else "SETUP PROBLEM: the files are not what they seem")
        return 0 if ok else 1
    if args.your_states is None:
        ap.error("give your method's labels, or use --check")

    labels, _ = _load(args.your_states, "labels")
    if one_state:
        if np.asarray(key).size != np.asarray(labels).size:
            sys.exit(f"the two labellings differ in length: {np.asarray(key).size} and {np.asarray(labels).size}")
        used, big = _states_used(labels)
        print("this dataset has one true state, so the index does not apply")
        print(f"your method used {used} label(s); {big} of them fill at least 5% of the time points")
        print("one is the right answer here")
        return 0
    try:
        ari = adjusted_rand_index(key, labels)
    except ValueError as e:
        sys.exit(f"cannot score: {e}")
    best = args.best if args.best is not None else file_best
    print(f"adjusted Rand index (ARI):  {ari:.3f}")
    if best is not None:
        print(f"normalised ARI:             {share_of_best(ari, best):.3f} (oracle ceiling {best:.3f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
