# Phase Plan

The work follows the roles in our submitted proposal:

- **Khizar:** data loading, preprocessing pipelines, the baseline, and choosing k.
- **Alishba:** stability checks, silhouette analysis, and evaluation against the hidden labels.
- **Both:** the mathematics, interpretation, paper and presentation.

Each of us commits our own work from our own account, on our own branch (`khizar`, `alishba`). The branches are merged into `main` at the end.

| Phase | Dates | Khizar (branch `khizar`) | Alishba (branch `alishba`) |
|---|---|---|---|
| **P0** Proposal | 21 Oct - 10 Nov 2026 | Data source, licence and download; run-time feasibility on the laptop | Evaluation and stability plan: held-out scoring, ARI, silhouette in two spaces, shuffled-data check |
| **P1** Feasibility checkpoint | 10 - 18 Nov 2026 | `config.py`, `data.py`, `pipelines.py`, `selection.py`, `tests/test_pipelines.py` | `evaluation.py`, `stability.py`, `tests/test_evaluation.py`, checkpoint notebook and its builder |
| **P2** Full experiment | 3 Dec 2026 - | Stage 1, `run_study.py`: feature scale, PCA variance, k curves and chosen k, rotation check, sensitivity checks | Stage 2, `run_evaluation.py`: held-out scores with intervals, contrasts, stability, shuffled-data check, crosstabs |
| **P3** Figures and results | after P2 | Results synthesis: what each number shows and where it comes from | `figures.py`, the three figures, the full reproducible notebook |
| **P4** Paper and presentation | dates from sir | Paper and slides, shared | Paper and slides, shared |

Stage 2 reads the chosen k written by stage 1, and the figures read both. So within a phase Khizar's part is committed first, then Alishba's.

## Where notes go

`docs/phases/P<n>_<name>/NOTES_khizar.md` on branch `khizar` and `docs/phases/P<n>_<name>/NOTES_alishba.md` on branch `alishba`. Use `NOTE_TEMPLATE.md`. Every number in a note cites the file under `results/` it comes from.

Notes for P0 and P1 were written on 3 December 2026, after sir's go-ahead, from the proposal, the checkpoint note and the Git history. They describe work done between 21 October and 18 November.
