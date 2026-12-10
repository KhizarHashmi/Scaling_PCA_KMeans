# P0 - Proposal - Khizar

**Dates:** 21 Oct - 10 Nov 2026. **Written:** 3 Dec 2026, from the proposal and the pilot log.

## 1. Goal
Choose a dataset with a clear licence, check that it loads and is usable, and check that the planned design runs on a laptop CPU in reasonable time.

## 2. What was done
- Picked the UCI Dry Bean Dataset (Track 3 allows any suitable public tabular data). Page: https://archive.ics.uci.edu/dataset/602/dry+bean+dataset, DOI 10.24432/C50S4B, licence CC BY 4.0.
- Downloaded the archive and recorded its SHA-256 (`0a64eff5...c06f`). The Excel file inside has SHA-256 `a9efa697...f714` (`data/README.md`).
- Loaded it and checked rows, columns, missing values, duplicates and classes.
- Ran a one-off timing trial of the full design before writing the compute line of the proposal.

## 3. Results (evidence)
- 13,611 beans, 16 numeric shape features, 7 varieties, 0 missing values, 68 duplicate rows (`results/run_info.json`, `data`).
- Largest feature standard deviation is about 49 million times the smallest (`run_info.json`, `std_ratio`). This is the fact the whole question rests on.
- Timing trial: 198 s on the laptop (16 logical cores, 32 GB RAM, no GPU used). The proposal says "under 10 minutes".

## 4. Decisions and why
- **Dry Bean** over other tabular sets: real measurements in very different units, enough rows for a 20% hold-out, and known labels we can hide.
- **Keep the 68 duplicates** in the main run, because the data should stay as published. Removing them is a sensitivity check in P2.
- **No stratified split**, because stratifying uses the labels.

## 5. Problems found
The UCI download took several minutes. We keep an unchanged copy in `data/`, as CC BY 4.0 allows.

## 6. Main takeaway
The data is clean, licensed and small enough that the full design runs in minutes on a CPU.

## 7. Hand-off
Data facts and the fixed split seed (2026) go into `src/config.py` and `src/data.py` in P1.
