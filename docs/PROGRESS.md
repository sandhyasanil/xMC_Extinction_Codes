# Progress: task-04 paper revision (MNRAS)

Task: `/home/vikram/dust/task-04-revision.md` (approved 2026-10-30). Plan: `/home/vikram/dust/xMC_Extinction_revision_plan.md`.
Earlier history (task-01 to 03, and task-04 set-up before T0): `xMC_autocal/xMC_Extinction_v2/xMC_Extinction/docs/`.

## Status (2026-10-30, evening): T3–T8 built and run; bootstrap/permutation running; waiting at Gate 3

Regenerate everything: `python revision/make_all.py` (the `t3fit` stage reruns only missing DE runs). The report is
`revision/REVISION_REPORT.md`. Nothing is committed or pushed.

### Gate 1 (decided 2026-10-30, recommended option each time; docs/DECISIONS.md)
C1 exclude Star 9 · C2 K/H out of the full-curve χ² · C6 scatter weights · C7 omit Sk −69 206 · C9 drop NPTS = 0 ·
C10 measurement-only errors · C11 x ≤ 8 · C8 email drafted (`revision/C8_email_draft.md`), not sent.

### T3–T8 (new code: fitlib.py, adopt.py, t3_fit.py, t3_summary.py, t4_kspace.py, t5_null.py, t6_ccm.py, t7_external.py,
t8_numbers.py, t8_tables.py, t8_figures.py, t8_check.py, t9_oldnew.yaml, README_template.md)
- 55 step-1 and 215 step-2/LOO runs, all converged. 1200 bootstrap/permutation runs in progress (`logs/t3_resample.log`).
- Adopted ΔR (A/A(V), UV): SMC 3.72 %, LMC 3.45 %, LMC2 2.79 %. Leave-one-out: 4.8, 4.5, 4.2 %.
- k-space ΔR: 23.2, 6.9, 21.6 %. The null in k-space (median R_phot of the others) does better: 18.8, 3.5, 7.7 %.
- **Stop: the LMC adopted b3 is at its bound (4.0).** ΔR is flat along the a3–b3 valley; options are in report §10.
- C5: fails P7 on ΔA (0.031 > 0.01) only; this equals the seed-to-seed spread.
- T6.3 CCM regression (code rebuilt): SMC χ²_avg 53, ΔR 11 % in-sample and 11.7 % LOO.
- T7: k-space fits for every external curve (5 have R_G24 outside [1, 8]).
- Tables `revision/tables/*.tex`, figures `revision/figures/*.pdf`, numbers.tex, proposed README `revision/README_proposed.md`.

### Waiting on Vikram (Gate 3)
LMC b3 stop; C3 (presenting R(V) recovery); C4 (SMC method); C5 (7 vs 9 parameters); the Table 4 scatter definition
(all calibrating sightlines, or without AzV 214 and SMC 5-398 as in the draft).

### T0
- Working copy `xMC_revision/` is a clone of Sandhya's main at `a5a8671`, on branch `revision`.
- Created `revision/`: `config.yaml` (P1–P9), `lib.py`, `data_io.py`, `make_all.py`, `report.py` + `report_template.md`,
  `environment.txt`, `out/`, `inputs/`.
- Inventory: md5 of the repo data, G24 FITS and G03 tables (`out/t0_inventory.json`).
- Read-only inputs:
  - `revision_inputs/`: draft, Sandhya clone, G24 Zenodo, G03 arXiv v1 tables, Sandhya's analysis tree
    (from ~/Downloads/MC Extinction Codes and Data.zip).

### T1 (`t1_reproduce.py`, `t1_map.yaml`, `t1_report.py`)
- Re-implemented Sandhya's table, χ², recovery and residual code with no file side effects. It matches
  `reproduce_paper.py` exactly.
- Ran it for the draft coefficients and the v21 SMC coefficients.
- Tables 1, 2 and 5 match cell for cell. Table 3 has one rounding slip (CCM χ² 7.35 printed as 7.4).
- All 201 in-scope prose numbers are mapped: OK 103, DEFINITION 32, CONFLICT 29, STALE-v21 21, UNVERIFIED 8,
  MISLABEL 4, EXTERNAL 4.
- Main cause: text not updated after the 20 Oct SMC coefficient change.
- The draft-number catalogue (`inputs/draft_numbers.csv`, 552 rows) was built by a subagent from the .tex; every
  prose row was checked against its line.

### T2 (`t2_audit.py`): see REVISION_REPORT §3. New findings beyond the plan
- **T2.9:** the SMC CSVs include G24 NPTS = 0 rows (≈ 100 per sightline, UNC = 0).
- **T2.10:** the SMC errors include σ_R propagated into every point. Measurement-only errors take the median χ²
  from 0.79 to 2.47.
- **T2.3:** there is no Lyα window. The SMC curves are truncated at x = 8.08–8.17, so no SMC data above that are
  used.
- **T2.4:** Sk −69 206 was digitised, but the curve is badly offset from G03's FM90 fit.
- **T2.5:** G03 LMC/LMC2 errors are identical and equal the SMC Bar errors shifted by 2 rows (arXiv v1; ApJ
  UNVERIFIED). The repo LMC average has a typo at x = 5.875.

## 2026-10-30 (later): message from Sandhya (re-run of task-01 `run_family.py`)
- She ran SMC step 2 with seeds 1–5 and maxiter 1000. She reports that her **seed 3** closely matches the numbers we sent.
  Ours: Table 1 = seed 1, which is identical at maxiter 300 and 1000 (converged at nit 305). Our maxiter-1000 seed 3 differs
  (e.g. γ 0.085 against 0.122). So her seeds do not reproduce ours one for one; diagnosis below.
- The files she sent do not contain her run.
  - `MC_autocal_for_Sandhya_20261008.zip` (md5 df34394c…, extracted read-only to
    `revision_inputs/sandhya_autocal_run_20261030/`) is the package we sent on 8 Oct, unchanged except for macOS metadata.
  - `binned_mr12-star09_ext_forecor_FM90.xlsx` is identical (md5) to the copy in `xMC_autocal`.
  - The repo `data/smc_sightlines/mr12-star09.csv` equals this xlsx to 1e-15.
- **Diagnosis**, from her run (`New xMC Extinction Working Codes.zip`, md5 c80a0a8c…, and `pip freeze output.txt`,
  extracted read-only to `revision_inputs/sandhya_run_20261030/`). There are two independent causes:
  1. **Different Star 9 file.** Her `common.py` hardcodes a local `.../Research Note/Analysis Codes/Binned SMC/binned_mr12-star09_ext_forecor_FM90.xlsx`.
     That file has 5 Å bins and 388 rows, 40 of them with a fractional error above 30 %; no cut is applied in the loader. It is
     the same as the copy in `revision_inputs/sandhya_source/`. The paper baseline is the 10 Å file (197 rows), which equals
     the repo CSV. Her message said she used the CSV; she did not.
  2. **Different environment.** Hers: Python 3.13, numpy 2.1.3, scipy 1.15.3 (macOS arm64). Ours: Python 3.12, numpy 1.26.4,
     scipy 1.13.1. Step 1 does not use Star 9, but its χ² per seed still differs (her χ²_min 1.97168 at seed 1, ours 1.97155
     at seed 3). So the DE trajectories are environment-dependent.
  - She also removed `provenance()` from `run_family.py` and `summarise_family.py`, so her JSONs carry no versions.
- **Effect.** All 10 maxiter-1000 runs (hers and ours) converge, with ΔR 3.79–3.80 %. Coefficients spread
  (γ 0.085–0.142, a3 −0.006 to −0.011). Against Table 1, the curve A/A(V) at x 3.3–8 differs by at most 0.25 % at R(V) 3.02
  and 1.3 % at R(V) 5.6 (her seed 2). No seed reproduces Table 1 digit for digit except our seed 1.
- This is the coefficient degeneracy behind P4 and T3: the exact Table 1 digits depend on seed and environment; ΔR does not.
- She invited Vikram as a GitHub collaborator, and plans a release with a Zenodo DOI. Advice pending to Vikram: wait for Gate 4.

## Next
- Vikram and Sandhya decide C1, C2, C6, C7, C9, C10 and C11 (REVISION_REPORT §5). Send C8 to K. Gordon. Ask
  Sandhya the UNVERIFIED items (§6).
- Then T3 (refit) with the chosen variants, T4, T5.1, T6, T7 → Gate 2.
