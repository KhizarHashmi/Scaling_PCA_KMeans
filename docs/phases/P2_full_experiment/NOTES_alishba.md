# P2 - Full experiment, stage 2 - Alishba

**Dates:** 3 Dec 2026. **Written:** 3 Dec 2026.

## 1. Goal
Score all four recipes on the held-out beans, test whether the differences between recipes are real, check stability, and see what silhouette gives on data with no real groups.

## 2. What was done
- Added `src/run_evaluation.py` (stage 2). It reads `results/chosen_k.csv` from Khizar's stage 1. Command: `cd src`, then `python run_evaluation.py ../results`. Run time 158 s.
- Output: `scores.csv`, `contrasts.csv`, `stability.csv`, `null_silhouette.csv`, `crosstab_Raw.csv`, `crosstab_Z.csv`, `evaluation_info.json`.

## 3. Results (evidence)

**All recipes at k = 7** (`scores.csv`, rows with `k_source = k=7`):

| Recipe | Silhouette own | Silhouette common | ARI (95% interval) |
|---|---|---|---|
| Raw | 0.529 | 0.084 | 0.387 (0.366-0.411) |
| Raw+PCA | 0.530 | 0.084 | 0.388 (0.367-0.411) |
| Z | 0.311 | 0.311 | 0.683 (0.660-0.708) |
| Z+PCA | 0.331 | 0.311 | 0.672 (0.648-0.697) |

**One factor at a time** (`contrasts.csv`, paired ARI difference with 95% interval):

| Contrast | Difference | Interval |
|---|---|---|
| Z minus Raw (effect of scaling) | +0.296 | +0.267 to +0.324 |
| Z+PCA minus Raw+PCA (scaling, with PCA) | +0.284 | +0.254 to +0.313 |
| Raw+PCA minus Raw (PCA, no scaling) | +0.0004 | -0.0011 to +0.0018 |
| Z+PCA minus Z (PCA, with scaling) | -0.0115 | -0.021 to -0.002 |

**At the chosen k** (`scores.csv`): silhouette's choices give low ARI (Raw and Raw+PCA at k = 2: 0.040; Z and Z+PCA at k = 3: 0.300). Gap's choices give 0.329 (Raw, k = 12), 0.248 (Raw+PCA, k = 3), 0.504 (Z, k = 12) and 0.556 (Z+PCA, k = 5).

**Shuffled data** (`null_silhouette.csv`): Raw scores 0.387 on shuffled data, higher than Z on real data (0.311). Z on shuffled data scores 0.058.

**Stability** (`stability.csv`):

| Recipe | Single starts: worst pair | Bootstrap: mean pairwise ARI | Bootstrap: worst pair |
|---|---|---|---|
| Raw | 0.50 | 0.90 | 0.73 |
| Raw+PCA | 0.47 | 0.89 | 0.67 |
| Z | 0.46 | 0.97 | 0.93 |
| Z+PCA | 0.47 | 0.97 | 0.93 |

**Which varieties are found** (`crosstab_Z.csv`, `crosstab_Raw.csv`): with Z, all 127 Bombay beans form one cluster on their own, and Seker (375 of 417), Horoz (337 of 373), Dermason (582 of 692) and Sira (477 of 545) each have a main cluster. Barbunya (223 of 262) and Cali (261 of 307) share one cluster, so even scaled k-means does not separate these two. With Raw, Dermason, Seker and Sira are mixed together because they have similar sizes.

## 4. Decisions and why
- **Compare at k = 7 as well as at the chosen k**, so recipes are judged at the same k; the chosen-k rows show what an analyst without labels would get.
- **Contrasts change one factor only**, so each difference has one cause.
- **Same real/shuffled k-means setting** in the null check, so the only difference is the structure in the data.

## 5. Problems found
- The common-space silhouette uses z-scored distance, which is what the Z recipes optimise. It leans toward them by construction, so we use it only as a second view, not as the verdict.
- The interval for PCA without scaling covers 0: PCA adds nothing on raw data. With scaling, PCA costs a small but real 0.0115 ARI.

## 6. Main takeaway
Scaling raises agreement with the varieties from 0.39 to 0.68, and the interval is far from 0. Silhouette ranks the recipes the other way round and even prefers raw data that has been shuffled. Scaled clusters are also more stable under bootstrap.

## 7. Hand-off
Stage 2 files and Khizar's `k_curves.csv` feed `src/figures.py` in P3.
