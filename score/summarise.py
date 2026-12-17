"""Turn a folder of results files into the per-setting table a paper reports.

Each results file is a CSV in the form of results-template.csv, one row per dataset:

    version,setting,dataset,method,ari,oracle_ari,share,states_found,seconds,seed

The dataset is the unit of replication. For each method and setting this prints n, the mean
share of the oracle ceiling (normalised ARI), its standard deviation across datasets
(n - 1 in the denominator), and the minimum and maximum. Rows with an empty share are
skipped and counted.

    python score/summarise.py results/            # Markdown
    python score/summarise.py results/ --latex    # LaTeX (booktabs)

Licence: Apache-2.0. Needs only the Python standard library.
"""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

COLUMNS = ["version", "setting", "dataset", "method", "ari", "oracle_ari", "share",
           "states_found", "seconds", "seed"]


def read_rows(folder: Path):
    files = sorted(folder.glob("*.csv"))
    if not files:
        raise SystemExit(f"no .csv files in {folder}")
    rows, skipped = [], 0
    for f in files:
        with f.open(newline="") as fh:
            reader = csv.DictReader(fh)
            missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
            if missing:
                raise SystemExit(f"{f.name}: missing columns {', '.join(missing)}")
            for r in reader:
                if not (r["share"] or "").strip():
                    skipped += 1
                    continue
                rows.append(r)
    return rows, skipped


def summarise(rows):
    groups = defaultdict(list)
    versions = set()
    for r in rows:
        groups[(r["method"], r["setting"])].append(float(r["share"]))
        versions.add(r["version"])
    table = []
    for (method, setting), shares in sorted(groups.items()):
        n = len(shares)
        sd = statistics.stdev(shares) if n > 1 else float("nan")
        table.append((method, setting, n, statistics.fmean(shares), sd, min(shares), max(shares)))
    return table, versions


def as_markdown(table) -> str:
    out = ["| Method | Setting | n | Normalised ARI, mean | SD | Min | Max |",
           "|---|---|---:|---:|---:|---:|---:|"]
    for m, s, n, mean, sd, lo, hi in table:
        out.append(f"| {m} | {s} | {n} | {mean:.3f} | {sd:.3f} | {lo:.3f} | {hi:.3f} |")
    return "\n".join(out)


def as_latex(table) -> str:
    def esc(t: str) -> str:
        return t.replace("_", r"\_").replace("&", r"\&").replace("%", r"\%")
    out = [r"\begin{tabular}{llrrrrr}", r"\toprule",
           r"Method & Setting & $n$ & Normalised ARI & SD & Min & Max \\", r"\midrule"]
    for m, s, n, mean, sd, lo, hi in table:
        out.append(f"{esc(m)} & {esc(s)} & {n} & {mean:.3f} & {sd:.3f} & {lo:.3f} & {hi:.3f} \\\\")
    out += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(out)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("folder", type=Path, help="folder of results CSV files")
    p.add_argument("--latex", action="store_true", help="print LaTeX instead of Markdown")
    a = p.parse_args(argv)
    rows, skipped = read_rows(a.folder)
    if not rows:
        raise SystemExit("no scored rows found")
    table, versions = summarise(rows)
    if len(versions) > 1:
        print(f"warning: results from more than one version: {', '.join(sorted(versions))}",
              file=sys.stderr)
    print(as_latex(table) if a.latex else as_markdown(table))
    if skipped:
        print(f"\n{skipped} row(s) had no share and were skipped.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
