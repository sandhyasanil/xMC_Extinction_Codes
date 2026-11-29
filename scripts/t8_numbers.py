"""T8.3: every quantity used in the text, from the stage outputs, into the number registry (-> numbers.json and the
numbers.tex macros for paper=True). Nothing here is typed by hand: each value is read from out/*.json or config.yaml.
Quantities whose inputs are not yet available (bootstrap, permutation) are listed under 'missing' and get no macro."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import fitlib as F
from lib import CFG, OUT, Registry

FAM = {"SMC": "smc", "LMC": "lmc", "LMC2": "lmctwo"}

def sci_tex(v, sig=1):
    """1e-4 -> '$1 \\times 10^{-4}$'; sig = significant figures in the mantissa."""
    if v == 0:
        return "0"
    mant, exp = f"{v:.{sig - 1}e}".split("e")      # '1e-04' -> ('1', '-04')
    return f"${mant} \\times 10^{{{int(exp)}}}$"   # int() drops the '-04' padding

def load(name):
    f = OUT / name
    return json.loads(f.read_text()) if f.exists() else None


def run():
    R = Registry("t8")
    missing = []
    t3, t4, t5, t6, t7, t2 = (load(f) for f in ("t3_summary.json", "t4_kspace.json", "t5_null.json", "t6_ccm.json",
                                                 "t7_external.json", "t2_audit.json"))
    O, rs = CFG["optimiser"], CFG["resampling"]

    def add(key, value, fmt, desc, paper=True):
        if value is None:
            missing.append(key)
            return
        R.add(key, value, fmt=fmt, desc=desc, paper=paper)

    def add_sci(key, value, desc, sig=1, paper=True):
        if value is None:
            missing.append(key)
            return
        R.add(key, sci_tex(value, sig), fmt="{}", desc=desc, paper=paper)

    pc = "{:.1f}"           # percentages
    # ---- settings (config)
    add("n_seeds", len(O["seeds"]), "{:d}", "DE seeds per step")
    add("de_popsize", O["popsize"], "{:d}", "DE popsize")
    add("de_maxiter", O["maxiter"], "{:d}", "DE maxiter")
    add("de_tol", O["tol"], "{:g}", "DE tol")
    add("de_recomb", O["recombination"], "{:g}", "DE recombination")
    add("chi_tol_pct", 100 * (O["chi2_tolerance"] - 1), "{:.0f}", "step-2 chi2 tolerance above chi2_min (%)")
    add("rv_lo", CFG["rv_fit"]["bounds"][0], "{:g}", "R(V) fit lower bound")
    add("rv_hi", CFG["rv_fit"]["bounds"][1], "{:g}", "R(V) fit upper bound")
    add("x_max", CFG["gate1"]["C11_x_max"], "{:g}", "fit range upper limit (micron^-1)")
    add("qcut_pct", 100 * CFG["data"]["smc_quality_cut"], "{:.0f}", "quality cut on fractional error (%)")
    add("n_boot", rs["n_bootstrap"], "{:d}", "bootstrap replicates")
    add("n_perm", rs["n_permutation"], "{:d}", "permutation replicates")
    add("n_mc", CFG["rphot_mc"]["n_draws"], "{:d}", "R_phot Monte Carlo draws")
    add("smc_fatwo_lim", CFG["coef_bounds"]["SMC"]["hi"][5], "{:.0e}", "SMC |fa2|, |fb2| limit")
    add_sci("smc_fatwo_lim_tex", CFG["coef_bounds"]["SMC"]["hi"][5], "SMC |fa2|, |fb2| limit (Latex style)")

    # ---- data
    S = F.sightlines("SMC")
    band = lambda s, b: sum(1 for s_ in S if np.any(s_["band"].astype(str) == "John" + b))   # G24 NAME column: JohnJ etc.
    for b in ("J", "H", "K"):
        add(f"smc_n_keep_{b}", band(None, b), "{:d}", f"SMC calibrating sightlines keeping {b}")
    for fam in FAM:
        add(f"{FAM[fam]}_n_cal", len(F.sightlines(fam)), "{:d}", f"{fam} calibrating sightlines")
    add("smc_n_rv_gt_fourpteight", int(sum(s["rv_pub"] > 4.8 for s in S)), "{:d}", "SMC sightlines with R_phot > 4.8")
    cnt = pd.read_csv(F.DATA / "smc_npts0_counts.csv").set_index("sightline").loc[[s["name"] for s in S]]
    add("smc_npts_zero_pct", 100 * cnt.n_npts0.sum() / cnt.n_rows.sum(), pc, "G24 NPTS = 0 rows dropped (% of points)")
    if t2:
        d8 = t2["T2.8"]
        for fam in ("LMC", "LMC2"):
            rs_ = d8[fam]["repo_sample"]
            add(f"{FAM[fam]}_dig_mean", rs_["mean_of_means_axav"], "{:+.3f}", f"{fam} digitisation mean residual (A/AV)")
            add(f"{FAM[fam]}_dig_rms", rs_["median_rms_axav"], "{:.2f}", f"{fam} digitisation median RMS (A/AV)")
        st = t2["T2.5"]["shift_test"]["2"]
        add("gzero_err_shift_match", st["n_equal"], "{:d}", "G03 LMC/LMC2 errors = SMC Bar shifted by 2 (rows)")
        add("gzero_err_shift_rows", st["n_compared"], "{:d}", "rows compared for the shift")
        d6 = t2["T2.6"]
        add("lmc_k_recomputed", d6["LMC_K"]["mean"], "{:.3f}", "LMC A(K)/A(V) from the sightlines")
        add("lmc_k_recomputed_err", d6["LMC_K"]["sem"], "{:.3f}", "its standard error")
        add("lmctwo_h_recomputed", d6["LMC2_H"]["mean"], "{:.3f}", "LMC2 A(H)/A(V) from the sightlines")
        add("lmctwo_h_recomputed_err", d6["LMC2_H"]["sem"], "{:.3f}", "its standard error")

    # ---- T3 per family
    m = t3["variants"]["main"]
    for fam, k in FAM.items():
        r = m[fam]
        from gate4_apply import coef_tuples        # Table 1 = exactly the model-file values (5 significant figures)
        a, b, g = coef_tuples(fam)
        for i in range(5):
            add(f"{k}_a{i + 1}", a[i], "{:.5g}", f"{fam} a{i + 1}", paper=False)
            add(f"{k}_b{i + 1}", b[i], "{:.5g}", f"{fam} b{i + 1}", paper=False)
        add(f"{k}_gamma", g, "{:.5g}", f"{fam} gamma", paper=False)
        bp = r["bump"]
        add(f"{k}_fwhm", bp["fwhm"], "{:.2f}", f"{fam} bump FWHM = 2 sqrt(gamma)")
        add(f"{k}_bump_term", bp["bump_term"], "{:.3f}", f"{fam} bump term (a3 + b3/R)/gamma at nominal R")
        add(f"{k}_bump_pct", 100 * bp["frac_vs_without"], pc, f"{fam} bump: % above the curve without it")
        add(f"{k}_athree", bp["a3"], "{:.4f}", f"{fam} a3")
        add(f"{k}_bthree", bp["b3"], "{:.4f}", f"{fam} b3")
        add(f"{k}_seed", r["adopted_seed"], "{:d}", f"{fam} adopted seed")
        add(f"{k}_dR", 100 * r["dR"], pc, f"{fam} Delta_R in-sample (A/AV, UV, %)")
        add(f"{k}_dR_k", 100 * r["dR_k"], pc, f"{fam} Delta_R in-sample (k-space, UV, %)")
        add(f"{k}_dR_seed_lo", 100 * r["dR_seed_range"][0], "{:.2f}", f"{fam} Delta_R seed range low")
        add(f"{k}_dR_seed_hi", 100 * r["dR_seed_range"][1], "{:.2f}", f"{fam} Delta_R seed range high")
        add(f"{k}_curve_seed_pct", 100 * r["curve_seed_maxrel"], pc, f"{fam} max curve difference among seeds (%)")
        add(f"{k}_chi_min", r["chi2_min"], "{:.3f}", f"{fam} step-1 chi2_min (UV)")
        add(f"{k}_chi_avg_uv", r["average"]["uv"]["redchi2"], "{:.3f}", f"{fam} chi2 to the average, UV (dof N-1)")
        add(f"{k}_chi_min_2sf", r["chi2_min"], "{:.2g}", f"{fam} step-1 chi2_min (UV) 2 sig figs")
        add(f"{k}_chi_min_2dp", r["chi2_min"], "{:.2f}", f"{fam} step-1 chi2_min (UV) 2 decimal places")
        add(f"{k}_chi_avg_uv_2sf", r["average"]["uv"]["redchi2"], "{:.2g}", f"{fam} chi2 to the average, UV (dof N-1) 2 sig figs")
        add(f"{k}_chi_avg_uv_2dp", r["average"]["uv"]["redchi2"], "{:.2f}", f"{fam} chi2 to the average, UV (dof N-1) 2 decimal places")
        add(f"{k}_dof_avg_uv", r["average"]["uv"]["dof"], "{:d}", f"{fam} dof, UV average")
        fu = r["average"]["full"]
        add(f"{k}_chi_avg_full", fu["redchi2"], "{:.3f}", f"{fam} chi2 to the average, full curve (C2 points out)")
        add(f"{k}_chi_avg_full_2sf", fu["redchi2"], "{:.2g}", f"{fam} chi2 to the average, full curve (C2 points out) 2 sig figs")
        add(f"{k}_dof_avg_full", fu["dof"], "{:d}", f"{fam} dof, full average")
        add(f"{k}_rv_avg", fu["rv_bestfit"], "{:.3f}", f"{fam} best-fit R(V) of the average (full curve)")
        add(f"{k}_rv_avg_2sf", fu["rv_bestfit"], "{:.2g}", f"{fam} best-fit R(V) of the average (full curve) 2 sig fig")
        add(f"{k}_rv_avg_2dp", fu["rv_bestfit"], "{:.2f}", f"{fam} best-fit R(V) of the average (full curve) 2 decimal places")
        add(f"{k}_rv_avg_err", fu["rv_bestfit_err"], "{:.3f}", f"{fam} its error")
        add(f"{k}_rv_avg_err_2sf", fu["rv_bestfit_err"], "{:.2g}", f"{fam} its error 2 sig figs")
        add(f"{k}_rv_avg_dev", abs(fu["rv_dev_pct"]), pc, f"{fam} |best-fit - nominal| (%)")
        add(f"{k}_rv_avg_dev_2sf", abs(fu["rv_dev_pct"]), "{:.2g}", f"{fam} |best-fit - nominal| (%) 2 sig fig")
        add(f"{k}_worst_x", fu["worst_x"], "{:.3f}", f"{fam} dominant point x (full)")
        add(f"{k}_worst_frac", 100 * fu["worst_frac"], "{:.0f}", f"{fam} dominant point share of chi2 (%)")
        if "full_c2_recomputed" in r["average"]:
            add(f"{k}_rv_avg_printed", r["average"]["full_c2_printed"]["rv_bestfit"], "{:.3f}", f"{fam} R(V) of average with C2 point as printed")
            add(f"{k}_rv_avg_printed_2sf", r["average"]["full_c2_printed"]["rv_bestfit"], "{:.2g}", f"{fam} R(V) of average with C2 point as printed 2 sig figs")
            add(f"{k}_chi_avg_printed", r["average"]["full_c2_printed"]["redchi2"], "{:.2f}", f"{fam} full chi2 with C2 point as printed")
            add(f"{k}_rv_avg_recomp", r["average"]["full_c2_recomputed"]["rv_bestfit"], "{:.3f}", f"{fam} R(V) of average with C2 point recomputed")
        add(f"{k}_cont_max", max(abs(r["continuity"]["da_exact"]), abs(r["continuity"]["db_exact"])), "{:.0e}",
            f"{fam} continuity at x = 3.3 (derived a1, b1)", paper=False)
        ps = r["per_sightline"]
        if fam == "SMC":
            c2 = [x["chi2_rphot"] for x in ps]
            add("smc_med_chi_rphot", float(np.median(c2)), "{:.2f}", "SMC median reduced chi2 at R_phot (UV, dof N)")
            add("smc_n_chi_lt_two", int(sum(c < 2 for c in c2)), "{:d}", "SMC sightlines with chi2 < 2 at R_phot")
            add("smc_max_chi_rphot", float(max(c2)), "{:.1f}", "SMC largest chi2 at R_phot")
        else:
            add(f"{k}_med_rms_rphot", float(np.median([x["rms_rphot"] for x in ps])), "{:.2f}", f"{fam} median RMS at R_phot (A/AV)")
        L = r["loo"]
        add(f"{k}_loo_dR", 100 * L["dR_out"], pc, f"{fam} Delta_R leave-one-out (A/AV, %)")
        add(f"{k}_loo_dR_k", 100 * L["dR_out_k"], pc, f"{fam} Delta_R leave-one-out (k, %)")
        add(f"{k}_loo_stat", L["stat_out"], "{:.2f}", f"{fam} leave-one-out median {L['stat_name']}")
        add(f"{k}_n_loo_bound", int(sum(bool(f["flags"]) for f in L["folds"])), "{:d}", f"{fam} LOO folds with a coefficient at a bound")
        add(f"{k}_draft_dR", 100 * r["draft_on_new_data"]["dR"], pc, f"{fam} Delta_R of the draft coefficients on the adopted data")
        add(f"{k}_draft_curve_pct", 100 * r["draft_on_new_data"]["curve_maxrel_vs_new"], "{:.0f}", f"{fam} max |new/draft - 1| of the curve (%)")
        sc = r["scatter"]
        add(f"{k}_scat_four", sc["halfwidth_x4"], "{:.2f}", f"{fam} scatter (16-84 half-width) at x = 4")
        add(f"{k}_scat_four_2sf", sc["halfwidth_x4"], "{:.2g}", f"{fam} scatter (16-84 half-width) at x = 4 2 sig figs")
        add(f"{k}_scat_eight", sc["halfwidth_x8"], "{:.2f}", f"{fam} scatter (16-84 half-width) at x = 8")
        add(f"{k}_scat_eight_2sf", sc["halfwidth_x8"], "{:.2g}", f"{fam} scatter (16-84 half-width) at x = 8 2 sig figs")
        add(f"{k}_scat_growth", sc["halfwidth_x8"] / sc["halfwidth_x4"], "{:.1f}",
            f"{fam} scatter growth: half 16-84 width at x = 8 over x = 4 (unrounded widths)")
        bs = r.get("bootstrap")
        if bs:
            add(f"{k}_boot_n_bound", bs["n_coef_at_bound"], "{:d}", f"{fam} bootstrap replicates with a coefficient at a bound")
            add(f"{k}_boot_n_nc", bs["n_not_converged"], "{:d}", f"{fam} bootstrap replicates not converged")
            for Rk, env in bs["envelope"].items():
                tag = "lo" if float(Rk[1:]) == CFG["families"][fam]["rv_range"][0] else "hi"
                add(f"{k}_env_{tag}_pct", 100 * env["max_rel_halfwidth"], "{:.0f}", f"{fam} bootstrap 16-84 half-width, max over x, at R = {Rk[1:]} (%)")
        else:
            missing.append(f"{k}_bootstrap")
    # ---- quantities the manuscript text needs (Part B edits)
    from _common import ccm_optical_nir
    for fam, k in FAM.items():
        xf, yf, ef = F.average(fam, "main", full=True)
        mo = xf <= 3.3
        a, b = ccm_optical_nir(xf[mo])
        r2 = ((yf[mo] - a - b / CFG["families"][fam]["rv_nominal"]) / ef[mo]) ** 2
        drop = np.isin(np.round(xf[mo], 3), np.round(CFG["gate1"]["C2_full_chi2_drop"].get(fam, []), 3))
        add(f"{k}_ccm_optnir_chi", float(r2[~drop].sum() / (np.sum(~drop) - 1)), "{:.2f}",
            f"{fam}: CCM optical-NIR reduced chi2 to the average (x <= 3.3, C2 points out, dof N-1)")
        if drop.any():
            add(f"{k}_ccm_optnir_chi_printed", float(r2.sum() / (len(r2) - 1)), "{:.1f}",
                f"{fam}: same with the C2 point as printed")
        sc = m[fam]["scatter"]
        med = np.array(sc["median"], float)
        g = np.array(sc["grid"])
        add(f"{k}_resid_med_min", float(np.nanmin(med)), "{:+.2f}", f"{fam} median residual at R_phot, minimum over x")
        add(f"{k}_resid_med_max", float(np.nanmax(med)), "{:+.2f}", f"{fam} median residual at R_phot, maximum over x")
    import SMC as _S
    from fitlib import OPT_BREAK
    cont = []
    for fam, mod in (("SMC", "SMC"), ("LMC", "LMC"), ("LMC2", "LMC2")):
        cls = getattr(__import__(mod), f"{mod}Extinction")
        ca, cb = cls._uv(np.array([OPT_BREAK]))
        cont.append(max(abs(ca[0] - F.A_BREAK), abs(cb[0] - F.B_BREAK)))
    add("cont_tab_max", float(max(cont)), "{:.0e}", "continuity at x = 3.3 with the tabulated (model-file) coefficients")
    add_sci("cont_tab_max_tex", float(max(cont)), "continuity at x = 3.3, tabulated coefficients (LaTeX form)")
    q = m["SMC"]["coefficients"]
    xx, RR = np.linspace(5.9, 8, 200), np.linspace(*CFG["families"]["SMC"]["rv_range"], 37)
    add("smc_cubic_max", float(np.max(np.abs((q["fa2"] + q["fb2"] / RR[:, None]) * (xx - 5.9) ** 3))), "{:.0e}",
        "largest contribution of the SMC cubic far-UV terms to A/A(V)")
    add_sci("smc_cubic_max_tex", float(np.max(np.abs((q["fa2"] + q["fb2"] / RR[:, None]) * (xx - 5.9) ** 3))), "largest contribution of the SMC cubic far-UV terms to A/A(V)(LaTeX form)")
    pl = F.published_rv("LMC")
    pl = pl[~pl.sightline.isin(CFG["exclude"].get("LMC", []) + CFG["gate1"]["C7_lmc_omit"])]
    add("lmc_rv_span_over_sig", float((pl.rv_pub.max() - pl.rv_pub.min()) / pl.rv_pub_err.median()), "{:.1f}",
        "LMC R(V) span of the sample in units of the median photometric error")
    import t7_external as T7
    add("smc_n_sightlines_gtwofour", len(F.published_rv("SMC")) + len(T7.NONCAL), "{:d}",
        "SMC sightlines in G24 (16 steep + 16 others)")
    pub = F.published_rv("SMC").set_index("sightline")
    add("smc_n_steep", len(pub), "{:d}", "G24 steep SMC sightlines (before C1)")
    add("star_nine_rv", float(pub.loc["mr12-star09", "rv_pub"]), "{:.2f}", "MR12 Star 9 photometric R(V)")
    add("star_nine_rv_err", float(pub.loc["mr12-star09", "rv_pub_err"]), "{:.2f}", "its uncertainty")
    add("azvtwoonefour_rv_pub", float(pub.loc["azv214", "rv_pub"]), "{:.2f}", "AzV 214 photometric R(V)")
    add("azvtwoonefour_rv_err", float(pub.loc["azv214", "rv_pub_err"]), "{:.2f}", "its uncertainty")
    if t2:
        add("lmc_n_gzero", len(t2["T2.4"]["g03_lmc_average"]), "{:d}", "G03 LMC average sample size")
        sk = [r for r in t2["T2.8"]["LMC"]["per_sightline"] if r["sightline"] == "Sk 69 206"][0]
        add("sk_twozerosix_offset", sk["mean_axav"], "{:.1f}", "Sk -69 206: mean digitised minus G03 FM90 (A/AV, x > 3)")
    add("lmctwo_n_gzero", len(F.published_rv("LMC2")), "{:d}", "G03 LMC2 sample size (incl. Sk -69 256)")
    add("seed_tie_pp", CFG["optimiser"]["seed_tie_pp"], "{:g}", "P4 tie tolerance (percentage points)")
    fr = []
    for fam in FAM:
        q = F.published_rv(fam)
        q = q[~q.sightline.isin(CFG["exclude"].get(fam, []) + (CFG["gate1"]["C7_lmc_omit"] if fam == "LMC" else []))]
        fr += list(q.rv_pub_err / q.rv_pub)
    add("rv_frac_err_min", 100 * min(fr), "{:.0f}", "smallest sigma(R_phot)/R_phot over the calibrating sightlines (%)")
    add("rv_frac_err_max", 100 * max(fr), "{:.0f}", "largest sigma(R_phot)/R_phot (%)")
    # ---- verification ladder and stop-condition facts (report only)
    v = t3["verification"]
    add("rung_one_identity", v["rung1_identity_max"], "{:.1e}", "max |model files - adopted| in a, b (Gate 4 rounding)", paper=False)
    add("rung_one_cont", v["rung1_continuity_max"], "{:.1e}", "max continuity residual, adopted, derived a1 b1", paper=False)
    add("rung_three", v["rung3_max"], "{:.1e}", "max |closed form - numerical| R(V), adopted, both spaces", paper=False)
    for fam, k in FAM.items():
        add(f"{k}_step_one_spread_pct", 100 * v["rung4_spread"][fam], "{:.2f}", f"{fam} step-1 chi2 spread across seeds (%)", paper=False)
    lb = t3["lmc_b3"]
    add("lmc_bthree_min", lb["min"], "{:.2f}", "LMC b3, smallest over all LMC runs", paper=False)
    add("lmc_bthree_max", lb["max"], "{:.3f}", "LMC b3, largest over all LMC runs", paper=False)
    add("lmc_bthree_hi", CFG["coef_bounds"]["LMC"]["hi"][3], "{:g}", "LMC b3 upper bound", paper=False)
    add("lmc_alt_seed", lb["best_unbounded_seed"], "{:d}", "lowest-dR LMC seed without a bound hit", paper=False)
    add("lmc_alt_bthree", lb["best_unbounded_b3"], "{:.3f}", "its b3", paper=False)
    add("lmc_alt_ddr_pp", lb["best_unbounded_ddR_pp"], "{:+.4f}", "its dR minus the adopted dR (pp)", paper=False)
    add("smc_fbone", m["SMC"]["coefficients"]["fb1"], "{:.3f}", "SMC adopted fb1", paper=False)
    xa, ya, ea = F.average("SMC", "main")
    add("smc_avg_err_min", float(ea.min()), "{:.3f}", "SMC average UV errors, min", paper=False)
    add("smc_avg_err_max", float(ea.max()), "{:.3f}", "SMC average UV errors, max", paper=False)
    rr = np.abs(np.array(t6["families"]["SMC"]["avg_resid_over_err"]["r"]))
    add("smc_ccmreg_sig_max", float(rr.max()), "{:.0f}", "CCM regression: largest |residual|/sigma on the SMC average", paper=False)
    add("smc_ccmreg_sig_med", float(np.median(rr)), "{:.0f}", "CCM regression: median |residual|/sigma", paper=False)
    # ---- T4
    for fam, k in FAM.items():
        s4 = t4["families"][fam]["summary"]
        add(f"{k}_dR_k_optnir", 100 * s4["k_optnir"]["dR"], pc, f"{fam} Delta_R k-space optical+NIR (%)")
        add(f"{k}_dR_k_all", 100 * s4["k_all"]["dR"], pc, f"{fam} Delta_R k-space all x (%)")
        add(f"{k}_z_k_uv", s4["k_uv"]["median_abs_z"], "{:.2f}", f"{fam} median |R_k - R_phot|/sigma, UV")
        add(f"{k}_z_axav_uv", s4["axav_uv"]["median_abs_z"], "{:.2f}", f"{fam} median |R - R_phot|/sigma, A/AV UV")
    for fam, k in FAM.items():
        rows4 = t4["families"][fam]["per_sightline"]
        n = len(rows4)
        for key, lab in (("axav_uv", "auv"), ("k_uv", "kuv"), ("k_optnir", "kopt")):
            add(f"{k}_n_within_ten_{lab}", int(sum(abs(r[key]["dev"]) <= 0.10 for r in rows4)), "{:d}",
                f"{fam} sightlines with |R_fit/R_phot - 1| <= 10 % ({key})")
        add(f"{k}_n_below_auv", int(sum(r["axav_uv"]["dev"] < 0 for r in rows4)), "{:d}", f"{fam} sightlines with R_fit < R_phot (A/AV UV)")
        add(f"{k}_med_signed_dev_auv", 100 * float(np.median([r["axav_uv"]["dev"] for r in rows4])), "{:+.1f}",
            f"{fam} median signed (R_fit/R_phot - 1), A/AV UV (%)")
    mc = t4["families"]["SMC"]["rphot_mc"]
    add("smc_mc_dR", 100 * mc["dR_axav"]["median"], pc, "SMC Delta_R, R_phot Monte Carlo median (A/AV)")
    add("smc_mc_dR_lo", 100 * mc["dR_axav"]["p16"], pc, "16th percentile")
    add("smc_mc_dR_hi", 100 * mc["dR_axav"]["p84"], pc, "84th percentile")
    # ---- T5
    for fam, k in FAM.items():
        f5 = t5["families"][fam]
        sm = f5["summary"]
        add(f"{k}_null_dR", 100 * sm["null"]["dR"], pc, f"{fam} null model Delta_R (A/AV)")
        add(f"{k}_null_dR_k", 100 * sm["null"]["dR_k"], pc, f"{fam} null Delta_R k-space (median R_phot of the others)")
        add(f"{k}_ccm_dR", 100 * sm["ccm_mw"]["dR"], pc, f"{fam} CCM MW Delta_R (A/AV)")
        add(f"{k}_ccm_dR_k", 100 * sm["ccm_mw"]["dR_k"], pc, f"{fam} CCM MW Delta_R (k)")
        add(f"{k}_ccm_stat", sm["ccm_mw"]["stat"], "{:.2f}", f"{fam} CCM MW median {f5['stat_name']} at R_phot")
        P = f5["permutation"]
        add(f"{k}_ccm_stat_2sf", sm["ccm_mw"]["stat"], "{:.2g}", f"{fam} CCM MW median {f5['stat_name']} at R_phot 2 sig figs")
        P = f5["permutation"]
        if P:
            add(f"{k}_perm_dR", 100 * P["dR"]["median"], pc, f"{fam} permutation median Delta_R (A/AV)")
            add(f"{k}_perm_p", P["dR"]["p_value"], "{:.3f}", f"{fam} permutation p-value (A/AV)")
            add(f"{k}_perm_p_2sf", P["dR"]["p_value"], "{:.2g}", f"{fam} permutation p-value (A/AV) 2 sig figs")
            add(f"{k}_perm_dR_k", 100 * P["dR_k"]["median"], pc, f"{fam} permutation median Delta_R (k)")
            add(f"{k}_perm_p_k", P["dR_k"]["p_value"], "{:.3f}", f"{fam} permutation p-value (k)")
            add(f"{k}_perm_p_k_2sf", P["dR_k"]["p_value"], "{:.2g}", f"{fam} permutation p-value (k) 2 sig figs")
            # p = (1 + n)/(N + 1) (t5_null.permutation, unchanged); n and N recomputed from the stored values and checked
            nle = int(np.sum(np.array(P["values"]) <= m[fam]["dR"]))
            nle_k = int(np.sum(np.array(P["values_k"]) <= m[fam]["dR_k"]))
            for nn, pv in ((nle, P["dR"]["p_value"]), (nle_k, P["dR_k"]["p_value"])):
                if abs((1 + nn) / (P["n"] + 1) - pv) > 1e-12:
                    raise SystemExit(f"{fam}: (1 + n)/(N + 1) = {(1 + nn) / (P['n'] + 1)} != stored p {pv}")
            add(f"{k}_perm_n", P["n"], "{:d}", f"{fam} permutation replicates N (p = (1 + n)/(N + 1))")
            add(f"{k}_perm_n_le", nle, "{:d}", f"{fam} permutations with Delta_R (A/AV) at or below the real value, n")
            add(f"{k}_perm_n_le_k", nle_k, "{:d}", f"{fam} permutations with Delta_R (k) at or below the real value, n")
        else:
            missing.append(f"{k}_permutation")
    # ---- T3.6, T3.7 (C5), C6
    c5 = t3["c5"]
    add("cfive_dA", c5["max_abs_dA"], "{:.3f}", "C5: max |dA/A(V)|, 7 vs 9 parameters")
    add("cfive_dR_pp", abs(c5["dR_change_pp"]), "{:.2f}", "C5: |Delta_R change| (pp)")
    add("cfive_chi_ratio", c5["chi2_ratio"], "{:.3f}", "C5: chi2 ratio")
    cmp_ = t3["comparisons"]
    for key, v in cmp_.items():
        var, fam = key.split("/")
        # k = f"{FAM[fam]}_{var.replace('87', 'eightseven').replace('7', 'seven')}"
        k = f"{FAM[fam]}_{var.replace('87', 'eightseven').replace('7', 'seven').replace('9', 'nine')}"
        add(f"{k}_dR", 100 * v["dR"], pc, f"{key} Delta_R (A/AV)")
        add(f"{k}_chi", v["chi2"], "{:.3f}", f"{key} chi2_avg UV")
        add(f"{k}_curve_pct", 100 * v["curve_maxrel_vs_main"], pc, f"{key} max curve difference from main (%)")
    # ---- T6.3
    c = t6["families"]["SMC"]
    add("smc_ccmreg_chi", c["chi2_avg"], "{:.0f}", "CCM-regression SMC chi2 to the average (UV)")
    add("smc_ccmreg_dR", 100 * c["dR"], pc, "CCM-regression SMC Delta_R in-sample")
    add("smc_ccmreg_dR_2sf", 100 * c["dR"], "{:.2g}", "CCM-regression SMC Delta_R in-sample 2 sig figs")
    add("smc_ccmreg_loo_dR", 100 * c["loo_dR"], pc, "CCM-regression SMC Delta_R leave-one-out")
    add("smc_ccmreg_chi_rphot", c["median_chi2_rphot"], "{:.2f}", "CCM-regression SMC median chi2 at R_phot, in-sample")
    add("smc_ccmreg_loo_chi_rphot", c["loo_median_chi2_rphot"], "{:.2f}", "CCM-regression SMC median chi2 at R_phot, LOO")
    for fam, k in FAM.items():                     # C14: Fig. 3 reference line 1 + <k>/R
        f3 = t6["families"][fam]["fig3_reference"]
        add(f"{k}_fig3_kbar", f3["kbar"], "{:.2f}", f"{fam} Fig. 3: mean k(2400 A) of the calibrating sightlines, <k>")
        add(f"{k}_fig3_fve_pct", 100 * f3["fve"], "{:.0f}", f"{fam} Fig. 3: variance of A(2400)/A(V) explained by 1 + <k>/R (%)")
        add(f"{k}_fig3_n", f3["n"], "{:d}", f"{fam} Fig. 3: sightlines with points in the window", paper=False)
    for fam in ("LMC", "LMC2"):
        add(f"{FAM[fam]}_ccmreg_chi", t6["families"][fam]["chi2_avg"], "{:.0f}" if t6["families"][fam]["chi2_avg"] > 10 else "{:.2f}",
            f"CCM-regression {fam} chi2 to the average (UV)")
    # ---- T7
    az = t7["azv456"]
    add("azv_rv_gtwofour", az["rv_g24"], "{:.2f}", "AzV 456 G24 R(V)")
    add("azv_rv_gtwofour_err", az["rv_g24_err"], "{:.2f}", "its error")
    KK = {"SMC": "smc", "LMC": "lmc", "LMC2": "lmctwo", "CCM89": "ccm"}
    for mname, fr in az["fits"].items():          # superseded by C12 (A/A(V) built with R_G24, R refitted): report only
        kk = KK[mname]
        add(f"azv_{kk}_rv", fr["rv_fit"], "{:.2f}", f"AzV 456 best-fit R(V), {mname} (A/AV with R_G24; superseded by C12)", paper=False)
        add(f"azv_{kk}_rv_err", fr["sig"], "{:.3f}", f"its error, {mname} (superseded by C12)", paper=False)
        add(f"azv_{kk}_chi", fr["chi2"], "{:.1f}", f"AzV 456 reduced chi2, {mname} (A/AV R free; superseded by C12)", paper=False)
    c12 = t7["azv456_c12"]                         # C12: Table 4 (tables/table3_azv456.tex), Sec. 6.2, Fig. 8
    add("azv_n_uv", c12["n_uv"], "{:d}", "AzV 456 UV points (3.3 < x <= 8) in the C12 fits")
    add("azv_n_full", c12["n_full"], "{:d}", "AzV 456 points with x <= 8 (full curve, C12)")
    add("azv_n_optnir", len(c12["x_optnir"]), "{:d}", "AzV 456 optical/NIR band points in the full-curve fit")
    for mname, fr in c12["fits"].items():
        kk = KK[mname]
        add(f"azv_{kk}_chi_fixed", fr["chi2_fixed"], "{:.1f}", f"C12 (a) AzV 456 {mname}: reduced chi2 of the UV at R_G24 (no free parameter)")
        for lab, tag in (("uv", "kuv"), ("full", "kfull")):
            f = fr[lab]
            add(f"azv_{kk}_rv_{tag}", f["rv_fit"], "{:.3f}", f"C12 AzV 456 {mname}: best-fit R(V), k-space, {lab}")
            add(f"azv_{kk}_rv_{tag}_err", f["sig"], "{:.3f}", f"its formal error ({lab})")
            add(f"azv_{kk}_rv_{tag}_err_sc", f["sig_scaled"], "{:.3f}", f"its error scaled by sqrt(chi2_red) ({lab})")
            add(f"azv_{kk}_chi_{tag}", f["chi2"], "{:.1f}", f"C12 AzV 456 {mname}: reduced chi2 (dof N - 1), k-space, {lab}")
            add(f"azv_{kk}_dev_{tag}_pct", 100 * f["dev_g24"], "{:+.0f}", f"C12 AzV 456 {mname}: (R_fit/R_G24 - 1), {lab} (%)")
            add(f"azv_{kk}_z_{tag}", f["z_g24"], "{:+.1f}", f"C12 AzV 456 {mname}: (R_fit - R_G24)/sigma_G24, {lab}")
            add(f"azv_{kk}_hit_{tag}", "yes" if f["hit"] else "no", "{}", f"C12 {mname} {lab}: R(V) bound hit", paper=False)
    nice_ = {"SMC": "SMC", "LMC": "LMC", "LMC2": "LMC2", "CCM89": "CCM"}
    for r in ("a", "b", "c"):
        add(f"azv_rank_{r}", ", ".join(nice_[q] for q in c12[f"ranking_{r}"]), "{}", f"C12 ranking by reduced chi2, case ({r})", paper=False)
    add("azv_same_rank_ab", "yes" if c12["same_ranking_ab"] else "no", "{}", "C12: ranking (a) = ranking (b)", paper=False)
    add("azv_same_best_ab", "yes" if c12["ranking_a"][0] == c12["ranking_b"][0] else "no", "{}", "C12: same best curve in (a) and (b)", paper=False)
    nc = [r for r in t7["noncal"] if r["name"] != "mr12-star09"]
    for mname in ("SMC", "LMC", "LMC2", "CCM89"):
        kk = {"SMC": "smc", "LMC": "lmc", "LMC2": "lmctwo", "CCM89": "ccm"}[mname]
        add(f"ext_n_best_{kk}", int(sum(r["k"]["best"] == mname for r in nc)), "{:d}", f"external G24 curves best fitted by {mname} (k-space)")
    add("ext_n", len(nc), "{:d}", "external G24 curves")
    add("ext_n_bad_rv", int(sum(r["axav"] is None for r in nc)), "{:d}", "external curves with R_G24 outside [1, 8]")
    for n, kk in (("azv214", "azvtwoonefour"), ("smc5-000398", "smcfivethreenineeight")):
        f = t7["failures"][n]
        add(f"{kk}_slope", f["at_rphot"]["slope"], "{:+.3f}", f"{n} residual slope vs x at R_phot (A/AV per micron^-1)")
        ps = {p["name"]: p for p in m["SMC"]["per_sightline"]}
        add(f"{kk}_chi", ps[n]["chi2_rphot"], "{:.1f}", f"{n} reduced chi2 at R_phot")
        add(f"{kk}_rv_fit", ps[n]["rv_fit"], "{:.2f}", f"{n} best-fit R(V)")
    # ---- C13: zero-information injection distribution (Appendix A)
    inj = load("t5_injection.json")
    if inj:
        add("inj_n_sets", inj["n_sets"], "{:d}", "C13: synthetic zero-information SMC sets")
        add("inj_n_de_seeds", len(CFG["optimiser"]["seeds"]), "{:d}", "C13: DE seeds per set (P4)", paper=False)
        for q, lab in (("dR", "A/AV"), ("dR_k", "k")):
            tag = "dR" if q == "dR" else "dR_k"
            d = inj[q]
            add(f"inj_{tag}_med", 100 * d["median"], pc, f"C13: median Delta_R over the sets ({lab}, %)")
            add(f"inj_{tag}_lo", 100 * d["p16"], pc, f"C13: 16th percentile of Delta_R over the sets ({lab}, %)")
            add(f"inj_{tag}_hi", 100 * d["p84"], pc, f"C13: 84th percentile of Delta_R over the sets ({lab}, %)")
        add("inj_frac_le_real", inj["frac_le_real"], "{:.2f}", "C13: fraction of sets with Delta_R (A/AV) <= the real SMC value")
        add("inj_n_le_real", inj["n_le_real"], "{:d}", "C13: number of sets with Delta_R (A/AV) <= the real SMC value")
        add("inj_frac_le_real_k", inj["frac_le_real_k"], "{:.2f}", "C13: fraction of sets with Delta_R (k) <= the real SMC value", paper=False)
        for kk, v in inj["flags"].items():
            add(f"inj_{kk}", v, "{:d}", f"C13 flags: {kk}", paper=False)
        add("inj_n_failed", len(inj["failed"]), "{:d}", "C13: sets with a generator failure", paper=False)
        add("inj_n_within_ten_auv_med", inj["within_ten"]["axav"]["median"], "{:.0f}",
            "C13: median over the sets of sightlines with |R_fit/R - 1| <= 10 % (A/AV UV), of 15")
        add("inj_n_within_ten_kuv_med", inj["within_ten"]["k"]["median"], "{:.0f}",
            "C13: median over the sets of sightlines with |R_fit/R - 1| <= 10 % (k UV), of 15")
        su = inj["sensitivity_unflagged"]
        if su:
            add("inj_unflagged_n", su["n"], "{:d}", "C13 sensitivity: sets without any flag (report only)", paper=False)
            add("inj_unflagged_dR_med", 100 * su["dR"]["median"], pc, "C13 sensitivity: median Delta_R, unflagged sets", paper=False)
            add("inj_unflagged_frac_le_real", su["frac_le_real"], "{:.2f}", "C13 sensitivity: fraction <= real, unflagged sets", paper=False)
    else:
        missing.append("inj (C13: out/t5_injection.json)")
    # ---- table-only entries (paper=False): Table 1 bootstrap ranges, Table 5 per sightline
    for fam, k in FAM.items():
        bs = m[fam].get("bootstrap")
        if bs:
            for n, v in bs["coef_percentiles"].items():
                add(f"tab1_{k}_{n}_p16", v["p16"], "{:.4g}", f"{fam} {n} bootstrap 16th pct", paper=False)
                add(f"tab1_{k}_{n}_p84", v["p84"], "{:.4g}", f"{fam} {n} bootstrap 84th pct", paper=False)
        k4 = {r["name"]: r for r in t4["families"][fam]["per_sightline"]}
        cc = {r["name"]: r for r in t5["families"][fam]["ccm"]}
        for r in m[fam]["per_sightline"]:
            q = f"tab5_{k}_{r['name']}"
            kk = k4[r["name"]]
            add(f"{q}_rv_pub", r["rv_pub"], "{:.2f}", "R_phot", paper=False)
            add(f"{q}_rv_err", r["rv_err"], "{:.2f}", "sigma R_phot", paper=False)
            add(f"{q}_rv_uv", r["rv_fit"], "{:.2f}", "R fit A/AV UV", paper=False)
            add(f"{q}_dev_uv", 100 * r["dev"], "{:+.1f}", "dev A/AV UV (%)", paper=False)
            add(f"{q}_rv_k", kk["k_uv"]["rv_fit"], "{:.2f}", "R fit k UV", paper=False)
            add(f"{q}_rv_k_err", kk["k_uv"]["sig"], "{:.2f}", "its error", paper=False)
            add(f"{q}_dev_k", 100 * kk["k_uv"]["dev"], "{:+.1f}", "dev k UV (%)", paper=False)
            add(f"{q}_z_k", kk["k_uv"]["z"], "{:+.1f}", "(R_k - R_phot)/sigma", paper=False)
            add(f"{q}_rv_k_opt", kk["k_optnir"]["rv_fit"], "{:.2f}", "R fit k opt+NIR", paper=False)
            add(f"{q}_rv_ccm", cc[r["name"]]["rv_fit"], "{:.2f}", "CCM R fit A/AV UV", paper=False)
            if "chi2_rphot" in r:
                add(f"{q}_chi_fixed", r["chi2_rphot"], "{:.2f}", "chi2 at R_phot", paper=False)
                add(f"{q}_chi_fit", r["chi2_rfit"], "{:.2f}", "chi2 at R_fit", paper=False)
            add(f"{q}_rms_fixed", r["rms_rphot"], "{:.3f}", "RMS at R_phot", paper=False)
            add(f"{q}_rms_fit", r["rms_rfit"], "{:.3f}", "RMS at R_fit", paper=False)
            add(f"{q}_hit", "yes" if (r["hit"] or kk["k_uv"]["hit"]) else "", "{}", "R bound hit", paper=False)
    R.save()
    (OUT / "t8_missing.json").write_text(json.dumps(missing, indent=1))
    print(f"t8 numbers: {len(R.items)} registered; missing: {missing}")


if __name__ == "__main__":
    run()
