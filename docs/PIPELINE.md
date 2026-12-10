# The pipeline: what runs, in what order, and what it writes

## 1. In one picture

```
 data/Dry_Bean_Dataset.xlsx  (UCI copy; downloaded from UCI if missing)
        |
        v
 src/config.py          seeds and settings, fixed before the study
 src/data.py            load, keep labels apart, 80/20 split (seed 2026)
 src/pipelines.py       the four recipes: Raw, Raw+PCA, Z, Z+PCA
        |
        v
 STAGE 1  src/run_study.py        (Khizar, about 3.5 min)
        |   feature scale, PCA variance, k curves for k = 2..12,
        |   chosen k (silhouette, gap), rotation check, sensitivity checks
        |   writes: feature_scale, pca_variance, k_curves, chosen_k,
        |           sensitivity, run_info.json
        v
 STAGE 2  src/run_evaluation.py   (Alishba, about 2.5 min)
        |   reads chosen_k.csv; held-out silhouette (own and common space),
        |   ARI with 95% intervals, contrasts, stability, shuffled-data check
        |   writes: scores, contrasts, stability, null_silhouette,
        |           crosstab_Raw, crosstab_Z, evaluation_info.json
        v
 FIGURES  src/figures.py          (Alishba, a few seconds)
            reads k_curves, scores, null_silhouette, stability
            writes: results/figures/fig1..fig3
```

`notebooks/reproduce_study.ipynb` runs the same three steps in one file, with the code copied in from `src/` by `notebooks/build_notebooks.py`.

## 2. Setup (once)

```
conda env create -f environment.yml
conda activate msf_clustering
```

Python 3.12 with pinned numpy, pandas, scipy, scikit-learn and matplotlib. CPU only, no GPU. On Windows, set `OMP_NUM_THREADS=4` to avoid a scikit-learn memory warning for k-means.

## 3. Full run, in order

Run from the repository folder.

| Step | Command | Time on our laptop | Output |
|---|---|---|---|
| 0. Tests | `python -m pytest -q tests` | 2 s | `7 passed` |
| 1. Stage 1 | `cd src` then `python run_study.py ../results` | 198 s | stage-1 files in `results/` |
| 2. Stage 2 | `python run_evaluation.py ../results` | 158 s | stage-2 files in `results/` |
| 3. Figures | `python figures.py ../results` | about 5 s | `results/figures/*.png` |

Stage 2 stops with a clear message if `chosen_k.csv` is missing, so the order cannot be mixed up silently. Times are from 3 December 2026 (`results/run_info.json`, `results/evaluation_info.json`).

**Notebook route (Colab or Kaggle):** upload `notebooks/reproduce_study.ipynb` and run all cells. Without `data/` next to it, the data is downloaded from UCI, which can take a few minutes. Results are written to `results/` beside the notebook.

## 4. What each result file holds

| File | Written by | Holds |
|---|---|---|
| `feature_scale.csv` | stage 1 | Standard deviation and share of total variance of each raw feature |
| `pca_variance.csv` | stage 1 | Cumulative variance of the first 8 principal components, raw and z-scored |
| `k_curves.csv` | stage 1 | J, silhouette, gap and its standard error for each recipe and k = 2..12, on the fit part |
| `chosen_k.csv` | stage 1 | k chosen by silhouette and by the gap rule, and whether the gap rule fired |
| `sensitivity.csv` | stage 1 | ARI and silhouette at k = 7 for 10 other splits, duplicates removed, PCA at 90% and 99%, min-max scaling |
| `run_info.json` | stage 1 | Data facts, rotation check, settings, package versions, run time |
| `scores.csv` | stage 2 | Held-out J, silhouette (own and common space), ARI and its 95% interval, at k = 7 and at both chosen k |
| `contrasts.csv` | stage 2 | Paired ARI differences between recipes that differ in one factor, with 95% intervals |
| `stability.csv` | stage 2 | Pairwise ARI across 30 single-start runs and 30 bootstrap refits |
| `null_silhouette.csv` | stage 2 | Silhouette on real data and on shuffled data with no real groups |
| `crosstab_Raw.csv`, `crosstab_Z.csv` | stage 2 | Varieties against clusters at k = 7 |
| `evaluation_info.json` | stage 2 | Package versions and run time of stage 2 |

## 5. Reproduction checks

- 3 December 2026: the two-stage run reproduced the single-script run of 10 November in every file. Largest relative difference 4e-14, in `k_curves.csv` (floating-point rounding).
- 10 November 2026: a repeat run, a run on older packages (scikit-learn 1.4.2) and the notebook all matched to 1e-12.

## 6. Five-minute demo

1. `python -m pytest -q tests` and point at the leakage and rotation tests.
2. Open `results/chosen_k.csv`: neither silhouette nor gap finds 7.
3. Open `results/scores.csv`, rows with `k_source = k=7`: Raw has the highest own-space silhouette (0.529) and the lowest ARI (0.387). Z has 0.311 and 0.683.
4. Open `results/null_silhouette.csv`: Raw on shuffled data still scores 0.387.
5. Show `results/figures/fig2_scores_at_k7.png`.
