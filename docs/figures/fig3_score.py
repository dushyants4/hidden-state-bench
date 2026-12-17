#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib==3.11.2", "numpy>=2.0", "scipy>=1.13", "scikit-learn>=1.5", "fonttools==4.69.1", "pyoxipng==9.1.1"]
# ///
"""Figure 3, how the score works: one dataset, four labellings, and the number each one gets.

    uv run --script fig3_score.py REPO [--out DIR] [--set anchor-s100] [--recording 1] [--no-baseline]

Rows, top to bottom: the oracle (the labels exact decoding with the true settings gives, stored in the dataset file), the ground
truth (set apart on a pale plate, in the middle), one reference baseline, and the one-state guess. The baseline is the
repository's own k-means (baselines/run_baselines.py, scikit-learn, seed 0, the true number of states); if that file or
scikit-learn is missing, a numpy k-means with the same recipe is used and the footnote says so. The row's score is checked
against baselines/results/kmeans.csv when that file holds this dataset. A bar under each strip is hatched where
that row's label, matched to the ground truth for drawing, differs from it.

The numbers on the right are never typed: each row's labels are written to a file and score/score.py is RUN on the dataset file and
that labels file, and its printed score and normalised ARI are what the figure prints. The strips show one recording;
the scores are over all of the dataset's recordings, as the scorer reads them. --no-baseline draws three rows (the oracle and the
one-state guess have scores that hold by definition, 1 and 0).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

from hsb_common import (BAND, GRAPHITE, INK, SIZE_LABEL, SIZE_TICK, STATE, TRACK, WHITE, CM, Page, axis_x,  # noqa: E402
                        match_labels, open_dataset, repo_arg, runs, text_on)

W_PT = 16.0 * CM
LEFT, RIGHT_COLS = 86.0, 104.0            # row names; the two number columns
SLOT_H = 5.0


def kmeans(x: np.ndarray, k: int, seed: int = 0, starts: int = 10, iters: int = 100) -> np.ndarray:
    """Plain k-means (k-means++ starts, Lloyd's steps); the start with the lowest inertia is kept. Numpy only."""
    rng = np.random.default_rng(seed)
    best_lab, best_in = None, np.inf
    for _ in range(starts):
        idx = [int(rng.integers(len(x)))]
        d2 = ((x - x[idx[0]]) ** 2).sum(1)
        for _j in range(1, k):
            i = int(rng.choice(len(x), p=d2 / d2.sum()))
            idx.append(i)
            d2 = np.minimum(d2, ((x - x[i]) ** 2).sum(1))
        c = x[idx].copy()
        for _it in range(iters):
            d = ((x[:, None, :] - c[None, :, :]) ** 2).sum(2)
            lab = d.argmin(1)
            new = np.array([x[lab == j].mean(0) if np.any(lab == j) else c[j] for j in range(k)])
            if np.allclose(new, c):
                break
            c = new
        inertia = float(d[np.arange(len(x)), lab].sum())
        if inertia < best_in:
            best_in, best_lab = inertia, lab
    return best_lab


def repo_kmeans(repo: Path, y: np.ndarray, k: int):
    """The repository's own k-means labels (baselines/run_baselines.py, fit_labels), or None if it cannot be run here."""
    path = repo / "baselines" / "run_baselines.py"
    if not path.is_file():
        return None
    try:
        import sklearn  # noqa: F401
        import importlib.util
        spec = importlib.util.spec_from_file_location("hsb_run_baselines", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return np.asarray(mod.fit_labels("kmeans", y.astype(np.float64), k, 0))
    except Exception as exc:
        print(f"note: the repository's k-means could not be run ({exc}); drawing the numpy k-means instead", file=sys.stderr)
        return None


def run_scorer(repo: Path, dataset_file: Path, labels: np.ndarray, work: Path, tag: str) -> tuple[str, str]:
    """Run score/score.py on the dataset file and these labels; -> (score, share) exactly as it prints them."""
    lab_file = work / f"{tag}.npy"
    np.save(lab_file, labels.astype(np.int64))
    out = subprocess.run([sys.executable, "-I", str(repo / "score" / "score.py"), str(dataset_file), str(lab_file)],
                         capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"score.py failed on {tag}:\n{out.stdout}{out.stderr}")
    a = re.search(r"(?:adjusted Rand index \(ARI\)|score \(adjusted Rand index\)):\s*(-?\d+\.\d+)", out.stdout)
    b = re.search(r"(?:normalised ARI|share of the best possible):\s*(-?\d+\.\d+)", out.stdout)
    if not a or not b:
        raise SystemExit(f"could not read score.py's output for {tag}:\n{out.stdout}")
    return a.group(1), b.group(1)


def draw(repo: Path, out: Path, name: str = "anchor-s100", recording: int = 1, baseline: bool = True,
         baseline_labels: Path | None = None, baseline_name: str | None = None):
    arrays, data, row = open_dataset(repo, name)
    y_all, truth_all, oracle_all = arrays["y"], arrays["states"].astype(int), arrays["oracle_states"].astype(int)
    stored_oracle = float(np.asarray(arrays["oracle_ari"]).ravel()[0])
    rec = recording - 1
    if not 0 <= rec < y_all.shape[0]:
        raise SystemExit(f"recording {recording} is outside 1 to {y_all.shape[0]}")
    S, T, D = y_all.shape
    n_states = len(np.unique(truth_all))

    rows = [("oracle", "Oracle", oracle_all)]
    from_repo = False
    if baseline:
        if baseline_labels is not None:
            lab = np.load(baseline_labels).astype(int)
            if lab.shape != (S, T):
                raise SystemExit(f"{baseline_labels} holds labels of shape {lab.shape}; {name} needs {(S, T)}")
            rows.append(("base", baseline_name or baseline_labels.stem, lab))
        else:
            lab = repo_kmeans(repo, y_all, n_states)
            from_repo = lab is not None
            if lab is None:
                lab = kmeans(y_all.reshape(S * T, D), n_states).reshape(S, T)
            rows.append(("base", "k-means, k = 5", lab))
    rows.append(("one", "One state", np.zeros_like(truth_all)))

    scores = {}
    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        ds = work / f"{name}.mat"
        ds.write_bytes(data)
        scores["truth"] = run_scorer(repo, ds, truth_all, work, "truth")
        for key, _n, lab in rows:
            scores[key] = run_scorer(repo, ds, lab, work, key)
    best_printed = scores["oracle"][0]
    if abs(float(scores["oracle"][0]) - stored_oracle) > 5e-4 or abs(float(scores["oracle"][1]) - 1.0) > 5e-4:
        raise SystemExit(f"the oracle row scores {scores['oracle']}, but the file stores oracle_ari {stored_oracle:.4f}")
    if scores["one"] != ("0.000", "0.000"):
        raise SystemExit(f"the one-state guess must score 0, and score.py printed {scores['one']}")

    if baseline and baseline_labels is None and from_repo:
        table = repo / "baselines" / "results" / "kmeans.csv"
        if table.is_file():
            import csv
            hit = [r for r in csv.DictReader(open(table, newline="")) if r["dataset"] == name]
            if hit:
                if f"{float(hit[0]['ari']):.3f}" != scores["base"][0] or f"{float(hit[0]['share']):.3f}" != scores["base"][1]:
                    raise SystemExit(f"the k-means row scores {scores['base']}; baselines/results/kmeans.csv says "
                                     f"{hit[0]['ari']} and {hit[0]['share']}")
                print(f"k-means row matches baselines/results/kmeans.csv ({hit[0]['ari']}, {hit[0]['share']})")

    # ---- layout, in points from the top
    key_y = 9.0
    head_y = 31.0
    y = 44.0
    layout: dict[str, tuple[float, float]] = {}                      # key -> (strip top, height)
    order = [r[0] for r in rows]
    top_rows = [k for k in order if k == "oracle"]
    bottom_rows = [k for k in order if k != "oracle"]
    for k in top_rows:
        layout[k] = (y, 20.0)
        y += 20.0 + SLOT_H + 1.5 + 8.0
    plate_top = y - 4.0
    layout["truth"] = (y + 1.0, 28.0)
    y += 28.0 + 2.0 + 10.0
    plate_h = y - plate_top - 6.0
    for k in bottom_rows:
        layout[k] = (y, 20.0)
        y += 20.0 + SLOT_H + 1.5 + 8.0
    strips_bottom = y - 8.0
    axis_y = strips_bottom + 5.0
    foot_y = axis_y + 38.0
    k_note = ("k-means: the repository's untuned baseline (baselines/run_baselines.py), given the true number of states." if from_repo
              else "k-means: untuned, given the true number of states (a numpy version of the repository's baseline).")
    notes = ["Strips show recording %d of %s; the scores are over all %d recordings, as score/score.py prints them." % (recording, row["set"], S),
             "Other rows are matched to the ground truth's colours for drawing only; the score does not need it.",
             "Normalised ARI = ARI / %s, the oracle ceiling of this dataset." % best_printed]
    if baseline:
        notes.append(k_note if baseline_labels is None else "%s: labels from a file given to the script." % rows[1][1])
    H = foot_y + 12.0 * len(notes) + 8.0
    pg = Page(W_PT, H)
    plot_l, plot_r = LEFT, W_PT - RIGHT_COLS
    x_of = lambda t: plot_l + (t / T) * (plot_r - plot_l)
    col_a, col_b = W_PT - 52.0, W_PT - 8.0                           # right edges of the two number columns

    pg.rect(0, plate_top, W_PT, plate_h, fc=BAND, z=0)
    for t in range(0, T + 1, 50):
        pg.line(x_of(t), layout[order[0]][0], x_of(t), strips_bottom, color=TRACK, lw=0.4, z=0.8)

    s0 = truth_all[rec]
    matches = {k: match_labels(truth_all, lab) for k, _n, lab in rows}
    label_of = {k: lab[rec] for k, _n, lab in rows}

    def strip(key: str, labels, mapping):
        top, h = layout[key]
        differ = []
        for start, length, lab in runs(labels):
            i = lab if mapping is None else mapping.get(lab)
            if i is None:
                pg.rect(x_of(start), top, x_of(start + length) - x_of(start), h, fc=WHITE, ec=GRAPHITE, lw=0.0, hatch="////", z=2)
            else:
                pg.rect(x_of(start), top, x_of(start + length) - x_of(start), h, fc=STATE[i], ec=WHITE, lw=0.25, z=2)
        pg.rect(plot_l, top, plot_r - plot_l, h, ec=GRAPHITE, lw=0.5, z=6)
        return differ

    strip("truth", s0, None)
    for key, name, lab in rows:
        strip(key, lab[rec], matches[key])
        top, h = layout[key]
        slot = top + h + 1.5
        pg.rect(plot_l, slot, plot_r - plot_l, SLOT_H, ec=TRACK, lw=0.3, z=2.4)
        mapped = [matches[key].get(l) for l in lab[rec]]
        flags = [m != t for m, t in zip(mapped, s0)]
        for start, length, flag in runs([int(f) for f in flags]):
            if flag:
                pg.rect(x_of(start), slot, x_of(start + length) - x_of(start), SLOT_H, fc=WHITE, ec=GRAPHITE, lw=0.4, hatch="//////", z=3)

    # dotted line at every true switch, from the first strip to the last
    for start, _l, _lab in runs(s0)[1:]:
        pg.dotted(x_of(start), layout[order[0]][0], strips_bottom, lw=0.4)

    # row names, and the numbers the scorer printed
    names = {"truth": "Ground truth", **{k: n for k, n, _l in rows}}
    for key in ["oracle", "truth"] + [k for k in order if k != "oracle"]:
        top, h = layout[key]
        yc = top + h / 2
        pg.text(LEFT - 7, yc, names[key], size=SIZE_LABEL, weight="bold" if key == "truth" else "normal", ha="right")
        a, b = scores[key]
        pg.text(col_a, yc, a, size=SIZE_LABEL, mono=True, ha="right")
        pg.text(col_b, yc, "reference" if key == "truth" else b, size=SIZE_LABEL if key != "truth" else SIZE_TICK, mono=key != "truth",
                color=INK if key != "truth" else GRAPHITE, ha="right")
    pg.text(col_a, head_y, "ARI", size=SIZE_TICK, color=GRAPHITE, ha="right")
    pg.text(col_b, head_y - 5.0, "normalised", size=SIZE_TICK, color=GRAPHITE, ha="right")
    pg.text(col_b, head_y + 4.0, "ARI", size=SIZE_TICK, color=GRAPHITE, ha="right")

    axis_x(pg, x_of, list(range(0, T, 50)), list(range(0, T + 1, 10)), axis_y, "Time point", axis_y + 13.5)
    for i, line in enumerate(notes):
        pg.text(8.0, foot_y + 12.0 * i, line, size=SIZE_TICK, color=GRAPHITE, va="top")

    # the key
    chip, x = 11.0, LEFT
    for i in range(n_states):
        pg.rect(x + i * chip, key_y - chip / 2, chip, chip, fc=STATE[i], ec=WHITE, lw=0.3, z=2)
        pg.text(x + i * chip + chip / 2, key_y, str(i), size=SIZE_TICK, color=text_on(STATE[i]), ha="center")
    pg.rect(x, key_y - chip / 2, chip * n_states, chip, ec=GRAPHITE, lw=0.4, z=6)
    x += chip * n_states + 4.0
    pg.text(x, key_y, "state", size=SIZE_TICK)
    x += pg.width_of("state") + 14.0
    pg.dotted(x + 1.0, key_y - 4.5, key_y + 4.5)
    pg.text(x + 7.0, key_y, "a true switch", size=SIZE_TICK)
    x += 7.0 + pg.width_of("a true switch") + 14.0
    pg.rect(x, key_y - 2.5, 14.0, 5.0, fc=WHITE, ec=GRAPHITE, lw=0.4, hatch="//////")
    pg.text(x + 18.0, key_y, "differs from the ground truth", size=SIZE_TICK)
    end = x + 18.0 + pg.width_of("differs from the ground truth")
    if end > W_PT - 8.0:
        raise SystemExit(f"the key is {end:.0f} pt wide and the page {W_PT:.0f}")

    pg.check_text()
    pdf, png = pg.save(out / "fig3-score", f"Figure 3. How the score works, on {row['set']}", 1890)
    print(pdf, png)
    for k in ["oracle", "truth"] + [k for k in order if k != "oracle"]:
        print(f"  {names[k]:16s} ARI {scores[k][0]}   normalised {scores[k][1]}")
    print(f"stored oracle_ari {stored_oracle:.6f}")
    print("words:", ", ".join(w for w in pg.words() if not w.replace('.', '').isdigit()))
    return pdf, png


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "out")
    ap.add_argument("--set", default="anchor-s100", dest="name")
    ap.add_argument("--recording", type=int, default=1, help="counts from 1")
    ap.add_argument("--no-baseline", action="store_true")
    ap.add_argument("--baseline-labels", type=Path, help="a .npy of labels (recordings x time points) to draw in place of the built-in k-means")
    ap.add_argument("--baseline-name", help="the row's name for --baseline-labels")
    a = ap.parse_args()
    draw(repo_arg([a.repo]), a.out, a.name, a.recording, not a.no_baseline, a.baseline_labels, a.baseline_name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
