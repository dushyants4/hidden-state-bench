#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib==3.11.2", "numpy>=2.0", "scipy>=1.13", "fonttools==4.69.1", "pyoxipng==9.1.1"]
# ///
"""The banner, 1280 by 640 px, which is also the repository's social preview.

    uv run --script banner.py REPO [--out DIR] [--tagline "..."]

Carries the title and the version (both read from REPO/CITATION.cff), the one line that says what the benchmark is, and a
cropped piece of Figure 2: the ground-truth strip of one main-set recording under its time axis, with a dotted line at
every true switch. The crop runs off both edges on purpose. Writes banner.pdf (vector, 12.8 by 6.4 in) and banner.png
(exactly 1280 by 640). Text is never under 20 px at 1280 px (14.4 pt on the PDF's page).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

from hsb_common import (BAND, GRAPHITE, INK, STATE, TRACK, WHITE, Page, open_dataset, repo_arg, runs,  # noqa: E402
                        text_on)

PX = 72.0 / 100.0                       # one pixel of the 1280 by 640 canvas, in points
W_PT, H_PT = 1280 * PX, 640 * PX
TAGLINE = ("A benchmark for hidden-state inference in multichannel time series: synthetic datasets with ground-truth state "
           "labels, a per-dataset oracle ceiling, and a scorer in Python and MATLAB.")
MIN_PT = 20 * PX                        # 20 px, the smallest text on the banner


def cff_field(repo: Path, key: str) -> str:
    m = re.search(rf'^{key}:\s*"?([^"\n]+?)"?\s*$', (repo / "CITATION.cff").read_text(encoding="utf-8"), re.M)
    if not m:
        raise SystemExit(f"CITATION.cff has no {key}")
    return m.group(1)


def wrap(pg: Page, text: str, size: float, width: float) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if pg.width_of(trial, size=size) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + [cur]


def draw(repo: Path, out: Path, tagline: str = TAGLINE, name: str = "anchor-s100", recording: int = 1):
    arrays, _d, _row = open_dataset(repo, name)
    s = arrays["states"][recording - 1].astype(int)
    title, version = cff_field(repo, "title"), cff_field(repo, "version")
    pg = Page(W_PT, H_PT)
    m = 52.0 * PX                                       # outer margin
    pg.rect(0.4, 0.4, W_PT - 0.8, H_PT - 0.8, ec=GRAPHITE, lw=0.8, z=1)

    # title and version
    pg.text(m, 122 * PX, title, size=80 * PX, ha="left", va="baseline")
    vsize = 22 * PX
    vw = pg.width_of(f"v{version}", size=vsize, weight="bold")
    pg.rect(W_PT - m - vw - 16 * PX, 74 * PX, vw + 16 * PX, 40 * PX, ec=INK, lw=0.7, z=2)
    pg.text(W_PT - m - 8 * PX, 94 * PX, f"v{version}", size=vsize, weight="bold", ha="right")

    # the one line
    tsize = 26 * PX
    lines = wrap(pg, tagline, tsize, W_PT - 2 * m)
    y = 188 * PX
    for ln in lines:
        pg.text(m, y, ln, size=tsize, color=INK, va="center")
        y += 36 * PX

    # the cropped strip of Figure 2: window t0..t1 bleeds off both edges
    t0, t1 = 34.0, 246.0
    x_of = lambda t: (t - t0) / (t1 - t0) * W_PT
    plate_top, strip_h = 300 * PX, 150 * PX
    strip_top = plate_top + 46 * PX
    plate_h = strip_h + 46 * PX + 20 * PX
    pg.rect(0.4, plate_top, W_PT - 0.8, plate_h, fc=BAND, z=0.5)
    for start, length, lab in runs(s):
        a, b = x_of(start), x_of(start + length)
        if b < 0 or a > W_PT:
            continue
        pg.rect(a, strip_top, b - a, strip_h, fc=STATE[lab], ec=WHITE, lw=0.5, z=2)
        va, vb = max(a, 0.0), min(b, W_PT)                    # the visible part of the run
        if vb - va >= 26 * PX:
            pg.text((va + vb) / 2, strip_top + strip_h / 2, str(lab), size=MIN_PT, color=text_on(STATE[lab]), ha="center", z=7)
    pg.rect(0, strip_top, W_PT, strip_h, ec=GRAPHITE, lw=0.8, z=6)
    for start, _length, _lab in runs(s)[1:]:
        x = x_of(start)
        if 0 < x < W_PT:
            pg.dotted(x, strip_top - 12 * PX, strip_top + strip_h + 12 * PX, lw=0.8)
    pg.text(m, plate_top + 23 * PX, "Ground truth", size=MIN_PT, weight="bold", va="center")

    # the time axis under it, majors every 50 with numbers, minors every 10
    axis_y = plate_top + plate_h + 24 * PX
    pg.line(0.4, axis_y, W_PT - 0.4, axis_y, color=GRAPHITE, lw=0.9, z=6)
    for t in range(int(t0) // 10 * 10, int(t1) + 11, 10):
        x = x_of(t)
        if not 0.5 < x < W_PT - 0.5:
            continue
        major = t % 50 == 0
        pg.line(x, axis_y, x, axis_y + (9 if major else 5) * PX, color=GRAPHITE, lw=0.9 if major else 0.6, z=6)
        if major:
            pg.text(x, axis_y + 12 * PX, f"{t}", size=MIN_PT, color=GRAPHITE, ha="center", va="top")
    pg.text(W_PT - m, axis_y + 12 * PX, "Time point", size=MIN_PT, ha="right", va="top")

    pg.check_text(floor_pt=MIN_PT - 1e-6)
    pdf, png = pg.save(out / "banner", f"{title} {version}", 1280)
    print(pdf, png)
    print("words:", ", ".join(w for w in pg.words() if not w.isdigit()))
    return pdf, png


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "out")
    ap.add_argument("--tagline", default=TAGLINE, help="the one line under the title (the README's own line)")
    a = ap.parse_args()
    draw(repo_arg([a.repo]), a.out, a.tagline)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
