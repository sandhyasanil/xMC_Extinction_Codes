"""T5.1 null model, T5.3 CCM Milky Way comparison, and the T5.4 summary table (with the T5.2 permutation runs when
present). Definitions: DECISIONS 2026-10-30. Output: out/t5_null.json."""
from __future__ import annotations

import json

import numpy as np

import adopt
import fitlib as F
from _common import ccm89
from lib import CFG, OUT, provenance, write_json

XM = CFG["gate1"]["C11_x_max"]


def kbar_on(x, others):
    """Mean k of the other sightlines at x (linear interpolation; only sightlines covering x)."""
    v = np.full((len(others), len(x)), np.nan)
    for i, s in enumerate(others):
        m = (x >= s["x"].min()) & (x <= s["x"].max())
        v[i, m] = np.interp(x[m], s["x"], s["k"])
    return np.nanmean(v, axis=0), np.sum(np.isfinite(v), axis=0)


def null_fits(S):
    """A/A(V)_null = 1 + kbar/R fitted with R free (UV, weights as the family); k-space null: median R_phot of the others."""
    rows = []
    for j, s in enumerate(S):
        others = [t for i, t in enumerate(S) if i != j]
        m = (s["x"] > F.X_MIN) & (s["x"] <= XM)
        kb, n = kbar_on(s["x"][m], others)
        ok = n >= 1
        w = np.ones(ok.sum()) if s["e"] is None else 1 / s["e"][m][ok] ** 2
        y = s["y"][m][ok]
        u = np.sum(w * kb[ok] * (y - 1)) / np.sum(w * kb[ok] ** 2)
        R = 1 / np.clip(u, 1 / F.RV_HI, 1 / F.RV_LO)
        Rk = float(np.median([t["rv_pub"] for t in others]))
        rows.append(dict(name=s["name"], rv_pub=s["rv_pub"], rv_null=float(R), dev=float(R / s["rv_pub"] - 1),
                         rv_null_k=Rk, dev_k=float(Rk / s["rv_pub"] - 1), n_points=int(ok.sum()),
                         hit=bool(np.isclose(R, F.RV_LO, atol=1e-3) or np.isclose(R, F.RV_HI, atol=1e-3))))
    return rows


def ccm_rows(S):
    """CCM89 Milky Way: statistics at R_phot, and R fitted (A/A(V) and k, UV)."""
    rows = []
    for s in S:
        m = (s["x"] > F.X_MIN) & (s["x"] <= XM)
        x, y, k = s["x"][m], s["y"][m], s["k"][m]
        w = np.ones(m.sum()) if s["e"] is None else 1 / s["e"][m] ** 2
        r = y - ccm89(x, s["rv_pub"])
        d = dict(name=s["name"], rv_pub=s["rv_pub"], rms=float(np.sqrt(np.mean(r ** 2))))
        if s["e"] is not None:
            d["chi2"] = float(np.sum(w * r ** 2) / m.sum())
        # closed form (CCM is linear in 1/R in A/A(V) and linear in R in k-space)
        a = ccm89(x, 1e12)                      # CCM a(x); b(x) = A/A(V)(R = 1) - a(x)
        b = ccm89(x, 1.0) - a
        u = np.sum(w * b * (y - a)) / np.sum(w * b * b)
        R = 1 / np.clip(u, 1 / F.RV_HI, 1 / F.RV_LO)
        wk = np.ones(m.sum()) if s["unc"] is None else 1 / s["unc"][m] ** 2
        Rk = np.clip(np.sum(wk * (a - 1) * (k - b)) / np.sum(wk * (a - 1) ** 2), F.RV_LO, F.RV_HI)
        d.update(rv_fit=float(R), dev=float(R / s["rv_pub"] - 1), rv_fit_k=float(Rk), dev_k=float(Rk / s["rv_pub"] - 1))
        rows.append(d)
    return rows


def permutation(fam, real_dR, real_dR_k):
    recs = []
    for r in range(CFG["resampling"]["n_permutation"]):
        try:
            recs.append(adopt.load("main", fam, "perm", CFG["resampling"]["de_seed_per_replicate"], rep=r))
        except FileNotFoundError:
            return None
    d = np.array([r["dR"] for r in recs])
    dk = np.array([r["dR_k"] for r in recs])
    N = len(d)
    return dict(n=N, n_not_converged=int(sum(not r["success"] for r in recs)),
                n_coef_at_bound=int(sum(bool(r["coef_at_bound"]) for r in recs)),
                dR=dict(median=float(np.median(d)), p16=float(np.percentile(d, 16)), p84=float(np.percentile(d, 84)),
                        min=float(d.min()), p_value=float((1 + np.sum(d <= real_dR)) / (N + 1))),
                dR_k=dict(median=float(np.median(dk)), p16=float(np.percentile(dk, 16)), p84=float(np.percentile(dk, 84)),
                          min=float(dk.min()), p_value=float((1 + np.sum(dk <= real_dR_k)) / (N + 1))),
                values=d, values_k=dk)


def run():
    out = dict(provenance=provenance(), families={})
    for fam in ("SMC", "LMC", "LMC2"):
        rec = adopt.adopted(fam)
        S = F.sightlines(fam)
        nul = null_fits(S)
        ccm = ccm_rows(S)
        stat = "chi2" if fam == "SMC" else "rms"
        ours = [adopt.sightline_stats(s, rec["p"], fam, s["rv_pub"]) for s in S]
        perm = permutation(fam, rec["dR"], rec["dR_k"])
        med = lambda rows, k: float(np.median([abs(r[k]) for r in rows]))
        summary = {
            "this_work": dict(dR=rec["dR"], dR_k=rec["dR_k"], stat=float(np.median([o[stat] for o in ours]))),
            "null": dict(dR=med(nul, "dev"), dR_k=med(nul, "dev_k"), stat=None),
            "ccm_mw": dict(dR=med(ccm, "dev"), dR_k=med(ccm, "dev_k"), stat=float(np.median([c[stat] for c in ccm]))),
            "permutation_median": (dict(dR=perm["dR"]["median"], dR_k=perm["dR_k"]["median"], stat=None) if perm else None),
        }
        out["families"][fam] = dict(stat_name=stat, null=nul, ccm=ccm, ours_at_rphot=ours, permutation=perm, summary=summary)
        print(fam, json.dumps({k: (None if v is None else {a: (None if b is None else round(b, 4)) for a, b in v.items()})
                               for k, v in summary.items()}))
    write_json(OUT / "t5_null.json", out)


if __name__ == "__main__":
    run()
