# P2 - Full experiment, stage 1 - Khizar

**Dates:** 3 Dec 2026. **Written:** 3 Dec 2026.

## 1. Goal
For each recipe: measure how the raw variance is spread, see how many principal components PCA keeps, choose k without labels, confirm the rotation property on the real data, and test whether the main comparison survives other data and preprocessing choices.

## 2. What was done
- Merged Alishba's checkpoint branch into `khizar`, because stage 1 uses her `score` and `common_space` for the sensitivity checks.
- Added `src/run_study.py` (stage 1). Command: `cd src`, then `python run_study.py ../results`. Run time 198 s.
- Output: `feature_scale.csv`, `pca_variance.csv`, `k_curves.csv`, `chosen_k.csv`, `sensitivity.csv`, `run_info.json`.

## 3. Results (evidence)

**Where the raw variance sits** (`feature_scale.csv`): ConvexArea holds 50.75% and Area 49.24% of the total raw variance, 99.99% together. Every other feature is below 0.01%.

**PCA** (`pca_variance.csv`, `chosen_k.csv`): on raw data one component already holds more than 99.99%, so Raw+PCA keeps 1 component. On z-scored data, 4 components hold 95.05%, so Z+PCA keeps 4.

**Chosen k** (`chosen_k.csv`):

| Recipe | Components | k by silhouette | k by gap | Gap rule fired |
|---|---|---|---|---|
| Raw | 16 | 2 | 12 | no |
| Raw+PCA | 1 | 2 | 3 | yes |
| Z | 16 | 3 | 12 | no |
| Z+PCA | 4 | 3 | 5 | yes |

Neither criterion finds the 7 varieties. For Raw and Z the gap keeps rising up to k = 12 (`k_curves.csv`), so the rule never fires and we report 12 as "not chosen".

**Rotation check** (`run_info.json`): J before and after a full-rank PCA rotation of the raw fit data differ by a relative 2 × 10^-16, and the two partitions are identical (ARI 1.0).

**Sensitivity at k = 7** (`sensitivity.csv`, ARI on the held-out part):

| Check | Raw | Raw+PCA | Z | Z+PCA |
|---|---|---|---|---|
| 10 other split seeds (min to max) | 0.351-0.394 | 0.346-0.396 | 0.637-0.677 | 0.628-0.674 |
| 68 duplicates removed | 0.388 | 0.386 | 0.657 | 0.654 |

Z beats Raw on 10 of 10 splits, and Z+PCA beats Raw+PCA on 10 of 10. PCA at 90% keeps 4 components for Z+PCA (ARI 0.672) and at 99% keeps 7 (0.682); Raw+PCA keeps 1 component either way (0.388). Min-max scaling gives 0.634, and 0.623 with PCA.

## 4. Decisions and why
- **Two stages instead of one script.** Stage 1 covers our proposal roles for Khizar (data, preprocessing, choosing k); stage 2 covers Alishba's (evaluation, silhouette analysis, stability). The two-stage run reproduces the earlier single-script run in every file to within 4 × 10^-14.
- **Sensitivity checks in stage 1**, because each one changes the data or the preprocessing: the split, the duplicates, the PCA share, the scaler.
- **PCA variance reported for 8 components**, enough to show where 95% is reached.

## 5. Problems found
- The gap rule does not fire for Raw and Z inside k = 2..12. This is reported, not hidden. Extending k is possible but not part of the plan.
- Silhouette picks k = 2 for raw data. On the held-out beans that split puts all 127 Bombay beans (mean area about 173,000 pixels) and 1 Cali bean in one cluster and the other 2,595 beans (mean area about 48,000) in the other. So it is "very large beans against the rest", which matches the area-dominated variance above. Checked with a one-off script on 3 Dec; not part of `results/`.

## 6. Main takeaway
Without scaling, two area features hold 99.99% of the variance, so raw k-means and raw PCA both reduce to "how big is the bean". Scaling changes this, and the advantage of scaling holds on every split and check we tried.

## 7. Hand-off
`results/chosen_k.csv` goes to Alishba's stage 2, which scores every recipe at k = 7 and at both chosen k.
