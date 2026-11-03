# Progress: task-04 paper revision (MNRAS)

Task: `/home/vikram/dust/task-04-revision.md` (approved 2026-10-30). Plan: `/home/vikram/dust/xMC_Extinction_revision_plan.md`.
Earlier history (task-01 to 03, and task-04 set-up before T0): `xMC_autocal/xMC_Extinction_v2/xMC_Extinction/docs/`.

## Status (2026-10-30, night): all gates passed; paper edit package ready; local commits only, nothing pushed

Regenerate: `python revision/make_all.py`. The baseline stages use a worktree of a5a8671, and `t3fit` reruns only missing
runs. The report is `revision/REVISION_REPORT.md`. Branch `revision` holds local commits only.

### Decisions (all in docs/DECISIONS.md)
- Gate 1: C1 exclude Star 9 · C2 K/H out of the full-curve χ² · C6 scatter weights · C7 omit Sk −69 206 · C9 drop NPTS = 0 ·
  C10 measurement-only errors · C11 x ≤ 8.
- Gate 3: LMC b3 at its bound kept and reported · C3 calibrated interpolation · C4 adopted method · C5 keep 9 parameters ·
  scatter over all calibrating sightlines · bootstrap includes all replicates.
- Gate 4: model files and data/ updated (5 significant figures), committed separately.

### Results (adopted)
- ΔR (A/A(V), UV), in-sample / leave-one-out:
  - SMC 3.7 / 4.8 %;
  - LMC 3.4 / 4.5 %;
  - LMC2 2.8 / 4.2 %.
- Permutation p (A/A(V)): 0.13 / 0.44 / 0.24.
- k-space ΔR: 23 / 6.9 / 22 %, against a constant-R null of 19 / 3.5 / 7.7 %.
- SMC median χ² at R_phot: 1.91 (8 of 15 below 2); CCM MW: 11.4.

### Part B
- `revision/PAPER_EDITS.md`: 54 FIND/REPLACE edits using the macros.
- `revision/t9_edits_check.py`: all 51 non-FLAG edits apply cleanly and the preview compiles (19 pages, abstract 240 words).
  The only LaTeX errors are already in the draft (`\iint`).

### Package for Sandhya (2026-10-30)
- `/home/vikram/dust/xMC_Extinction_revision_for_Sandhya_20261030.zip` (12.8 MB) holds a git clone of `revision` (origin =
  her GitHub repo), `GUIDE_FOR_SANDHYA.html` (built by `revision/t9_guide.py`), `background/` (plan, task prompt) and
  README.txt.
- Tested: a clean clone with `make_all.py --release` reproduces all numbers, numbers.tex and tables exactly. A DE fit
  rerun from scratch gives bit-identical coefficients with the pinned versions. Every guide exercise was run on a fresh
  copy.
- The guide is also published as a private artifact: https://claude.ai/artifact/Q6DZavryLzxmx9Szfokm4L

### Next (human)
1. Vikram reviews the report and the edits.
2. Send the reply to Sandhya (environment and file mismatch), the Gate 1–4 summary, and the C8 email to Gordon
   (`revision/C8_email_draft.md`).
3. With Vikram's OK, push `revision` and open the PR to Sandhya's repo.
4. Sandhya applies the edits, rewrites the prose, and makes the release; then the Zenodo DOI goes into E47.

## Status (2026-11-03, morning): Part 5 done on `check-nov` (paper edits for Sandhya's 3 Nov .tex)
- Draft: `/home/vikram/dust/mnras_template.tex` (3 Nov 08:13, md5 4960e1dc…; not committed), now `baseline.draft_tex`.
  Support files (cls, bst, bib, figs) from the 29 Oct folder (DECISIONS 2026-11-03).
- **5.1 t8_check:**
  - 151 of 357 macros used; 347 literal numbers (`out/t8_check.json`), classified in `PAPER_EDITS_nov.md` N25.
  - Three macros used by the draft no longer exist (`\AzvLmctwoChi`, `\AzvLmctwoRv`, `\AzvLmctwoRvErr`; retired by C12).
- **5.2 `revision/PAPER_EDITS_nov.md`:** 26 entries (23 edits, 3 FLAG). They cover:
  - abstract, Valencic "but see FM07" (Sec. 1, Sec. 3; the "within 3σ" wording is flagged UNVERIFIED);
  - Sec. 2 counts, the R(V) bounds, the Fig. 3 caption (C14), the macro spacing;
  - Sec. 5.6 in k-space with the null model and the permutation, citing Table 3;
  - the Fig. 7 caption, Sec. 6.2 and the Fig. 8 caption (C12), the Sec. 6.3.2 LOO, Summary (ii)/(iv)/(v), Appendix A (C13).
  - The Table 3 caption (p definition) is in the generated table.
- **5.3 t9_edits_check:**
  - Every FIND matches once; no overlaps.
  - The preview has no undefined control sequences, references or citations. LaTeX errors: only the old `\iint` ones.
  - Abstract 241 words; 20 pages.
  - t8_check on the preview: 199 macros used, 317 literals, no unknown macros (`out/t8_check_preview.json`).
- **The brief's "no H or K" for the SMC is wrong:** H survives the cut in AzV 23 (`\SmcNKeepH` = 1). The text uses the macros.

## Status (2026-11-03, night): C12–C14 and Part 4 done on branch `check-nov`; Part 5 (paper edits) NOT started
Branch `check-nov` (from `revision`), local commits only. `revision` and `main` untouched. `python revision/make_all.py`
reproduces everything from the stored runs (71 s).
- **C12 (AzV 456, Table 4 = `tables/table3_azv456.tex`, Fig. 8 in E(λ−V)/E(B−V)).**
  - (a) R(V) known, χ²_ν at R_G24: LMC2 8.3, CCM 19.7, LMC 118.1, SMC 123.8.
  - (b) R(V) unknown, k-space UV: LMC2 R 2.871 ± 0.024 [0.067], χ²_ν 7.8 (+20 % from R_G24); LMC 3.435, 10.6; CCM 2.598,
    18.3; SMC 5.488, 55.5. (c) full curve: same ranking as (b).
  - Best curve the same in (a) and (b); the order of LMC and CCM is not. No R(V) bound hit.
  - The old A/A(V) R-free AzV macros are retired (report-only in numbers.json). PAPER_EDITS.md E37/E39 use the C12 macros.
- **C13 (injection, 100 sets × 5 DE seeds, all converged).** ΔR median [16–84]: A/A(V) 6.9 [4.6, 10.0] %, k 32.9
  [21.3, 48.9] %. Sets at or below the real SMC 3.7 %: 7 of 100. Flags: 4 sets (1 coefficient at a bound, 3 A/A(V) R hits);
  41 sets with a k-space R hit. Kept in the numbers, as pre-declared.
- **C14 (Fig. 3).** ⟨k⟩ 4.29 / 4.99 / 4.44; variance explained by 1 + ⟨k⟩/R: 64 / 21 / 65 %.
- **Part 4.** p counts n (A/A(V)) 26 / 87 / 47 of N = 200 (k: 29 / 95 / 109). Scatter growth x = 8 / x = 4: 3.2 / 5.5 / 2.3.
  The Sec. 5.6 k-space macros were already registered.
- **Fix:** make_all.py now merges numbers.tex before the t9 edit check (before, the preview used the previous run's macros).
- **Part 5 not done:** the task gave `<PATH>` for Sandhya's .tex; no new .tex is on disk (only the Nov 2 PDF).
  Next: get her .tex → set `baseline.draft_tex`, `t8_check.py`, write `revision/PAPER_EDITS_nov.md`, `t9_edits_check.py`.

## 2026-11-02: check_nov (verification and exploration; report `revision/exploration/check_nov/REPORT.md`)
Run on `revision` at 0083c46, pinned environment; nothing in the pipeline changed. Committed on branch `check-nov`.
- **Permutation stage:** does exactly what DECISIONS says (all 600 stored perm records reproduced). The Table 3 caption calls
  p a "fraction"; the code computes (1 + n)/(N + 1).
- **Null model:** the A/A(V) null returns R_phot × (amplitude ratio) exactly, so its ΔR measures the spread in UV amplitude,
  not an R(V)-free baseline. Only the k-space null (median R_phot of the others) is information-free.
- **AzV 456:** Table 4 / Fig. 8 are A/A(V) fits built with R_G24 = 2.39. In k-space LMC2 still ranks first, but at
  R = 2.87 (UV), not 2.25.
- **FM07-style figure:** the A(2400)/A(V)–1/R correlation is reproduced by permuted labels; the line 1 + ⟨k⟩/R alone explains
  64 / 21 / 65 % of the variance.
- **Nov 2 draft (PDF only):** stale Sec. 6.3.2 LOO numbers, Sec. 5.6 still in A/A(V), Summary (ii)/(iv)/(v) issues,
  Fig. 7 caption, abstract "E(B−V)". A real T8.6 check needs the .tex.
- **Injection (one realisation):** a zero-information SMC set gives ΔR 6.0 % (A/A(V)) and 38.7 % (k).
- Follow-up: decisions C12 (AzV 456 inverse example), C13 (injection distribution), C14 (Fig. 3 reference line).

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
