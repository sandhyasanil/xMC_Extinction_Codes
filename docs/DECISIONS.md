# Decisions log: task-04 paper revision

Decisions before T0 (approval of P1–P9, MNRAS, Zenodo download) are logged in
`xMC_autocal/xMC_Extinction_v2/xMC_Extinction/docs/DECISIONS.md` (2026-10-30 entries).

## 2026-10-30: T0–T2, choices made while executing (no methodology change; reported here for review)
- **Inputs.** Sandhya's original analysis tree was extracted read-only from Vikram's ~/Downloads zip to
  `revision_inputs/sandhya_source/` (md5 in config). Reason: the digitised G03 curves in E(λ−V)/E(B−V), the
  Sk −69 206 curve and the binning code exist only there.
- **G03 tables.** A subagent took them from the arXiv v1 e-print source (md5 in `revision_inputs/g03_arxiv/tables/README.md`).
  The published ApJ version was not checked.
- **T1 χ² definitions.** All follow Sandhya's scripts (`fixed_rv_chi2.py` UV-only, n_par = 0; Table 2 with dof N − 1 at
  nominal R(V)). They are reported, not replaced. Task-01's χ² definition is reported alongside where the draft uses it (App. A).
- **T2.2 option (b).** Implemented as Sandhya's own 10 Å plain-mean binning (`smc_steep_sightline_bin.py`) applied to
  every SMC sightline. `b2` adds the 30 % cut after binning; for the 15 non-Star-9 sightlines it equals `b1`.
- **T2.6.** Recomputed from the digitised curves (k/R_phot + 1), the only per-sightline NIR data in hand. The draft
  cites G03 photometry; that route was not attempted (needs G03 Table A1 photometry and intrinsic colours): UNVERIFIED.
- **New audit items T2.9 and T2.10** (not in the plan). They were found while reconstructing T2.1, are reported with
  their effect on the draft numbers, and are raised as decisions C9 and C10. Nothing was changed.
- **Truncation (T2.3).** Reported as found. Proposed as decision C11.

## 2026-10-30: Gate 1 decisions (Vikram, answering for Vikram and Sandhya; logged BEFORE any T3 run)
All seven Gate 1 decisions took the recommended option:

| # | Decision |
|---|---|
| C1 | **Exclude MR12 Star 9** from the SMC calibration (G24 R(V) = 2.92 ± 1.90; R_phot unconstrained). SMC calibrates on 15 sightlines. Star 9 is reported only as a non-calibrating sightline (T7). |
| C2 | **LMC K and LMC2 H average points**: plotted as printed, **excluded from the full-curve χ² of the average**, with a footnote. The UV coefficients are unaffected (χ²_avg and the inner fit are UV-only). |
| C6 | **LMC/LMC2 averages weighted by errors from the sightline scatter**: at each average x, std (ddof = 1) / √n of the calibrating sightlines' A/A(V), linearly interpolated, using only sightlines that cover that x. Unweighted and G03-printed-error fits are run as comparison variants (report only). |
| C7 | **Sk −69 206 omitted** (9 LMC sightlines). The text states that the digitised curve failed the check against G03's FM90 fit. |
| C8 | Email to K. Gordon: the agent drafts it (`revision/C8_email_draft.md`); Vikram sends. |
| C9 | **Drop G24 NPTS = 0 rows** from every SMC curve. |
| C10 | **SMC per-point errors are measurement only**, err = UNC / R_phot. σ_R is handled separately (T4.4). |
| C11 | **x ≤ 8 for all fits, ΔR and χ²_avg, in all families**; the per-sightline truncation goes. Model `X_RANGE` stays 8.7 until Gate 4, and the text calls x > 8 an extrapolation. T3.6 (x ≤ 8.7) stays a comparison-only variant. |

Implementation consequences (they follow from the decisions; recorded so nothing is silent):
- **SMC sightline data are rebuilt from the G24 FITS** in revision code: forecor curves, A/A(V) = k/R + 1 with
  R = header RV (equal to `smc_published_rv.csv`), NPTS = 0 dropped (C9), err = UNC/R (C10). `data/` is unchanged until Gate 4.
- **Quality cut**: 30 % on the fractional error |err/(A/A(V))|, now with the C10 measurement-only error. Against the draft
  (σ_R-inclusive) cut this adds one point (AzV 23, H) and removes none; no UV point is cut either way (checked 2026-10-30).
- **SMC average**: `data/smc_average_g24.csv`, unchanged. Its errors are already measurement only (checked against the G24
  BANDEXT UNC/R). Its UV rebinning stays UNVERIFIED (T2.7).
- **LMC/LMC2 averages**: read from G03 arXiv Table A4 (`revision_inputs/g03_arxiv/tables`), not from `data/`. This corrects
  the repo typo at x = 5.875 (2.589 against 2.598; T2.5). The ApJ table is still UNVERIFIED.
- **LMC/LMC2 sightlines**: the repo CSVs, which equal the digitised E(λ−V)/E(B−V) divided by R_phot, plus 1, to 9e-16 (T2.8).
  k is recovered as R_phot·(A/A(V) − 1). So T4 uses the digitised quantity, k itself.
- **Step 1 reuse**: χ²_min (step 1) depends on the average and its errors only. It is computed once per family and variant,
  and reused for LOO, bootstrap and permutation (P6). For C6 that includes the scatter errors from the full calibrating sample.

## 2026-10-30: Gate 2 settled in advance (Vikram: "do everything so that we can finalize the paper")
- Gate 1 fixed every variant choice, so T3.8 (bootstrap) and T5.2 (permutation) run on the **adopted variant of each
  family only**, with P6 settings. The cost is about 1–2 h on 16 cores (task-01 SMC runs took about 45 s at maxiter 1000).
- Interpretations fixed before running, because the plan is ambiguous here:
  - **T5.2 permutation**: R_phot is shuffled among a family's sightlines, and each curve is re-derived as
    A/A(V) = k/R_perm + 1 (errors UNC/R_perm), so the normalisation effect is the same in the real and the permuted data.
    Only the link between curve shape and R(V) is broken. Shuffling the labels alone would leave the true R(V) encoded in
    the normalisation and make the test trivially passed. Step 2 is rerun (seed 1), and ΔR is computed against R_perm in
    A/A(V) and k-space. p = (1 + #{ΔR_perm ≤ ΔR_real}) / (N + 1).
  - **T5.1 null in k-space**: A/A(V)_null = 1 + k̄/R becomes k_null = k̄ in k-space, which carries no R(V). The k-space
    null is therefore the constant predictor R_null = median R_phot of the other sightlines (leave-one-out). The
    A/A(V)-space null is fitted as specified.
  - **T4.4 (P8)**: the coefficients stay fixed at the adopted values. For each of 1000 R_phot draws, A/A(V) and its
    errors are re-derived from k, and every sightline's R(V) is refitted. ΔR is taken against the drawn R_phot.
- **Comparison variants (report only, never adopted):** SMC 7-parameter form (fa2 = fb2 = 0, T3.7); x ≤ 8.7 for each
  family (T3.6); LMC/LMC2 unweighted and with G03-printed errors (C6 alternatives).

## 2026-10-30: T6.3 CCM regression implementation (fixed before running; the draft's code is missing, UNVERIFIED item 6)
- Bins of 0.1 µm⁻¹ over 3.3–8.0. In each bin, a sightline's A/A(V) is its inverse-variance mean (SMC) or plain mean
  (LMC/LMC2). Each bin then gets a weighted linear regression A/A(V) = a + b/R_phot across sightlines (σ from the SMC
  bin errors; LMC/LMC2 unweighted, with σ(a), σ(b) from the residual scatter). A bin needs at least 3 sightlines.
- The UV form is fitted to a(x) and b(x) together (shared γ, continuity, P3 bounds, SMC fa2 and fb2 ±1e-4) with
  `scipy.optimize.least_squares`, from γ starts {0.01, 0.03, 0.1, 0.3, 1}; the lowest cost wins. No bump constraint, as in CCM.
- Leave-one-out (SMC) reruns both steps without the held-out sightline. In-sample and out-of-sample metrics are
  computed as for the adopted procedure. χ² against the published average uses the task-01 definition.

## 2026-10-30: T7.1 data rule (found while running T7; no threshold set after seeing results)
- Five of the 16 non-calibrating G24 curves have a photometric R(V) outside the [1, 8] fitting range: ngc330-110 (−1.00),
  smc5-082923 (−0.49), AzV 462 (0.06), ngc330-114 (0.57), ngc330-116 (0.92). A/A(V) = k/R + 1 is meaningless for them.
- T7.1 therefore fits **every** external curve in k-space (UV 3.3 < x ≤ 8, NPTS = 0 dropped, weights 1/UNC², R free
  in [1, 8]), which does not use R_phot. The best family is the one with the lowest k-space reduced χ².
  A/A(V) fits (the calibration's data rules) are added only where 1 ≤ R_G24 ≤ 8, the existing R(V) bound.
- No fractional-error cut is applied in k-space. The 30 % cut is defined on A/A(V) and needs R_phot; in the calibration
  set it removed no UV point.

## 2026-10-30: Gate 3, part 1 (Vikram; recommended option each time; C3 waits for the permutation runs)
- **LMC b3 stop**: keep P3 and P4 as pre-registered (adopted seed 2, b3 = 4.0, at the bound). The text states that the
  LMC a3 and b3 are individually unconstrained: only a3 + b3/R(V) over 3.15–3.96 is. The bootstrap ranges show it. No rerun.
- **C4**: the SMC keeps the adopted two-step DE method. Sec. 4 justifies it with the T6.3 out-of-sample comparison.
- **C5**: keep 9 SMC parameters, per P7 (fails on ΔA only). The text states that fa2 and fb2 are limited to ±1e-4 and
  contribute at most 3.4e-4 to A/A(V) (`exploration/scatter_excluding_failures.txt`).
- **Scatter definition (T8.4)**: all calibrating sightlines, as set in config. AzV 214 and SMC 5-398 stay listed as
  known problems. The draft's exclusion gives 0.12 / 0.45 (SMC, x = 4 / 8), for reference only.

## 2026-10-30: Gate 3, part 2, and Gate 4 (Vikram; recommended option each time)
- **C3**: the paper presents the curves as a calibrated interpolation (plan B1/B5). Recovered R(V) is a calibration
  property. Sec. 5.4 reports the T4/T5 numbers (k-space, null, permutation p = 0.13 / 0.44 / 0.24 in A/A(V)) without claiming
  that the UV shape carries R(V) information.
- **Bootstrap stop** (15 LMC and 7 LMC2 replicates hit maxiter on a ΔR ≈ 0 plateau): Table 1 ranges use all 200 replicates
  (P6). The report also gives converged-only ranges as a sensitivity check.
- **Gate 4**: apply the adopted coefficients to SMC.py / LMC.py / LMC2.py and regenerate `data/`, then commit locally on
  `revision`. The revision/ work and the model files + data/ go in separate commits. No push.
- **Part B**: the agent prepares a FIND/REPLACE package (`revision/PAPER_EDITS.md`, TASK-03 format) using the numbers.tex
  macros, plus the MNRAS items. The agent does not edit the .tex.
- **Coefficient precision (Gate 4 implementation; set from a test of 4, 5 and 6 significant figures before writing the
  files).** Model files and Table 1 carry **5 significant figures**: a2..γ rounded, then a1 and b1 rounded from the
  continuity values. The rule is the fewest significant figures with continuity < 1e-4 (P9) and a maximum change of the curve
  below 1e-4 relative. With 5: continuity ≤ 1.9e-5, curve ≤ 1.0e-5 relative, ΔR change ≤ 0.0006 pp. (With 4, SMC and
  LMC continuity fails at 2–3e-4, and SMC fa2 = 1.4e-5 would print as 0.0000 to four decimals.)
- **Gate 4 data/ (gate4_apply.py)**: data/ now holds the Gate 1 SMC curves (x, A/A(V), err, k, unc, band), the
  non-calibrating G24 curves for T7 (`smc_external/`), and the G03 arXiv A4 averages. Read back with exact round-trip, the
  inputs are bit-identical to the FITS-based ones used for every DE run (checked).
- **σ(R_phot) of the SMC** now comes from `data/smc_published_rv.csv` (the draft's Table 5 values) instead of the FITS
  header RV_UNC; the two differ by ≤ 1.3 %. This affects only z-scores, Table 5 ± values and the T4.4 draws; registry texts
  changed by at most 0.1 (listed in the Gate 4 commit). Which of the two equals the published G24 table: UNVERIFIED.
- Baseline stages (pipeline, T0–T2) now run from a git worktree of a5a8671, so they keep describing the 29 Oct draft
  (checked identical, provenance excluded).

## 2026-10-30: Part B edit package (PAPER_EDITS.md): content choices, for the authors to accept or change
- All numbers are macros. Literal numbers kept in the proposed text are definitions (3.3, 8, nominal R(V), R(V) ranges)
  or published external values (G03 0.030 / 0.097, dust_extinction 0.100 / 0.150, G03 bump centres, LMC2 widths).
- **Appendix A (trade-off method) is replaced by "Robustness of the calibration".** The trade-off numbers came from the
  pre-revision data and were not recomputed.
- **The "≈170 sightlines" claim (Summary item 6) is dropped**: it was computed on the pre-revision data. The authors can
  re-run `xMC_autocal` F2 on the new data if they want it back.
- Not added without verification (FLAGs): the Brands et al. (2023) caveat, G24 x0 = 4.59, G03 R(V) of AzV 456
  (2.05 ± 0.17, from the plan), the published ApJ G03 Table 4.
- Table 1 = the model-file values exactly (5 significant figures, `gate4_apply.coef_tuples`).
