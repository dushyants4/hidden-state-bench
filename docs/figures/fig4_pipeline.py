#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib==3.11.2", "numpy>=2.0", "scipy>=1.13", "fonttools==4.69.1", "pyoxipng==9.1.1"]
# ///
"""Figure 4, how it works: what is in a dataset file, what the method is given, and what the scorer reads.

    uv run --script fig4_pipeline.py REPO [--out DIR] [--set anchor-s100]

The names are the ones inside every dataset file (y, states, oracle_states, oracle_ari, info, settings) and the scorer's own
path. The traces in the y cell are the first channels-by-time of a real recording of the chosen dataset; nothing else in the
picture is data. One heavy line crosses the page: the method sees y only. The only thing that crosses it is the method's labels,
on their way to the scorer. Everything is ink and graphite: the five state colours mean states, and no state is drawn here.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

from hsb_common import (BAND, GRAPHITE, INK, SIZE_LABEL, SIZE_TICK, TRACK, WHITE, CM, Page,  # noqa: E402
                        open_dataset, repo_arg)

W_PT = 16.0 * CM
H_PT = 242.0
BARRIER_Y = 118.0
FIELDS = [("states", "the true state at each time point"),
          ("oracle_states", "the labels behind the oracle ceiling"),
          ("oracle_ari", "the oracle ceiling"),
          ("info", "name and settings in words"),
          ("settings", "the true settings it was made with")]


def arrow_right(pg: Page, x0: float, x1: float, y: float, lw: float = 0.9):
    pg.line(x0, y, x1 - 4.0, y, color=INK, lw=lw, z=7)
    pg.ax.add_patch(Polygon([(x1, y), (x1 - 5.5, y - 2.5), (x1 - 5.5, y + 2.5)], closed=True, fc=INK, ec=INK, lw=0, zorder=7))


def arrow_down(pg: Page, x: float, y0: float, y1: float, lw: float = 0.9):
    pg.line(x, y0, x, y1 - 4.0, color=INK, lw=lw, z=7)
    pg.ax.add_patch(Polygon([(x, y1), (x - 2.5, y1 - 5.5), (x + 2.5, y1 - 5.5)], closed=True, fc=INK, ec=INK, lw=0, zorder=7))


def draw(repo: Path, out: Path, name: str = "anchor-s100"):
    arrays, _data, row = open_dataset(repo, name)
    y = np.asarray(arrays["y"], dtype=float)[0]                          # recording 1: time points x channels
    pg = Page(W_PT, H_PT)

    box_l, box_r, box_t, box_b = 8.0, 236.0, 14.0, 230.0
    name_x, desc_x = 16.0, 88.0
    right_l, right_r = 258.0, W_PT - 8.5

    # ---- the dataset file, straddling the barrier
    pg.rect(box_l, box_t, box_r - box_l, box_b - box_t, fc=WHITE, ec=GRAPHITE, lw=0.7, z=1)
    pg.text(name_x, 26.0, "A dataset file", size=SIZE_LABEL, weight="bold")

    # y: the real traces of one recording, 11 channels offset one above another
    cell_l, cell_r, cell_t, cell_b = name_x, box_r - 8.0, 37.0, 97.0
    pg.rect(cell_l, cell_t, cell_r - cell_l, cell_b - cell_t, fc=WHITE, ec=TRACK, lw=0.5, z=2)
    t0, n = 34, 100
    seg = y[t0:t0 + n]
    seg = (seg - seg.mean(0)) / (seg.std(0) + 1e-9)
    pitch = (cell_b - cell_t - 6.0) / (seg.shape[1] - 1)
    xs = np.linspace(cell_l + 3.0, cell_r - 3.0, n)
    for c in range(seg.shape[1]):
        yc = cell_t + 3.0 + c * pitch
        pg.poly(xs, yc + np.clip(seg[:, c], -2.0, 2.0) * 1.25, color=GRAPHITE, lw=0.4, z=3)
    pg.text(name_x, 107.0, "y", size=SIZE_TICK, mono=True, weight="bold")
    pg.text(desc_x, 107.0, "recordings × time points × channels", size=SIZE_TICK, color=GRAPHITE, style="italic")

    pg.text(name_x, 129.0, "withheld from the method", size=SIZE_TICK, color=GRAPHITE, style="italic")
    rows_y = [144.0 + 17.0 * i for i in range(len(FIELDS))]
    for (field, desc), yc in zip(FIELDS, rows_y):
        pg.text(name_x, yc, field, size=SIZE_TICK, mono=True, weight="bold" if field in ("states", "oracle_ari") else "normal")
        pg.text(desc_x, yc, desc, size=SIZE_TICK, color=GRAPHITE, style="italic")
        if desc_x + pg.width_of(desc, style="italic") > box_r - 4.0:
            raise SystemExit(f"{desc!r} does not fit in the dataset box")

    # ---- the method: sees y, returns labels
    m_l, m_r, m_t, m_b = right_l, right_l + 82.0, 40.0, 92.0
    pg.rect(m_l, m_t, m_r - m_l, m_b - m_t, fc=WHITE, ec=GRAPHITE, lw=0.7, z=2)
    pg.ax.patches[-1].set_linestyle((0, (3.0, 2.2)))
    pg.text((m_l + m_r) / 2, 61.0, "Your method", size=SIZE_LABEL, weight="bold", ha="center")
    pg.text((m_l + m_r) / 2, 74.0, "any language", size=SIZE_TICK, color=GRAPHITE, style="italic", ha="center")
    arrow_right(pg, box_r, m_l, 67.0)

    cells, cw = 12, 7.0
    s_r = right_r
    s_l = s_r - cells * cw
    for i in range(cells):
        pg.rect(s_l + i * cw, 61.0, cw, 12.0, fc=BAND, ec=GRAPHITE, lw=0.4, z=3)
    arrow_right(pg, m_r, s_l, 67.0)
    pg.text(s_l, 51.0, "labels", size=SIZE_TICK, mono=True, weight="bold")
    pg.text(s_r, 83.0, "one whole number", size=SIZE_TICK, color=GRAPHITE, style="italic", ha="right")
    pg.text(s_r, 93.0, "per time point", size=SIZE_TICK, color=GRAPHITE, style="italic", ha="right")

    # ---- the scorer
    sc_l, sc_t = right_l, 134.0
    pg.rect(sc_l, sc_t, right_r - sc_l, box_b - sc_t, fc=WHITE, ec=GRAPHITE, lw=0.7, z=2)
    pg.text(sc_l + 10.0, 148.0, "score/score.py", size=SIZE_LABEL, mono=True, weight="bold")
    pg.text(sc_l + 10.0, 163.0, "compares labels with states", size=SIZE_TICK, color=GRAPHITE, style="italic")
    pg.line(sc_l + 10.0, 173.0, right_r - 10.0, 173.0, color=TRACK, lw=0.5, z=3)
    col = sc_l + 10.0 + 78.0
    pg.text(sc_l + 10.0, 187.0, "ARI", size=SIZE_LABEL, weight="bold")
    pg.text(col, 187.0, "adjusted Rand index", size=SIZE_TICK, color=GRAPHITE, style="italic")
    pg.text(sc_l + 10.0, 207.0, "normalised ARI", size=SIZE_LABEL, weight="bold")
    pg.text(col, 207.0, "= ARI \u00f7", size=SIZE_TICK, color=GRAPHITE, style="italic")
    xo = col + pg.width_of("= ARI \u00f7", style="italic") + 3.2
    pg.text(xo, 207.0, "oracle_ari", size=SIZE_TICK, mono=True, weight="bold")
    if xo + pg.width_of("oracle_ari", mono=True, weight="bold") > right_r - 6.0:
        raise SystemExit("the scorer's formula does not fit")
    for yy, tag in ((rows_y[0], "states"), (rows_y[2], "oracle_ari")):
        arrow_right(pg, box_r, sc_l, yy)

    # ---- the barrier: one heavy line, one gap, and the labels through it
    gx = s_l + cells * cw / 2
    gap = 7.0
    pg.line(2.0, BARRIER_Y, gx - gap, BARRIER_Y, color=INK, lw=1.8, z=9)
    pg.line(gx + gap, BARRIER_Y, W_PT - 2.0, BARRIER_Y, color=INK, lw=1.8, z=9)
    arrow_down(pg, gx, 101.0, sc_t, lw=0.9)
    # the words that sit on the barrier
    sp = 2.4                                         # one word space at 9 pt
    xx = right_l
    for txt, wt, mono, after in (("The method sees", "normal", False, sp - 0.4), ("y", "bold", True, sp - 1.0), ("only.", "normal", False, 0.0)):
        pg.text(xx, BARRIER_Y - 7.5, txt, size=SIZE_LABEL, weight=wt, mono=mono)
        xx += pg.width_of(txt, size=SIZE_LABEL, weight=wt, mono=mono) + after
    if xx > gx - gap - 2.0:
        raise SystemExit("the barrier words run into the labels arrow")

    pg.check_text()
    pdf, png = pg.save(out / "fig4-pipeline", "Figure 4. How the bench works", 1890)
    print(pdf, png)
    print("words:", ", ".join(pg.words()))
    return pdf, png


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "out")
    ap.add_argument("--set", default="anchor-s100", dest="name")
    a = ap.parse_args()
    draw(repo_arg([a.repo]), a.out, a.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
