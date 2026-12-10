# P1 - Feasibility checkpoint - Khizar

**Dates:** 10 - 18 Nov 2026. **Written:** 3 Dec 2026, from the checkpoint note and the Git history.

## 1. Goal
Show that the data loads, the four recipes work without leakage, the raw baseline runs, and k can be chosen without labels.

## 2. What was done
Committed on `khizar` on 18 Nov 2026:
- `src/config.py`: every seed and setting fixed before the study (split seed 2026, 20% hold-out, k = 2..12, 10 restarts, 95% PCA variance, 20 gap reference sets).
- `src/data.py`: read the local copy or download from UCI; separate labels from features; plain random 80/20 split.
- `src/pipelines.py`: the four recipes as one preprocessing pipeline each (scaler, then PCA); one shared k-means setting (k-means++, 10 restarts, seed 0); the rotation check.
- `src/selection.py`: J, silhouette and gap for every k on the fit part; silhouette picks the k with the highest score; the gap rule of Tibshirani et al. (2001) picks the smallest k with Gap(k) >= Gap(k+1) - s(k+1).
- `tests/test_pipelines.py`: 6 tests. The scaler learns from the fit part only; Raw changes nothing; PCA keeps at least 95%; the recipes are exactly the 2 × 2; full-rank PCA leaves J and the clusters unchanged; the gap rule on two small examples.

Command: `python -m pytest -q tests` gives `7 passed` together with Alishba's test.

## 3. Results (evidence)
From `notebooks/checkpoint.ipynb`:
- Fit part 10,888 beans, held-out part 2,723.
- Raw baseline at k = 7 fits in about 0.2 s, J = 4.678 × 10^11.
- Standard deviations run from 29,226 (ConvexArea) and 28,788 (Area) down to 0.0006 (ShapeFactor2).

## 4. Decisions and why
- **Preprocessing inside a pipeline fitted on the fit part only**, so the held-out beans never influence the scaler or PCA. A test checks this.
- **One k-means setting for every fit**, so recipes differ only in preprocessing.
- **Gap rule returns whether it fired.** If it never fires inside k = 2..12 we report the largest k and say so, rather than claim a choice that was not made.
- **Rotation check as a code test:** full-rank PCA only rotates the centred data, so J must stay the same. If it did not, the code would be wrong.

## 5. Problems found
On Windows, k-means warns about a memory leak in the maths library with many threads. Setting `OMP_NUM_THREADS=4` removes it. Results do not change.

## 6. Main takeaway
The pipeline parts are in place and tested, and the baseline runs in under a second.

## 7. Hand-off
Alishba's evaluation and stability code uses `transform_pair` and `kmeans` from `pipelines.py`. Her branch starts from `khizar` so both parts run together.
