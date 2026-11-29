"""T4: R(V) fits in observed (reddening) space, k = E(x-V)/E(B-V), with the adopted coefficients.
(a) UV 3.3 < x <= 8, (b) optical + NIR x <= 3.3, (c) all x <= 8; A/A(V) UV for comparison.
T4.4 (P8): SMC R_phot Monte Carlo. Output: out/t4_kspace.json."""
from __future__ import annotations

import numpy as np

import adopt
import fitlib as F
from lib import CFG, OUT, provenance, write_json

XM = CFG["gate1"]["C11_x_max"]
RANGES = {"uv": dict(x_lo=F.X_MIN, x_max=XM), "optnir": dict(x_lo=0.0, x_max=F.OPT_BREAK),
          "all": dict(x_lo=0.0, x_max=XM)}


def fits(S, p, fam):
    rows = {s["name"]: dict(name=s["name"], rv_pub=s["rv_pub"], rv_err=s["rv_err"]) for s in S}
    for space in ("k", "axav"):
        for rng, kw in RANGES.items():
            if space == "axav" and rng != "uv":
                continue      # A/A(V) optical "recovery" is circular by construction (plan B5); not reported
            P = F.Pack(S, kw["x_max"], space, x_lo=kw["x_lo"])
            R, sig, hit, q = P.fit_err(p, fam)
            for n, r, sg, h, qq, nn in zip(P.names, R, sig, hit, q, np.diff(np.r_[P.starts, len(P.x)])):
                d = rows[n]
                d[f"{space}_{rng}"] = dict(rv_fit=float(r), sig=float(sg), hit=bool(h), n=int(nn),
                                           dev=float(r / d["rv_pub"] - 1), z=float((r - d["rv_pub"]) / d["rv_err"]),
                                           **({"chi2": float(qq)} if P.weighted else {"rms": float(qq)}))
    rows = list(rows.values())
    summ = {}
    for key in [k for k in rows[0] if k.startswith(("k_", "axav_"))]:
        summ[key] = dict(dR=float(np.median([abs(r[key]["dev"]) for r in rows])),
                         median_abs_z=float(np.median([abs(r[key]["z"]) for r in rows])),
                         n_hits=int(sum(r[key]["hit"] for r in rows)),
                         hits=[r["name"] for r in rows if r[key]["hit"]])
    return rows, summ


def rphot_mc(S, p):
    """P8: R_phot ~ N(R, sigma) truncated to [1, 8] per sightline, independently per draw; A/A(V) re-derived from k;
    coefficients fixed (adopted); R refitted (A/A(V), UV); dR against the drawn R_phot. k-space R does not depend on
    R_phot, so its dR changes only through the reference value."""
    c = CFG["rphot_mc"]
    rng = np.random.default_rng(c["rng_seed"])
    lo, hi = c["truncate"]
    Pk = F.Pack(S, XM, "k")
    Rk, _ = Pk.fit(p, "SMC")
    dr, drk, nhit = [], [], 0
    for _ in range(c["n_draws"]):
        Rd = []
        for s in S:
            while True:
                v = rng.normal(s["rv_pub"], s["rv_err"])
                if lo <= v <= hi:
                    break
            Rd.append(v)
        Rd = np.array(Rd)
        P = F.Pack([F.rederive(s, r) for s, r in zip(S, Rd)], XM, "axav")
        R, hit = P.fit(p, "SMC")
        nhit += int(hit.sum())
        dr.append(np.median(np.abs(R / Rd - 1)))
        drk.append(np.median(np.abs(Rk / Rd - 1)))
    pc = lambda v: dict(median=float(np.median(v)), p16=float(np.percentile(v, 16)), p84=float(np.percentile(v, 84)))
    return dict(settings=c, dR_axav=pc(dr), dR_k=pc(drk), n_rv_bound_hits=nhit)


def run():
    out = dict(provenance=provenance(), families={})
    for fam in ("SMC", "LMC", "LMC2"):
        rec = adopt.adopted(fam)
        p = rec["p"]
        S = F.sightlines(fam)
        rows, summ = fits(S, p, fam)
        out["families"][fam] = dict(seed=rec["seed"], per_sightline=rows, summary=summ,
                                    k_source=("G24 FITS EXT (E(x-V)/E(B-V))" if fam == "SMC" else
                                              "digitised G03 E(x-V)/E(B-V), recovered exactly as R_phot (A/A(V) - 1)"))
        if fam == "SMC":
            out["families"][fam]["rphot_mc"] = rphot_mc(S, p)
        print(fam, {k: f"{100 * v['dR']:.1f}% |z|={v['median_abs_z']:.2f} hits={v['n_hits']}" for k, v in summ.items()})
    write_json(OUT / "t4_kspace.json", out)


if __name__ == "__main__":
    run()
