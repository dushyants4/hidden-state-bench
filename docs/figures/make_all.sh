#!/usr/bin/env bash
# Build every Hidden State Bench picture from the repository's own files.
#
#   ./make_all.sh PATH_TO_hidden-state-bench [OUT_DIR]
#
# Needs: uv (it fetches matplotlib, numpy, scipy, fonttools and pyoxipng for each script) and the release zips in
# REPO/release (the datasets are read from them and checked against the manifest's sha256). The type is P052 (URW
# Palatino, the urw-base35 / gsfonts package) and IBM Plex Mono; without them the scripts fall back to DejaVu and say so.
# Set HSB_FONT_DIR to look for the fonts somewhere else.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="${1:?give the path of the hidden-state-bench repository}"
out="${2:-$here/out}"
mkdir -p "$out"
for script in banner fig1_ladder fig2_data fig3_score fig4_pipeline; do
  uv run --script "$here/$script.py" "$repo" --out "$out" >/dev/null
  echo "built $script"
done
