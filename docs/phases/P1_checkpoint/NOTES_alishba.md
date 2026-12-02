# P1 - Feasibility checkpoint - Alishba

**Dates:** 10 - 18 Nov 2026. **Written:** 3 Dec 2026, from the checkpoint notebook and the Git history.

## 1. Goal
Show that the planned evaluation and stability checks can be computed on the held-out beans, and give sir a notebook with real output.

## 2. What was done
Committed on `alishba` on 18 Nov 2026, on top of Khizar's branch:
- `src/evaluation.py`: `score` fits k-means on the fit part, predicts the held-out beans, and returns J, silhouette in own and common space, and ARI. `ari_interval` gives a 95% percentile interval from 2,000 resamples of the held-out beans. `ari_difference_interval` does the same for the difference between two recipes, resampling the same beans for both. `shuffle_columns` and `null_silhouette` build and score data with no real groups.
- `src/stability.py`: `restart_stability` runs 30 single-start k-means fits and compares every pair with ARI (435 pairs). `bootstrap_stability` resamples the fit part 30 times and refits the whole recipe, scaler and PCA included.
- `tests/test_evaluation.py`: shuffling keeps every column's values but breaks the link between columns.
- `notebooks/checkpoint.ipynb` and `notebooks/build_notebooks.py`: the builder copies the code from `src/` into the notebook, so the two can never disagree. The notebook was run before committing, so sir sees the output.

## 3. Results (evidence)
From `notebooks/checkpoint.ipynb`, Raw baseline at k = 7 on the 2,723 held-out beans:

| Output | Value |
|---|---|
| Silhouette, own space | 0.529 |
| Silhouette, common z-scored space | 0.084 |
| ARI | 0.387 (95% interval 0.366 to 0.411) |
| Restart stability: mean pairwise ARI | 0.82 |
| Restart stability: worst pair | 0.50 |
| Share of pairs with ARI at least 0.9 | 0.37 |
| Worst J over best J | 1.34 |

## 4. Decisions and why
- **Percentile bootstrap for the ARI interval**, because ARI has no simple formula for its standard error.
- **Paired resampling for differences**, so both recipes are judged on the same beans each time and the interval reflects only the difference.
- **Bootstrap refits the whole recipe**, because the scaler and PCA also depend on which beans are in the fit part.

## 5. Problems found
Silhouette in raw space (0.529) and in the common space (0.084) differ a lot for the same clusters. This is not a bug: it is the first sign that raw-space silhouette rewards groups formed by area alone.

## 6. Main takeaway
The evaluation runs, and a single start of k-means is not reliable here (worst pair 0.50), which is why every main fit uses 10 restarts.

## 7. Hand-off
For P2, the same functions score every recipe at k = 7 and at the k chosen by Khizar's stage 1.
