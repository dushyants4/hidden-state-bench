#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib==3.11.2", "numpy>=2.0", "fonttools==4.69.1", "pyoxipng==9.1.1"]
# ///
"""Figure 1, the benchmark at a glance: how hard each setting is before any method runs.

    uv run --script fig1_ladder.py REPO [--out DIR]

Built from REPO/manifest.csv and nothing else. One row per setting of the 24 in the release (the `grid` group), grouped by the
one factor that changes from the main set. Each dot is one dataset at its oracle ARI (the score exact decoding with the true
settings reaches); a short tick marks the row's mean; a dotted line carries the main set's mean through every row. Open
circles mark the clipped rows, whose oracle is approximate (oracle_exact 0 in the manifest). The one-state row has no oracle.
Ink and graphite only: the five state colours mean states and appear in no other figure's chart. Writes fig1-ladder.pdf and
fig1-ladder.png into DIR (default: next to this script, in out/).
"""
from __future__ import annotations

import argparse
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from hsb_common import (BAND, GRAPHITE, HAIR, INK, SIZE_LABEL, SIZE_TICK, TRACK, WHITE, CM, Page,  # noqa: E402
                        read_manifest, repo_arg)

W_PT = 16.0 * CM
PL, PR_PAD = 168.0, 50.0                  # the plot's left edge; the room kept on the right for the means
ROW, GAP = 10.6, 7.0                      # points per row; extra points between groups
LABEL_X, LEVEL_R = 8.0, 156.0

# (group label, [(cell, level text), ...]) in the order they are drawn; the main set is drawn first, alone
LADDER = [
    ("Channels", [("D3", "3"), ("D6", "6"), ("D20", "20")]),
    ("Time points", [("T100", "100"), ("T200", "200"), ("T800", "800")]),
    ("Recordings", [("S10", "10"), ("S30", "30"), ("S300", "300")]),
    ("Mean dwell", [("L4", "4"), ("L8", "8"), ("L28", "28")]),
    ("Noise scale", [("nu0.5", "0.5"), ("nu2", "2"), ("nu4", "4")]),
    ("Clipping", [("clip3", "at 3 SD"), ("clip2", "at 2 SD"), ("clip1", "at 1 SD")]),
    ("States differ", [("type-level-only", "level only"), ("type-dynamics-only", "dynamics only"),
                       ("type-covariance-only", "covariance only")]),
    ("Model", [("gfa", "no memory between points")]),
    ("No states", [("null", "one state")]),
]
MAIN = "anchor"


def cells(repo: Path) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in read_manifest(repo):
        if r["group"] == "grid":
            out.setdefault(r["cell"], []).append(r)
    expected = {MAIN} | {c for _g, lv in LADDER for c, _t in lv}
    if set(out) != expected:
        raise SystemExit(f"the manifest's grid cells are not the ones this figure draws: {sorted(set(out) ^ expected)}")
    return out


def draw(repo: Path, out: Path):
    data = cells(repo)
    vals = {c: [float(r["oracle_ari"]) for r in rows if r["oracle_ari"] != ""] for c, rows in data.items()}
    exact = {c: all(r["oracle_exact"] == "1.0" for r in rows if r["oracle_ari"] != "") for c, rows in data.items()}
    n_rows = 1 + sum(len(lv) for _g, lv in LADDER)
    key_y, head_y = 9.0, 29.0
    top = 40.0
    n_gaps = len(LADDER)
    plot_h = n_rows * ROW + n_gaps * GAP
    axis_y = top + plot_h + 4.0
    H = axis_y + 38.0
    pg = Page(W_PT, H)
    PR = W_PT - PR_PAD
    x_of = lambda v: PL + v * (PR - PL)

    # row positions, the main set first, then each group with a gap above it
    ypos: dict[str, float] = {}
    y = top
    ypos[MAIN] = y + ROW / 2
    main_top = y
    y += ROW
    group_tops = []
    for _g, lv in LADDER:
        y += GAP
        group_tops.append(y)
        for cell, _t in lv:
            ypos[cell] = y + ROW / 2
            y += ROW
    # the plate for the main set, full width, and light gridlines at the majors
    pg.rect(0, main_top - 1.5, W_PT, ROW + 3.0, fc=BAND, z=0)
    for v in (0.2, 0.4, 0.6, 0.8, 1.0):
        pg.line(x_of(v), main_top, x_of(v), top + plot_h, color=TRACK, lw=0.4, z=1)
    for gt in group_tops:
        pg.line(LABEL_X, gt - GAP / 2, W_PT - 8.0, gt - GAP / 2, color=TRACK, lw=0.4, z=1)

    main_mean = statistics.mean(vals[MAIN])
    pg.dotted(x_of(main_mean), main_top - 3.0, top + plot_h, lw=0.5, z=4)

    def row_dots(cell: str):
        yy = ypos[cell]
        v = sorted(vals[cell])
        approx = not exact[cell]
        for i, x in enumerate(v):
            dy = (-2.6, 0.0, 2.6)[i % 3]
            pg.ax.scatter([x_of(x)], [yy + dy], s=7.5, marker="o", facecolors=WHITE if approx else GRAPHITE,
                          edgecolors=GRAPHITE, linewidths=0.55 if approx else 0.3, zorder=5)
        m = statistics.mean(v)
        pg.line(x_of(m), yy - 4.4, x_of(m), yy + 4.4, color=WHITE, lw=2.4, z=6)
        pg.line(x_of(m), yy - 4.4, x_of(m), yy + 4.4, color=INK, lw=1.2, z=6.1)
        pg.text(W_PT - 8.0, yy, f"{m:.3f}", size=SIZE_TICK, color=INK, ha="right")

    pg.text(LABEL_X, ypos[MAIN], "Main set", size=SIZE_LABEL, weight="bold")
    pg.text(LEVEL_R, ypos[MAIN], "11 channels, 405 time points", size=SIZE_TICK, color=GRAPHITE, ha="right")
    row_dots(MAIN)
    for (g, lv), gt in zip(LADDER, group_tops):
        pg.text(LABEL_X, gt + ROW / 2, g, size=SIZE_LABEL, weight="bold")
        for cell, level in lv:
            pg.text(LEVEL_R, ypos[cell], level, size=SIZE_TICK, color=GRAPHITE, ha="right")
            if vals[cell]:
                row_dots(cell)
            else:
                pg.text(PL + 6.0, ypos[cell], "no oracle: scored by the number of states found", size=SIZE_TICK, color=GRAPHITE,
                        style="italic")
                pg.text(W_PT - 8.0, ypos[cell], "none", size=SIZE_TICK, color=GRAPHITE, ha="right")

    # the x axis: oracle ARI 0 to 1, majors every 0.2, minors every 0.05
    pg.line(PL, axis_y, PR, axis_y, color=GRAPHITE, lw=0.5, z=6)
    for k in range(0, 21):
        v = k / 20
        major = k % 4 == 0
        pg.line(x_of(v), axis_y, x_of(v), axis_y + (2.5 if major else 1.5), color=GRAPHITE, lw=0.5 if major else 0.4, z=6)
        if major:
            pg.text(x_of(v), axis_y + 4.2, f"{v:g}", size=SIZE_TICK, color=GRAPHITE, ha="center", va="top")
    pg.text((PL + PR) / 2, axis_y + 17.0, "Oracle ARI of the dataset", size=SIZE_LABEL, ha="center", va="top")
    pg.text(W_PT - 8.0, head_y, "mean", size=SIZE_TICK, color=GRAPHITE, ha="right")

    # the key, one line on top
    x = LABEL_X
    pg.ax.scatter([x + 3.0], [key_y], s=7.5, facecolors=GRAPHITE, edgecolors=GRAPHITE, linewidths=0.3, zorder=6)
    pg.text(x + 9.0, key_y, "one dataset", size=SIZE_TICK)
    x += 9.0 + pg.width_of("one dataset") + 14.0
    pg.line(x + 2.0, key_y - 4.4, x + 2.0, key_y + 4.4, color=INK, lw=1.2, z=6)
    pg.text(x + 8.0, key_y, "mean of the row", size=SIZE_TICK)
    x += 8.0 + pg.width_of("mean of the row") + 14.0
    pg.dotted(x + 1.0, key_y - 4.5, key_y + 4.5)
    pg.text(x + 7.0, key_y, "main set mean", size=SIZE_TICK)
    x += 7.0 + pg.width_of("main set mean") + 14.0
    pg.ax.scatter([x + 3.0], [key_y], s=7.5, facecolors=WHITE, edgecolors=GRAPHITE, linewidths=0.55, zorder=6)
    pg.text(x + 9.0, key_y, "oracle approximate (clipped data)", size=SIZE_TICK)
    end = x + 9.0 + pg.width_of("oracle approximate (clipped data)")
    if end > W_PT - 8.0:
        raise SystemExit(f"the key is {end:.0f} pt wide and the page {W_PT:.0f}")

    pg.check_text()
    pdf, png = pg.save(out / "fig1-ladder", "Figure 1. The benchmark at a glance: oracle ARI of every dataset in the 24 settings", 1890)
    print(pdf, png)
    print(f"main set mean {main_mean:.4f} over {len(vals[MAIN])} datasets; rows drawn: {n_rows}")
    print("words:", ", ".join(w for w in pg.words() if not w.replace('.', '').isdigit()))
    return pdf, png


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "out")
    a = ap.parse_args()
    draw(repo_arg([a.repo]), a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
