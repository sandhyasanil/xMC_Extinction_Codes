"""T7: external / failure-mode checks with the adopted coefficients.
T7.1 the 16 G24 SMC sightlines not in the calibration set (+ MR12 Star 9, excluded by C1), fitted with SMC, LMC, LMC2
     and CCM89 (A/A(V), UV 3.3 < x <= 8, weighted, R free in [1, 8]; same data rules as the calibration: C9, C10, 30 % cut).
T7.2 AzV 456 worked example (same fits; also its 10 A binned curve for the figure).
T7.3 AzV 214 and SMC 5-398: slope of the residual vs x (UV, at R_phot and at R_fit).
Output: out/t7_external.json."""
from __future__ import annotations

import numpy as np

import adopt
import fitlib as F
from _common import ccm89
from data_io import g24
from lib import CFG, OUT, provenance, write_json

XM = CFG["gate1"]["C11_x_max"]
NONCAL = ["2dfs3030", "azv456", "mr12-star10", "mr12-star11", "azv4", "azv70", "azv86", "azv132", "azv289", "azv380",
          "azv462", "ngc330-110", "ngc330-114", "ngc330-116", "sk191", "smc5-082923"]
# Bump sightlines: the four curves in Sandhya's "Binned SMC Bumps Data" folder (= G24 bump sample of 4).
# G24's flat / unreliable split of the other 12 is not in any file we hold: UNVERIFIED.
BUMP = {"2dfs3030", "azv456", "mr12-star10", "mr12-star11"}


def ccm_ab(x):
    a = ccm89(x, 1e12)
    return a, ccm89(x, 1.0) - a


def fit_k(name, P):
    """k-space fits (no R_phot needed): k = R (a - 1) + b, UV 3.3 < x <= 8, NPTS = 0 dropped, weights 1/UNC^2."""
    ext = F.DATA / "smc_external" / f"{name}.csv"
    if ext.exists():                                    # data/ copy written at Gate 4 (gate4_apply.py)
        import pandas as pd
        t = pd.read_csv(ext, float_precision="round_trip")
        rv = pd.read_csv(F.DATA / "smc_external_rv.csv", float_precision="round_trip").set_index("sightline").loc[name]
        h = {"RV": rv.rv_pub, "RV_UNC": rv.rv_pub_err}
    else:                                               # Star 9 and the pre-Gate-4 path: the G24 FITS
        t, h = g24(name)
    m = (t.x > F.X_MIN) & (t.x <= XM) & (t.unc > 0)
    x, k, w = t.x.values[m], t.k.values[m], 1 / t.unc.values[m] ** 2
    out = {}
    for mod, ab in models(P).items():
        a, b = ab(x)
        R = float(np.clip(np.sum(w * (a - 1) * (k - b)) / np.sum(w * (a - 1) ** 2), F.RV_LO, F.RV_HI))
        r = k - R * (a - 1) - b
        out[mod] = dict(rv_fit=R, sig=float(1 / np.sqrt(np.sum(w * (a - 1) ** 2))),
                        chi2=float(np.sum(w * r ** 2) / (m.sum() - 1)),
                        hit=bool(np.isclose(R, F.RV_LO, atol=1e-3) or np.isclose(R, F.RV_HI, atol=1e-3)))
    return dict(n=int(m.sum()), fits=out, best=min(out, key=lambda q: out[q]["chi2"]), rv_g24=float(h["RV"]),
                rv_g24_err=float(h["RV_UNC"]))


def models(P):
    M = {f: (lambda xx, f=f: F.ab_full(xx, P[f], f)) for f in ("SMC", "LMC", "LMC2")}
    M["CCM89"] = ccm_ab
    return M


def fit_all(s, P):
    """R fits for every family + CCM on one sightline (A/A(V), UV, weighted)."""
    m = (s["x"] > F.X_MIN) & (s["x"] <= XM)
    x, y, e = s["x"][m], s["y"][m], s["e"][m]
    w = 1 / e ** 2
    out = {}
    for name, ab in models(P).items():
        a, b = ab(x)
        u = np.clip(np.sum(w * b * (y - a)) / np.sum(w * b * b), 1 / F.RV_HI, 1 / F.RV_LO)
        R = 1 / u
        r = y - a - b * u
        sig = R ** 2 / np.sqrt(np.sum(w * b ** 2))
        rp = y - a - b / s["rv_pub"]
        out[name] = dict(rv_fit=float(R), sig=float(sig), chi2=float(np.sum(w * r ** 2) / (m.sum() - 1)),
                         chi2_rphot=float(np.sum(w * rp ** 2) / m.sum()),
                         hit=bool(np.isclose(R, F.RV_LO, atol=1e-3) or np.isclose(R, F.RV_HI, atol=1e-3)))
    best = min(out, key=lambda k: out[k]["chi2"])
    return dict(n=int(m.sum()), fits=out, best=best)


def bin10(s):
    """Sandhya's 10 A plain-mean binning (smc_steep_sightline_bin.py), for display only."""
    lam = 1 / s["x"]
    edges = np.arange(0.121, 2.0, 0.001)
    idx = np.digitize(lam, edges)
    xs, ys, es = [], [], []
    for k in np.unique(idx):
        m = idx == k
        if 0 < k < len(edges):
            xs.append(1 / (0.5 * (edges[k - 1] + edges[k])))
            ys.append(s["y"][m].mean())
            es.append(np.sqrt(np.sum(s["e"][m] ** 2)) / m.sum())
    o = np.argsort(xs)
    return np.array(xs)[o], np.array(ys)[o], np.array(es)[o]


def resid_slope(s, p, fam, R):
    m = (s["x"] > F.X_MIN) & (s["x"] <= XM)
    a, b = F.ab_full(s["x"][m], p, fam)
    r = s["y"][m] - a - b / R
    w = 1 / s["e"][m] ** 2
    A = np.vstack([np.ones(m.sum()), s["x"][m]]).T
    cov = np.linalg.inv(A.T @ (A * w[:, None]))
    c = cov @ (A.T @ (w * r))
    return dict(slope=float(c[1]), slope_err=float(np.sqrt(cov[1, 1])), intercept=float(c[0]),
                mean_resid=float(np.average(r, weights=w)))


def run():
    P = {f: adopt.adopted(f)["p"] for f in ("SMC", "LMC", "LMC2")}
    out = dict(provenance=provenance(), noncal=[], notes="G24 flat/unreliable split UNVERIFIED; bump = Sandhya's bumps folder")
    for name in NONCAL + ["mr12-star09"]:
        cls = "bump" if name in BUMP else ("steep (excluded, C1)" if name == "mr12-star09" else "flat/unreliable (UNVERIFIED)")
        rk = fit_k(name, P)
        row = dict(name=name, g24_class=cls, rv_g24=rk["rv_g24"], rv_g24_err=rk["rv_g24_err"], k=rk)
        if F.RV_LO <= rk["rv_g24"] <= F.RV_HI:
            row["axav"] = fit_all(F.smc_sightline(name), P)
        else:
            row["axav"] = None
            row["axav_reason"] = f"R_G24 = {rk['rv_g24']:.2f} outside [{F.RV_LO:g}, {F.RV_HI:g}]"
        out["noncal"].append(row)
    s = F.smc_sightline("azv456")
    xb, yb, eb = bin10(s)
    out["azv456"] = dict(fit_all(s, P), rv_g24=s["rv_pub"], rv_g24_err=s["rv_err"], rv_g03=2.05, rv_g03_err=0.17,
                         binned=dict(x=xb, y=yb, e=eb))
    S = {s["name"]: s for s in F.sightlines("SMC")}
    rec = adopt.adopted("SMC")
    Rfit = {r["name"]: r["rv_fit"] for r in rec["per_sightline"]}
    out["failures"] = {n: dict(at_rphot=resid_slope(S[n], P["SMC"], "SMC", S[n]["rv_pub"]),
                               at_rfit=resid_slope(S[n], P["SMC"], "SMC", Rfit[n]), rv_fit=Rfit[n], rv_pub=S[n]["rv_pub"])
                       for n in ("azv214", "smc5-000398")}
    write_json(OUT / "t7_external.json", out)
    for r in out["noncal"]:
        k = r["k"]
        print(f"{r['name']:12s} {r['g24_class'][:9]:9s} R_G24 {r['rv_g24']:5.2f} k-best {k['best']:5s} "
              + " ".join(f"{m}:{v['rv_fit']:.2f}/{v['chi2']:.1f}" for m, v in k["fits"].items())
              + ("" if r["axav"] is None else f" | A/AV best {r['axav']['best']}"))


if __name__ == "__main__":
    run()
