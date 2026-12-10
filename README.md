# Does Scaling Decide the Clusters?

Feature scaling and PCA in k-means on the UCI Dry Bean data. Semester project for Mathematical and Statistical Foundations, Fall 2026, FAST-NUCES.

Khizar Mohammad Hashmi (26I-8009), Alishba Abbas (26I-8032), MDS-1A.

- **Paper:** [`paper/26I-8009_26I-8032_Paper.pdf`](paper/26I-8009_26I-8032_Paper.pdf)
- **Run everything in Colab:** [open `notebooks/reproduce_study.ipynb` in Colab](https://colab.research.google.com/github/KhizarHashmi/Scaling_PCA_KMeans/blob/main/notebooks/reproduce_study.ipynb), then Runtime → Run all (about 10 minutes on CPU; the data is downloaded from UCI)
- **Slides:** [`presentation/`](presentation/)

## Question

How do z-score scaling and PCA change the clusters k-means finds on the Dry Bean data, and does the silhouette score favour the same pipeline as the hidden variety labels?

## Design

Four recipes in a 2 × 2 design, all clustered with k-means (k-means++, 10 restarts):

| | No PCA | PCA keeping 95% of variance |
|---|---|---|
| No scaling | Raw (baseline) | Raw+PCA |
| Z-score scaling | Z | Z+PCA |

The scaler and PCA are fitted on 80% of the beans. Everything is scored on the held-out 20%. The variety labels are used only after clustering, for ARI.

## How to run

```
conda env create -f environment.yml
conda activate msf_clustering
python -m pytest -q tests
cd src
python run_study.py ../results        # stage 1, about 3.5 minutes
python run_evaluation.py ../results   # stage 2, about 2.5 minutes, needs stage 1
python figures.py ../results
```

CPU only, no GPU. `notebooks/reproduce_study.ipynb` does the same in one self-contained notebook for Colab or Kaggle. Step-by-step details and what each result file holds: `docs/PIPELINE.md`.

## Layout

| Path | What it is | Owner |
|---|---|---|
| `src/config.py` | Seeds and settings fixed before the study | Khizar |
| `src/data.py` | Loading and the 80/20 split | Khizar |
| `src/pipelines.py` | The four recipes, the shared k-means fit, the rotation check | Khizar |
| `src/selection.py` | Choosing k with silhouette and the gap statistic | Khizar |
| `src/run_study.py` | Stage 1: feature scale, PCA variance, chosen k, rotation check, sensitivity checks | Khizar |
| `src/evaluation.py` | Held-out silhouette, ARI with interval, shuffled-data check | Alishba |
| `src/stability.py` | Restart and bootstrap stability | Alishba |
| `src/run_evaluation.py` | Stage 2: held-out scores, contrasts, stability, shuffled-data check | Alishba |
| `src/figures.py` | The three figures | Alishba |
| `tests/` | Leakage, PCA, rotation, gap rule (Khizar); shuffle (Alishba) | Both |
| `notebooks/` | Checkpoint notebook, full notebook and the script that builds them from `src/` | Alishba |
| `results/` | Every number we report, from the scripts above | Both |
| `docs/` | Pipeline guide, phase plan and phase notes | Both |
| `paper/` | The final paper (PDF) | Both |
| `presentation/` | The slides used in the presentation video | Both |

## Data

UCI Dry Bean Dataset, Koklu and Ozkan (2020), DOI 10.24432/C50S4B, licence CC BY 4.0. See `data/README.md`.
