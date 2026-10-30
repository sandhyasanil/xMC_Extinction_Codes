"""T2: audit of the data inputs (no refitting of coefficients).

Items (revision plan T2.1-T2.8): quality cut, MR12 Star 9 options, Ly-alpha window, LMC sightline count,
G03 average-curve uncertainties, questionable NIR average points, G24 average normalisation, digitisation check.
Writes out/t2_audit.json, out/t2_numbers.json and out/t2_audit.md.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from lib import CFG, OUT, ROOT, Registry, path_from_cfg, provenance, write_json   # sets sys.path
import paperlib as PL
from data_io import digitised_raw, fm90_k, g03_table, g24, norm_star, num

R = Registry("t2")
LYA_X = CFG["t2"]["lya_x"]
MATCH_TOL = 1e-4          # micron^-1; FITS float32 vs Excel 1/wl
BIN_EDGES = np.arange(0.121, 2, 0.001)   # micron, Sandhya's smc_steep_sightline_bin.py
BAND_SHORT = {"JohnU": "U", "JohnB": "B", "JohnV": "V", "JohnJ": "J", "JohnH": "H", "JohnK": "K"}


# ------------------------------------------------------------------ helpers
def g24_axav(name, keep_flagged=False):
    """FITS -> A/A(V) = k/R + 1. Two error definitions:
    err_stat = UNC/R (measurement only); err = sqrt((UNC/R)^2 + (k sigma_R/R^2)^2), the repo CSV definition
    (photometric R(V) error propagated into every point; verified to rounding in T2.1)."""
    t, h = g24(name, keep_flagged=keep_flagged)
    rv, srv = float(h["RV"]), float(h["RV_UNC"])
    t["axav"] = t.k / rv + 1.0
    t["err_stat"] = t.unc / rv
    t["err"] = np.sqrt(t.err_stat ** 2 + (t.k * srv / rv ** 2) ** 2)
    t["frac"] = t.err / t.axav
    t["flagged"] = t.npts <= 0
    t["bandshort"] = t.band.map(BAND_SHORT).fillna(t.band)
    return t, h, rv


def match(fits_x, csv_x):
    """index of the nearest CSV point for each FITS point, and whether it is within MATCH_TOL."""
    j = np.searchsorted(csv_x, fits_x).clip(1, len(csv_x) - 1)
    j = np.where(np.abs(csv_x[j - 1] - fits_x) < np.abs(csv_x[j] - fits_x), j - 1, j)
    return j, np.abs(csv_x[j] - fits_x) < MATCH_TOL


def bin10(x, y, e):
    """Sandhya's 10 A binning in wavelength (plain mean, err = sqrt(sum s^2)/n, bin midpoint).
    Points with wavelength >= 2 micron (Johnson K) fall outside the bins and are dropped."""
    wl = 1.0 / np.asarray(x)
    out = []
    for lo, hi in zip(BIN_EDGES[:-1], BIN_EDGES[1:]):
        m = (wl >= lo) & (wl < hi)
        if m.any():
            out.append((1.0 / (0.5 * (lo + hi)), y[m].mean(), np.sqrt(np.sum(e[m] ** 2)) / m.sum()))
    o = np.array(out)
    o = o[np.argsort(o[:, 0])]
    return o[:, 0], o[:, 1], o[:, 2]


def smc_stats(curves, cls):
    """Draft definitions (scripts/rv_recovery.py, fixed_rv_chi2.py): d_uv from a UV-only (x > 3.3) weighted R(V) fit;
    reduced chi2 at photometric R(V) over the same UV points (n_par = 0). curves: {name: (x, y, e, rv_pub)}."""
    rows = []
    for n, (x, y, e, rp) in curves.items():
        m = x > 3.3
        rv_uv, rv_uv_err, hit = PL.fit_rv(lambda xx, r: cls.axav(xx, r), x[m], y[m], e[m])
        rows.append(dict(sightline=n, rv_pub=rp, rv_uv=rv_uv, hit=hit, d_uv=100 * (rv_uv - rp) / rp,
                         chi2_fixed=PL.red_chi2(y[m], cls.axav(x[m], rp), e[m], 0), n=len(x)))
    t = pd.DataFrame(rows)
    return t, float(t.d_uv.abs().median()), float(t.chi2_fixed.median()), int((t.chi2_fixed < 2).sum())


def star9_unbinned():
    """The unbinned Star 9 curve the repo file was binned from (task-01 copy of the pre-20-Oct repo data)."""
    return pd.read_csv(path_from_cfg("autocal_dir") / "data/smc_sightlines/mr12-star09.csv")


def repo_smc_curves():
    out = {}
    for name, d, rp, _ in PL.sightlines("SMC"):
        out[name] = (d.x.values, d.axav.values, d.err.values, rp)
    return out


# ------------------------------------------------------------------ T2.1 + T2.3
def t21_quality_cut():
    rows, pts = [], []
    for name, d, rp, _ in PL.sightlines("SMC"):
        if name == "mr12-star09":
            continue                                   # binned in the repo; handled in T2.2
        t, h, rv = g24_axav(name, keep_flagged=True)
        j, ok = match(t.x.values, d.x.values)
        t["kept"] = ok
        t["csv_axav"] = np.where(ok, d.axav.values[j], np.nan)
        t["csv_err"] = np.where(ok, d.err.values[j], np.nan)
        t["sightline"] = name
        n_csv_unmatched = len(d) - len(set(j[ok]))
        rows.append(dict(sightline=name, rv_header=rv, rv_repo=rp, n_fits=len(t), n_csv=len(d),
                         n_flagged_in_fits=int(t.flagged.sum()), n_flagged_kept=int((t.flagged & t.kept).sum()),
                         n_csv_unmatched=n_csv_unmatched,
                         max_dval=float(np.nanmax(np.abs(t.csv_axav - t.axav))),
                         max_derr=float(np.nanmax(np.abs(t.csv_err - t.err)))))
        pts.append(t)
    P = pd.concat(pts, ignore_index=True)
    P["afrac"] = P.err / P.axav.abs()            # fractional error on |A/A(V)| (negative A(K)/A(V) occur)
    # per-sightline UV truncation: the last kept point; everything above it is dropped
    top = P[P.kept].groupby("sightline").x.max()
    P["x_top"] = P.sightline.map(top)
    below = P.x <= P.x_top
    # cut threshold implied by the data, from unflagged points below the truncation
    kept_max = float(P.loc[P.kept & ~P.flagged, "afrac"].max())
    drop = P[~P.kept & ~P.flagged & below]
    drop_min = float(drop.afrac.min()) if len(drop) else np.nan
    consistent = {f"{c:.2f}": bool(kept_max <= c < drop_min) for c in CFG["t2"]["quality_cut_candidates"]}
    thr = CFG["t2"]["quality_cut_candidates"][1] if consistent.get("0.30") else kept_max
    unexplained = P[~P.kept & below & ~(P.afrac > thr)]
    first_drop = P[~P.kept & ~below].groupby("sightline").x.min()
    bands = []
    for n, g in P.groupby("sightline", sort=False):
        b = {"sightline": n}
        for bs in ["U", "B", "V", "J", "H", "K"]:
            gb = g[g.bandshort == bs]
            b[bs] = "kept" if gb.kept.any() else ("cut" if len(gb) else "absent")
        iue = g[g.src == "IUEEXT"]
        ib = iue.x <= iue.x_top
        b.update(iue_rows=len(iue), iue_kept=int(iue.kept.sum()),
                 iue_kept_flagged_npts0=int((iue.kept & iue.flagged).sum()),
                 iue_cut_frac=int((~iue.kept & ib & (iue.afrac > thr)).sum()),
                 iue_cut_above_truncation=int((~iue.kept & ~ib).sum()),
                 iue_cut_above_truncation_unflagged=int((~iue.kept & ~ib & ~iue.flagged).sum()),
                 x_last_kept=float(top[n]), x_first_dropped_above=float(first_drop.get(n, np.nan)),
                 lam_last_kept_A=float(1e4 / top[n]))
        bands.append(b)
    B = pd.DataFrame(bands)
    nJHK = {bs: int((B[bs] == "kept").sum()) for bs in "JHK"}
    R.add("t2_cut_kept_frac_max", kept_max, fmt="{:.3f}", desc="largest fractional |A/A(V)| error kept (15 SMC sightlines, Star 9 aside; repo error definition)")
    R.add("t2_cut_drop_frac_min", drop_min, fmt="{:.3f}", desc="smallest fractional error dropped below the UV truncation")
    for bs in "JHK":
        R.add(f"t2_smc_n_keep_{bs}", nJHK[bs], fmt="{:d}", desc=f"SMC calibrating sightlines (of 15, Star 9 aside) keeping {bs}", paper=True)
    R.add("t2_smc_xtop_min", float(top.min()), fmt="{:.2f}", desc="SMC UV truncation, smallest last-kept x (micron^-1)", paper=True)
    R.add("t2_smc_xtop_max", float(top.max()), fmt="{:.2f}", desc="SMC UV truncation, largest last-kept x (micron^-1)", paper=True)
    R.add("t2_smc_lamtop_min_A", float(1e4 / top.max()), fmt="{:.0f}", desc="SMC shortest wavelength used (A)", paper=True)
    R.add("t2_smc_lamtop_max_A", float(1e4 / top.min()), fmt="{:.0f}", desc="SMC shortest-wavelength limit, largest (A)", paper=True)
    R.add("t2_smc_flagged_kept_total", int(B.iue_kept_flagged_npts0.sum()), fmt="{:d}", desc="G24 NPTS=0 (no measurement) points in the repo SMC CSVs, 15 sightlines")
    R.add("t2_smc_points_total", int(B.iue_kept.sum()), fmt="{:d}", desc="IUE points in the repo SMC CSVs, 15 sightlines")
    return dict(per_sightline=rows, bands=B.to_dict("records"), kept_frac_max=kept_max, dropped_frac_min=drop_min,
                consistent_with=consistent, threshold_used_for_counts=thr,
                truncation_x=dict(min=float(top.min()), max=float(top.max())),
                n_unexplained_drops=len(unexplained),
                unexplained=unexplained[["sightline", "x", "axav", "afrac", "flagged", "src", "band"]].to_dict("records"),
                n_keep_JHK=nJHK, error_definition="err = sqrt((UNC/R)^2 + (k sigma_R/R^2)^2), matches repo CSV to rounding")


# ------------------------------------------------------------------ T2.2
def t22_star9():
    """Star 9 options with the draft coefficients (no refit). The repo file is Sandhya's 10 A binning of the
    unbinned G24 curve with no quality cut ('100 %'); validated here by rebinning the FITS."""
    cls = PL.model_class("SMC")
    repo = next(d for n, d, _, _ in PL.sightlines("SMC") if n == "mr12-star09")
    u = star9_unbinned()
    bx, by, be = bin10(u.x.values, u.axav.values, u.err.values)
    j, ok = match(bx, repo.x.values)
    t, h, rv = g24_axav("mr12-star09", keep_flagged=True)
    ju, oku = match(u.x.values, t.x.values)
    jf, okf = match(t.x.values, u.x.values)
    gone = t[~okf]
    valid = dict(repo_equals_bin10_of_unbinned=dict(n_bins=len(bx), n_repo=len(repo), n_matched=int(ok.sum()),
                                                    max_dval=float(np.max(np.abs(repo.axav.values[j][ok] - by[ok]))),
                                                    max_derr=float(np.max(np.abs(repo.err.values[j][ok] - be[ok])))),
                 unbinned_vs_fits=dict(n_unbinned=len(u), n_matched=int(oku.sum()),
                                       max_dval=float(np.max(np.abs(u.axav.values[oku] - t.axav.values[ju][oku]))),
                                       n_npts0_rows_included=int(t.flagged.values[ju][oku].sum()),
                                       n_fits_rows_dropped=len(gone),
                                       dropped_above_x=int((gone.x > u.x.max()).sum()),
                                       dropped_below_with_afrac_gt_1=int(((gone.x <= u.x.max()) & (gone.frac.abs() > 1)).sum()),
                                       dropped_below_other=int(((gone.x <= u.x.max()) & (gone.frac.abs() <= 1)).sum()),
                                       x_last=float(u.x.max())))
    thr = CFG["t2"]["quality_cut_candidates"][1]
    base = repo_smc_curves()
    b1 = {k: (*bin10(v[0], v[1], v[2]), v[3]) for k, v in base.items()}
    # b2: one rule for all = bin to 10 A, then the 30 % cut on |A/A(V)|. For the other 15 sightlines this equals b1
    # (the 30 % cut removed no IUE point; photometric bands are single-point bins), so only Star 9 changes.
    b2 = {}
    for k, (x, y, e, rp) in b1.items():
        m = e / np.abs(y) <= thr
        b2[k] = (x[m], y[m], e[m], rp)
    s9 = b1["mr12-star09"]
    out = {"star9_rv_pub": float(h["RV"]), "star9_rv_pub_err": float(h["RV_UNC"]), "binning_validation": valid,
           "star9_bins": len(s9[0]), "star9_bins_passing_cut": int(np.sum(s9[2] / np.abs(s9[1]) <= thr)),
           "star9_uv_bins_passing_cut": int(np.sum((s9[2] / np.abs(s9[1]) <= thr) & (s9[0] > 3.3))),
           "star9_median_frac_err_binned": float(np.median(s9[2] / np.abs(s9[1])))}
    variants = {"baseline_16_star9_binned": base,
                "a_exclude_star9_15": {k: v for k, v in base.items() if k != "mr12-star09"},
                "b1_bin_all_10A": b1, "b2_bin_all_10A_then_30pc_cut": b2}
    res = {}
    for key, cur in variants.items():
        tab, dR, chi2, n2 = smc_stats(cur, cls)
        res[key] = dict(n=len(cur), dR_uv=dR, median_chi2_fixed=chi2, n_chi2_lt2=n2,
                        any_rv_bound=bool(tab.hit.any()), star9=tab[tab.sightline == "mr12-star09"].to_dict("records"))
        R.add(f"t2_star9_{key}_dR_uv", dR, fmt="{:.2f}", desc=f"SMC median |dR| UV-only, draft coefficients, {key}")
        R.add(f"t2_star9_{key}_chi2", chi2, fmt="{:.3f}", desc=f"SMC median red. chi2 at photometric R(V), {key}")
    out["variants"] = res
    return out


# ------------------------------------------------------------------ T2.9 + T2.10 (new; not in the plan)
def t29_flagged_and_errors():
    """Effect on the draft SMC numbers of (T2.9) dropping G24 NPTS=0 rows and (T2.10) using measurement-only
    errors UNC/R instead of the repo errors (which add k sigma_R/R^2, fully correlated within a sightline)."""
    cls = PL.model_class("SMC")
    variants = {k: {} for k in ["baseline", "no_npts0", "stat_err", "no_npts0_stat_err"]}
    nflag = {}
    for name, d, rp, _ in PL.sightlines("SMC"):
        t, h, rv = g24_axav(name, keep_flagged=True)
        if name == "mr12-star09":
            u = star9_unbinned()
            ju = np.array([int(np.argmin(np.abs(t.x.values - xi))) for xi in u.x.values])
            fl, es = t.flagged.values[ju], t.err_stat.values[ju]
            ux, uy, ue = u.x.values, u.axav.values, u.err.values
            variants["baseline"][name] = (x := d.x.values, d.axav.values, d.err.values, rp)
            variants["no_npts0"][name] = (*bin10(ux[~fl], uy[~fl], ue[~fl]), rp)
            variants["stat_err"][name] = (*bin10(ux, uy, np.where(es > 0, es, ue)), rp)
            variants["no_npts0_stat_err"][name] = (*bin10(ux[~fl], uy[~fl], es[~fl]), rp)
            nflag[name] = int(fl.sum())
            continue
        j = np.array([int(np.argmin(np.abs(t.x.values - xi))) for xi in d.x.values])
        if np.max(np.abs(t.x.values[j] - d.x.values)) > MATCH_TOL:
            raise RuntimeError(f"{name}: repo point without FITS counterpart")
        fl = t.flagged.values[j]
        es = t.err_stat.values[j]
        x, y, e = d.x.values, d.axav.values, d.err.values
        nflag[name] = int(fl.sum())
        variants["baseline"][name] = (x, y, e, rp)
        variants["no_npts0"][name] = (x[~fl], y[~fl], e[~fl], rp)
        # photometric points: UNC/R from the FITS as well
        variants["stat_err"][name] = (x, y, np.where(es > 0, es, e), rp)
        variants["no_npts0_stat_err"][name] = (x[~fl], y[~fl], es[~fl], rp)
    res = {"n_npts0_per_sightline": nflag}
    for key, cur in variants.items():
        bad = [k for k, v in cur.items() if not np.all(v[2] > 0)]
        if bad:
            res[key] = {"error": f"non-positive errors in {bad}"}
            continue
        tab, dR, chi2, n2 = smc_stats(cur, cls)
        res[key] = dict(dR_uv=dR, median_chi2_fixed=chi2, n_chi2_lt2=n2, any_rv_bound=bool(tab.hit.any()),
                        per_sightline=tab.to_dict("records"))
        R.add(f"t2_{key}_dR_uv", dR, fmt="{:.2f}", desc=f"SMC median |dR| UV, draft coefficients, variant {key}")
        R.add(f"t2_{key}_chi2", chi2, fmt="{:.3f}", desc=f"SMC median red. chi2 at photometric R(V), variant {key}")
        R.add(f"t2_{key}_nlt2", n2, fmt="{:d}", desc=f"SMC sightlines with chi2 < 2, variant {key}")
    return res


# ------------------------------------------------------------------ T2.4
def t24_lmc_count():
    s = g03_table("sample")
    lmc = s[(s.row_type == "sightline") & (s["sample"] == "LMC average")]
    g03_names = [norm_star(n) for n in lmc.reddened_star]
    repo_names = [n for n, *_ in PL.sightlines("LMC")]
    missing = [n for n in g03_names if n not in repo_names]
    out = dict(g03_lmc_average=g03_names, repo=repo_names, missing_from_repo=missing)
    cls = PL.model_class("LMC")
    extra = []
    for n in missing:
        row = lmc[[norm_star(v) == n for v in lmc.reddened_star]].iloc[0]
        rp, rpe = float(row.RV), float(row.RV_err)
        try:
            d = digitised_raw("LMC", n)
        except FileNotFoundError as e:
            extra.append(dict(sightline=n, digitised="MISSING", file=str(e)))
            continue
        x, y = d.x.values, d.k.values / rp + 1.0
        m = x > 3.3
        rv_uv, _, hit = PL.fit_rv(lambda xx, r: cls.axav(xx, r), x[m], y[m])
        extra.append(dict(sightline=n, digitised="present (Sandhya's plot-digitiser tree; not in repo)",
                          rv_pub=rp, rv_pub_err=rpe, n_points=len(d), rv_uv_draft=rv_uv, hit=hit,
                          d_uv=100 * (rv_uv - rp) / rp))
    out["missing_detail"] = extra
    # LMC dR with and without the missing sightline(s), draft coefficients
    rr = pd.read_csv(ROOT / "results" / "rv_recovery.csv")
    d9 = rr[rr.family == "LMC"].d_uv.abs().values
    d10 = np.concatenate([d9, [abs(e["d_uv"]) for e in extra if "d_uv" in e]])
    out["lmc_dR_uv_9"] = float(np.median(d9))
    out["lmc_dR_uv_with_missing"] = float(np.median(d10))
    R.add("t2_lmc_dR_uv_9", out["lmc_dR_uv_9"], fmt="{:.2f}", desc="LMC median |dR| UV, 9 sightlines (draft)")
    R.add("t2_lmc_dR_uv_10", out["lmc_dR_uv_with_missing"], fmt="{:.2f}", desc="LMC median |dR| UV incl. Sk -69 206")
    return out


# ------------------------------------------------------------------ T2.5
def t25_g03_errors():
    a = g03_table("avg")
    x = num(a.x_inv_um).values
    e = {k: num(a[f"{k}_err"]).values for k in ["SMC_Bar", "LMC_Average", "LMC2_Supershell"]}
    both = np.isfinite(e["LMC_Average"]) & np.isfinite(e["LMC2_Supershell"])
    identical = bool(np.all(e["LMC_Average"][both] == e["LMC2_Supershell"][both]))
    shifts = {}
    for s in range(-3, 4):
        sm = np.roll(e["SMC_Bar"], s)
        idx = np.arange(len(x))
        valid = (idx - s >= 0) & (idx - s < len(x)) & np.isfinite(e["LMC_Average"]) & np.isfinite(sm)
        shifts[s] = dict(n_compared=int(valid.sum()), n_equal=int(np.sum(e["LMC_Average"][valid] == sm[valid])))
    best = max(shifts, key=lambda s: shifts[s]["n_equal"])
    # compare the repo average files with the arXiv table
    comp = {}
    for fam, col in [("LMC", "LMC_Average"), ("LMC2", "LMC2_Supershell")]:
        r = PL.average_curve(fam)
        tv, te = num(a[f"{col}_AlamAV"]).values, num(a[f"{col}_err"]).values
        diffs, missing = [], []
        for xi, vi, ei in zip(x, tv, te):
            if not np.isfinite(vi):
                continue
            m = np.isclose(r.x.values, xi, atol=2e-3)
            if not m.any():
                missing.append(float(xi))
                continue
            rv_, re_ = float(r.axav.values[m][0]), float(r.err.values[m][0])
            if not (np.isclose(rv_, vi, atol=5e-4) and np.isclose(re_, ei, atol=5e-4)):
                diffs.append(dict(x=float(xi), repo=rv_, repo_err=re_, g03_arxiv=float(vi), g03_arxiv_err=float(ei)))
        comp[fam] = dict(rows_differing=diffs, rows_missing_from_repo=missing, n_repo=len(r))
    return dict(source="G03 arXiv v1 Table A4 (ApJ Table 4 UNVERIFIED)", lmc_lmc2_errors_identical=identical,
                n_rows_both=int(both.sum()), shift_test=shifts, best_shift=best, repo_vs_arxiv=comp)


# ------------------------------------------------------------------ T2.6
def t26_nir_points():
    s = g03_table("sample")
    out = {}
    try:
        from dust_extinction.averages import G03_LMCAvg, G03_LMC2
        de = {"LMC": G03_LMCAvg(), "LMC2": G03_LMC2()}
        de_vals = {}
        for fam, m in de.items():
            xx = np.asarray(m.obsdata_x.value if hasattr(m.obsdata_x, "value") else m.obsdata_x)
            de_vals[fam] = {f"{xv:.3f}": float(yv) for xv, yv in zip(xx, m.obsdata_axav) if xv < 1.0}
    except Exception as ex:                                  # report, don't hide
        de_vals = {"error": repr(ex)}
    out["dust_extinction_nir"] = de_vals
    a = g03_table("avg")
    for fam, band, xb, col, samp, excl in [("LMC", "K", 0.455, "LMC_Average", "LMC average", []),
                                           ("LMC2", "H", 0.606, "LMC2_Supershell", "LMC2 supershell", ["Sk 69 256"]),
                                           ("LMC2", "K", 0.455, "LMC2_Supershell", "LMC2 supershell", ["Sk 69 256"])]:
        rows = []
        sub = s[(s.row_type == "sightline") & (s["sample"] == samp)]
        for _, r in sub.iterrows():
            n = norm_star(r.reddened_star)
            try:
                d = digitised_raw(fam, n)
            except FileNotFoundError:
                rows.append(dict(sightline=n, value=None, note="no digitised curve"))
                continue
            i = int(np.argmin(np.abs(d.x.values - xb)))
            if abs(d.x.values[i] - xb) > CFG["t2"]["nir_band_tol"]:
                rows.append(dict(sightline=n, value=None, note=f"no point near x={xb}"))
                continue
            rv = float(r.RV)
            rows.append(dict(sightline=n, x=float(d.x.values[i]), k=float(d.k.values[i]), rv=rv,
                             value=float(d.k.values[i] / rv + 1.0), excluded=n in excl))
        v = np.array([r["value"] for r in rows if r.get("value") is not None and not r.get("excluded")])
        printed = a[np.isclose(num(a.x_inv_um), xb, atol=2e-3)]
        res = dict(per_sightline=rows, n=len(v), mean=float(v.mean()), sem=float(v.std(ddof=1) / np.sqrt(len(v))),
                   std=float(v.std(ddof=1)),
                   g03_printed=f"{printed[col + '_AlamAV'].iloc[0]} +- {printed[col + '_err'].iloc[0]}")
        # without Sk -69 206 (the repo's 9-sightline LMC set)
        if fam == "LMC":
            v9 = np.array([r["value"] for r in rows if r.get("value") is not None and r["sightline"] != "Sk 69 206"])
            res["mean_without_Sk69206"] = float(v9.mean())
            res["sem_without_Sk69206"] = float(v9.std(ddof=1) / np.sqrt(len(v9)))
        out[f"{fam}_{band}"] = res
        R.add(f"t2_nir_{fam}_{band}_mean", res["mean"], fmt="{:.3f}", desc=f"{fam} A({band})/A(V) mean of digitised sightlines")
        R.add(f"t2_nir_{fam}_{band}_sem", res["sem"], fmt="{:.3f}", desc=f"{fam} A({band})/A(V) standard error")
    return out


# ------------------------------------------------------------------ T2.7
def t27_g24_average():
    from astropy.io import fits
    from data_io import G24
    with fits.open(G24 / "smcave_ext_FM90.fits") as h:
        rv = float(h[0].header["RV"])
        b = h["BANDEXT"].data
        bands = {str(n): (float(w), float(e), float(u)) for n, w, e, u in zip(b["NAME"], b["WAVELENGTH"], b["EXT"], b["UNC"])}
        s = h["STISEXT"].data
        sx = 1 / np.asarray(s["WAVELENGTH"], float)
        sk = np.asarray(s["EXT"], float)
        su = np.asarray(s["UNC"], float)
    good = np.isfinite(sk) & (np.asarray(s["NPTS"]) > 0)
    sx, sk, su = sx[good], sk[good], su[good]
    o = np.argsort(sx)
    sx, sk, su = sx[o], sk[o], su[o]
    rep = PL.average_curve("SMC")
    kV, kB = bands["JohnV"][1], bands["JohnB"][1]
    # how the repo curve relates to the FITS: compare at the photometric bands and interpolate the STIS curve
    phot = []
    for n, (w, e, u) in bands.items():
        if not np.isfinite(e):
            continue
        m = np.isclose(rep.x.values, 1 / w, atol=0.02)
        phot.append(dict(band=n, x=1 / w, k=e, axav_k_over_R_plus1=e / rv + 1,
                         axav_renorm=(e - kV) / (rv * (kB - kV)) * 1.0 + 1 if False else None,
                         repo=float(rep.axav.values[m][0]) if m.any() else None))
    uv = rep[rep.x > 3.3]
    interp = np.interp(uv.x.values, sx, sk / rv + 1)
    return dict(rv_header=rv, kB=kB, kV=kV, AV_over_AV_implied=kV / rv + 1,
                repo_at_V=float(rep.axav.values[np.argmin(np.abs(rep.x.values - 1 / bands["JohnV"][0]))]),
                photometry=phot, uv_repo_minus_fits_interp=dict(
                    median=float(np.median(uv.axav.values - interp)),
                    max_abs=float(np.max(np.abs(uv.axav.values - interp))), n=len(uv)),
                repo_x_grid_note="repo UV grid is coarser than the STIS grid (rebinned average from 'New SMC averages.xlsx')")


# ------------------------------------------------------------------ T2.8
def t28_digitisation():
    fm = g03_table("fm90")
    out = {}
    for fam, samp in [("LMC", "LMC average"), ("LMC2", "LMC2 supershell")]:
        rows = []
        sub = fm[(fm.row_type == "sightline") & (fm["sample"] == samp)]
        for _, r in sub.iterrows():
            n = norm_star(r.reddened_star)
            try:
                d = digitised_raw(fam, n)
            except FileNotFoundError:
                rows.append(dict(sightline=n, note="no digitised curve"))
                continue
            m = d.x.values > CFG["t2"]["digitisation_x_min_exclusive"]
            p = [float(r[c]) for c in ["c1", "c2", "c3", "c4", "x0", "gamma"]]
            res = d.k.values[m] - fm90_k(d.x.values[m], *p)
            rv = float(r.RV_from_TableA2)
            rows.append(dict(sightline=n, n=int(m.sum()), mean_k=float(res.mean()), rms_k=float(np.sqrt(np.mean(res ** 2))),
                             mean_axav=float(res.mean() / rv), rms_axav=float(np.sqrt(np.mean(res ** 2)) / rv),
                             in_repo=(ROOT / "data" / f"{fam.lower()}_sightlines" / f"{n.replace(' ', '_')}.csv").exists()))
        t = pd.DataFrame([r for r in rows if "n" in r])
        used = t[t.in_repo]
        fam_out = dict(per_sightline=rows)
        for lab, tt in [("repo_sample", used), ("all_digitised", t)]:
            fam_out[lab] = dict(n=len(tt), mean_of_means_k=float(tt.mean_k.mean()), median_rms_k=float(tt.rms_k.median()),
                                mean_of_means_axav=float(tt.mean_axav.mean()), median_rms_axav=float(tt.rms_axav.median()))
        out[fam] = fam_out
        R.add(f"t2_dig_{fam}_mean_k", fam_out["repo_sample"]["mean_of_means_k"], fmt="{:.3f}",
              desc=f"{fam} digitised minus G03 FM90, x>3, mean of per-sightline means, E(x-V)/E(B-V) units", paper=True)
        R.add(f"t2_dig_{fam}_rms_k", fam_out["repo_sample"]["median_rms_k"], fmt="{:.3f}",
              desc=f"{fam} digitised minus FM90, median per-sightline RMS, E/E units", paper=True)
        R.add(f"t2_dig_{fam}_mean_axav", fam_out["repo_sample"]["mean_of_means_axav"], fmt="{:.3f}",
              desc=f"{fam} same, A/A(V) units", paper=True)
        R.add(f"t2_dig_{fam}_rms_axav", fam_out["repo_sample"]["median_rms_axav"], fmt="{:.3f}",
              desc=f"{fam} same RMS, A/A(V) units", paper=True)
    # consistency: repo CSV == raw/R_phot + 1
    cons = {}
    for fam in ("LMC", "LMC2"):
        mx = 0.0
        for n, d, rp, _ in PL.sightlines(fam):
            raw = digitised_raw(fam, n)
            if len(raw) == len(d):
                mx = max(mx, float(np.max(np.abs(raw.k.values / rp + 1 - d.axav.values))))
            else:
                mx = np.nan
        cons[fam] = mx
    out["repo_equals_raw_over_Rphot_plus1_maxdiff"] = cons
    return out


def run():
    res = {"provenance": provenance()}
    for key, fn in [("T2.1+T2.3", t21_quality_cut), ("T2.2", t22_star9), ("T2.4", t24_lmc_count),
                    ("T2.5", t25_g03_errors), ("T2.6", t26_nir_points), ("T2.7", t27_g24_average),
                    ("T2.8", t28_digitisation), ("T2.9+T2.10", t29_flagged_and_errors)]:
        print(f"--- {key}")
        res[key] = fn()
    write_json(OUT / "t2_audit.json", res)
    R.save()
    print(f"wrote {OUT / 't2_audit.json'}")
    return res


if __name__ == "__main__":
    run()
