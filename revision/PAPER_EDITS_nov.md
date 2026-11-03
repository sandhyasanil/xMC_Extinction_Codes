# Paper edits for the 3 Nov 2026 draft (check-nov)

These edits apply to Sandhya's `mnras_template.tex` of 3 Nov 2026 (md5 `4960e1dc…`; config `baseline.draft_tex`), in
paper order. They follow `revision/exploration/check_nov/REPORT.md` and decisions C12–C14 (`docs/DECISIONS.md`,
2026-11-02). **Every number in them is a macro from `revision/numbers.tex`.** The prose is only a proposal: Sandhya
rewrites it freely, keeping the macros. The format and the ACTION types are those of `PAPER_EDITS.md` (29 Oct).

**Setup, before applying:**
1. Copy `revision/numbers.tex` next to the .tex (the draft already has `\input{numbers}`).
2. Copy `revision/tables/` to `tables/` (Table 3 caption and Table 4 are regenerated), and `revision/figures/*.pdf` to
   `figs/` (Fig. 3 and Fig. 8 are regenerated).

`revision/t9_edits_check.py` checks every edit: each FIND occurs exactly once outside `%` comments, and no two edits
overlap. It then applies all edits to a scratch copy, compiles it with the unedited draft alongside, and reports the
undefined macros, references and citations of each. Result: `revision/out/t9_edits_check.json`.

**Three macros of the 3 Nov draft no longer exist:** `\AzvLmctwoChi`, `\AzvLmctwoRv` and `\AzvLmctwoRvErr` (Sec. 6.2 and
the Fig. 8 caption). C12 retired them, so the draft shows them as undefined with the current `numbers.tex`. N15 and N17
replace them.

---

### N01 · Abstract
- **ACTION:** REPLACE
- **FIND:** `fits to the reddening $E(B-V)$ recover $R(V)$ no better than a constant`
- **WHY:** E(B−V) is a single colour excess, not the reddening curve. "ultraviolet" is added because the claim holds for
  the UV fits only: in the LMC and LMC2 the optical-NIR fits in E(λ−V)/E(B−V) do beat the constant (N11, N22).
```latex
fits to the ultraviolet reddening $E(\lambda-V)/E(B-V)$ recover $R(V)$ no better than a constant
```

### N02 · Sec 1
- **ACTION:** REPLACE
- **FIND:** `\citet{Valencic04} find this for 93 per cent of 417 sightlines \citep[see also][]{Clayton00}.`
- **WHY:** \citet{Fitzpatrick07} argue that much of the apparent R(V) dependence of the UV extinction comes from the
  normalisation by A(V). 93 and 417 are published values and stay literal.
```latex
\citet{Valencic04} find this for 93 per cent of 417 sightlines \citep[see also \citealt{Clayton00}; but see][]{Fitzpatrick07}.
```

### N03 · Sec 2
- **ACTION:** REPLACE
- **FIND:** `The data consist of extinction along 32 sightlines within the SMC`
- **WHY:** Registry count (`\SmcNSightlinesGtwofour` = 32).
```latex
The data consist of extinction along \SmcNSightlinesGtwofour\ sightlines within the SMC
```

### N04 · Sec 2
- **ACTION:** REPLACE
- **FIND:** `The 32 sightlines have extinction curves of different profiles: 16 have steep UV slopes with a negligible bump,`
- **WHY:** Registry counts (`\SmcNSightlinesGtwofour` = 32, `\SmcNSteep` = 16). The other class counts (4, 2, 10) are
  G24's and stay literal.
```latex
The \SmcNSightlinesGtwofour\ sightlines have extinction curves of different profiles: \SmcNSteep\ have steep UV slopes with a negligible bump,
```

### N05 · Sec 2
- **ACTION:** REPLACE
- **FIND:** `so this was excluded from the LMC2 average; we do the same, leaving us with 8 sightlines in the LMC2.`
- **WHY:** Registry count (`\LmctwoNCal`). The 0.64 earlier in the sentence is G03's published value.
```latex
so this was excluded from the LMC2 average; we do the same, leaving us with \LmctwoNCal\ sightlines in the LMC2.
```

### N06 · Sec 3
- **ACTION:** REPLACE
- **FIND:** `with the latter finding that the fitted $R(V)$ agrees with the photometric value within 3$\sigma$ for 93\% of the 417 sightlines.`
- **WHY:** The "but see" note, as in N02. **UNVERIFIED, left unchanged:** the "within 3σ" wording. It is not in the
  V04 abstract, which says only that CCM applies to 93 per cent of the sightlines. One later citing paper reads it that
  way, but it has not been checked against V04 itself. Also, the same 93 per cent is attributed to a different claim in
  Sec. 1 (N02). MNRAS style would write "per cent" for "\%"; left as it is.
```latex
with the latter finding that the fitted $R(V)$ agrees with the photometric value within 3$\sigma$ for 93\% of the 417 sightlines (but see \citealt{Fitzpatrick07}).
```

### N07 · Sec 4
- **ACTION:** REPLACE
- **FIND:** `we allow $R(V)$ to vary between 1 and 8,`
- **WHY:** The R(V) bounds are config settings with macros (`\RvLo`, `\RvHi`).
```latex
we allow $R(V)$ to vary between \RvLo\ and \RvHi,
```

### N08 · Fig. 3
- **ACTION:** REPLACE
- **FIND:** `Dashed lines: the per-$x$ linear regression of the CCM method (Section~\ref{sec:method}).`
- **WHY:** C14: the new reference line in each panel. It is drawn grey and dotted, as specified. The "this work"
  extrapolation is also dotted, in thin black. In the LMC panel the two are easy to confuse, so consider dashing one of
  them.
```latex
Dashed lines: the per-$x$ linear regression of the CCM method (Section~\ref{sec:method}). Grey dotted lines: $A/A(V) = 1 + \langle k \rangle / R(V)$, where $\langle k \rangle$ is the mean $E(\lambda-V)/E(B-V)$ of the calibrating sightlines at this wavelength. This is the relation expected if the reddening curve did not depend on $R(V)$, and it accounts for \SmcFigThreeFvePct, \LmcFigThreeFvePct\ and \LmctwoFigThreeFvePct\ per cent of the variance of the points.
```

### N09 · Sec 5.1
- **ACTION:** REPLACE
- **FIND:** `\LmctwoChiAvgFull for the LMC2.`
- **WHY:** The macro swallows the following space (it prints as "0.200for").
```latex
\LmctwoChiAvgFull\ for the LMC2.
```

### N10 · Sec 5.4
- **ACTION:** REPLACE
- **FIND:** `from \LmcDR\% to \LmcLooDR\% per cent in the LMC`
- **WHY:** Noticed while checking: "% per cent".
```latex
from \LmcDR\% to \LmcLooDR\% in the LMC
```

### N11 · Sec 5.6
- **ACTION:** REPLACE RANGE
- **FIND:** `$R(V)$ is often calculated using IR photometry. Our best-fit $R(V)$ values, in contrast, were obtained by fitting the entire UV-NIR extinction.`
- **FIND_END:** `In the SMC, we find that the UV fit does sightly better with 11 of 16 sightlines recovering $R(V)$ within 10\% against 10 of 16 with just the optical-NIR segment.`
- **WHY:**
  - The draft's numbers were the A/A(V) optical "recovery", which is circular (REPORT §5, item 2), and its counts used 16
    sightlines.
  - The fits are now in k-space, keeping the draft's structure. The numbers are the T4 registry values (Part 4.2).
  - "Fitting the entire UV-NIR extinction" was not right either: the calibration fits the UV only.
  - In k-space the SMC count comparison flips: optical-NIR 6 against UV 4 within 10 per cent. By ΔR the UV is still
    better (23.2 against 37.4).
  - **The SMC NIR:** the 30 per cent cut keeps J in 5 sightlines, H in 1 (AzV 23) and K in none. That is "H in one", not
    "no H" as the brief said.
```latex
$R(V)$ is usually measured from NIR photometry, whereas the $R(V)$ that our curves return comes from fitting the curve itself. To see how much each part of the curve contributes, we fit the UV and the optical-NIR parts separately (Table~\ref{tab:sightlines}, Fig.~\ref{fig:rv_v_rv}). We make these fits to the reddening, $E(\lambda-V)/E(B-V) = R(V)\,[a(x)-1] + b(x)$, rather than to $A(\lambda)/A(V)$: the data are converted to $A(\lambda)/A(V)$ with the photometric $R(V)$ itself (Equation~\ref{eq:v_norm}), so a fit in that space partly returns the value used to build the data \citep{Fitzpatrick07}.

Fitting the optical-NIR part alone gives $\Delta_R$ of \SmcDRKOptnir, \LmcDRKOptnir\ and \LmctwoDRKOptnir\ per cent for the SMC, LMC and LMC2, against \SmcDRK, \LmcDRK\ and \LmctwoDRK\ per cent for the UV. In the LMC and LMC2, the optical-NIR fit also recovers $R(V)$ within 10 per cent of the photometric value for more sightlines than the UV fit: \LmcNWithinTenKopt\ of \LmcNCal\ against \LmcNWithinTenKuv\ for the LMC, and \LmctwoNWithinTenKopt\ of \LmctwoNCal\ against \LmctwoNWithinTenKuv\ for the LMC2. In the SMC, the UV fit gives the lower $\Delta_R$, but the optical-NIR fit is within 10 per cent for more sightlines (\SmcNWithinTenKopt\ of \SmcNCal, against \SmcNWithinTenKuv). The SMC optical-NIR fits rest almost entirely on the $U$, $B$ and $V$ bands: the quality cut of Section~\ref{sec:data} keeps $J$ in \SmcNKeepJ\ sightlines, $H$ in \SmcNKeepH\ and $K$ in \SmcNKeepK.
```

### N12 · Sec 5.6
- **ACTION:** REPLACE RANGE
- **FIND:** `This does not, however, mean that the UV extinction carries information about the $R(V)$.`
- **FIND_END:** `The LMC2 has the highest scatter about the mean relationship, so we find that fitting the optical-NIR section alone recovers $R(V)$ better, with a $\Delta_R$ of 6\% compared to 10\% with the UV curve.`
- **WHY:**
  - The draft's 4.6/8, 6/7 and 6/10 per cent are stale.
  - Its scatter argument is not supported: at x = 4 the LMC has the smallest scatter (`\LmcScatFour`), not the SMC.
  - The block puts in the two tests behind the abstract's sentence. The Nov draft no longer presents them, and it does not
    cite Table 3.
  - The null-model definition follows REPORT §3: the A/A(V) null returns R_phot × the amplitude ratio exactly, so it is
    not information-free.
```latex
This does not, however, mean that the UV extinction carries information about $R(V)$. We test this in two ways (Table~\ref{tab:null}). For the null model, each sightline is compared with the unweighted mean reddening curve $\bar{k}(x)$ of the other sightlines of its family, interpolated onto its own wavelengths over $3.3 < x \leq \XMax\,\mu\mathrm{m}^{-1}$. In $A(\lambda)/A(V)$ we fit $1 + \bar{k}(x)/R(V)$ with the weights of the calibration, which gives $\Delta_R$ of \SmcNullDR, \LmcNullDR\ and \LmctwoNullDR\ per cent; because each sightline was converted to $A(\lambda)/A(V)$ with its own photometric $R(V)$, this fit returns that $R(V)$ scaled by the ratio of $\bar{k}$ to the sightline's UV reddening, so it measures the spread in UV amplitude rather than any $R(V)$ information in the shape. In $E(\lambda-V)/E(B-V)$ the null curve does not depend on $R(V)$, so we predict each sightline with the median photometric $R(V)$ of the others, which gives \SmcNullDRK, \LmcNullDRK\ and \LmctwoNullDRK\ per cent: the UV fits of our curves in this space (\SmcDRK, \LmcDRK\ and \LmctwoDRK\ per cent) do no better than this constant.

Second, we repeat the whole calibration \NPerm\ times with the photometric $R(V)$ randomly permuted among the sightlines of each family. The median $\Delta_R$ of these recalibrations is \SmcPermDR, \LmcPermDR\ and \LmctwoPermDR\ per cent, against \SmcDR, \LmcDR\ and \LmctwoDR\ per cent for the true $R(V)$, and a permuted calibration matches or beats the real $\Delta_R$ with $p =$ \SmcPermP, \LmcPermP\ and \LmctwoPermP. Appendix~\ref{app:A} gives a test with synthetic curves that carry no $R(V)$ information.
```

### N13 · Sec 5.6
- **ACTION:** REPLACE
- **FIND:** `Thus, $R(V)$ recovery is better with the optical-NIR fit if the scatter of the UV extinction about the $1/R(V)$ relationship is high. Otherwise, fitting the UV curve results in an overall improvement in the recovered $R(V)$ because the UV coefficients were adjusted to minimise this deviation.`
- **WHY:** Follows from N11–N12. The draft's last sentence ("Any deviations … calibration residual …") stays.
```latex
Thus, in $A(\lambda)/A(V)$ the UV fits recover $R(V)$ well because the UV coefficients were adjusted to do so. In $E(\lambda-V)/E(B-V)$, where this circularity is absent, the $R(V)$ information lies in the optical and NIR, where $R(V)$ is measured, and only where NIR photometry is available.
```

### N14 · Fig. 7
- **ACTION:** REPLACE ENV
- **ENV:** `figure*`
- **FIND:** `\includegraphics[width=\textwidth]{figs/fig7_rv_recovery_k.pdf}`
- **WHY:** The caption describes the current figure (REPORT §5, item 4):
  - The filled symbols are per family and in E(λ−V)/E(B−V).
  - The grey squares and the equality line were not described.
  - The UV range is x ≤ 8.
  - The SMC optical fits also use H in one sightline.
  - MR 12 Star 9 is not in the calibration, so it was never in the panel to be "removed".
  - Three SMC fits are at an R(V) bound: AzV 218 (UV, R = 1), AzV 18 (optical-NIR, R = 8) and SMC 5-398 (optical-NIR,
    R = 1).
```latex
\begin{figure*}
    \centering
    \includegraphics[width=\textwidth]{figs/fig7_rv_recovery_k.pdf}
    \caption{Best-fitting against photometric $R(V)$ for the calibrating sightlines of the SMC, LMC and LMC2 (MR~12~Star~9, which is not used in the calibration, is not shown). Filled symbols: fits to the UV ($3.3 < x \leq \XMax\,\mu\mathrm{m}^{-1}$) of $E(\lambda-V)/E(B-V)$, with their statistical errors; open triangles: fits to its optical and NIR part (for the SMC mostly $U$, $B$ and $V$: $J$ survives the quality cut in \SmcNKeepJ\ sightlines and $H$ in \SmcNKeepH); small grey squares: fits to the UV of $A(\lambda)/A(V)$, the space in which the curves are calibrated. Horizontal error bars: photometric uncertainties. The line is equality and the grey band $\pm 10$ per cent. Some SMC fits reach the $R(V)$ bounds of \RvLo\ and \RvHi.}
    \label{fig:rv_v_rv}
\end{figure*}
```

### N15 · Sec 6.2
- **ACTION:** REPLACE
- **FIND:** `From the table, we see that the changes in best-fit $R(V)$ values across models are smaller than the changes in reduced $\chi^2$, showing that both the goodness of fit and recovered $R(V)$ values need to be considered to assess the best-fitting curve.`
- **WHY:** C12: Table 4 now has (a) R(V) known, (b) R(V) unknown in the UV and (c) the full curve, all in
  E(λ−V)/E(B−V). Ranking: (a) LMC2, CCM, LMC, SMC; (b) and (c) LMC2, LMC, CCM, SMC. The best curve is the same, but
  the order of the others is not.
```latex
We compare them in two ways: with $R(V)$ known, at the photometric value, and with $R(V)$ fitted to the reddening $E(\lambda-V)/E(B-V)$ (cases a and b of the table; case c fits the full curve).
```

### N16 · Sec 6.2
- **ACTION:** REPLACE
- **FIND:** `For the sightline AzV~456, the LMC2 curve gives the lowest reduced $\chi^2$, \AzvLmctwoChi, with $R(V) =$ \AzvLmctwoRv~$\pm$~\AzvLmctwoRvErr\ (statistical), against the photometric \AzvRvGtwofour~$\pm$~\AzvRvGtwofourErr\ of \citet{Gordon24} and stands out as the best-fitting curve.`
- **WHY:**
  - C12. The three old macros are retired.
  - The R(V) error is scaled by √χ²_ν, because no curve fits within the uncertainties.
  - In k-space the LMC2 R(V) is +20 per cent, or 5.0 σ_G24, from the photometric value. The draft's "consistent with
    the photometric R(V)" held only in A/A(V) built with that same R(V).
```latex
With $R(V)$ known (\AzvRvGtwofour~$\pm$~\AzvRvGtwofourErr; \citealt{Gordon24}), the LMC2 curve fits the UV of AzV~456 best, with a reduced $\chi^2$ of \AzvLmctwoChiFixed, followed by the Milky Way curve (\AzvCcmChiFixed). With $R(V)$ fitted to the UV, LMC2 again fits best ($\chi^2_\nu = \AzvLmctwoChiKuv$), at $R(V) = \AzvLmctwoRvKuv \pm \AzvLmctwoRvKuvErrSc$ (statistical, scaled by $\sqrt{\chi^2_\nu}$), which differs from the photometric value by \AzvLmctwoDevKuvPct\ per cent; the LMC curve is now second ($\chi^2_\nu = \AzvLmcChiKuv$). Fitting the full curve gives nearly the same values. None of the curves fits within the uncertainties, so the best-fitting family is the closest of the four rather than a description of this sightline.
```

### N17 · Sec 6.2
- **ACTION:** REPLACE RANGE
- **FIND:** `The results are also shown graphically in Figure \ref{fig:example1}, where the upper panel shows the sightline extinction along with the best-fit extinction curves`
- **FIND_END:** `This can be attributed to the difference in widths and central wavelengths of the UV bump of the observed extinction and the LMC2 curve.`
- **WHY:**
  - Fig. 8 is now in E(λ−V)/E(B−V).
  - The "slight deviation at x ≈ 5.4" no longer describes the residuals. In the new figure the LMC2 residuals swing
    across the bump and stay positive between the bump and the far-UV rise. **Check against the figure.**
  - The sentences after this one stay.
```latex
The fits are also shown in Figure~\ref{fig:example1}: the upper panel shows the reddening of the sightline with the best-fitting curves, and the lower panel the residuals in the same units. The LMC2 residuals are the smallest, but they are not random: they swing across the bump and stay positive between the bump and the far-UV rise, which points to a difference in the width and centre of the bump between AzV~456 and the LMC2 curve.
```

### N18 · Fig. 8
- **ACTION:** REPLACE ENV
- **ENV:** `figure`
- **FIND:** `\includegraphics[width=\columnwidth]{figs/fig8_azv456.pdf}`
- **WHY:** C12: the regenerated figure is in E(λ−V)/E(B−V), with the case (b) fits. The retired `\AzvLmctwoChi` is
  removed. The draft's "consistent with the photometric R(V)" does not hold in this space (+20 per cent). Colours and
  line styles are those of `t8_figures.fig8`.
```latex
\begin{figure}
    \centering
    \includegraphics[width=\columnwidth]{figs/fig8_azv456.pdf}
    \caption{Upper panel: the reddening $E(\lambda-V)/E(B-V)$ of AzV~456 (grey circles; binned to 10\,\AA\ for display, the fits use the unbinned data) with the SMC (red dash-dot line), LMC (blue dashed line), LMC2 (green solid line) and Milky Way (purple dotted line) curves, each at the $R(V)$ that best fits the UV (Table~\ref{tab:example_fit}, case b). The LMC2 curve fits best, at $R(V) = \AzvLmctwoRvKuv$, which differs from the photometric \AzvRvGtwofour\ by \AzvLmctwoDevKuvPct\ per cent. Lower panel: residuals, data minus curve, in the same units. The shaded region, $x > \XMax\,\mu\mathrm{m}^{-1}$, is beyond the calibrated range.}
    \label{fig:example1}
\end{figure}
```

### N19 · Tables 3 and 4
- **ACTION:** FLAG
- **WHY:** Both tables are generated, and the draft already `\input`s them, so no FIND is needed. Copy the new
  `revision/tables/`:
  - **Table 3** (`table_null.tex`, `tab:null`): the caption now defines p = (1 + n)/(N + 1), where n is the number of the
    N = `\NPerm` permutations with ΔR at or below the real value, and gives n per family. It points to Sec. 5.6 for the
    null model. N12 adds the in-text citation.
  - **Table 4** (`table3_azv456.tex`, `tab:example_fit`): the C12 columns (a)/(b)/(c). It is now a `table*`.

### N20 · Sec 6.3.2
- **ACTION:** REPLACE
- **FIND:** `The $\Delta_R$ obtained using leave-one-out analysis can be used as a realistic estimate for this: 4.6\% for the SMC, 5.3\% for the LMC, and 10.1\% for the LMC2.`
- **WHY:** These are the stale manual-coefficient values. Sec. 5.4 and Summary (iii) of the same draft give 4.8 / 4.5 / 4.2.
```latex
The leave-one-out $\Delta_R$ (Section~\ref{ssec:loo}) can be used as a realistic estimate for this: \SmcLooDR\ per cent for the SMC, \LmcLooDR\ per cent for the LMC and \LmctwoLooDR\ per cent for the LMC2.
```

### N21 · Summary (ii)
- **ACTION:** REPLACE
- **FIND:** `with a median reduced $\chi^2$ of \SmcMedChiRphot, with \SmcNChiLtTwo of the 16 below 2. The Milky Way relation of \citetalias{CCM89} gives a reduced $\chi^2$ of \SmcCcmStat on the same data.`
- **WHY:**
  - The sightline count is 15, not 16 (C1), as the same item says.
  - Two macros swallowed the following space ("8of", "11.39on").
```latex
with a median reduced $\chi^2$ of \SmcMedChiRphot, with \SmcNChiLtTwo\ of the \SmcNCal\ below 2. The Milky Way relation of \citetalias{CCM89} gives a reduced $\chi^2$ of \SmcCcmStat\ on the same data.
```

### N22 · Summary (iv)
- **ACTION:** REPLACE
- **FIND:** `\item Because all three prescriptions are calibrated against the photometric $R(V)$, most of the $R(V)$ information lies in the optical and NIR where $R(V)$ is conventionally measured.`
- **WHY:**
  - The draft's item holds in k-space for the LMC (optical-NIR 1.7 against UV 6.9) and the LMC2 (5.3 against 21.6), but
    not for the SMC (37.4 against 23.2).
  - It also dropped the permutation result that the abstract relies on.
```latex
\item The agreement in (iii) is a property of the calibration. Recalibrating with the photometric $R(V)$ randomly permuted gives similar deviations ($p =$ \SmcPermP, \LmcPermP\ and \LmctwoPermP), and fitted to the UV reddening $E(\lambda-V)/E(B-V)$ the curves recover $R(V)$ no better than a constant (\SmcDRK, \LmcDRK\ and \LmctwoDRK\ per cent, against \SmcNullDRK, \LmcNullDRK\ and \LmctwoNullDRK). In that space the $R(V)$ information lies in the optical and NIR, where $R(V)$ is measured: the optical-NIR fits do better in the LMC and LMC2 (\LmcDRKOptnir\ and \LmctwoDRKOptnir\ per cent), but not in the SMC, whose NIR photometry is mostly removed by the quality cut (\SmcDRKOptnir\ per cent).
```

### N23 · Summary (v)
- **ACTION:** REPLACE
- **FIND:** `The scatter of individual sightlines about the prescriptions grows by a factor of two to five between $x = 4$ and $8\,\mu\mathrm{m}^{-1}$,`
- **WHY:** Part 4.2. The ratio of the half 16–84 per cent widths at x = 8 and x = 4 is 3.2 / 5.5 / 2.3, so "two to
  five" understated the LMC.
```latex
The scatter of individual sightlines about the prescriptions grows by factors of \SmcScatGrowth, \LmcScatGrowth\ and \LmctwoScatGrowth\ (SMC, LMC, LMC2) between $x = 4$ and $8\,\mu\mathrm{m}^{-1}$,
```

### N24 · Appendix A
- **ACTION:** INSERT AFTER
- **FIND:** `weighting them by their published uncertainties gives \LmcGZeroThreeerrDR\% and \LmctwoGZeroThreeerrDR\%.`
- **WHY:**
  - C13, pre-declared for Appendix A as one or two sentences, whatever the result.
  - The sets: 100 generator seeds, 5 DE seeds each, rule P4, step 1 reused.
  - All 100 sets are counted, including the 4 with an A/A(V) flag and the 41 with a k-space R(V) bound hit.
  - The real ΔR is lower than in 93 of the 100 sets.
  - Versus the check_nov single realisation (6.0 per cent): it was not representative; the median is 6.9.
```latex


\textbf{Zero-information test} To see what the calibration returns when the curve shapes carry no $R(V)$ information, we built \InjNSets\ synthetic SMC sets in which each sightline's reddening curve is the mean curve, scaled by a random amplitude with the spread of the real sightlines, plus noise drawn from its uncertainties, with the photometric $R(V)$ values assigned at random, and calibrated each set with the same procedure. They give a median $\Delta_R$ of \InjDRMed\ per cent (16th--84th percentiles \InjDRLo--\InjDRHi) in $A(\lambda)/A(V)$ and \InjDRKMed\ per cent (\InjDRKLo--\InjDRKHi) in $E(\lambda-V)/E(B-V)$; \InjNLeReal\ of the \InjNSets\ sets reach the \SmcDR\ per cent of the real SMC sample or lower.
```

### N25 · Literal numbers left in the text (t8_check)
- **ACTION:** FLAG
- **WHY:** `python revision/t8_check.py` on the 3 Nov .tex found 347 literal numbers outside tables and comments, listed with
  line numbers in `revision/out/t8_check.json`. 151 of the 357 macros are used. By group (line numbers are those of the
  3 Nov .tex):
  - **Replaced by the edits above:**
    - Sec. 2, lines 529–530 and 577 (N03–N05).
    - Line 820, the R(V) bounds (N07).
    - Sec. 5.6, lines 1172–1174 and 1184–1187 (N11–N12).
    - Fig. 7 caption, line 1195 (N14).
    - Sec. 6.2, lines 1370 and 1375 (N17–N18).
    - Sec. 6.3.2, line 1427 (N20).
    - Summary, lines 1496 and 1510 (N21, N23).
  - **Hand-typed derived values with no macro.** Not changed; each needs a registry entry or rewording:
    - Line 578: "about 100 data points compared to only 6 optical-NIR points".
    - Line 800: "within about 5\%" of 4.6, derived from G03's 4.36–4.72.
    - Line 834: "1/R(V) ≈ 0.6" (Sk −69 265).
    - Line 1160: "a higher average R(V) value of about 3".
    - Line 1089: the G03 FM90 γ (0.54–1.9) and c4 (−0.3–0.4) ranges. Verify them against G03.
  - **config.yaml settings typed in the text.** They could become macros:
    - The R(V) ranges 2.0–5.6, 3.15–3.96 and 1.68–3.41 (lines 832, 840, 1040, 1429).
    - The nominal R(V) 3.02 / 3.41 / 2.76 (lines 803, 837, 914, 1040, 1161).
    - The χ² "below 2" (lines 1099, 1496).
    - The 0.15 µm⁻¹ bins of Fig. 6 (line 1147).
    - The 10 per cent band (lines 1173–1174, 1195).
    - R(V) > 4.8 (line 1510).
    - x ≤ 8.7 (line 1699).
    - The 10 Å display binning (line 1375).
  - **Published values.** They stay literal (DECISIONS, 30 Oct):
    - V04: 93 per cent and 417 (lines 219, 665).
    - G24: 22 of 32, and the class counts 4, 2, 10 (lines 274, 530).
    - Sk −69 256: R(V) = 0.64 (lines 577, 1730).
    - The G03 and dust_extinction K and H values (line 586).
    - CCM89: 70 sightlines, line 648. A VK comment asks to verify this.
    - G23: 912 Å, 32 µm, 3.1 (line 666).
    - CCM89 bump centres and widths (line 797).
    - G03 bump centres 4.36–4.72 (line 800).
    - Brands et al.: 50 stars (line 240).
  - **Definitions and equation constants:**
    - The CCM polynomial and power-law coefficients and the x breaks 0.3, 1.1, 1.82, 3.3, 5.9, 4.6, 8 (lines 690–759).
    - The continuity values 0.66208 and 3.53402 (line 786).
    - The wavelength limits (lines 120, 195, 1420, 1484).
    - The 16th–84th percentiles.
    - "+1" in Eq. 1, NPTS = 0, 2√γ, "step 2", A/A(V) = 1.
  - **Names, references and units:**
    - HD 204827, Trumpler 37, R136, 30 Dor, M31/M33, the Sk names, AzV 214/456, SMC 5-398, MR 12 Star 9.
    - The figure and table numbers of G03, the postcodes, the Zenodo record and the `^{-1}` exponents.
    - The code example (lines 1357–1360).

### N26 · Notes for the authors
- **ACTION:** FLAG
- **WHY:**
  - **AzV 456 ranking at fixed R(V).** The best curve (LMC2) is the same in (a) and (b), but the full order is not:
    - (a): LMC2, CCM, LMC, SMC.
    - (b) and (c): LMC2, LMC, CCM, SMC.

    So write "LMC2 fits best in both cases", not "the same ranking".
  - **Appendix A injection.** The real SMC ΔR (3.7 per cent) is below 93 of 100 zero-information sets. The median of
    those sets is 6.9 per cent, higher and wider than the permutation median (5.5 per cent, p = 0.134). The check_nov
    single realisation (6.0 per cent, "as many within 10 per cent") is superseded: the median within-10 per cent count
    over the sets is 9 of 15, against 10 for the real sample (A/A(V)), and 3 against 4 in k-space.
  - **SMC near-IR.** H survives the 30 per cent cut in one calibrating sightline (AzV 23), so it is not true that no H
    survives. Sec. 2 already says this correctly with the macros.
