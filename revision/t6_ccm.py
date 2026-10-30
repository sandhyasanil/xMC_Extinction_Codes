"""T6.3: the CCM (1989) two-step regression method, in-sample (all families) and leave-one-out (SMC).
Settings: config t6_ccm (DECISIONS 2026-10-30). Output: out/t6_ccm.json."""
from __future__ import annotations

import time

import numpy as np
from scipy.optimize import least_squares

import fitlib as F
from adopt import sightline_stats
from lib import CFG, OUT, provenance, write_json

C = CFG["t6_ccm"]
EDGES = np.arange(C["bin_edges"][0], C["bin_edges"][1] + 1e-9, C["bin_edges"][2])
CENT = 0.5 * (EDGES[1:] + EDGES[:-1])


def binned(s):
    """Per-bin A/A(V) of one sightline: inverse-variance mean (weighted) or plain mean; NaN where empty."""
    y, e = np.full(len(CENT), np.nan), np.full(len(CENT), np.nan)
    for i, (lo, hi) in enumerate(zip(EDGES[:-1], EDGES[1:])):
        m = (s["x"] > lo) & (s["x"] <= hi)
        if not m.any():
            continue
        if s["e"] is None:
            y[i] = s["y"][m].mean()
        else:
            w = 1 / s["e"][m] ** 2
            y[i], e[i] = np.sum(w * s["y"][m]) / w.sum(), w.sum() ** -0.5
    return y, e


def regress(S):
    """Step 1: a(x_i), b(x_i) and their errors from A/A(V) = a + b u across sightlines (u = 1/R_phot)."""
    Y, E = zip(*[binned(s) for s in S])
    Y, E = np.array(Y), np.array(E)
    u = np.array([1 / s["rv_pub"] for s in S])
    weighted = S[0]["e"] is not None
    rows = []
    for i, xc in enumerate(CENT):
        m = np.isfinite(Y[:, i])
        if m.sum() < C["min_sightlines_per_bin"]:
            continue
        w = 1 / E[m, i] ** 2 if weighted else np.ones(m.sum())
        A = np.vstack([np.ones(m.sum()), u[m]]).T
        cov = np.linalg.inv(A.T @ (A * w[:, None]))
        coef = cov @ (A.T @ (w * Y[m, i]))
        if not weighted:
            res = Y[m, i] - A @ coef
            cov = cov * np.sum(res ** 2) / (m.sum() - 2)
        rows.append((xc, coef[0], coef[1], np.sqrt(cov[0, 0]), np.sqrt(cov[1, 1]), int(m.sum())))
    return np.array(rows)


def fit_form(reg, family):
    """Step 2: UV form fitted to a(x), b(x) jointly; P3 bounds; lowest cost over gamma starts."""
    x, a, b, sa, sb = reg[:, 0], reg[:, 1], reg[:, 2], reg[:, 3], reg[:, 4]
    var = "main"
    lo, hi = np.array(F.bounds(family, var)).T
    names = F.free_names(family, var)

    def resid(q):
        aa, bb = F.ab_uv(x, F.full_p(q, family, var), family)
        return np.r_[(aa - a) / sa, (bb - b) / sb]
    best = None
    for g0 in C["gamma_starts"]:
        q0 = np.clip(np.where(np.array(names) == "gamma", g0, 0.5 * (lo + hi)), lo + 1e-9, hi - 1e-9)
        q0[np.array(names) == "b2"] = 2.5
        r = least_squares(resid, q0, bounds=(lo, hi), x_scale="jac", max_nfev=20000)
        if best is None or r.cost < best.cost:
            best = r
    p = F.full_p(best.x, family, var)
    return p, dict(cost=float(best.cost), success=bool(best.success), n_bins=len(x),
                   coef_at_bound=F.coef_bound_hits(p, family, var))


def evaluate(S, p, family):
    P = F.Pack(S, CFG["gate1"]["C11_x_max"], "axav")
    Pk = F.Pack(S, CFG["gate1"]["C11_x_max"], "k")
    R, hit = P.fit(p, family)
    Rk, _ = Pk.fit(p, family)
    rows = []
    for s, r, rk, h in zip(S, R, Rk, hit):
        st = sightline_stats(s, p, family, s["rv_pub"])
        rows.append(dict(name=s["name"], rv_pub=s["rv_pub"], rv_fit=float(r), rv_fit_k=float(rk), hit=bool(h),
                         dev=float(r / s["rv_pub"] - 1), dev_k=float(rk / s["rv_pub"] - 1), **st))
    return rows


def run():
    t0 = time.time()
    out = dict(settings=C, provenance=provenance(), families={})
    for fam in ("SMC", "LMC", "LMC2"):
        S = F.sightlines(fam)
        reg = regress(S)
        p, info = fit_form(reg, fam)
        rows = evaluate(S, p, fam)
        avg = F.average(fam, "main")
        a, b, g = F.table1_row(p, fam)
        rec = dict(regression=reg, p=p, table1=dict(a=a, b=b, gamma=g), fit=info, per_sightline=rows,
                   dR=float(np.median([abs(r["dev"]) for r in rows])),
                   dR_k=float(np.median([abs(r["dev_k"]) for r in rows])),
                   chi2_avg=F.chi2avg(avg, p, fam))
        if fam == "SMC":
            rec["median_chi2_rphot"] = float(np.median([r["chi2"] for r in rows]))
            loo = []
            for s in S:
                rest = [t for t in S if t["name"] != s["name"]]
                pl, il = fit_form(regress(rest), fam)
                h = evaluate([s], pl, fam)[0]
                loo.append(dict(h, fit=il, p=pl))
            rec["loo"] = loo
            rec["loo_dR"] = float(np.median([abs(r["dev"]) for r in loo]))
            rec["loo_dR_k"] = float(np.median([abs(r["dev_k"]) for r in loo]))
            rec["loo_median_chi2_rphot"] = float(np.median([r["chi2"] for r in loo]))
            # Fig. 4 data: average residuals / errors at nominal R(V)
            x, y, e = avg
            aa, bb = F.ab_full(x, p, fam)
            rec["avg_resid_over_err"] = dict(x=x, r=(y - (aa + bb / CFG["families"][fam]["rv_nominal"])) / e)
        else:
            rec["median_rms_rphot"] = float(np.median([r["rms"] for r in rows]))
        out["families"][fam] = rec
        print(f"{fam}: chi2_avg {rec['chi2_avg']:.3f} dR {100 * rec['dR']:.2f}% bound {info['coef_at_bound']}"
              + (f" LOO dR {100 * rec['loo_dR']:.2f}%" if fam == "SMC" else ""))
    out["runtime_s"] = time.time() - t0
    write_json(OUT / "t6_ccm.json", out)


if __name__ == "__main__":
    run()
