# P3 - Results synthesis - Khizar

**Dates:** 3 Dec 2026. **Written:** 3 Dec 2026.

## 1. Goal
Bring the stage 1 and stage 2 results together, and explain each finding from the mathematics of k-means, PCA and the scores. This note is the base for the results and discussion sections of the paper.

## 2. What was done
- Brought Alishba's stage 2 work into `khizar` (a fast-forward to her commit `2186a8e`, so her commits keep her name).
- Read every result file and linked each finding to the equation that explains it. No new experiments were run. The cluster purities in section 3.4 are counted directly from `crosstab_Z.csv` and `crosstab_Raw.csv`.
- Checked the full pipeline from a fresh clone of the `alishba` branch: tests, stage 1, stage 2 and figures (see section 5).

## 3. Results (evidence)

### 3.1 Without scaling, k-means only sees bean size
The k-means objective is J = sum over clusters of sum over points of ||x - mu_c||^2. This is a sum over features, so a feature with variance s^2 counts in proportion to s^2. ConvexArea holds 50.75% and Area 49.24% of the raw variance (`feature_scale.csv`), so raw J is almost entirely about area. Raw PCA confirms this: one component holds 99.997% of the raw variance (`pca_variance.csv`).

### 3.2 PCA does not change raw k-means, and only slightly changes scaled k-means
PCA is a rotation Q with Q^T Q = I, so distances, and therefore J, do not change when all components are kept. We confirmed this on the real data: relative difference 2 x 10^-16, ARI 1.0 between the two partitions (`run_info.json`).

When components are dropped, J splits into the part in the kept components plus the part in the dropped ones. So the effect of dropping depends on how much variance is dropped:

| Recipe pair | Variance dropped by PCA | ARI difference (95% interval) | File |
|---|---|---|---|
| Raw+PCA vs Raw | 0.003% (1 component kept) | +0.0004 (-0.0011 to +0.0018) | `pca_variance.csv`, `contrasts.csv` |
| Z+PCA vs Z | 4.95% (4 components kept) | -0.0115 (-0.021 to -0.002) | `pca_variance.csv`, `contrasts.csv` |

On raw data almost nothing is dropped, and the interval covers 0. On scaled data PCA drops about 5% of the variance and costs a small but real 0.0115 ARI. Keeping 99% (7 components) gives 0.682, back at the level of Z (`sensitivity.csv`).

### 3.3 Scaling is the factor that matters
At k = 7 on the held-out beans (`scores.csv`, `contrasts.csv`):

| Recipe | ARI (95% interval) |
|---|---|
| Raw | 0.387 (0.366-0.411) |
| Raw+PCA | 0.388 (0.367-0.411) |
| Z | 0.683 (0.660-0.708) |
| Z+PCA | 0.672 (0.648-0.697) |

The effect of scaling is +0.296 (0.267 to 0.324) without PCA and +0.284 (0.254 to 0.313) with it. Both intervals are far from 0. The result holds on 10 of 10 other splits, with duplicates removed, at PCA 90% and 99%, and with min-max scaling instead of z-scores (0.634) (`sensitivity.csv`).

### 3.4 What the clusters are
Purity is the share of beans that belong to the main variety of their cluster, counted from the crosstabs:

| | Raw | Z |
|---|---|---|
| Purity | 1,607 / 2,723 = 0.590 | 2,197 / 2,723 = 0.807 |
| Bombay (127 beans) | split over 2 clusters (51 and 75), 1 bean elsewhere | 1 cluster, all 127 |
| Clusters with one variety at 90% or more | 2 (both Bombay) | 4 (Bombay, Horoz, Seker, Dermason) |

Raw k-means spends 2 of its 7 clusters on the 127 largest beans, because cutting along area is what lowers raw J. Z keeps Bombay together and finds Seker (0.93), Horoz (0.95) and Dermason (0.91). Barbunya and Cali share one cluster (223 and 261 of its 488 beans), and a small mixed cluster of 84 beans remains (`crosstab_Z.csv`).

### 3.5 Silhouette points the wrong way
Silhouette compares the distance to the own cluster with the distance to the nearest other cluster. On data that is almost one-dimensional, any cut of the line gives clusters that are well separated along that line, so silhouette is high whatever the labels are.

| Recipe | Silhouette, real data | Silhouette, shuffled data | ARI |
|---|---|---|---|
| Raw | 0.529 | 0.387 | 0.387 |
| Z | 0.311 | 0.058 | 0.683 |

(`null_silhouette.csv`, `scores.csv`.) Raw scores higher than Z even after its columns are shuffled, which destroys any real group structure. For Z, shuffling drops silhouette from 0.311 to 0.058, so the scaled silhouette does respond to real structure. Silhouette's own-space value is therefore not comparable across recipes. The common z-space silhouette ranks them in line with ARI (Raw 0.084, Z 0.311), but it is computed in the space Z optimises, so it is only a second view.

### 3.6 Choosing k without labels does not recover 7
| Recipe | Silhouette k (ARI) | Gap k (ARI) |
|---|---|---|
| Raw | 2 (0.040) | 12, rule not met (0.329) |
| Raw+PCA | 2 (0.040) | 3 (0.248) |
| Z | 3 (0.300) | 12, rule not met (0.504) |
| Z+PCA | 3 (0.300) | 5 (0.556) |

(`chosen_k.csv`, `scores.csv`.) Silhouette favours the biggest single cut: raw k = 2 separates the very large Bombay beans from the rest. The gap statistic chooses more clusters and gets closer to the varieties, and its best case, Z+PCA at k = 5, reaches 0.556. Neither criterion gives 7. This is why the main comparison is made at k = 7, with the chosen-k rows reported next to it.

### 3.7 Scaling also makes the result more stable
(`stability.csv`.) Single k-means starts are unstable for every recipe (worst pair 0.46 to 0.50), because one start can end in a poor local minimum: the worst start's J is 1.34 times the best for Raw and 1.12 times for Z. Under bootstrap refits of the full recipe (with its restarts), Z and Z+PCA reach a mean pairwise ARI of 0.97, and 100% of pairs are above 0.9. Raw reaches 0.90, with 49% of pairs above 0.9. In 30 bootstrap fits, Z+PCA kept 4 or 5 components, because 4 components hold 95.05%, just above the 95% threshold.

## 4. Decisions and why
- **The paper leads with ARI at k = 7 and its contrasts.** It is the only score that is comparable across recipes and has an interval. Silhouette and the chosen-k rows support it; they are not the verdict.
- **Purity is reported only as a plain reading of the crosstabs.** It is not part of the scripts, so the paper either cites it as counted from `crosstab_*.csv` or leaves it out.
- **Every number in the paper will come from a file under `results/`**, and the paper will name the file in its table and figure notes where that helps.

## 5. Problems found
- **Alishba's author name:** her 5 commits of 3 Dec show the author name `AlishbaSoftTeche` (her GitHub username) instead of `Alishba Abbas`. The email is correct (`1alishba2abbas@gmail.com`), so GitHub links the commits to her account. It does not affect any file.
- **Line endings:** the files in the handoff zip had Windows line endings, and Git stored them with plain line endings, the same as the rest of the repository. After that conversion, every file is identical to the handoff.
- **Open questions:** the gap rule not firing for Raw and Z, and Barbunya and Cali staying together, are limitations for the paper, not errors.

## 6. Main takeaway
Scaling decides the clusters and PCA does not. Without scaling, two area features hold 99.99% of the variance, so k-means and PCA both reduce to bean size. Z-scoring raises agreement with the varieties from 0.39 to 0.68, and the gain holds on every check. Silhouette rewards the raw, size-only clustering, even on shuffled data, so it cannot be used to choose between preprocessing recipes.

## 7. Hand-off
P4: this note is the outline of the paper's results and discussion. The tables in sections 3.3, 3.5 and 3.6, and Figures 2 and 3, are the core of the results section.
