"""T1: reproduce the draft's numbers with the draft's Table 1 (no refitting).

Every quantity is computed for two SMC coefficient sets:
  'draft' = Table 1 of the 29 Oct draft (= SMC.py @ a5a8671; task-01 automated seed 1);
  'v21'   = the pre-20-Oct manual SMC coefficients, because parts of the draft text were written for them.
LMC and LMC2 are the same in both sets. The computations re-implement scripts/make_tables.py, fixed_rv_chi2.py,
rv_recovery.py and residuals.py without their file side effects; check_against_pipeline() verifies the
re-implementation against results/*.csv produced by `python reproduce_paper.py` for the draft set.
Writes out/t1_values.json and out/t1_numbers.json.
"""
from __future__ import annotations

from contextlib import contextmanager

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

from lib import CFG, OUT, ROOT, Registry, path_from_cfg, provenance, write_json   # sets sys.path
import paperlib as PL
from _common import A_BREAK, B_BREAK, ccm89, ccm_optical_nir

FAMS = ("SMC", "LMC", "LMC2")
SMC_EXCL3 = ["azv214", "smc5-000398", "mr12-star09"]
R = Registry("t1")


@contextmanager
def coefficient_set(name):
    """Temporarily give SMCExtinction the requested coefficients (affects every module using the class)."""
    cls = PL.model_class("SMC")
    saved = (cls.A_PARS, cls.B_PARS, cls.GAMMA)
    src = CFG["draft_table1" if name == "draft" else "v21_table1"]["SMC"]
    cls.A_PARS, cls.B_PARS, cls.GAMMA = tuple(src["a"]), tuple(src["b"]), float(src["gamma"])
    try:
        yield cls
    finally:
        cls.A_PARS, cls.B_PARS, cls.GAMMA = saved


def star9_unbinned():
    return pd.read_csv(path_from_cfg("autocal_dir") / "data/smc_sightlines/mr12-star09.csv")


def sightline_curves(fam, star9="binned"):
    for name, d, rp, rpe in PL.sightlines(fam):
        if fam == "SMC" and name == "mr12-star09" and star9 == "unbinned":
            d = star9_unbinned()
        yield name, d, rp, rpe


# ------------------------------------------------------------------ averages (Table 2 + extras)
def average_fits(fam):
    c = PL.model_class(fam)
    d = PL.average_curve(fam)
    x, y, e = d.x.values, d.axav.values, d.err.values
    rvn = CFG["families"][fam]["rv_nominal"]
    uv = x > 3.3
    p, cov = curve_fit(lambda xx, r: c.axav(xx, r), x, y, sigma=e, absolute_sigma=True, p0=[3.0], bounds=(1, 6))
    r2 = ((y - c.axav(x, rvn)) / e) ** 2
    k = int(np.argmax(r2))
    keep = np.arange(len(x)) != k
    out = dict(rv_bestfit=float(p[0]), rv_bestfit_err=float(np.sqrt(cov[0, 0])),
               redchi2_all=float(r2.sum() / (len(x) - 1)), redchi2_uv=float(r2[uv].sum() / (uv.sum() - 1)),
               worst_x=float(x[k]), worst_frac=float(r2[k] / r2.sum()), worst_relerr=float(e[k] / y[k]),
               redchi2_all_nolargest=float(r2[keep].sum() / (keep.sum() - 1)), n=len(x))
    # best-fit R(V) without the dominant point (Sec 5.1: LMC without K)
    p2, cov2 = curve_fit(lambda xx, r: c.axav(xx, r), x[keep], y[keep], sigma=e[keep], absolute_sigma=True,
                         p0=[3.0], bounds=(1, 6))
    out.update(rv_bestfit_nolargest=float(p2[0]), rv_bestfit_nolargest_err=float(np.sqrt(cov2[0, 0])))
    # task-01 definition (UV 3.3 < x <= 8, nominal R(V), dof N - 1)
    m = (x > CFG["chi2_avg"]["x_min_exclusive"]) & (x <= CFG["chi2_avg"]["x_max_inclusive"])
    out["redchi2_task01"] = float(r2[m].sum() / (m.sum() - CFG["chi2_avg"]["dof_subtract"]))
    out["rv_bestfit_rel_dev_pct"] = float(100 * (p[0] - rvn) / rvn)
    return out


# ------------------------------------------------------------------ sightlines
def sightline_table(fam, star9="binned"):
    c = PL.model_class(fam)
    rows = []
    for name, d, rp, rpe in sightline_curves(fam, star9):
        x, y, e = d.x.values, d.axav.values, d.err.values
        has_err = bool(np.all(np.isfinite(e)) and np.all(e > 0))
        E = e if has_err else None

        def fit(mask, fn=None):
            fn = fn or (lambda xx, r: c.axav(xx, r))
            if mask.sum() < 3:
                return np.nan, np.nan, False
            return PL.fit_rv(fn, x[mask], y[mask], E[mask] if has_err else None)

        uv, opt = x > 3.3, x < 3.0
        rv_all, _, h1 = fit(np.ones_like(x, bool))
        rv_uv, rv_uv_err, h2 = fit(uv)
        rv_opt, _, h3 = fit(opt)
        rv_mw, _, _ = fit(uv, lambda xx, r: ccm89(xx, r))
        row = dict(sightline=name, rv_pub=rp, rv_pub_err=rpe, n_uv=int(uv.sum()), n_opt=int(opt.sum()),
                   rv_all=rv_all, rv_uv=rv_uv, rv_uv_err=rv_uv_err, rv_opt=rv_opt, rv_uv_mw=rv_mw,
                   d_all=100 * (rv_all - rp) / rp, d_uv=100 * (rv_uv - rp) / rp, d_opt=100 * (rv_opt - rp) / rp,
                   d_uv_mw=100 * (rv_mw - rp) / rp, hit=bool(h1 or h2 or h3))
        xu, yu = x[uv], y[uv]
        if has_err:
            eu = e[uv]
            row.update(chi2_fixed=PL.red_chi2(yu, c.axav(xu, rp), eu, 0),
                       chi2_fitted=PL.red_chi2(yu, c.axav(xu, rv_uv), eu, 1),
                       chi2_mw_fixed=PL.red_chi2(yu, ccm89(xu, rp), eu, 0),
                       chi2_mw_fitted=PL.red_chi2(yu, ccm89(xu, rv_mw), eu, 1))
        else:
            row.update(rms_fixed=PL.rms(yu, c.axav(xu, rp)), rms_fitted=PL.rms(yu, c.axav(xu, rv_uv)),
                       rms_mw_fixed=PL.rms(yu, ccm89(xu, rp)), rms_mw_fitted=PL.rms(yu, ccm89(xu, rv_mw)))
        rows.append(row)
    return pd.DataFrame(rows)


def summarise(fam, t):
    s = dict(n=len(t))
    for col in ["d_all", "d_uv", "d_opt", "d_uv_mw"]:
        s[f"dR_{col[2:]}"] = float(t[col].abs().median())
        s[f"n_within10_{col[2:]}"] = int((t[col].abs() < 10).sum())
    s["median_signed_d_uv"] = float(t.d_uv.median())
    s["n_below_phot_uv"] = int((t.d_uv < 0).sum())
    s["any_bound_hit"] = bool(t.hit.any())
    if "chi2_fixed" in t:
        for col in ["chi2_fixed", "chi2_fitted", "chi2_mw_fixed", "chi2_mw_fitted"]:
            s[f"median_{col}"] = float(t[col].median())
        s["n_chi2_fixed_lt2"] = int((t.chi2_fixed < 2).sum())
        s13 = t[~t.sightline.isin(SMC_EXCL3)]
        s["n_excl3"] = len(s13)
        s["median_chi2_fixed_excl3"] = float(s13.chi2_fixed.median())
        s["median_chi2_mw_fixed_excl3"] = float(s13.chi2_mw_fixed.median())
        s["dR_uv_excl3"] = float(s13.d_uv.abs().median())
    else:
        for col in ["rms_fixed", "rms_fitted", "rms_mw_fixed", "rms_mw_fitted"]:
            s[f"median_{col}"] = float(t[col].median())
    return s


# ------------------------------------------------------------------ residual scatter
GRID = np.arange(3.35, 8.05, 0.15)
FLAG = {"SMC": ["azv214", "smc5-000398"]}


def residual_profiles(fam, exclude_flagged=True):
    c = PL.model_class(fam)
    curves = []
    for name, d, rp, _ in PL.sightlines(fam):
        if exclude_flagged and name in FLAG.get(fam, []):
            continue
        m = d.x.values > 3.3
        x, y = d.x.values[m], d.axav.values[m]
        res = y - c.axav(x, rp)
        curves.append([np.median(res[np.abs(x - xc) < 0.075]) if np.any(np.abs(x - xc) < 0.075) else np.nan
                       for xc in GRID])
    C = np.array(curves)
    with np.errstate(invalid="ignore"):
        lo, med, hi = (np.nanpercentile(C, p, axis=0) for p in (16, 50, 84))
    return med, lo, hi, len(C)


def scatter(fam, exclude_flagged=True):
    med, lo, hi, n = residual_profiles(fam, exclude_flagged)
    out = dict(n=n)
    for xq in CFG["t1"]["scatter_x"]:
        i = int(np.argmin(np.abs(GRID - xq)))
        out[f"x{xq:g}_grid"] = float(GRID[i])
        out[f"x{xq:g}_width"] = float(hi[i] - lo[i])
        out[f"x{xq:g}_halfwidth"] = float((hi[i] - lo[i]) / 2)
    out["median_min"], out["median_max"] = float(np.nanmin(med)), float(np.nanmax(med))
    lo75, hi75 = GRID <= 7.5, GRID > 7.5
    out["median_min_xle7p5"], out["median_max_xle7p5"] = float(np.nanmin(med[lo75])), float(np.nanmax(med[lo75]))
    out["median_max_xgt7p5"] = float(np.nanmax(med[hi75]))
    out["growth_x8_over_x4"] = out["x8_width"] / out["x4_width"]
    return out


# ------------------------------------------------------------------ bump, continuity, CCM optical-NIR
def bump(fam, rv):
    c = PL.model_class(fam)
    a1, a2, a3 = c.A_PARS[:3]
    b1, b2, b3 = c.B_PARS[:3]
    g = c.GAMMA
    term = (a3 + b3 / rv) / g
    tot = float(c.axav(np.array([4.6]), rv)[0])
    return dict(a3=a3, b3=b3, gamma=g, rv=rv, bump_term=term, axav_4p6=tot, bump_frac=term / tot,
                fwhm=2 * np.sqrt(g))


def continuity(fam):
    da, db = PL.model_class(fam).continuity_residual()
    return dict(da=da, db=db, a_break=A_BREAK, b_break=B_BREAK)


def ccm_optnir_chi2(fam, k_override=None, drop_k=False):
    d = PL.average_curve(fam)
    x, y, e = d.x.values.copy(), d.axav.values.copy(), d.err.values
    if k_override is not None:
        y[np.isclose(x, 0.455, atol=2e-3)] = k_override
    m = x < 3.3
    if drop_k:
        m &= ~np.isclose(x, 0.455, atol=2e-3)
    rvn = CFG["families"][fam]["rv_nominal"]
    return float(np.sum(((y[m] - ccm89(x[m], rvn)) / e[m]) ** 2) / m.sum())


# ------------------------------------------------------------------ AzV 456 (Table 3, Sec 6.2)
def azv456():
    d = pd.read_csv(ROOT / "data/smc_bumps/azv456_binned10A.csv")
    x, y, e = d.x.values, d.axav.values, d.err.values
    uv = x > 3.3
    x, y, e = x[uv], y[uv], e[uv]
    out = {}
    for name, fn in [("LMC2", PL.model_class("LMC2").axav), ("LMC", PL.model_class("LMC").axav),
                     ("SMC", PL.model_class("SMC").axav), ("CCM89", ccm89)]:
        p, cov = curve_fit(lambda xx, r: fn(xx, r), x, y, sigma=e, absolute_sigma=True, p0=[3.0], bounds=(1.0, 8.0))
        out[name] = dict(rv=float(p[0]), rv_err=float(np.sqrt(cov[0, 0])),
                         chi2=float(np.sum(((y - fn(x, p[0])) / e) ** 2) / (len(x) - 1)), n=int(len(x)))
    return out


# ------------------------------------------------------------------ extras for stale-number tracing
def extras():
    import t2_audit as T2
    t, h, rv = T2.g24_axav("mr12-star09", keep_flagged=True)
    b = t[t.x <= star9_unbinned().x.max()]
    out = {"star9_frac_gt30": float(np.mean(b.err / b.axav.abs() > 0.30))}
    with coefficient_set("draft"):
        av = {f: average_fits(f) for f in FAMS}
    out["max_abs_reldev_smc_lmc2"] = max(abs(av[f]["rv_bestfit_rel_dev_pct"]) for f in ("SMC", "LMC2"))
    out["max_abs_bestfit_minus_nominal"] = max(abs(av[f]["rv_bestfit"] - CFG["families"][f]["rv_nominal"]) for f in FAMS)
    global FLAG
    saved = FLAG
    FLAG = {"SMC": SMC_EXCL3}
    try:
        with coefficient_set("v21"):
            out["smc_scatter_v21_excl3"] = scatter("SMC")
        with coefficient_set("draft"):
            out["smc_scatter_draft_excl3"] = scatter("SMC")
    finally:
        FLAG = saved
    return out


# ------------------------------------------------------------------ checks
def check_against_pipeline(vals):
    """Draft set: the re-implementation must match `python reproduce_paper.py` outputs."""
    res = ROOT / "results"
    fails = []
    t2 = pd.read_csv(res / "table2_average_fits.csv").set_index("extinction")
    for fam in FAMS:
        a = vals["draft"]["averages"][fam]
        for k_mine, k_pipe in [("rv_bestfit", "rv_bestfit"), ("redchi2_all", "redchi2_all"), ("redchi2_uv", "redchi2_uv"),
                               ("worst_frac", "worst_point_chi2frac"), ("redchi2_all_nolargest", "redchi2_all_nolargest")]:
            if not np.isclose(a[k_mine], t2.loc[fam, k_pipe], rtol=1e-6):
                fails.append(f"T2 {fam} {k_mine}: {a[k_mine]} vs {t2.loc[fam, k_pipe]}")
    rr = pd.read_csv(res / "rv_recovery_summary.csv").set_index("family")
    fx = pd.read_csv(res / "fixed_rv_chi2_summary.csv").set_index("family")
    for fam in FAMS:
        s = vals["draft"]["summary"][fam]
        for col in ["d_all", "d_uv", "d_opt", "d_uv_mw"]:
            if not np.isclose(s[f"dR_{col[2:]}"], rr.loc[fam, f"median_abs_{col}"], rtol=1e-6):
                fails.append(f"recovery {fam} {col}")
        key = "median_chi2_fixed" if fam == "SMC" else "median_rms_fixed"
        if not np.isclose(s[key], fx.loc[fam, key], rtol=1e-6):
            fails.append(f"fixed {fam} {key}: {s[key]} vs {fx.loc[fam, key]}")
    return fails


def run():
    vals = {"provenance": provenance()}
    for cs in ("draft", "v21"):
        with coefficient_set(cs):
            v = dict(averages={f: average_fits(f) for f in FAMS},
                     sightlines={f: sightline_table(f).to_dict("records") for f in FAMS},
                     summary={f: summarise(f, sightline_table(f)) for f in FAMS},
                     scatter={f: scatter(f) for f in FAMS},
                     scatter_all_sightlines={f: scatter(f, exclude_flagged=False) for f in FAMS},
                     bump={f: bump(f, CFG["families"][f]["rv_nominal"]) for f in FAMS},
                     continuity={f: continuity(f) for f in FAMS},
                     azv456=azv456())
            t9 = sightline_table("SMC", star9="unbinned")
            v["summary_smc_star9_unbinned"] = summarise("SMC", t9)
            v["star9_unbinned_row"] = t9[t9.sightline == "mr12-star09"].to_dict("records")[0]
            vals[cs] = v
    vals["extras"] = extras()
    vals["ccm_optnir"] = {"SMC": ccm_optnir_chi2("SMC"), "LMC2": ccm_optnir_chi2("LMC2"), "LMC": ccm_optnir_chi2("LMC"),
                          "LMC_K_dust_extinction_0.100": ccm_optnir_chi2("LMC", k_override=0.100),
                          "LMC_without_K": ccm_optnir_chi2("LMC", drop_k=True)}
    fails = check_against_pipeline(vals)
    vals["pipeline_check_failures"] = fails
    write_json(OUT / "t1_values.json", vals)
    print("pipeline check:", "PASS" if not fails else fails)
    return vals


if __name__ == "__main__":
    run()
