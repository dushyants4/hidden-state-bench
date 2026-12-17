"""Check the scorer before you trust it. Run: python selftest.py

Every case has an answer worked out by hand from the formula, so a wrong scorer fails here.
"""

import numpy as np

from score import adjusted_rand_index, share_of_best

CASES = [
    # (name, true labels, guessed labels, expected score)
    ("identical labels", [0, 0, 1, 1, 2, 2], [0, 0, 1, 1, 2, 2], 1.0),
    ("same groups, other names", [0, 0, 1, 1, 2, 2], [5, 5, 3, 3, 9, 9], 1.0),
    ("one state guessed everywhere", [0, 0, 1, 1, 2, 2], [7, 7, 7, 7, 7, 7], 0.0),
    # Pairs within cells 1, within true groups 2, within guessed groups 1, of 6 pairs:
    # (1 - 2*1/6) / ((2 + 1)/2 - 2*1/6) = 4/7
    ("one group split in two", [0, 0, 1, 1], [0, 0, 1, 2], 4 / 7),
    # (2 - 6*3/15) / ((6 + 3)/2 - 6*3/15) = 0.8 / 3.3
    ("two groups cut in three", [0, 0, 0, 1, 1, 1], [0, 0, 1, 1, 2, 2], 0.8 / 3.3),
]


def main() -> int:
    failed = 0
    for name, truth, guess, want in CASES:
        got = adjusted_rand_index(truth, guess)
        ok = abs(got - want) < 1e-12
        failed += not ok
        print(f"{'pass' if ok else 'FAIL'}  {name}: {got:.6f} (expected {want:.6f})")

    # A 2-D array (recordings x time points) scores the same as its rows laid end to end.
    rng = np.random.default_rng(0)
    truth = rng.integers(0, 5, size=(4, 50))
    guess = np.where(rng.random((4, 50)) < 0.8, truth, rng.integers(0, 5, size=(4, 50)))
    flat = adjusted_rand_index(truth.ravel(), guess.ravel())
    ok = adjusted_rand_index(truth, guess) == flat
    failed += not ok
    print(f"{'pass' if ok else 'FAIL'}  2-D input is read row by row: {flat:.6f}")

    ok = abs(share_of_best(0.45, 0.9) - 0.5) < 1e-12
    failed += not ok
    print(f"{'pass' if ok else 'FAIL'}  normalised ARI: 0.45 of an oracle ceiling of 0.9 is 0.5")

    print("all checks passed" if not failed else f"{failed} check(s) FAILED")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
