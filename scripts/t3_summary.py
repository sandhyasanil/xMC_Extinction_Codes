"""T3 summary (+ T3.5-T3.8, C5, C6 alternatives) and T6 leave-one-out aggregation, from the run records.
Output: out/t3_summary.json. Stop conditions (task-04) are collected in 'stops' and reported, never hidden."""
from __future__ import annotations

import json

import numpy as np

import adopt
import fitlib as F
from lib import CFG, OUT, provenance, write_json

OPT = CFG["optimiser"]
XM = CFG["gate1"]["C11_x_max"]
FAMS = ("SMC", "LMC", "LMC2")


def curve_grid(fam, n_x=471, n_r=37):
    lo, hi = CFG["families"][fam]["rv_range"]
    return np.linspace(3.3, 8.0, n_x), np.linspace(lo, hi, n_r)


def axav(p, fam, x, R):
    a, b = F.ab_full(x, p, fam)
    return a[None, :] + b[None, :] / R[:, None]


def max_rel_diff(p1, p2, fam):
    x, R = curve_grid(fam)
    A1, A2 = axav(p1, fam, x, R), axav(p2, fam, x, R)
    return float(np.max(np.abs(A2 - A1) / np.abs(A1))), float(np.max(np.abs(A2 - A1)))


def fit_rv_curve(x, y, e, p, fam):
    """Weighted (or unweighted) closed-form R(V) fit to a whole curve, with its error."""
    a, b = F.ab_full(x, p, fam)
    w = np.ones_like(x) if e is None else 1 / e ** 2
    u = np.sum(w * b * (y - a)) / np.sum(w * b * b)
    R = 1 / np.clip(u, 1 / F.RV_HI, 1 / F.RV_LO)
    sig = (1 / np.sqrt(np.sum(w * b * b))) * R ** 2
    if e is None:
        sig *= np.sqrt(np.sum((y - a - b / R) ** 2) / (len(x) - 1))
    return float(R), float(sig)


def average_table(p, fam, variant="main"):
    """Table 2 quantities. UV chi2: task-01 definition. Full curve: all points with x <= x_max, the C2 points removed
    (C2 variants (i) printed and (iii) recomputed reported alongside)."""
    rvn = CFG["families"][fam]["rv_nominal"]
    uv = F.average(fam, variant)
    xf, yf, ef = F.average(fam, variant, full=True)
    m = xf <= F.variant_cfg(variant, fam)["x_max"]
    xf, yf, ef = xf[m], yf[m], (None if ef is None else ef[m])
    drop = np.isin(np.round(xf, 3), np.round(CFG["gate1"]["C2_full_chi2_drop"].get(fam, []), 3))

    def full(x, y, e):
        a, b = F.ab_full(x, p, fam)
        r2 = (y - a - b / rvn) ** 2 / (1 if e is None else e ** 2)
        k = int(np.argmax(r2))
        R, sR = fit_rv_curve(x, y, e, p, fam)
        return dict(n=len(x), dof=len(x) - 1, redchi2=float(r2.sum() / (len(x) - 1)), worst_x=float(x[k]),
                    worst_frac=float(r2[k] / r2.sum()), rv_bestfit=R, rv_bestfit_err=sR,
                    rv_dev_pct=float(100 * (R - rvn) / rvn))
    a, b = F.ab_full(uv[0], p, fam)
    r2 = (uv[1] - a - b / rvn) ** 2 / (1 if uv[2] is None else uv[2] ** 2)
    k = int(np.argmax(r2))
    out = dict(uv=dict(n=len(uv[0]), dof=len(uv[0]) - 1, redchi2=F.chi2avg(uv, p, fam), worst_x=float(uv[0][k]),
                       worst_frac=float(r2[k] / r2.sum())),
               full=full(xf[~drop], yf[~drop], None if ef is None else ef[~drop]),
               full_c2_printed=full(xf, yf, ef), c2_dropped_x=xf[drop])
    if drop.any():
        t26 = json.loads((OUT / "t2_audit.json").read_text())["T2.6"]
        key = {"LMC": "LMC_K", "LMC2": "LMC2_H"}[fam]
        y3 = yf.copy()
        y3[drop] = t26[key]["mean"]
        e3 = None if ef is None else ef.copy()
        out["full_c2_recomputed"] = full(xf, y3, e3)
        out["full_c2_recomputed"]["value_used"] = t26[key]["mean"]
    return out


def bump(p, fam):
    a, b, g = F.table1_row(p, fam)
    rv = CFG["families"][fam]["rv_nominal"]
    term = (a[2] + b[2] / rv) / g
    tot = float(axav(p, fam, np.array([4.6]), np.array([rv]))[0, 0])
    return dict(rv=rv, a3=a[2], b3=b[2], gamma=g, fwhm=2 * np.sqrt(g), bump_term=term, axav_4p6=tot,
                frac_of_total=term / tot, frac_vs_without=term / (tot - term))


def continuity(p, fam):
    a, b = F.ab_uv(np.array([3.3]), p, fam)
    return dict(da=float(a[0] - CFG["model"]["a_break"]), db=float(b[0] - CFG["model"]["b_break"]),
                da_exact=float(a[0] - F.A_BREAK), db_exact=float(b[0] - F.B_BREAK))


def per_sightline(p, fam, rec):
    S = F.sightlines(fam)
    rows = []
    fits = {r["name"]: r for r in rec["per_sightline"]}
    for s in S:
        st = adopt.sightline_stats(s, p, fam, s["rv_pub"])
        f = fits[s["name"]]
        st_fit = adopt.sightline_stats(s, p, fam, f["rv_fit"], dof_sub=1)
        rows.append(dict(name=s["name"], rv_pub=s["rv_pub"], rv_err=s["rv_err"], rv_fit=f["rv_fit"], rv_fit_k=f["rv_fit_k"],
                         dev=f["rv_fit"] / s["rv_pub"] - 1, dev_k=f["rv_fit_k"] / s["rv_pub"] - 1, hit=f["hit"],
                         n_uv=st["n"], rms_rphot=st["rms"], rms_rfit=st_fit["rms"],
                         **({"chi2_rphot": st["chi2"], "chi2_rfit": st_fit["chi2"]} if "chi2" in st else {})))
    return rows


def scatter(p, fam):
    """T8.4: per-sightline median residual (A/A(V) at R_phot) in bins of width w centred on the grid; the statistic is
    the 16-84 percentile half-width across all calibrating sightlines."""
    c = CFG["t8_scatter"]
    grid = np.arange(c["grid"][0], c["grid"][1] + 1e-9, c["grid"][2])
    C = []
    for s in F.sightlines(fam):
        m = (s["x"] > F.X_MIN) & (s["x"] <= XM)
        a, b = F.ab_full(s["x"][m], p, fam)
        r = s["y"][m] - a - b / s["rv_pub"]
        C.append([np.median(r[np.abs(s["x"][m] - g) <= c["width"] / 2]) if np.any(np.abs(s["x"][m] - g) <= c["width"] / 2)
                  else np.nan for g in grid])
    C = np.array(C)
    with np.errstate(invalid="ignore"):
        lo, med, hi = (np.nanpercentile(C, q, axis=0) for q in (16, 50, 84))
    out = dict(grid=grid, median=med, p16=lo, p84=hi, n=len(C))
    for xq in c["report_x"]:
        i = int(np.argmin(np.abs(grid - xq)))
        out[f"halfwidth_x{xq:g}"] = float((hi[i] - lo[i]) / 2)
    return out


def bootstrap(fam, p_adopt):
    recs = []
    for r in range(CFG["resampling"]["n_bootstrap"]):
        try:
            recs.append(adopt.load("main", fam, "boot", CFG["resampling"]["de_seed_per_replicate"], rep=r))
        except FileNotFoundError:
            return None
    T = []
    for r in recs:
        a, b, g = F.table1_row(r["p"], fam)
        T.append(a + b + [g])
    T = np.array(T)
    names = [f"a{i}" for i in range(1, 6)] + [f"b{i}" for i in range(1, 6)] + ["gamma"]
    pc = {n: dict(p16=float(np.percentile(T[:, i], 16)), p50=float(np.percentile(T[:, i], 50)),
                  p84=float(np.percentile(T[:, i], 84))) for i, n in enumerate(names)}
    x = np.linspace(3.3, 8.0, 95)
    env = {}
    for R in CFG["families"][fam]["rv_range"]:
        A = np.array([axav(r["p"], fam, x, np.array([R]))[0] for r in recs])
        A0 = axav(p_adopt, fam, x, np.array([R]))[0]
        env[f"R{R:g}"] = dict(x=x, adopted=A0, p16=np.percentile(A, 16, axis=0), p84=np.percentile(A, 84, axis=0),
                              max_rel_halfwidth=float(np.max((np.percentile(A, 84, axis=0) - np.percentile(A, 16, axis=0)) / 2 / A0)))
    # sensitivity (not a replacement for P6): the same percentiles without the replicates that hit maxiter
    ok = np.array([r["success"] for r in recs])
    pc_conv = {n: dict(p16=float(np.percentile(T[ok, i], 16)), p84=float(np.percentile(T[ok, i], 84)))
               for i, n in enumerate(names)}
    nc_obj = [r["objective"] for r in recs if not r["success"]]
    return dict(n=len(recs), n_not_converged=int(sum(not r["success"] for r in recs)),
                not_converged_max_objective=float(max(nc_obj)) if nc_obj else None,
                coef_percentiles_converged_only=pc_conv,
                n_coef_at_bound=int(sum(bool(r["coef_at_bound"]) for r in recs)),
                bound_hits=sorted({h for r in recs for h in r["coef_at_bound"]}),
                dR=dict(median=float(np.median([r["dR"] for r in recs])), p16=float(np.percentile([r["dR"] for r in recs], 16)),
                        p84=float(np.percentile([r["dR"] for r in recs], 84))),
                coef_percentiles=pc, envelope=env)


def run():
    out = dict(provenance=provenance(), variants={}, stops=[])
    for var, vc in CFG["variants"].items():
        if vc.get("kind") == "injection":     # C13 synthetic sets: summarised by t5_injection.py
            continue
        for fam in vc["families"]:
            s1 = adopt.step1(fam, var)
            s2 = adopt.step2(fam, var)
            ad = adopt.choose(s2)
            p = ad["p"]
            seeds = [dict(seed=r["seed"], dR=r["dR"], dR_k=r["dR_k"], chi2=r["chi2"], success=r["success"], nit=r["nit"],
                          coef_at_bound=r["coef_at_bound"], rv_bound_hits=r["rv_bound_hits"],
                          curve_maxrel_vs_adopted=max_rel_diff(p, r["p"], fam)[0]) for r in s2]
            rec = dict(step1=[dict(seed=r["seed"], chi2=r["chi2"], success=r["success"], nit=r["nit"],
                                   coef_at_bound=r["coef_at_bound"]) for r in s1],
                       chi2_min=ad["chi2_min"], chi2_cap=ad["chi2_cap"], seeds=seeds, adopted_seed=ad["seed"],
                       p=p, coefficients=ad["coefficients"], table1=ad["table1"], dR=ad["dR"], dR_k=ad["dR_k"],
                       chi2=ad["chi2"], flags=adopt.flags(ad),
                       dR_seed_range=[min(s["dR"] for s in seeds), max(s["dR"] for s in seeds)],
                       chi2_seed_range=[min(s["chi2"] for s in seeds), max(s["chi2"] for s in seeds)],
                       curve_seed_maxrel=max(s["curve_maxrel_vs_adopted"] for s in seeds),
                       continuity=continuity(p, fam), bump=bump(p, fam), average=average_table(p, fam, var))
            for r in s1 + s2:
                for f in adopt.flags(r):
                    if f.startswith("R(V) bound") and r is not ad:
                        continue      # only reported fits count (task-04)
                    out["stops"].append(dict(variant=var, family=fam, stage=r["stage"], seed=r["seed"], flag=f,
                                             adopted=r is ad))
            if var == "main":
                rec["per_sightline"] = per_sightline(p, fam, ad)
                rec["scatter"] = scatter(p, fam)
                draft = F.p_from_table1(CFG["draft_table1"][fam])
                draft = draft if fam == "SMC" else draft[[0, 1, 2, 3, 4, 5, 8]]
                Sd = F.sightlines(fam)
                rec["draft_on_new_data"] = dict(dR=F.Pack(Sd, XM).dR(draft, fam), dR_k=F.Pack(Sd, XM, "k").dR(draft, fam),
                                                chi2=F.chi2avg(F.average(fam, "main"), draft, fam),
                                                curve_maxrel_vs_new=max_rel_diff(draft, p, fam)[0])
                # T6 leave-one-out (P4 per fold)
                loo = []
                for s in Sd:
                    lr = adopt.loo(fam, s["name"])
                    h = lr["held_out"]
                    st = adopt.sightline_stats(s, lr["p"], fam, s["rv_pub"])
                    loo.append(dict(name=s["name"], seed=lr["seed"], dev=h["dev"], dev_k=h["dev_k"], hit=h["hit"],
                                    hit_k=h["hit_k"], rv_fit=h["rv_fit"], rv_fit_k=h["rv_fit_k"], in_sample_dR=lr["dR"],
                                    flags=adopt.flags(lr), **{f"{k}_rphot": v for k, v in st.items() if k != "n"}))
                    for f in adopt.flags(lr):
                        out["stops"].append(dict(variant="main", family=fam, stage="loo", seed=lr["seed"], leave=s["name"],
                                                 flag=f, adopted=True))
                stat = "chi2_rphot" if fam == "SMC" else "rms_rphot"
                rec["loo"] = dict(folds=loo, dR_out=float(np.median([abs(r["dev"]) for r in loo])),
                                  dR_out_k=float(np.median([abs(r["dev_k"]) for r in loo])),
                                  stat_out=float(np.median([r[stat] for r in loo])),
                                  stat_in=float(np.median([r[stat] for r in rec["per_sightline"]])), stat_name=stat)
                rec["bootstrap"] = bootstrap(fam, p)
            out["variants"].setdefault(var, {})[fam] = rec
    # C5 (T3.7) and T3.6 / C6 comparisons against main
    m = out["variants"]["main"]
    s7, s9 = m["SMC"], out["variants"]["smc9"]["SMC"] 
    c = CFG["c5_negligible"]
    d = max_rel_diff(s9["p"], s7["p"], "SMC")
    x, R = np.linspace(*c["x_range"], 471), np.linspace(*c["rv_range"], 37)
    dA = float(np.max(np.abs(axav(s7["p"], "SMC", x, R) - axav(s9["p"], "SMC", x, R))))
    out["c5"] = dict(max_abs_dA=dA, dR_change_pp=100 * (s7["dR"] - s9["dR"]), chi2_ratio=s7["chi2"] / s9["chi2"],
                     chi2_min_ratio=s7["chi2_min"] / s9["chi2_min"], thresholds=c,
                     negligible=bool(dA <= c["max_abs_dA"] and abs(100 * (s7["dR"] - s9["dR"])) <= c["max_dR_change_pp"]
                                     and s7["chi2"] / s9["chi2"] <= c["max_chi2_ratio"]))
    out["comparisons"] = {f"{var}/{fam}": dict(dR=r["dR"], dR_k=r["dR_k"], chi2=r["chi2"],
                                                curve_maxrel_vs_main=max_rel_diff(m[fam]["p"], r["p"], fam)[0])
                          for var, fams in out["variants"].items() if var != "main" for fam, r in fams.items()}
    # verification ladder (rungs 1, 3, 4) on the adopted coefficients
    import SMC, LMC, LMC2
    cls = {"SMC": SMC.SMCExtinction, "LMC": LMC.LMCExtinction, "LMC2": LMC2.LMC2Extinction}
    xg = np.linspace(0.3, 8.7, 2000)
    ident, cont, r3, spread = [], [], [], {}
    for fam in FAMS:
        # rung 1 after Gate 4: the model files (5 significant figures) against the full-precision adopted coefficients
        a, b = F.ab_full(xg, m[fam]["p"], fam)
        am, bm = cls[fam].ab(xg)
        ident.append(max(np.abs(a - am).max(), np.abs(b - bm).max()))
        c = m[fam]["continuity"]
        cont.append(max(abs(c["da_exact"]), abs(c["db_exact"])))
        S = F.sightlines(fam)
        for space in ("axav", "k"):
            Pk = F.Pack(S, XM, space)
            Rc, _ = Pk.fit(m[fam]["p"], fam)
            Rn = [F.fit_rv_numeric(Pk.x[Pk.i == j], Pk.y[Pk.i == j], Pk.w[Pk.i == j], m[fam]["p"], fam, space) for j in range(len(S))]
            r3.append(float(np.max(np.abs(Rc - np.array(Rn)))))
        c1 = [s["chi2"] for s in m[fam]["step1"]]
        spread[fam] = (max(c1) - min(c1)) / min(c1)
    out["verification"] = dict(rung1_identity_max=float(max(ident)), rung1_continuity_max=float(max(cont)),
                               rung3_max=float(max(r3)), rung4_spread=spread)
    # LMC b3 facts for the stop report
    b3s = []
    for var, vc in CFG["variants"].items():
        if "LMC" in vc["families"]:
            b3s += [r["coefficients"]["b3"] for r in adopt.step2("LMC", var)]
    b3s += [adopt.load("main", "LMC", "loo", sd, leave=s["name"])["coefficients"]["b3"]
            for s in F.sightlines("LMC") for sd in OPT["seeds"]]
    free = [r for r in adopt.step2("LMC") if not r["coef_at_bound"]]
    alt = min(free, key=lambda r: r["dR"]) if free else None
    out["lmc_b3"] = dict(min=float(min(b3s)), max=float(max(b3s)),
                         best_unbounded_seed=alt["seed"] if alt else None,
                         best_unbounded_b3=alt["coefficients"]["b3"] if alt else None,
                         best_unbounded_ddR_pp=100 * (alt["dR"] - m["LMC"]["dR"]) if alt else None)
    write_json(OUT / "t3_summary.json", out)
    for fam in FAMS:
        r = m[fam]
        print(f"{fam}: seed {r['adopted_seed']} dR {100 * r['dR']:.2f}% (seeds {100 * r['dR_seed_range'][0]:.2f}-"
              f"{100 * r['dR_seed_range'][1]:.2f}) dR_k {100 * r['dR_k']:.1f}% chi2 {r['chi2']:.4f} flags {r['flags']} | "
              f"LOO dR {100 * r['loo']['dR_out']:.2f}% | draft-on-new dR {100 * r['draft_on_new_data']['dR']:.2f}%")
    print("C5", {k: v for k, v in out["c5"].items() if k != "thresholds"})
    print("stops:", len(out["stops"]), sorted({(s["family"], s["stage"], s["flag"]) for s in out["stops"]}))


if __name__ == "__main__":
    run()
