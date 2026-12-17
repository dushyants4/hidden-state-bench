#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib==3.11.2", "numpy>=2.0", "scipy>=1.13", "fonttools==4.69.1", "pyoxipng==9.1.1"]
# ///
"""Figure 2, the data: one recording of one main-set dataset, with its ground truth set apart under it.

    uv run --script fig2_data.py REPO [--out DIR] [--set anchor-s100] [--recording 1]

Reads the dataset from the bench's own release zip (REPO/release/grid-anchor.zip, hash-checked against manifest.csv) and draws
one recording as one XY plot: time point along x (major ticks every 50, minor every 10), the 11 channels as offset traces,
tinted bands behind them for the true state at each time point, and the ground-truth strip directly under, on a pale plate
with a bold name. A dotted line at every true switch runs from the top trace to the bottom of the strip. Two dwell lengths
are bracketed and read from the data: the longest run of a long state, and a run of the short state nearest its mean dwell.
Writes fig2-data.pdf (vector) and fig2-data.png (300 dpi) into DIR (default: next to this script, in out/).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

from hsb_common import (BAND, GRAPHITE, HAIR, INK, SIZE_LABEL, SIZE_TICK, STATE, TRACK, WHITE, CM, Page, axis_x, blend,  # noqa: E402
                        open_dataset, repo_arg, runs, text_on)

W_PT = 16.0 * CM
LEFT, RIGHT = 76.0, 12.0
PITCH, AMP = 16.0, 3.8                   # points between channel baselines; points per unit of amplitude


def pick_dwells(states: np.ndarray, rec: int, short_dwell: float) -> tuple[tuple, tuple]:
    """-> (long run, short run), each (start, length, label) in recording `rec`. The short state is the label with the
    smallest mean run length over the whole dataset; the short run bracketed is the one nearest its mean dwell (at least
    3 points, so it can be seen), the one with the longest neighbours on a tie."""
    all_runs = [runs(row) for row in states]
    mean_len = {}
    for rr in all_runs:
        for _s, ln, lab in rr:
            mean_len.setdefault(lab, []).append(ln)
    short = min(mean_len, key=lambda k: np.mean(mean_len[k]))
    rr = runs(states[rec])
    long_runs = [r for r in rr if r[2] != short]
    longest = max(long_runs, key=lambda r: r[1])
    cands = []
    for i, r in enumerate(rr):
        if r[2] == short and r[1] >= 3:
            nb = (rr[i - 1][1] if i > 0 else 0) + (rr[i + 1][1] if i + 1 < len(rr) else 0)
            cands.append((abs(r[1] - short_dwell), -nb, r))
    return longest, min(cands)[2]


def draw(repo: Path, out: Path, name: str = "anchor-s100", recording: int = 1):
    arrays, _data, row = open_dataset(repo, name)
    y_all, states = arrays["y"], arrays["states"]
    rec = recording - 1
    if not 0 <= rec < y_all.shape[0]:
        raise SystemExit(f"recording {recording} is outside 1 to {y_all.shape[0]}")
    y, s = y_all[rec], states[rec].astype(int)
    T, D = y.shape
    long_dwell, short_dwell = float(row["long_dwell"]), float(row["short_dwell"])
    n_states = len(STATE)
    if len(np.unique(states)) != n_states:
        raise SystemExit(f"the figure has {n_states} state colours and the dataset has {len(np.unique(states))} states")
    (ls, ll, llab), (ss, sl, slab) = pick_dwells(states.astype(int), rec, short_dwell)

    top_key = 9.0
    traces_top = 52.0
    traces_bot = traces_top + D * PITCH
    plate_top = traces_bot
    strip_top, strip_h = plate_top + 5.0, 28.0
    plate_h = strip_h + 10.0
    brk_y = strip_top + strip_h + 9.0
    axis_y = brk_y + 17.0
    H = axis_y + 40.0
    pg = Page(W_PT, H)
    plot_l, plot_r = LEFT, W_PT - RIGHT
    x_of = lambda t: plot_l + (t / T) * (plot_r - plot_l)

    # the plate behind the ground truth, full width, so its name sits on it too
    pg.rect(0, plate_top, W_PT, plate_h, fc=BAND, z=0)
    # tinted bands for the true state, behind the traces
    for start, length, lab in runs(s):
        a = 0.62 if lab == n_states - 1 else 0.20
        pg.rect(x_of(start), traces_top, x_of(start + length) - x_of(start), traces_bot - traces_top, fc=blend(STATE[lab], a), z=1)
    # light gridlines at the major ticks
    for t in range(0, T + 1, 50):
        pg.line(x_of(t), traces_top, x_of(t), strip_top + strip_h, color=TRACK, lw=0.4, z=1.5)
    # the traces: one common amplitude scale, channel 1 at the top
    xs = [x_of(t + 0.5) for t in range(T)]
    for k in range(D):
        base = traces_top + (k + 0.5) * PITCH
        pg.poly(xs, [base - AMP * v for v in y[:, k]], color=INK, lw=0.5, z=3)
        pg.text(LEFT - 7, base, str(k + 1), size=SIZE_TICK, color=GRAPHITE, ha="right")
    pg.text(LEFT - 7, traces_top - 8, "Channel", size=SIZE_LABEL, ha="right")
    # the amplitude scale bar: 4 units, in arbitrary units
    bar_x, bar_mid = 44.0, traces_top + 3.5 * PITCH
    pg.line(bar_x, bar_mid - 2 * AMP, bar_x, bar_mid + 2 * AMP, color=INK, lw=0.7, z=6)
    for dy in (-2 * AMP, 2 * AMP):
        pg.line(bar_x - 2.2, bar_mid + dy, bar_x + 2.2, bar_mid + dy, color=INK, lw=0.7, z=6)
    pg.text(bar_x - 7, bar_mid, "4 arbitrary units", size=SIZE_TICK, color=INK, ha="center", rotation=90)

    # the ground-truth strip
    for start, length, lab in runs(s):
        pg.rect(x_of(start), strip_top, x_of(start + length) - x_of(start), strip_h, fc=STATE[lab], ec=WHITE, lw=0.25, z=2)
        if x_of(start + length) - x_of(start) >= 7.0:
            pg.text((x_of(start) + x_of(start + length)) / 2, strip_top + strip_h / 2, str(lab), size=SIZE_TICK,
                    color=text_on(STATE[lab]), ha="center", z=7)
    pg.rect(plot_l, strip_top, plot_r - plot_l, strip_h, ec=GRAPHITE, lw=0.5, z=6)
    pg.text(LEFT - 7, strip_top + strip_h / 2, "Ground truth", size=SIZE_LABEL, weight="bold", ha="right")

    # a dotted line at every true switch, from the top trace to the foot of the strip
    for start, _length, _lab in runs(s)[1:]:
        pg.dotted(x_of(start), traces_top, strip_top + strip_h, lw=0.4)

    # the two bracketed dwells, under the strip
    for start, length in ((ls, ll), (ss, sl)):
        x0, x1 = x_of(start), x_of(start + length)
        pg.line(x0, brk_y - 3.5, x0, brk_y, color=INK, lw=0.6, z=6)
        pg.line(x1, brk_y - 3.5, x1, brk_y, color=INK, lw=0.6, z=6)
        pg.line(x0, brk_y, x1, brk_y, color=INK, lw=0.6, z=6)
        pg.text((x0 + x1) / 2, brk_y + 2.0, str(length), size=SIZE_TICK, color=INK, ha="center", va="top")

    # the time axis
    axis_x(pg, x_of, list(range(0, T, 50)), list(range(0, T + 1, 10)), axis_y, "Time point", axis_y + 13.5)
    pg.text(plot_r, H - 6, f"{row['set']}, recording {recording}", size=SIZE_TICK, color=GRAPHITE, ha="right", va="bottom")

    # the key, two lines on top: the five state colours and what they are, then the line symbols
    chip = 11.0
    x = LEFT
    for lab in range(n_states - 1):
        pg.rect(x, top_key - chip / 2, chip, chip, fc=STATE[lab], ec=WHITE, lw=0.3, z=2)
        pg.text(x + chip / 2, top_key, str(lab), size=SIZE_TICK, color=text_on(STATE[lab]), ha="center")
        x += chip
    pg.rect(LEFT, top_key - chip / 2, chip * (n_states - 1), chip, ec=GRAPHITE, lw=0.4, z=6)
    x += 4.0
    pg.text(x, top_key, f"long states, mean dwell {long_dwell:g}", size=SIZE_TICK)
    x += pg.width_of(f"long states, mean dwell {long_dwell:g}") + 14.0
    pg.rect(x, top_key - chip / 2, chip, chip, fc=STATE[-1], ec=GRAPHITE, lw=0.4, z=2)
    pg.text(x + chip / 2, top_key, str(n_states - 1), size=SIZE_TICK, color=text_on(STATE[-1]), ha="center")
    pg.text(x + chip + 4.0, top_key, f"short state, mean dwell {short_dwell:g}", size=SIZE_TICK)
    key_end = x + chip + 4.0 + pg.width_of(f"short state, mean dwell {short_dwell:g}")
    y2 = top_key + 17.0
    x = LEFT
    pg.dotted(x + 1.0, y2 - 4.5, y2 + 4.5)
    pg.text(x + 7.0, y2, "a true switch", size=SIZE_TICK)
    x += 7.0 + pg.width_of("a true switch") + 14.0
    pg.line(x, y2 + 3.0, x, y2 - 1.5, color=INK, lw=0.6)
    pg.line(x + 14.0, y2 + 3.0, x + 14.0, y2 - 1.5, color=INK, lw=0.6)
    pg.line(x, y2 + 3.0, x + 14.0, y2 + 3.0, color=INK, lw=0.6)
    pg.text(x + 19.0, y2, "dwell, in time points", size=SIZE_TICK)
    x += 19.0 + pg.width_of("dwell, in time points") + 14.0
    for i in range(n_states):
        pg.rect(x + i * 4.0, y2 - 3.5, 4.0, 7.0, fc=blend(STATE[i], 0.62 if i == n_states - 1 else 0.20), z=2)
    pg.rect(x, y2 - 3.5, 4.0 * n_states, 7.0, ec=TRACK, lw=0.3, z=3)
    pg.text(x + 4.0 * n_states + 5.0, y2, "tint: the true state", size=SIZE_TICK)
    key2_end = x + 4.0 * n_states + 5.0 + pg.width_of("tint: the true state")
    if max(key_end, key2_end) > plot_r + RIGHT - 6:
        raise SystemExit(f"the key is {max(key_end, key2_end):.0f} pt wide and the page {W_PT:.0f}")

    pg.check_text()
    pdf, png = pg.save(out / "fig2-data", f"Figure 2. One recording of {row['set']} with its ground truth", 1890)
    print(pdf, png)
    print(f"bracketed: long state {llab}: {ll} time points at {ls}; short state {slab}: {sl} time points at {ss}")
    print("words:", ", ".join(w for w in pg.words() if not w.isdigit()))
    return pdf, png


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "out")
    ap.add_argument("--set", default="anchor-s100", dest="name")
    ap.add_argument("--recording", type=int, default=1, help="counts from 1")
    a = ap.parse_args()
    draw(repo_arg([a.repo]), a.out, a.name, a.recording)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
