# check_nov: verification and exploration (2026-11-02)

Branch `revision` at 0083c46, pinned environment (Python 3.12.2, numpy 1.26.4, scipy 1.13.1). Exploration only: nothing in
`config.yaml`, the model files, `data/`, `numbers.*`, `tables/`, `runs/main/`, `out/` or the paper was changed (checked:
`git status` shows only the two new folders below; `out/*.json`, `numbers.*` and `tables/` keep their 30 Oct timestamps).
Nothing committed.

New files, all in `revision/exploration/check_nov/` except the injection runs:
- `config_check_nov.yaml`: every setting used here (window, replicate, seeds), fixed before running.
- `task1_perm_check.py` → `task1_perm_check.json`
- `task2_fm07.py` → `fig_fm07_{SMC,LMC,LMC2}.{pdf,png}`, `task2_fm07.json`, `task2_fm07.log`
- `task3_null_check.py` → `task3_null_check.json`, `task3_null_check.log`
- `task4_azv456.py` → `task4_azv456.json`, `task4_azv456.log`
- `task5_t8_check.py` → `t8_out/t8_check.json`, `task5_registry_match.json`
- `draft_nov2/nov2_{raw,layout}.txt`: pdftotext of Sandhya's 2 Nov PDF (draft content; do not commit).
- `task6_injection.py` → `task6_injection.json`, `task6_synthetic.npz`, `task6_injection.log`; runs in
  `revision/runs/exploration_injection/SMC/` (the location you asked for; outside check_nov).

Run any script with `python revision/exploration/check_nov/<script>.py`.

---

## 1. Permutation stage (read-only)

### Quoted lines

**(a) R_phot is shuffled among the calibrating sightlines.** `t3_fit.py`:
```
89          S = F.sightlines(fam)                                   # calibrating set: config exclusions applied
 ...
99          elif j["stage"] == "perm":
100             perm = replicate(fam, "perm", j["rep"], len(S))
101             rvs = [s["rv_pub"] for s in S]
102             S = [F.rederive(s, rvs[perm[i]]) for i, s in enumerate(S)]
103             rec["permutation"] = perm
```
and the permutation itself (`t3_fit.py` 61–68):
```
64      tag = {"boot": 1, "perm": 2}[kind] * 10 + {"SMC": 1, "LMC": 2, "LMC2": 3}[family]
65      rng = np.random.default_rng([RS["rng_seed"], tag])
66      for _ in range(rep + 1):
67          r = rng.integers(0, n, n) if kind == "boot" else rng.permutation(n)
```
Sightline i keeps its own curve (k, UNC) and gets R_phot of sightline perm[i].

**(b) A/A(V) rebuilt as k/R_perm + 1, SMC errors as UNC/R_perm.** `fitlib.py` 184–190:
```
184 def rederive(s, R_new):
185     """Same curve, A/A(V) and errors re-derived with another R_phot (T4.4, T5.2)."""
186     t = dict(s)
187     t["y"] = s["k"] / R_new + 1.0
188     t["e"] = None if s["unc"] is None else s["unc"] / R_new
189     t["rv_pub"] = R_new
```
For LMC/LMC2, `unc` is None (`fitlib.py` 160: `e=None, k=rv * (y - 1.0), unc=None`), so they stay unweighted; their k is the
digitised E(x−V)/E(B−V) recovered exactly.

**(c) Step 1 unchanged.** `t3_fit.py` 50–58 (`chi2_min` reads the stored step-1 records of the variant; step 1 is not rerun),
78 (`avg = F.average(fam, var)`, which does not depend on the permutation), and 104–107:
```
104         c2min, c2seed, c2seeds, c2ok = chi2_min(fam, var)
105         cap = OPT["chi2_tolerance"] * c2min
107         cons.append(NonlinearConstraint(lambda q: F.chi2avg(avg, to_p(q), fam), -np.inf, cap))
```
For LMC/LMC2 the C6 average weights come from `fitlib.scatter_errors` (203–213), which calls `sightlines(family)`: the
**unpermuted** A/A(V). This is what DECISIONS (Gate 1, "Step 1 reuse") says.

**(d) ΔR against R_perm.** `t3_fit.py` 108–109 and 118–121:
```
108         P = F.Pack(S, vc["x_max"], "axav")                         # S = the re-derived list
109         obj = lambda q: P.dR(to_p(q), fam)
118         Pk = F.Pack(S, vc["x_max"], "k")
121         rec.update(chi2_ok=..., dR=P.dR(p, fam), dR_k=Pk.dR(p, fam), ...
```
`Pack.__init__` stores `self.rv.append(s["rv_pub"])` (`fitlib.py` 256), which is R_perm after `rederive`, and
`Pack.dR` (298–300) is `median(|R/self.rv - 1|)`.

### Numerical check (`task1_perm_check.py`, all 600 stored perm records)

| family | permutation = `replicate()` | max \|rv_pub − R_phot[perm]\| | stored ΔR reproduced from stored p | stored ΔR_k reproduced | χ²_min = step-1 min | cap = 1.05 χ²_min | stored χ² reproduced |
|---|---|---|---|---|---|---|---|
| SMC | 200/200 | 4.9e-10 | 4.4e-11 | 2.3e-10 | exact | exact | exact |
| LMC | 200/200 | 0 | 0 | 0 | exact | exact | exact |
| LMC2 | 200/200 | 0 | 0 | 0 | exact | exact | exact |

(The 5e-10 for the SMC: the perm runs predate Gate 4 and read R from the FITS header, now from `data/`.)
The stored ΔR is **not** reproduced if A/A(V) is only re-paired (left at k/R_phot + 1), or if ΔR is taken against
R_phot instead of R_perm (differences up to 0.50, 0.13 and 0.15). So the runs did what DECISIONS says.

One fact worth knowing: the error re-derivation in (b) has no effect on ΔR. Within one sightline, UNC/R_perm scales every
weight by the same factor, and the closed-form R(V) fit does not depend on that factor. The rep-0 ΔR with the errors left at
UNC/R_phot is identical to the stored value. The error re-derivation only matters for χ² values, which the perm stage does not use.

### How the k-space permutation ΔR in Table 3 is computed

(Table 3 = `tables/table_null.tex` in the preview numbering.) For each permutation r:
- **Coefficients:** that permutation's own step-2 coefficients (seed 1). They were calibrated by minimising ΔR in
  **A/A(V)** on the permuted, re-derived data, with the unchanged step-1 cap. They are not the adopted coefficients, and they
  are not re-optimised in k-space.
- **Fit:** every sightline's R by the closed-form k-space fit, k = R(a − 1) + b, over 3.3 < x ≤ 8. The fit is weighted
  1/UNC² for the SMC and unweighted for LMC/LMC2. k and UNC are unchanged by the permutation.
- **Target:** R_perm, giving ΔR_k,r = median_i |R_k,i / R_perm,i − 1|.
- **Table entries:** the "Permutation" column is the median of ΔR_k,r over the 200 runs (`t5_null.permutation`, lines
  75–84; `t8_numbers` 253). The p value is (1 + #{ΔR_k,r ≤ ΔR_k,real}) / (N + 1). ΔR_k,real is the adopted
  coefficients' k-space ΔR against R_phot (23.2 / 6.9 / 21.6 %).

**Small caption inaccuracy (report, not fixed):** the Table 3 caption calls p "the fraction of permutations at or below the
real ΔR". The code computes (1 + count)/(N + 1). The counts are 26, 87 and 47 (A/A(V)), so the fractions are 0.130, 0.435
and 0.235, against p = 0.134, 0.438 and 0.239. Either the caption should say "(1 + number at or below)/(N + 1)", or the
fraction should be reported.

---

## 2. FM07-style figure on our data (exploration)

**k at 2400 Å:** neither the nearest point nor interpolation. I used the Fig. 3 window: the mean of k over
|x − 4.167| ≤ 0.05 µm⁻¹, weighted 1/UNC² for the SMC and a plain mean for LMC/LMC2. Since A/A(V) = k/R + 1 is linear in k,
this equals the Fig. 3 A/A(V) value exactly.
- Points per sightline in the window: SMC 11–13; LMC 1–3 (Sk −69 213 has one); LMC2 2–3.
- Panels use perm-stage replicate 0 (file `*_perm_seed1_rep000.json`; every perm run uses DE seed 1). Its permutation was
  checked against `replicate()`.
- ⟨k⟩ is the unweighted mean of k(2400) over the family's sightlines.

Figures: `fig_fm07_SMC.png`, `fig_fm07_LMC.png`, `fig_fm07_LMC2.png` (PDF alongside; 174 mm wide). Panels: (a) A/A(V) vs 1/R,
true (red) and permuted with A/A(V) recomputed (blue), and the line 1 + ⟨k⟩/R; (b) the same permutation with A/A(V) not
recomputed, labelled "re-pairing only - not the test"; (c) k vs R; (d) r of panel (a) over all 200 permutations, true r
marked.

**Pearson r** (rep 0 in the panel columns):

| family | n | ⟨k(2400)⟩ | (a) true | (a) permuted, recomputed | (b) re-pairing only | (c) k–R true | (c) k–R permuted |
|---|---|---|---|---|---|---|---|
| SMC | 15 | 4.29 | +0.806 | +0.832 | +0.168 | +0.262 | +0.001 |
| LMC | 9 | 4.99 | +0.461 | +0.503 | +0.133 | +0.063 | −0.028 |
| LMC2 | 8 | 4.44 | +0.836 | +0.898 | +0.261 | +0.055 | +0.118 |

**Over all 200 perm-stage permutations:**

| family | r (a), median [16–84] | fraction with r ≥ true r | r (b) re-pairing, median | r (c) k–R, median |
|---|---|---|---|---|
| SMC | +0.820 [+0.762, +0.914] | 0.60 | −0.019 | +0.081 |
| LMC | +0.475 [+0.226, +0.702] | 0.52 | +0.049 | −0.032 |
| LMC2 | +0.885 [+0.820, +0.939] | 0.76 | −0.132 | +0.090 |

**Fraction of variance of A(2400)/A(V) explained by 1 + ⟨k⟩/R.** This is FVE = 1 − Σ(y − 1 − ⟨k⟩/R)² / Σ(y − ȳ)². The line
is fixed, not fitted, so FVE can be negative.

| family | true | permuted rep 0 (recomputed) | permuted, median of 200 | re-pairing only (rep 0) |
|---|---|---|---|---|
| SMC | 0.643 | 0.687 | 0.669 | −0.475 |
| LMC | 0.212 | 0.249 | 0.225 | −0.083 |
| LMC2 | 0.654 | 0.804 | 0.780 | −0.549 |

Reading, without interpretation beyond the numbers:
- The true r is typical of the permuted r: 60, 52 and 76 % of permutations reach or exceed it.
- r of k against R at 2400 Å is +0.26, +0.06 and +0.06.
- The line 1 + ⟨k⟩/R, which contains no information from the curve shape, explains 64 %, 21 % and 65 % of the variance of
  the true A(2400)/A(V).
- The low LMC values follow from its narrow R range (3.15–3.96), where 1/R hardly varies.

---

## 3. Null model (`t5_null.py`, read-only)

Code: `kbar_on` (lines 17–23) and `null_fits` (26–42). Checked numerically by `task3_null_check.py`, which reproduces
`out/t5_null.json` exactly.

| question | answer | lines |
|---|---|---|
| Mean curve in k or A/A(V)? | **k** = E(x−V)/E(B−V): `np.interp(x[m], s["x"], s["k"])` | 22 |
| Leave-one-out? | **Yes**: `others = [t for i, t in enumerate(S) if i != j]` | 30 |
| Weighted? | The mean k̄ is **unweighted** (`np.nanmean`). The fit of the held-out sightline uses the family's weights: SMC 1/err² with err = UNC/R_phot (its own), LMC/LMC2 unweighted. | 23, 34 |
| Common grid? | The others are **linearly interpolated onto the held-out sightline's own x points**, each only where it covers that x (no extrapolation). Points no other sightline covers would be dropped; there are none (every point has all 14, 8 or 7 others). | 19–23, 32–33 |
| x range? | The held-out sightline's points with **3.3 < x ≤ 8** (C11). Used: 3.302–7.996 (SMC), 3.315–7.986 (LMC), 3.320–7.985 (LMC2). | 31 |

**A/A(V) fit: confirmed.** It is the closed form with a = 1 and b = k̄ (line 36: `u = Σ w k̄ (y − 1) / Σ w k̄²`, R = 1/u,
clipped to [1, 8]). Weights: SMC w = 1/(UNC/R_phot)² = R_phot²/UNC², a constant factor times 1/UNC², so effectively
1/UNC². LMC/LMC2: w = 1.

**k-space null: confirmed.** The prediction is the median R_phot of the other sightlines (line 38). No curve is fitted:
k_null = k̄ does not contain R.

**A property the paper text should not miss.** The held-out sightline enters the fit as y = k/R_phot + 1, so the A/A(V) null
returns exactly

  R_null = R_phot · Σ w k̄² / Σ w k̄ k.

This holds to 1.6e-10 (SMC) and 2e-16 (LMC, LMC2). R_null/R_phot therefore does not depend on R_phot at all: re-deriving
A/A(V) with 0.9 R_phot leaves every deviation unchanged. The A/A(V) null ΔR (\SmcNullDR, \LmcNullDR, \LmctwoNullDR = 7.2, 9.1,
8.2 %) measures only how far each sightline's UV reddening amplitude is from the mean of the others. It is not a model
"without R(V) information": it receives R_phot through the normalisation, exactly as the calibrated curves do. The current
Table 3 caption and the preview's Sec. 5.5 sentence ("in E(λ−V)/E(B−V) the null model carries no R(V)") are correct for k-space;
they say nothing wrong about A/A(V), but a reader will assume the A/A(V) null is information-free.

**Proposed text for the paper** (existing macros only):

> For the null model, each sightline is compared in turn with the unweighted mean reddening curve $\bar{k}(x)$ of the other
> sightlines of its family, interpolated onto its own wavelengths over $3.3 < x \le 8\,\mu\mathrm{m}^{-1}$. In
> $A(\lambda)/A(V)$ we fit $1 + \bar{k}(x)/R(V)$ with the weights of the calibration, giving $\Delta_R$ of \SmcNullDR,
> \LmcNullDR\ and \LmctwoNullDR\ per cent; because the sightline is converted to $A(\lambda)/A(V)$ with its own photometric
> $R(V)$, this fit returns that $R(V)$ scaled by the ratio of $\bar{k}$ to the sightline's own reddening amplitude, so it
> measures the spread in UV amplitude rather than any $R(V)$ information in the curve shape. In $E(\lambda-V)/E(B-V)$ the
> null curve does not depend on $R(V)$, so we predict each sightline with the median photometric $R(V)$ of the others,
> which gives \SmcNullDRK, \LmcNullDRK\ and \LmctwoNullDRK\ per cent.

---

## 4. AzV 456 (Table 4, Fig. 8)

**Space of Table 4: A/A(V), built with R_G24.**
- `t7_external.fit_all(F.smc_sightline("azv456"))` uses A/A(V) = k/R_G24 + 1 with R_G24 = 2.388 (`data/smc_external_rv.csv`),
  err = UNC/R_G24, and the 30 % cut (it removes 1 point).
- Fit range UV 3.3 < x ≤ 8, weights 1/err². σ is the formal R²/√Σw b², not scaled by χ².
- Reproduced exactly. Fig. 8 plots the same A/A(V) (10 Å binned for display), with the same best-fit R.

**The four curves fitted in k-space** (`task4_azv456.py`): k = R(a − 1) + b, weights 1/UNC², UNC > 0, R free in [1, 8],
closed form as in `t7_external.fit_k`, no 30 % cut (as T7.1).
- σ formal = 1/√Σw(a − 1)². σ scaled = σ formal · √χ²_red. χ²_red has dof N − 1.
- Full curve = every point with x ≤ 8: the 6 G24 band points (K, H, J, V, B, U) plus the UV spectrum.

| curve | Table 4: A/A(V), UV (R ± σ, χ²_red) | k, UV only, N = 732 (R ± σ formal [scaled], χ²_red) | k, full curve, N = 738 (R ± σ formal [scaled], χ²_red) |
|---|---|---|---|
| LMC2 | 2.250 ± 0.003, 5.09 | 2.871 ± 0.024 [0.067], 7.78 | 2.833 ± 0.023 [0.064], 7.94 |
| LMC | 2.841 ± 0.002, 14.79 | 3.435 ± 0.004 [0.012], 10.57 | 3.432 ± 0.004 [0.012], 10.90 |
| CCM MW | 2.483 ± 0.002, 16.66 | 2.598 ± 0.007 [0.028], 18.27 | 2.598 ± 0.007 [0.028], 18.31 |
| SMC | 3.024 ± 0.003, 29.97 | 5.488 ± 0.014 [0.103], 55.55 | 5.385 ± 0.014 [0.103], 57.48 |

- **R bound hits:** none, in any space.
- **Ranking:** the same in all three, LMC2 < LMC < CCM < SMC. **LMC2 still fits best.**
- **Its R(V) changes with the space:**
  - A/A(V) (Table 4): 2.25.
  - k-space UV: 2.87.
  - k-space full curve: 2.83.
  - For comparison, G24 give 2.39 ± 0.10 and G03 2.05 ± 0.17. In k-space the LMC2 R is +20 % from G24 (about 5 σ_G24, or
    7 σ in its own scaled error); in A/A(V) it is −6 %.
- The optical/NIR points change little: in the full-curve fits the 6 band points carry 1–4 % of χ², and R moves by
  ≤ 0.1. **Context only (not asked):** the 6 band points alone give R = 2.48 ± 0.07 (formal; scaled 0.39), χ²_red 27.9,
  97 % of it from the V point. This is the same for every family, because the optical/NIR is CCM in all of them.
- Consequence for the text: the Fig. 8 caption's "the recovered R(V) value is consistent with the photometric R(V) of 2.39"
  holds in A/A(V) normalised with 2.39. It does not hold in the reddening itself.

---

## 5. Stale literals: Sandhya's 2 Nov draft

**Input.** You gave `/home/vikram/dust/MC_Extinction_Sandaya_Nov2.pdf` (18 pages, 2 Nov 22:01, md5 24e3f299…). It is a
**PDF; no .tex** was available. `t8_check.py` was run on its pdftotext output, with the output redirected to
`check_nov/t8_out/`.
- Result: "0/285 macros used; 2136 literal numbers". **Neither number is meaningful for a PDF:** macros are expanded, and
  table cells, references and page numbers all count as literals.
- Value matching is not enough either. `task5_registry_match.py` lists 108 body decimals or percentages that equal no
  registry text; all are definitions (3.3, 5.9, CCM constants) or published values. Some stale numbers pass that test by
  coincidence: "5.3" and "10.1" in Sec. 6.3.2 equal `lmctwo_dR_k_optnir` and `smc_ccm_dR`.
- **A proper T8.6 check needs the .tex.** The items below were checked by hand against the registry.

| # | where (Nov 2 PDF) | literal | status | replace with |
|---|---|---|---|---|
| 1 | Sec. 6.3.2 (p. 12) | "4.6% for the SMC, 5.3% for the LMC, and 10.1% for the LMC2" | **stale** (draft manual-coefficient LOO values). Conflicts with Sec. 5.4 and Summary (iii) of the same draft, which give 4.8 / 4.5 / 4.2 | `\SmcLooDR`, `\LmcLooDR`, `\LmctwoLooDR` (4.8 / 4.5 / 4.2) |
| 2a | Sec. 5.6 | "ΔR between 6%–8%" (optical–NIR fits) | **stale and circular**: A/A(V) optical "recovery" (plan B5). No A/A(V) number exists by design | k-space: `\SmcDRKOptnir`, `\LmcDRKOptnir`, `\LmctwoDRKOptnir` (37.4 / 1.7 / 5.3). No range macro; a range "6–8" no longer applies |
| 2b | Sec. 5.6 | "8 of 9 against 6 of 9" (LMC, opt-NIR vs UV) | stale | k-space, like for like: `\LmcNWithinTenKopt` of `\LmcNCal` against `\LmcNWithinTenKuv` of `\LmcNCal` (9 of 9 against 6 of 9). A/A(V) UV: `\LmcNWithinTenAuv` (7) |
| 2c | Sec. 5.6 | "6 of 8 against 4 of 8" (LMC2) | stale | `\LmctwoNWithinTenKopt` / `\LmctwoNWithinTenKuv` of `\LmctwoNCal` (5 and 2 of 8). A/A(V) UV: `\LmctwoNWithinTenAuv` (6) |
| 2d | Sec. 5.6 | "11 of 16 … against 10 of 16" (SMC, UV vs opt-NIR) | stale (16 → 15; old counts) | UV: `\SmcNWithinTenKuv` (4, k) or `\SmcNWithinTenAuv` (10, A/A(V)); opt-NIR: `\SmcNWithinTenKopt` (6); of `\SmcNCal` (15). **In k-space the order flips** (opt-NIR 6 > UV 4), so "the UV fit does slightly better" is not true by this count. It is still true by ΔR_k (23.2 against 37.4) |
| 2e | Sec. 5.6 | "The ΔR is 4.6%, an improvement from the 8%" (SMC) | stale (4.6 = old in-sample value; 8 = circular) | `\SmcDR` (3.7) for A/A(V) UV; like-for-like k pair: `\SmcDRK` vs `\SmcDRKOptnir` (23.2 vs 37.4) |
| 2f | Sec. 5.6 | LMC "6%, close to the 7%" | stale | `\LmcDR` (3.4); k pair `\LmcDRK` vs `\LmcDRKOptnir` (6.9 vs 1.7) |
| 2g | Sec. 5.6 | LMC2 "6% compared to 10%" | stale | k pair `\LmctwoDRKOptnir` vs `\LmctwoDRK` (5.3 vs 21.6); A/A(V) UV `\LmctwoDR` (2.8) |
| 3 | Summary (ii) | "with 8of the 16 below 2" | "16" **stale** (15 SMC sightlines; the same sentence says "each of the 15") | `\SmcNChiLtTwo\ of the \SmcNCal\ below 2` (8 of 15). **"8of" and "11.39on"** show macros followed by a plain space, which LaTeX swallows. Write `\SmcNChiLtTwo\ of` and `\SmcCcmStat\ on` |
| 4 | Fig. 7 caption | "empty triangles … optical and NIR (0.455 ≤ x ≤ 3.3) … filled circles … UV segment only (3.3 < x < 8) … U, B and V and J for five sightlines" | **does not match the figure** (`figures/fig7_rv_recovery_k`): see the list below the table | the preview caption (`PAPER_EDITS.md`, Fig. 7), plus "J in `\SmcNKeepJ` and H in `\SmcNKeepH` sightlines" |
| 5 | Abstract | "fits to the reddening E(B − V) recover R(V) no better than a constant" | **wrong quantity**: E(B−V) is one colour excess, not the reddening curve | "E(λ−V)/E(B−V)" (as in PAPER_EDITS). No number involved |
| 6a | Sec. 1 (p. 2) | "Valencic et al. (2004) find this for 93 per cent of 417 sightlines" | external, published; consistent with V04's abstract ("CCM applies for 93 %") | no macro (published values stay literal, DECISIONS 30 Oct). To register: `add("valencic04_pct", 93, "{:d}", "Valencic et al. 2004: per cent of 417 MW sightlines consistent with CCM (published)")` → `\ValencicZeroFourPct`, and `add("valencic04_n", 417, …)` → `\ValencicZeroFourN` |
| 6b | Sec. 3 | "agrees with the photometric value within 3σ for 93% of the 417 sightlines" | external. The "within 3σ R_V(UV) vs R_V(IR)" reading is in the paper body according to a later citing paper, not in the abstract: **UNVERIFIED** against V04 itself. MNRAS style: "per cent", not "%". Two different claims are attributed to one number (6a vs 6b) | same entries as 6a |

Item 4, how the Nov 2 Fig. 7 caption differs from the current figure:
- The UV fits are in E(x−V)/E(B−V) space. They are drawn with per-family filled markers (SMC circles, LMC squares, LMC2
  diamonds) and statistical y-error bars, not "filled circles".
- The grey squares (A/A(V) UV fits, the space of the calibration) are not described.
- The equality line is not described.
- UV range: the caption says x < 8; it should be x ≤ 8.
- The SMC optical fits also use H in 1 sightline.
- "MR12 Star 9 has been removed": it is excluded from the calibration (C1), not removed from the panel.
- The SMC points at R = 8 are R-bound hits (k UV: AzV 218; one opt+NIR).

**Other contradictions found while checking (not on your list; reported, not fixed):**
- **Summary (iv), new in the Nov 2 draft:** "most of the R(V) information lies in the optical and NIR". By T4 (k-space) this
  holds for the LMC (opt+NIR 1.7 % vs UV 6.9 %) and LMC2 (5.3 vs 21.6), but **not for the SMC** (37.4 vs 23.2). The draft
  also dropped the permutation item that the abstract still relies on.
- **Summary (v):** "grows by a factor of two to five between x = 4 and 8". The registry gives 0.67/0.21 = 3.2 (SMC),
  0.63/0.11 = 5.5 (LMC) and 0.45/0.20 = 2.3 (LMC2). Either use the preview wording, or add
  `add(f"{k}_scat_growth", sc["halfwidth_x8"] / sc["halfwidth_x4"], "{:.1f}", f"{fam} scatter ratio x = 8 / x = 4")`
  next to `t8_numbers.py` line 133 (→ `\SmcScatGrowth`, `\LmcScatGrowth`, `\LmctwoScatGrowth`).
- **Table 3 is not cited anywhere in the Nov 2 text.** Sec. 5.6 does not present the null or permutation tests, so the
  abstract's "recalibrating with the photometric R(V) randomly permuted gives similar deviations … no better than a
  constant" has no supporting section.
- **Fig. 8 caption:** "consistent with the photometric R(V) of 2.39". True only in A/A(V) normalised with 2.39 (task 4).
- **Table 3 caption:** "fraction of permutations" vs (1 + count)/(N + 1) (task 1).

---

## 6. Zero-information injection test (optional)

**How it was run.** `task6_injection.py` builds the synthetic set, then calls `t3_fit.run_job` unchanged.
- Step 1 and step 2, seeds 1–5, P2–P5 settings, P4 adoption.
- An in-memory variant `exploration_injection`, as in guide exercise 5.
- The only wrapper: `fitlib.sightlines` is replaced *in that process* by a function that returns the synthetic set.
  `fitlib.py` is not edited, so I did not need to stop.

**Expected answer, stated before the run:** ΔR ≈ 4–6 % in A/A(V) (the permutation range) and ≈ 20–35 % in k-space.

**Synthetic set** (seed 20261102, in `config_check_nov.yaml`):
- Sightline i uses real sightline i's UV grid (3.3 < x ≤ 8) and its UNC.
- k_i = A_i ⟨k⟩ + N(0, UNC_i), where ⟨k⟩ is the unweighted mean of the 15 real curves (t5_null.kbar_on).
- Real UV amplitudes (weighted least squares of k_j on ⟨k⟩): 0.61 (AzV 214) to 1.20 (AzV 218), mean 0.979, sd 0.153.
  The drawn A_i ~ N(0.979, 0.153) are 0.66–1.17.
- The 15 real R_phot are assigned in random order; the sample correlation of A_i with R_i is −0.10.
- The 30 % cut removed 1 point.
- Saved in `task6_synthetic.npz`.

**Results** (ΔR in %):

| | ΔR, A/A(V) | ΔR, k-space | within 10 %, A/A(V) / k |
|---|---|---|---|
| real data, adopted (main) | 3.7 | 23.2 | 10 / 4 of 15 |
| **injection, adopted (seed 1)** | **6.0** | **38.7** | **10 / 4 of 15** |
| permutation (200), median [16–84] | 5.5 [3.9, 6.4] | 33.9 [23.7, 42.7] | |
| null on the synthetic set | 11.9 | 18.8 | |
| null on the real set | 7.2 | 18.8 | |

- **Step 1:** χ²_min = 1.97155 (seed 3), identical to main. For the SMC, step 1 uses only the average.
- **Step 2:**
  - Seeds 1–4 give ΔR 6.000–6.003 %. Seed 5 converged in another basin, at 10.50 %. P4 picks seed 1.
  - χ² = 2.068 ≤ cap 2.070. All runs converged; no coefficient at a bound; no A/A(V) R-bound hit.
  - One k-space R-bound hit: syn00 at R_k = 1.0, assigned R 4.83.
- **Against the permutations:** 34 % of permutations have ΔR ≥ 6.0 (A/A(V)), and 27 % have ΔR_k ≥ 38.7.
- **Against my expectation:** A/A(V) came out at the top of the expected range; k-space came out above it (38.7 against
  20–35).
- **The null's k-space value** is 18.8 % for both sets by construction: the multiset of R values is the same.
- **This is one realisation.** The spread over realisations is unknown. If you want a distribution: each realisation costs
  ~1.5 min of wall time on 5 cores, so 100 realisations take about 1 h on 15 cores. Not run.

Reading, numbers only: a set whose UV shapes carry no R(V) information by construction gives, through the adopted pipeline,
ΔR = 6.0 % in A/A(V). That is inside the permutation distribution. It recovers as many sightlines within 10 % as the real
data (10 of 15 in A/A(V), 4 of 15 in k-space).

---

## What changes the email to Sandhya

1. **Null model (task 3).**
   - The A/A(V) null is leave-one-out: the **unweighted mean of k** of the other sightlines, on the held-out sightline's own
     x grid, 3.3 < x ≤ 8, fitted as 1 + k̄/R with the family's weights.
   - It returns **R_phot × (amplitude ratio)** exactly. Its 7.2 / 9.1 / 8.2 % measure the spread in UV reddening amplitude.
     They are not an "R(V)-information-free" baseline.
   - Only the k-space null (the median R_phot of the others) is information-free.
   - If the email describes the null as a mean A/A(V) curve, or as carrying no R(V) in both spaces, correct it. A paper text
     using only existing macros is in §3.
2. **AzV 456 space (task 4).**
   - Table 4 and Fig. 8 are fits in **A/A(V) built with R_G24 = 2.39**.
   - In k-space LMC2 is still the best family (UV and full curve), but its R(V) is **2.87 / 2.83**, not 2.25: +20 % from
     G24's 2.39 ± 0.10.
   - The Fig. 8 caption's "consistent with the photometric R(V) of 2.39" is true only in A/A(V). Decision for you and Sandhya:
     add the k-space R to Table 4, or a sentence in Sec. 6.2.
3. **The Nov 2 draft still has the old numbers in Sec. 5.6 and Sec. 6.3.2.**
   - Sec. 6.3.2 LOO: 4.6 / 5.3 / 10.1 must be `\SmcLooDR` etc.
   - Sec. 5.6 rests on the circular A/A(V) optical "recovery" and on 16-sightline counts. It needs rewriting in k-space, where
     the SMC within-10 % comparison flips (opt-NIR 6 against UV 4).
   - Summary (ii): 16 → `\SmcNCal`, and fix the macro spacing ("8of", "11.39on").
   - Abstract: "E(B − V)" → "E(λ−V)/E(B−V)".
   - The Fig. 7 caption no longer matches the figure.
4. **New text in the Nov 2 draft that the numbers do not support.**
   - Summary (iv), "most of the R(V) information lies in the optical and NIR", is false for the SMC in k-space (37.4 % against
     23.2 %).
   - Summary (v), "factor of two to five": the LMC ratio is 5.5.
   - Table 3 is not cited, and no section presents the permutation and null tests that the abstract relies on.
5. **Ask Sandhya for the .tex** of the 2 Nov draft. A PDF cannot show which numbers are macros, so the T8.6 check
   (`python revision/t8_check.py <tex>`) has not really been run on it.
6. **Supporting numbers you may want to quote:**
   - Permutation runs (task 1): no change; they do exactly what DECISIONS says. Optional: the Table 3 caption's "fraction"
     wording for p.
   - FM07 figure (task 2): the A(2400)/A(V)–1/R correlation is reproduced by permuted labels (true r = 0.81 / 0.46 / 0.84,
     at the 60th / 52nd / 76th percentile of the permuted r). The k–R correlation is 0.26 / 0.06 / 0.06.
   - Injection (task 6): a zero-information SMC set gives ΔR = 6.0 % (A/A(V)) and 38.7 % (k); one realisation.
