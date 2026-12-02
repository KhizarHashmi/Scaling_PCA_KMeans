# P0 - Proposal - Alishba

**Dates:** 21 Oct - 10 Nov 2026. **Written:** 3 Dec 2026, from the submitted proposal.

## 1. Goal
Plan how the clusters will be judged and how we will know a difference is real and not luck.

## 2. What was done
Planned the evaluation and stability parts of the proposal:
- Score on a held-out 20% that the scaler, PCA and k-means never see.
- Silhouette in two places: in each recipe's own space, and in one common z-scored space so recipes can be compared.
- ARI against the hidden varieties, used only after clustering.
- Stability: 30 single-start k-means runs and 30 bootstrap refits of the whole recipe.
- A shuffled copy of the data with no real groups, to see what silhouette gives when there is nothing to find.

## 3. Results (evidence)
No results at this stage; the proposal is a plan.

## 4. Decisions and why
- **Two silhouettes**, because a silhouette in raw units and one in z-scored units measure distance differently, so their values cannot be compared directly.
- **ARI rather than accuracy**, because cluster numbers are arbitrary. ARI does not care which cluster is called 0 or 1, and it is 0 for chance agreement.
- **Shuffled-data check**, because a high silhouette on data with no structure would show that silhouette can be fooled.

## 5. Problems found
Labels must never reach the clustering step, or the study is no longer unsupervised. In the code, they are separated at load time and used only in the scoring functions.

## 6. Main takeaway
Each claim we make will rest on held-out numbers with an interval or a repeat, not on one run.

## 7. Hand-off
These choices become `src/evaluation.py` and `src/stability.py` in P1.
