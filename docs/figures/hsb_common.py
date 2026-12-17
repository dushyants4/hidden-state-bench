"""Shared by the five figure scripts of the Hidden State Bench: the repo's files, the type, the palette, the page.

Nothing here draws a figure. It reads the bench's own files (manifest.csv, the datasets, score/score.py), finds the fonts,
sets one page in points (1 pixel = 1 point while drawing, y down) and writes the PDF and the PNG with neutral metadata.

Fonts: P052 (URW Palatino) for words, IBM Plex Mono (OFL) for the bench's own field names, numbers and file names, falling back to
DejaVu Sans Mono (bundled with matplotlib) with a console note. P052 is
read from the system's urw-base35 / gsfonts package and converted once to TrueType outlines in the temp folder, because
matplotlib mis-embeds PostScript-outline OpenType. If P052 is not installed the figures fall back to matplotlib's DejaVu
Serif and say so on the console; set HSB_FONT_DIR to look somewhere else.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import io
import os
import sys
import tempfile
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True

# ---- the palette: the five state colours mean states and nothing else; everything else is ink and graphite --------------
STATE = ["#2B2D50", "#703CA4", "#318D76", "#E5A104", "#DADDBD"]
INK, GRAPHITE, HAIR = "#1A1A1A", "#555555", "#8A8A8A"
BAND, TRACK = "#EFEFEF", "#BDBDBD"
WHITE = "#FFFFFF"
SIZE_LABEL, SIZE_TICK = 9.0, 8.0          # points; nothing in a figure is smaller than 8 at its own size
CM = 72.0 / 2.54
CREATOR = "hidden-state-bench docs/figures"


def blend(hex_colour: str, amount: float) -> str:
    """The colour mixed with white: amount 0 is white, 1 is the colour."""
    c = [int(hex_colour[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(255 - (255 - v) * amount):02X}" for v in c)


def text_on(hex_colour: str) -> str:
    """White or ink, whichever reads on this fill."""
    r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return WHITE if lum < 0.45 else INK


# ---- the bench's files --------------------------------------------------------------------------------------------------
def repo_arg(argv: list[str]) -> Path:
    if not argv:
        raise SystemExit("give the path of the hidden-state-bench repository as the first argument")
    repo = Path(argv[0]).expanduser().resolve()
    for need in ("manifest.csv", "score/score.py"):
        if not (repo / need).is_file():
            raise SystemExit(f"{repo} is not the bench repository: {need} is missing")
    return repo


def read_manifest(repo: Path) -> list[dict]:
    with open(repo / "manifest.csv", newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _loadmat(data: bytes) -> dict:
    from scipy.io import loadmat
    return {k: v for k, v in loadmat(io.BytesIO(data)).items() if not k.startswith("__")}


def open_dataset(repo: Path, name: str) -> tuple[dict, bytes, dict]:
    """-> (arrays, the file's bytes, its manifest row). A release dataset is read inside its zip; the hash is checked."""
    rows = {r["set"]: r for r in read_manifest(repo)}
    if name not in rows:
        raise SystemExit(f"no dataset called {name} in manifest.csv")
    row = rows[name]
    if row["release_asset"]:
        zpath = repo / "release" / row["release_asset"]
        if not zpath.is_file():
            raise SystemExit(f"{zpath} is missing: the release zips are not in git; download them first (see the README)")
        with zipfile.ZipFile(zpath) as z:
            data = z.read(row["path"])
    else:
        data = (repo / row["path"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise SystemExit(f"{name}: the file does not match the manifest's sha256")
    return _loadmat(data), data, row


def load_scorer(repo: Path):
    """The repo's own score/score.py, imported by path (the scores in the figures come from running it)."""
    spec = importlib.util.spec_from_file_location("hsb_score", repo / "score" / "score.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---- labels -------------------------------------------------------------------------------------------------------------
def runs(labels) -> list[tuple[int, int, int]]:
    """[(start, length, label), ...] over one row of labels."""
    out, start = [], 0
    labels = list(labels)
    for i in range(1, len(labels) + 1):
        if i == len(labels) or labels[i] != labels[start]:
            out.append((start, i - start, int(labels[start])))
            start = i
    return out


def match_labels(truth, other) -> dict[int, int | None]:
    """Label of `other` -> the true state it agrees with most, one label per true state (exact search); None for the rest.
    Drawing only: the score does not need the matching."""
    import numpy as np
    truth, other = np.asarray(truth).ravel(), np.asarray(other).ravel()
    tl, ol = sorted(set(truth.tolist())), sorted(set(other.tolist()))
    n = {(o, t): int(np.sum((other == o) & (truth == t))) for o in ol for t in tl}
    best: dict[tuple, tuple[int, dict]] = {(): (0, {})}
    for o in ol:
        nxt: dict[tuple, tuple[int, dict]] = {}
        for used, (score, assign) in best.items():
            for t in [None] + [t for t in tl if t not in used]:
                key = used + ((t,) if t is not None else ())
                gain = score + (n[(o, t)] if t is not None else 0)
                if key not in nxt or gain > nxt[key][0]:
                    nxt[key] = (gain, {**assign, o: (tl.index(t) if t is not None else None)})
        best = nxt
    return max(best.values(), key=lambda v: v[0])[1]


# ---- type ---------------------------------------------------------------------------------------------------------------
FONT_FILES = {"regular": ("P052-Roman.otf", "texgyrepagella-regular.otf"),
              "bold": ("P052-Bold.otf", "texgyrepagella-bold.otf"),
              "italic": ("P052-Italic.otf", "texgyrepagella-italic.otf")}
_FONTS: dict | None = None


def _find(names: tuple[str, ...]) -> Path | None:
    roots = [Path(os.environ["HSB_FONT_DIR"])] if os.environ.get("HSB_FONT_DIR") else []
    roots += [Path(p).expanduser() for p in ("/usr/share/fonts", "/usr/local/share/fonts", "~/.local/share/fonts",
                                             "/Library/Fonts", "/System/Library/Fonts", "~/Library/Fonts", "/usr/share/texmf")]
    for root in roots:
        if root.is_dir():
            for name in names:
                hit = next(root.rglob(name), None)
                if hit:
                    return hit
    return None


def _to_truetype(src: Path, ps_name: str, family: str) -> Path:
    cache = Path(tempfile.gettempdir()) / "hsb-figure-fonts"
    cache.mkdir(exist_ok=True)
    out = cache / f"{ps_name}.ttf"
    if out.exists():
        return out
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib import TTFont, newTable
    f = TTFont(src)
    order = f.getGlyphOrder()
    gs = f.getGlyphSet()
    glyf = newTable("glyf")
    glyf.glyphOrder = order
    glyf.glyphs = {}
    for name in order:
        pen = TTGlyphPen(gs)
        gs[name].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
        glyf.glyphs[name] = pen.glyph()
    f["glyf"], f["loca"] = glyf, newTable("loca")
    f["maxp"].tableVersion = 0x00010000
    for k in ("maxZones", "maxTwilightPoints", "maxStorage", "maxFunctionDefs", "maxInstructionDefs",
              "maxStackElements", "maxSizeOfInstructions", "maxComponentElements"):
        setattr(f["maxp"], k, 0)
    f["maxp"].maxZones = 1
    f["head"].glyphDataFormat = 0
    del f["CFF "]
    f.sfntVersion = "\x00\x01\x00\x00"
    for rec in f["name"].names:
        if rec.nameID in (1, 16):
            rec.string = family
        if rec.nameID in (4, 6):
            rec.string = ps_name if rec.nameID == 6 else f"{family} {ps_name}"
    f.save(out)
    return out


def setup_fonts() -> dict:
    """Register the fonts with matplotlib and set the defaults; -> {'serif': family, 'mono': family}."""
    global _FONTS
    if _FONTS:
        return _FONTS
    import matplotlib as mpl
    from matplotlib import font_manager
    family, fell_back = "HSB Palatino", False
    for key, names in FONT_FILES.items():
        src = _find(names)
        if src is None:
            fell_back = True
            break
        font_manager.fontManager.addfont(str(_to_truetype(src, f"HSBPalatino-{key}", family)))
    if fell_back:
        print("note: P052 (URW Palatino) is not installed; the figures are drawn in DejaVu Serif", file=sys.stderr)
        family = "DejaVu Serif"
    mpl.rcParams.update({"font.family": family, "pdf.fonttype": 42, "hatch.linewidth": 0.4, "axes.unicode_minus": True,
                         "text.color": INK, "lines.scale_dashes": False, "text.usetex": False})
    mono = "DejaVu Sans Mono"
    plex = [_find((n,)) for n in ("IBMPlexMono-Regular.ttf", "IBMPlexMono-Bold.ttf")]
    if all(plex):
        for src in plex:
            font_manager.fontManager.addfont(str(src))
        mono = "IBM Plex Mono"
    else:
        print("note: IBM Plex Mono is not installed (set HSB_FONT_DIR to a folder holding IBMPlexMono-Regular.ttf and "
              "IBMPlexMono-Bold.ttf); field names are drawn in DejaVu Sans Mono", file=sys.stderr)
    _FONTS = {"serif": family, "mono": mono}
    return _FONTS


# ---- the page -----------------------------------------------------------------------------------------------------------
class Page:
    """One page in points, y down, with the few marks the figures are made of."""

    def __init__(self, w_pt: float, h_pt: float):
        import matplotlib.pyplot as plt
        self.fonts = setup_fonts()
        self.w, self.h = w_pt, h_pt
        self.fig = plt.figure(figsize=(w_pt / 72.0, h_pt / 72.0), dpi=72)
        self.fig.patch.set_facecolor(WHITE)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, w_pt)
        self.ax.set_ylim(h_pt, 0)
        self.ax.axis("off")
        self.texts = []

    def rect(self, x, y, w, h, fc="none", ec="none", lw=0.0, hatch=None, z=2, alpha=1.0):
        from matplotlib.patches import Rectangle
        p = Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw, hatch=hatch, zorder=z, alpha=alpha)
        self.ax.add_patch(p)
        return p

    def line(self, x0, y0, x1, y1, color=INK, lw=0.5, dash=None, z=3):
        self.ax.plot([x0, x1], [y0, y1], color=color, linewidth=lw, linestyle=(0, dash) if dash else "-", zorder=z,
                     solid_capstyle="butt", dash_capstyle="butt")

    def poly(self, xs, ys, color=INK, lw=0.5, z=3):
        self.ax.plot(xs, ys, color=color, linewidth=lw, zorder=z, solid_joinstyle="round")

    def dotted(self, x, y0, y1, z=5, lw=0.45):
        """A dotted ink line with a white casing, so it holds on the dark colours."""
        self.line(x, y0, x, y1, color=WHITE, lw=lw + 0.4, z=z)
        self.line(x, y0, x, y1, color=INK, lw=lw, dash=(0.6, 1.5), z=z + 0.1)

    def text(self, x, y, s, size=SIZE_LABEL, color=INK, ha="left", va="center", weight="normal", style="normal",
             mono=False, rotation=0, z=8):
        if mono and va == "center" and self.fonts["mono"] == "IBM Plex Mono":
            y -= 0.11 * size              # the line box of Plex Mono sits a hair lower than Palatino's; line the digits up
        t = self.ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, fontweight=weight, fontstyle=style, rotation=rotation,
                         family=self.fonts["mono"] if mono else self.fonts["serif"], zorder=z, clip_on=False)
        self.texts.append(t)
        return t

    def width_of(self, s, size=SIZE_TICK, weight="normal", style="normal", mono=False) -> float:
        """The width in points. Measured at 8 times the size and divided down: at 72 dpi the renderer snaps each advance to
        a whole pixel, which overstates a 9 pt line by about a sixth, and the PDF is not laid out that way."""
        k = 8.0
        t = self.ax.text(0, 0, s, fontsize=size * k, fontweight=weight, fontstyle=style,
                         family=self.fonts["mono"] if mono else self.fonts["serif"])
        self.fig.canvas.draw()
        w = t.get_window_extent(self.fig.canvas.get_renderer()).width
        t.remove()
        return w / k

    def check_text(self, floor_pt: float = SIZE_TICK, edge: float = 0.0):
        """Nothing under the floor, nothing off the page."""
        self.fig.canvas.draw()
        r = self.fig.canvas.get_renderer()
        for t in self.texts:
            if not t.get_text().strip():
                continue
            if t.get_fontsize() < floor_pt - 1e-6:
                raise SystemExit(f"text {t.get_text()!r} is {t.get_fontsize()} pt; the floor is {floor_pt}")
            bb = t.get_window_extent(r)
            if bb.x0 < edge - 1 or bb.x1 > self.w - edge + 1 or bb.y0 < edge - 1 or bb.y1 > self.h - edge + 1:
                raise SystemExit(f"text {t.get_text()!r} runs off the page")

    def words(self) -> list[str]:
        return sorted({t.get_text() for t in self.texts if t.get_text().strip()})

    def save(self, stem: Path, title: str, png_px_width: int):
        """stem.pdf (vector) and stem.png; neutral metadata; the PNG recompressed without changing a pixel."""
        import matplotlib.pyplot as plt
        stem.parent.mkdir(parents=True, exist_ok=True)
        pdf, png = stem.with_suffix(".pdf"), stem.with_suffix(".png")
        meta = {"Title": title, "Author": "", "Subject": "", "Keywords": "", "Creator": CREATOR, "Producer": "matplotlib",
                "CreationDate": None, "ModDate": None, "Trapped": None}
        self.fig.savefig(pdf, format="pdf", metadata=meta)
        dpi = png_px_width / (self.w / 72.0)
        self.fig.savefig(png, format="png", dpi=dpi, metadata={"Software": None}, facecolor=WHITE)
        plt.close(self.fig)
        try:
            import oxipng
            oxipng.optimize(png, level=4, color_type_reduction=False, bit_depth_reduction=False, palette_reduction=False,
                            grayscale_reduction=False, strip=oxipng.StripChunks.safe())
        except Exception as exc:                          # a missing optimiser is not an error; the PNG is the same pixels
            print(f"note: PNG not recompressed ({exc})", file=sys.stderr)
        return pdf, png


def axis_x(page: Page, x_of, x_ticks, minor_ticks, y, label, label_y, tick_len=2.5, minor_len=1.5, size=SIZE_TICK):
    """A bottom axis in points: the line, major ticks with numbers, minor ticks, a centred label."""
    xs = [x_of(t) for t in x_ticks]
    page.line(min(xs), y, max(xs), y, color=GRAPHITE, lw=0.5, z=6)
    for t in x_ticks:
        page.line(x_of(t), y, x_of(t), y + tick_len, color=GRAPHITE, lw=0.5, z=6)
        txt = f"{t:g}"
        page.text(x_of(t), y + tick_len + 1.6, txt, size=size, color=GRAPHITE, ha="center", va="top")
    for t in minor_ticks:
        page.line(x_of(t), y, x_of(t), y + minor_len, color=GRAPHITE, lw=0.4, z=6)
    if label:
        page.text((min(xs) + max(xs)) / 2, label_y, label, size=SIZE_LABEL, ha="center", va="top")
