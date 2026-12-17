# Captions and alt text

The figures, the banner and the film preview, with the caption printed in the README and the alt text for each image.
Each figure ships as a PNG (2x) and a vector PDF twin, drawn by a script in this folder from the repository's own
files. Alt text describes what the image shows; the caption says how to read it.

## Banner (`docs/figures/banner.png`, `banner.pdf`; 1280 × 640, also the social preview)

**Alt text.** Hidden State Bench, version 1.0.0: a benchmark for hidden-state inference in multichannel time series.
Below the title, a cropped strip of one synthetic recording: eleven channels over time, with its ground-truth state
strip.

**Caption.** None; the banner opens the README.

## Film preview (`docs/hidden-state-bench-preview.gif`)

**Alt text.** A 12-second preview of the explainer film: eleven grey traces scroll past, a pin marks a guessed switch,
then five state colours fill in behind the traces and settle into the ground-truth strip. Select it to play the film.

**Text beside it.** The preview opens the 78-second explainer film; its captions and transcript are in `docs/`.
Narrated by an AI voice, from my own script. Music: Erik Satie, Gymnopédie No. 1, played by Robin Alciatore (Musopen),
public domain. The film says "made up" for synthetic, "answer key" for the ground truth and "best possible" for the
oracle ceiling.

## Figure 1 (`docs/figures/fig1-ladder.png`, `fig1-ladder.pdf`)

**Alt text.** Strip plot of the oracle ARI, from 0 to 1, of every dataset in the 24 settings, one row per setting,
grouped by the factor that changes from the main set: channels, time points, recordings, dwell, noise, clipping, which
parameters differ between states, and the generative model. The main set's row is shaded, and a dotted vertical line
marks its mean, 0.799. Channels and the long states' dwell move the ceiling most, from 0.260 with 3 channels to 0.906
with 20; the number of recordings and time points moves it little, between 0.776 and 0.787. The one-state row has no
oracle.

**Caption.** **Figure 1. The benchmark at a glance.** One row per setting, grouped by the factor changed from the main
set (shaded). Dots are datasets and ticks are setting means; the dotted line is the main set's mean, 0.799. Open
circles mark the clipped settings, whose oracle is approximate.

## Figure 2 (`docs/figures/fig2-data.png`, `fig2-data.pdf`)

**Alt text.** Recording 1 of the main-set dataset anchor-s100: eleven channels drawn as offset grey traces over 405
time points, with five state colours tinted behind them and the ground-truth state strip directly below. Dotted
vertical lines mark each true switch. Brackets mark one long and one short dwell, with their lengths in time points.

**Caption.** **Figure 2. One recording of the main set** (`anchor-s100`, recording 1). Eleven channels in arbitrary
units, the true state tinted behind them and the ground-truth strip below. Dotted lines mark the switches; brackets
mark one long and one short dwell.

## Figure 3 (`docs/figures/fig3-score.png`, `fig3-score.pdf`)

**Alt text.** Four label strips for recording 1 of the main-set dataset anchor-s100, aligned on a time axis: the
oracle's labels, the ground truth (highlighted), the k-means baseline with k = 5, and one state everywhere. Hatching
marks where each row differs from the ground truth. At the right, the normalised ARI of each compared row over the
whole dataset: 1 for the oracle, 0.047 for k-means (an ARI of 0.038), and 0 for one state.

**Caption.** **Figure 3. How a labelling is scored.** Top to bottom: the oracle, the ground truth (highlighted), the
k-means baseline (k = 5), and one state everywhere. Hatching marks disagreement with the ground truth. The normalised
ARI of each compared row, at the right, comes from `score/score.py` over all recordings of `anchor-s100`; the strips
show recording 1.

## Figure 4 (`docs/figures/fig4-pipeline.png`, `fig4-pipeline.pdf`)

**Alt text.** Pipeline diagram. The recordings y enter the method, which returns labels ŝ. The ground truth s sits
behind a dashed barrier labelled "the method sees y only" and joins only at the scorer, which computes the ARI against
s and divides it by the stored oracle ceiling to give the normalised ARI.

**Caption.** **Figure 4. The evaluation pipeline.** The ground truth $s$ is withheld from the method and joins only at
the scorer, which divides the ARI by the stored oracle ceiling. The dashed line is rule 2.
