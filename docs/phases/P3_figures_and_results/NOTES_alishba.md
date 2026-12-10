# P3 - Figures and the full notebook - Alishba

**Dates:** 3 Dec 2026. **Written:** 3 Dec 2026.

## 1. Goal
Turn the result files into three figures for the paper and slides, and give one notebook that reproduces everything on Colab or Kaggle.

## 2. What was done
- Added `src/figures.py`. Command: `cd src`, then `python figures.py ../results`. It reads `k_curves.csv`, `scores.csv`, `null_silhouette.csv` and `stability.csv`, and writes three PNG files to `results/figures/`.
- Updated `notebooks/build_notebooks.py` so the full notebook runs stage 1, then stage 2, then the figures, and prints the result tables.
- Built and ran `notebooks/reproduce_study.ipynb`; it was committed with its output.

## 3. Results (evidence)

| Figure | Shows | Data |
|---|---|---|
| `fig1_silhouette_by_k.png` | Silhouette against k for each recipe on the fit part. Raw and Raw+PCA lie on top of each other, so Raw+PCA is dashed. | `k_curves.csv` |
| `fig2_scores_at_k7.png` | Three panels at k = 7: silhouette own space with the shuffled-data value as a black diamond, silhouette common space, and ARI with its 95% interval | `scores.csv`, `null_silhouette.csv` |
| `fig3_stability.png` | Mean and worst pairwise ARI for single starts and for bootstrap refits | `stability.csv` |

The colours (blue, orange, green, yellow, one per recipe) were checked for colour-blind readers.

## 4. Decisions and why
- **Recipes in the same order and colour in every figure**, so a reader learns them once.
- **Shuffled-data silhouette drawn on the same axis** as the real silhouette, so the comparison needs no table.
- **The notebook is built from `src/`**, not edited by hand, so it cannot drift from the scripts.

## 5. Problems found
In the first draft, the Figure 2 legend covered a value label and the error bars hid the ARI labels. The legend now sits below the panels and the labels sit past the end of each interval.

## 6. Main takeaway
Figure 2 carries the main result in one picture: the recipe with the highest silhouette has the lowest ARI.

## 7. Hand-off
Figures and tables go into the paper (results section) and the slides.
