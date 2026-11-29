"""T8.1: LaTeX tables for the MNRAS manuscript, built only from the number registry (out/t8_numbers.json, which
make_all merges into numbers.json). Output: tables/*.tex. Cells whose inputs are missing print '\\ldots' and are listed."""
from __future__ import annotations

import json

from lib import CFG, OUT, REV

TAB = REV / "tables"
FAM = {"SMC": "smc", "LMC": "lmc", "LMC2": "lmctwo"}
NICE = {"2dfs": "2dFS~", "azv": "AzV~", "bbb-smc": "BBB-SMC~", "smc5-": "SMC~5-", "mr12-star": "MR12~Star~"}


def nice(name):
    if name.startswith("Sk"):
        p = name.split()
        return f"Sk~$-${p[1]}~{p[2]}"
    for k, v in NICE.items():
        if name.startswith(k):
            rest = name[len(k):].lstrip("0") or "0"
            return v + rest
    return name


class T:
    def __init__(self):
        self.n = json.loads((OUT / "t8_numbers.json").read_text())["numbers"]
        self.missing = []

    def __call__(self, key):
        if key not in self.n:
            self.missing.append(key)
            return r"\ldots"
        return self.n[key]["text"]

    def v(self, key):
        return self.n[key]["value"] if key in self.n else None


def sci(text, sig=2):
    """'1.2e-05' -> '$1.2\\times10^{-5}$' for the tiny SMC cubic terms, keeping `sig` significant figures."""
    try:
        v = float(text)
    except ValueError:
        return text
    if v != 0 and abs(v) < 1e-3:
        m, e = f"{v:.{sig - 1}e}".split("e")
        return f"${m}\\times10^{{{int(e)}}}$"
    return text


def table1(t):
    names = [f"a{i}" for i in range(1, 6)] + [f"b{i}" for i in range(1, 6)] + ["gamma"]
    head = ["$a_1$", "$a_2$", "$a_3$", "$f_{a1}$", "$f_{a2}$", "$b_1$", "$b_2$", "$b_3$", "$f_{b1}$", "$f_{b2}$", r"$\gamma$"]
    rows = []
    for fam, k in FAM.items():
        cells = [sci(t(f"{k}_{n}"), sig=len(t(f"{k}_{n}").split("e")[0].replace("-", "").replace(".", "").lstrip("0")))
                 for n in names]
        rows.append(f"{fam} & " + " & ".join(cells) + r" \\")
        lo = [t(f"tab1_{k}_{n}_p16") for n in names]
        hi = [t(f"tab1_{k}_{n}_p84") for n in names]
        rows.append(r"\quad 16--84\% & " + " & ".join(f"[{sci(a)}, {sci(b)}]" for a, b in zip(lo, hi)) + r" \\")
    return (r"""\begin{table*}
\caption{Coefficients of the UV segment (equations~\ref{eq:ccm_a}--\ref{eq:ccm_fb}). $a_1$ and $b_1$ follow from continuity at
$x = 3.3\,\mu\mathrm{m}^{-1}$. The second row of each family gives the 16th--84th percentile range over """ + t("n_boot")
            + r""" bootstrap resamples of the calibrating sightlines.}
\label{tab:pars}
\centering
\resizebox{\textwidth}{!}{%
\begin{tabular}{l""" + "r" * 11 + r"""}
\toprule
Extinction & """ + " & ".join(head) + r""" \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}}
\end{table*}
""")


def table2(t):
    rows = []
    for fam, k in FAM.items():
        rows.append(f"{fam} & {CFG['families'][fam]['rv_nominal']:.2f} & {t(k + '_rv_avg')} $\\pm$ {t(k + '_rv_avg_err')} & "
                    f"{t(k + '_chi_avg_full')} ({t(k + '_dof_avg_full')}) & {t(k + '_chi_avg_uv')} ({t(k + '_dof_avg_uv')}) & "
                    f"{t(k + '_worst_x')} & {t(k + '_worst_frac')} \\\\")
    return (r"""\begin{table*}
\centering
\caption{Reproduction of the published average curves at the nominal $R(V)$. Reduced $\chi^2$ with the degrees of freedom
in brackets: full curve ($x \le """ + t("x_max") + r"""\,\mu\mathrm{m}^{-1}$; the LMC $K$ and LMC2 $H$ points are excluded, see
Section~\ref{sec:data}) and UV only ($3.3 < x \le """ + t("x_max") + r"""$). The SMC average is weighted by the G24
uncertainties, the LMC and LMC2 averages by uncertainties from the scatter of their sightlines. The last two columns give the
point that dominates the full-curve $\chi^2$ and its share (\%).}
\label{tab:avg}
\begin{tabular}{lrrrrrr}
\toprule
Extinction & Nominal $R(V)$ & Best-fit $R(V)$ & $\chi^2_{\text{all}}$ (dof) & $\chi^2_{\text{UV}}$ (dof) & $x_{\max\chi^2}$ & Share \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}
\end{table*}
""")


def table3(t):
    """Table 4 of the paper (AzV 456; C12, DECISIONS 2026-11-02). Rows in order of the (b) reduced chi2."""
    K = ["lmctwo", "lmc", "ccm", "smc"]
    order = sorted(K, key=lambda k: t.v(f"azv_{k}_chi_kuv") or 1e9)
    lab = {"lmctwo": "LMC2 (this work)", "lmc": "LMC (this work)", "smc": "SMC (this work)", "ccm": "Milky Way (CCM)"}
    dag = lambda k, g: r"$^{\dagger}$" if t.v(f"azv_{k}_hit_{g}") == "yes" else ""
    cell = lambda k, g: (f"{t(f'azv_{k}_rv_{g}')}{dag(k, g)} & {t(f'azv_{k}_rv_{g}_err')} & {t(f'azv_{k}_rv_{g}_err_sc')} & "
                         f"{t(f'azv_{k}_chi_{g}')}")
    rows = [f"{lab[k]} & {t(f'azv_{k}_chi_fixed')} & {cell(k, 'kuv')} & {cell(k, 'kfull')} \\\\" for k in order]
    hits = any(t.v(f"azv_{k}_hit_{g}") == "yes" for k in K for g in ("kuv", "kfull"))
    hit_note = (r"A dagger marks a fit at an $R(V)$ bound (" + t("rv_lo") + " or " + t("rv_hi") + ")." if hits else
                r"No fit reaches an $R(V)$ bound (" + t("rv_lo") + " or " + t("rv_hi") + ").")
    return (r"""\begin{table*}
\caption{Each curve fitted to the extinction of AzV~456 in $E(\lambda-V)/E(B-V)$, weighted by the G24 uncertainties.
(a) $R(V)$ known: reduced $\chi^2$ of the UV ($3.3 < x \le """ + t("x_max") + r"""\,\mu\mathrm{m}^{-1}$, """ + t("azv_n_uv")
            + r""" points) at the photometric $R(V) = """ + t("azv_rv_gtwofour") + r" \pm " + t("azv_rv_gtwofour_err")
            + r"""$ of G24, with no free parameter. (b) $R(V)$ unknown: best-fit $R(V)$ from the UV, its statistical error
$\sigma$, the error scaled by $\sqrt{\chi^2_\nu}$, and the reduced $\chi^2_\nu$ ($N - 1$ degrees of
freedom). (c) As (b) for the full curve, $x \le """ + t("x_max") + r"""\,\mu\mathrm{m}^{-1}$ (the G24 $JHK$ and $UBV$ points
and the UV; """ + t("azv_n_full") + r""" points). Rows are in order of $\chi^2_\nu$ in (b). """ + hit_note + r"""}
\label{tab:example_fit}
\centering
\begin{tabular}{lrrrrrrrrr}
\toprule
& (a) $R(V)$ known & \multicolumn{4}{c}{(b) $R(V)$ unknown, UV} & \multicolumn{4}{c}{(c) $R(V)$ unknown, full curve} \\
\cmidrule(lr){2-2}\cmidrule(lr){3-6}\cmidrule(lr){7-10}
Curve & $\chi^2_\nu$ & $R(V)$ & $\sigma$ & $\sigma\sqrt{\chi^2_\nu}$ & $\chi^2_\nu$ & $R(V)$ & $\sigma$ & $\sigma\sqrt{\chi^2_\nu}$ & $\chi^2_\nu$ \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}
\end{table*}
""")


def table4(t):
    fr = lambda f: "--".join(f"{v:g}" for v in CFG["families"][f]["rv_range"])
    row = lambda lab, cells: f"{lab} & " + " & ".join(cells) + r" \\"
    K = list(FAM.values())
    lines = [
        row("Calibration", [f"{t('smc_n_cal')} sightlines (G24)", f"{t('lmc_n_cal')} sightlines (G03)", f"{t('lmctwo_n_cal')} sightlines (G03)"]),
        row("Nominal $R(V)$", [f"{CFG['families'][f]['rv_nominal']:.2f}" for f in FAM]),
        row("$R(V)$ range", [fr(f) for f in FAM]),
        row(r"$\Delta_R$ in-sample / leave-one-out (\%)", [f"{t(k + '_dR')} / {t(k + '_loo_dR')}" for k in K]),
        row(r"Scatter, $x = 4$", [t(k + "_scat_four") for k in K]),
        row(r"Scatter, $x = 8$", [t(k + "_scat_eight") for k in K]),
        row(r"Coefficient uncertainty at the $R(V)$ limits (\%)", [f"{t(k + '_env_lo_pct')} / {t(k + '_env_hi_pct')}" for k in K]),
    ]
    return (r"""\begin{table*}
\caption{Summary of the three prescriptions for users. Scatter: 16th--84th percentile half-width, across the calibrating
sightlines, of the residual $A(x)/A(V)$ at the photometric $R(V)$ (bins of 0.15\,$\mu\mathrm{m}^{-1}$). Coefficient
uncertainty: largest bootstrap 16th--84th half-width of $A(x)/A(V)$ over $3.3 \le x \le 8$, at the lower / upper end of the
$R(V)$ range.}
\label{tab:usage}
\centering
\begin{tabular}{llll}
\toprule
& SMC & LMC & LMC2 \\
\midrule
""" + "\n".join(lines) + r"""
Validity in $x$ & \multicolumn{3}{c}{0.455--""" + t("x_max") + r"""\,$\mu\mathrm{m}^{-1}$ calibrated; 0.3--0.455 is CCM (untested)} \\
\bottomrule
\end{tabular}
\end{table*}
""")


def table5(t):
    rows = []
    for fam, k in FAM.items():
        keys = sorted({kk.split("_")[2] if fam != "LMC2" else kk.split("_")[2] for kk in t.n
                       if kk.startswith(f"tab5_{k}_") and kk.endswith("_rv_pub")})
        names = [kk[len(f"tab5_{k}_"):-len("_rv_pub")] for kk in t.n if kk.startswith(f"tab5_{k}_") and kk.endswith("_rv_pub")]
        for n in names:
            q = lambda s: t(f"tab5_{k}_{n}_{s}")
            chi = f"{q('chi_fixed')} & {q('chi_fit')}" if fam == "SMC" else r"\ldots & \ldots"
            rms = r"\ldots & \ldots" if fam == "SMC" else f"{q('rms_fixed')} & {q('rms_fit')}"
            flag = r"$^{a}$" if t.v(f"tab5_{k}_{n}_hit") else ""
            rows.append(f"{fam} & {nice(n)}{flag} & {q('rv_pub')} $\\pm$ {q('rv_err')} & {q('rv_uv')} & {q('dev_uv')} & "
                        f"{q('rv_k')} $\\pm$ {q('rv_k_err')} & {q('dev_k')} & {q('z_k')} & {q('rv_k_opt')} & {q('rv_ccm')} & "
                        f"{chi} & {rms} \\\\")
    return (r"""\begin{landscape}
\begin{table}
\caption{Best-fit $R(V)$ for each calibrating sightline. $A/A(V)$: fit to $A(x)/A(V)$ in the UV ($3.3 < x \le """ + t("x_max")
            + r"""$). $k$: fit to $E(x-V)/E(B-V)$ in the UV, and in the optical and NIR ($x \le 3.3$). $\Delta$ is the
percentage difference from the photometric value and $z = (R_k - R_{\rm phot})/\sigma_{\rm phot}$. CCM: Milky Way curve
fitted to $A(x)/A(V)$ in the UV. $\chi^2$ (SMC, weighted by the measurement uncertainties) and RMS (LMC, LMC2, unweighted) of
the UV residuals at the photometric and at the best-fit $R(V)$. Uncertainties are statistical only.}
\label{tab:sightlines}
\centering
\begin{tabular}{llrrrrrrrrrrrr}
\toprule
Family & Sightline & $R_{\rm phot}$ & $R_{A/A(V)}$ & $\Delta$ (\%) & $R_k$ & $\Delta_k$ (\%) & $z_k$ & $R_{k,\rm opt}$ &
CCM $R$ & $\chi^2_{\rm fixed}$ & $\chi^2_{\rm fit}$ & RMS$_{\rm fixed}$ & RMS$_{\rm fit}$ \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}
\\ $^{a}$ A fit at an $R(V)$ bound (1 or 8).
\end{table}
\end{landscape}
""")


def table_null(t):
    rows = []
    for fam, k in FAM.items():
        if t(k + "_perm_n") != t("n_perm"):
            raise SystemExit(f"table_null: {fam} has N = {t(k + '_perm_n')} permutations, not {t('n_perm')}; the caption assumes one N")
        stat = "smc_med_chi_rphot" if fam == "SMC" else f"{k}_med_rms_rphot"
        rows.append(f"{fam} & {t(k + '_dR')} / {t(k + '_dR_k')} & {t(k + '_loo_dR')} / {t(k + '_loo_dR_k')} & "
                    f"{t(k + '_null_dR')} / {t(k + '_null_dR_k')} & {t(k + '_ccm_dR')} / {t(k + '_ccm_dR_k')} & "
                    f"{t(k + '_perm_dR')} / {t(k + '_perm_dR_k')} & {t(k + '_perm_p')} / {t(k + '_perm_p_k')} & "
                    f"{t(stat)} / {t(k + '_ccm_stat')} \\\\")
    n_le = ", ".join(f"{t(k + '_perm_n_le')} / {t(k + '_perm_n_le_k')}" for k in FAM.values())
    return (r"""\begin{table*}
\caption{How much $R(V)$ information the calibration uses. $\Delta_R$ (\%) of the UV fits in $A(x)/A(V)$ / in
$E(x-V)/E(B-V)$: this work, in-sample and leave-one-out; the null model (Section~\ref{ssec:rv_source}: the mean reddening
curve of the other sightlines; in $E(x-V)/E(B-V)$ it carries no $R(V)$, so the median photometric $R(V)$ of the other
sightlines is used); the CCM Milky Way curve; and the median over $N = """ + t("n_perm") + r"""$ recalibrations with the
photometric $R(V)$ permuted. $p = (1 + n)/(N + 1)$, where $n$ is the number of permutations with $\Delta_R$ at or below
the real value ($n$ = """ + n_le + r""" for the SMC, LMC and LMC2). Last column: median $\chi^2$ (SMC) or RMS (LMC, LMC2)
at the photometric $R(V)$, this work / CCM.}
\label{tab:null}
\centering
\begin{tabular}{lrrrrrrr}
\toprule
Family & This work & Leave-one-out & Null & CCM MW & Permutation & $p$ & Fit at $R_{\rm phot}$ \\
\midrule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}
\end{table*}
""")


def table_bounds():
    rows = []
    for fam in ("SMC", "LMC"):
        b = CFG["coef_bounds"][fam]
        rows.append(("SMC" if fam == "SMC" else "LMC, LMC2") + " & " +
                    " & ".join(f"[{lo:g}, {hi:g}]" for lo, hi in zip(b["lo"], b["hi"])) + r" \\")
    return (r"""\begin{table*}
\caption{Bounds on the free coefficients (the same box for every family; $f_{a2}$, $f_{b2}$ of the SMC are limited to
$\pm10^{-4}$). SMC order: $a_2, a_3, b_2, b_3, f_{a1}, f_{a2}, f_{b1}, f_{b2}, \gamma$; LMC and LMC2: $a_2, a_3, b_2, b_3,
f_1, f_2, \gamma$.}
\label{tab:bounds}
\centering
\begin{tabular}{l""" + "l" * 9 + r"""}
\toprule
""" + "\n".join(rows) + r"""
\bottomrule
\end{tabular}
\end{table*}
""")


def run():
    TAB.mkdir(exist_ok=True)
    t = T()
    for name, fn in [("table1_coefficients", table1), ("table2_averages", table2), ("table3_azv456", table3),
                     ("table4_usage", table4), ("table5_sightlines", table5), ("table_null", table_null)]:
        (TAB / f"{name}.tex").write_text("% Generated by revision/t8_tables.py from numbers.json -- do not edit.\n" + fn(t))
    (TAB / "table_bounds.tex").write_text("% Generated by revision/t8_tables.py from config.yaml -- do not edit.\n" + table_bounds())
    (OUT / "t8_tables_missing.json").write_text(json.dumps(sorted(set(t.missing)), indent=1))
    print(f"tables written; {len(set(t.missing))} missing cells: {sorted(set(t.missing))[:12]}")


if __name__ == "__main__":
    run()
