"""C13: zero-information injection distribution (Appendix A). DECISIONS 2026-11-02; settings in config c13_injection.

Generator (= exploration/check_nov/task6_injection.py, one set per generator seed g):
    synthetic sightline i sits on real sightline i's UV grid (3.3 < x <= 8) with its UNC,
    k_i(x) = A_i <k>(x) + N(0, UNC_i(x)),
    <k> = unweighted mean of the 15 calibrating curves (t5_null.kbar_on), A_i ~ N(mean, sd) of the real UV amplitudes
    A_j = sum(w k_j <k>) / sum(w <k>^2) (w = 1/UNC_j^2, sd with ddof = 1), and R_i = the real R_phot (with sigma) in a random
    order. A/A(V) = k/R_i + 1, err = UNC/R_i, then the 30 % cut (calibration data rules). Draws from default_rng(g) in the
    order: amplitudes, noise sightline by sightline, permutation. The UV shape carries no R(V) information by construction.
Runs: `t3_fit.py --phase inject` (variant 'injection', stage 'inj', rep = g, DE seeds 1-5; step 1 reused from main).
Summary (`python t5_injection.py`, make_all stage t5inj): P4 per set, md5 of each record's synthetic arrays checked against
the generator, distribution of Delta_R. Output: out/t5_injection.json."""
from __future__ import annotations

import hashlib
import json

import numpy as np

import adopt
import fitlib as F
from lib import CFG, OUT, provenance, write_json

C = CFG["c13_injection"]
FAM = C["family"]
VAR = next(v for v, c in CFG["variants"].items() if c.get("kind") == "injection")
X0, X1 = C["x_range"]
_REAL = {}


def gen_seeds():
    lo, hi = C["generator_seeds"]
    return list(range(lo, hi + 1))


def _real():
    """The real calibrating set, its UV grids, <k> on each grid and the real UV amplitudes (computed once per process)."""
    if not _REAL:
        from t5_null import kbar_on
        S = F.sightlines(FAM)
        grid, kb, amp, bad = [], [], [], []
        for s in S:
            m = (s["x"] > X0) & (s["x"] <= X1)
            k_mean, n = kbar_on(s["x"][m], S)
            if np.any(n == 0):
                bad.append(s["name"])
            w = 1 / s["unc"][m] ** 2
            amp.append(float(np.sum(w * s["k"][m] * k_mean) / np.sum(w * k_mean ** 2)))
            grid.append(m)
            kb.append(k_mean)
        _REAL.update(S=S, grid=grid, kb=kb, amp=np.array(amp), undefined_kbar=bad)
    return _REAL


def md5_of(syn):
    h = hashlib.md5()
    for s in syn:
        for q in ("x", "k", "unc", "y", "e"):
            h.update(np.ascontiguousarray(s[q], dtype=np.float64).tobytes())
        h.update(np.float64(s["rv_pub"]).tobytes())
    return h.hexdigest()


def synthetic_set(g):
    """-> (list of synthetic sightlines or None, metadata). None = generator failure (recorded, no redraw)."""
    r = _real()
    S, grid, kb, amp = r["S"], r["grid"], r["kb"], r["amp"]
    mu, sd = float(amp.mean()), float(amp.std(ddof=1))
    meta = dict(generator_seed=g, amp_mean=mu, amp_sd=sd, real_amplitudes=dict(zip([s["name"] for s in S], amp)))
    if C["amplitude_draw"] != "normal":
        raise SystemExit("c13_injection.amplitude_draw: only 'normal' is implemented")
    if r["undefined_kbar"]:
        return None, dict(meta, failure=f"<k> undefined on the grid of {r['undefined_kbar']}")
    rng = np.random.default_rng(g)
    A = rng.normal(mu, sd, len(S))
    noise = [rng.normal(0.0, s["unc"][m]) for s, m in zip(S, grid)]
    perm = rng.permutation(len(S))
    meta.update(drawn_amplitudes=A, permutation=perm)
    if np.any(A <= 0):
        return None, dict(meta, failure=f"non-positive amplitude drawn: {A.min():.3f}")
    syn, n_cut = [], 0
    for i, (s, m) in enumerate(zip(S, grid)):
        R, sR = S[perm[i]]["rv_pub"], S[perm[i]]["rv_err"]
        k = A[i] * kb[i] + noise[i]
        unc = s["unc"][m]
        y, e = k / R + 1.0, unc / R
        keep = np.abs(e / y) <= CFG["data"]["smc_quality_cut"]
        n_cut += int((~keep).sum())
        syn.append(dict(name=f"syn{i:02d}", x=s["x"][m][keep], y=y[keep], e=e[keep], k=k[keep], unc=unc[keep],
                        band=np.array([None] * int(keep.sum())), rv_pub=float(R), rv_err=float(sR), n_cut=int((~keep).sum()),
                        grid_from=s["name"], amplitude=float(A[i])))
    meta.update(rv_assigned=[t["rv_pub"] for t in syn], grid_from=[t["grid_from"] for t in syn], n_cut_30pc=n_cut,
                corr_amplitude_vs_R=float(np.corrcoef(A, [t["rv_pub"] for t in syn])[0, 1]), md5=md5_of(syn))
    return syn, meta


def run():
    t3 = json.loads((OUT / "t3_summary.json").read_text())["variants"]["main"][FAM]
    real_dR, real_dR_k = t3["dR"], t3["dR_k"]
    seeds = CFG["optimiser"]["seeds"]
    sets, missing, failed = [], [], []
    for g in gen_seeds():
        try:
            recs = [adopt.load(VAR, FAM, "inj", s, rep=g) for s in seeds]
        except FileNotFoundError as e:
            missing.append(dict(generator_seed=g, file=str(e)))
            continue
        if any(r.get("status") == "failed_generator" for r in recs):
            failed.append(dict(generator_seed=g, reason=recs[0]["synthetic"].get("failure")))
            continue
        syn, meta = synthetic_set(g)
        md5_ok = syn is not None and all(r["synthetic"]["md5"] == meta["md5"] for r in recs)
        ad = adopt.choose(recs)
        fl = adopt.flags(ad)
        hits_k = [p["name"] for p in ad["per_sightline"] if p["hit_k"]]
        sets.append(dict(generator_seed=g, adopted_seed=ad["seed"], dR=ad["dR"], dR_k=ad["dR_k"], chi2=ad["chi2"],
                         chi2_cap=ad["chi2_cap"], flags=fl, rv_bound_hits_k=hits_k, md5_ok=md5_ok,
                         seed_dR=[r["dR"] for r in recs], seed_dR_k=[r["dR_k"] for r in recs],
                         n_seeds_not_converged=int(sum(not r["success"] for r in recs)),
                         n_within_ten_axav=int(sum(abs(p["rv_fit"] / p["rv_pub"] - 1) <= 0.10 for p in ad["per_sightline"])),
                         n_within_ten_k=int(sum(abs(p["rv_fit_k"] / p["rv_pub"] - 1) <= 0.10 for p in ad["per_sightline"])),
                         corr_amplitude_vs_R=meta["corr_amplitude_vs_R"], n_cut_30pc=meta["n_cut_30pc"]))
    if missing or not sets:
        raise SystemExit(f"C13: {len(missing)} sets have missing runs ({len(sets)} complete); run t3_fit.py --phase inject first")
    pct = C["percentiles"]

    def dist(v):
        v = np.asarray(v, float)
        return dict(n=int(len(v)), median=float(np.median(v)), p16=float(np.percentile(v, pct[0])),
                    p84=float(np.percentile(v, pct[1])), min=float(v.min()), max=float(v.max()))

    d = np.array([s["dR"] for s in sets])
    dk = np.array([s["dR_k"] for s in sets])
    clean = [s for s in sets if not s["flags"] and not s["rv_bound_hits_k"]]
    out = dict(provenance=provenance(), settings=C, variant=VAR, n_sets=len(sets), missing=missing, failed=failed,
               n_md5_mismatch=int(sum(not s["md5_ok"] for s in sets)),
               real=dict(dR=real_dR, dR_k=real_dR_k),
               dR=dist(d), dR_k=dist(dk),
               n_le_real=int(np.sum(d <= real_dR)), frac_le_real=float(np.mean(d <= real_dR)),
               n_le_real_k=int(np.sum(dk <= real_dR_k)), frac_le_real_k=float(np.mean(dk <= real_dR_k)),
               flags=dict(n_sets_flagged=int(sum(bool(s["flags"]) for s in sets)),
                          n_not_converged=int(sum(any(f == "not converged" for f in s["flags"]) for s in sets)),
                          n_coef_at_bound=int(sum(any(f.startswith("coef at bound") for f in s["flags"]) for s in sets)),
                          n_rv_hit_axav=int(sum(any(f.startswith("R(V) bound") for f in s["flags"]) for s in sets)),
                          n_rv_hit_k=int(sum(bool(s["rv_bound_hits_k"]) for s in sets)),
                          n_seed_runs_not_converged=int(sum(s["n_seeds_not_converged"] for s in sets))),
               sensitivity_unflagged=(dict(n=len(clean), dR=dist([s["dR"] for s in clean]),
                                           dR_k=dist([s["dR_k"] for s in clean]),
                                           frac_le_real=float(np.mean([s["dR"] <= real_dR for s in clean])))
                                      if clean else None),
               within_ten=dict(axav=dist([s["n_within_ten_axav"] for s in sets]), k=dist([s["n_within_ten_k"] for s in sets])),
               sets=sets)
    write_json(OUT / "t5_injection.json", out)
    print(f"C13 injection: {len(sets)} sets ({len(missing)} missing, {len(failed)} failed, md5 mismatch {out['n_md5_mismatch']}); "
          f"dR {100 * out['dR']['median']:.2f} [{100 * out['dR']['p16']:.2f}, {100 * out['dR']['p84']:.2f}] %; "
          f"dR_k {100 * out['dR_k']['median']:.1f} [{100 * out['dR_k']['p16']:.1f}, {100 * out['dR_k']['p84']:.1f}] %; "
          f"frac dR <= real ({100 * real_dR:.3f} %): {out['frac_le_real']:.2f}; flags {out['flags']}")


if __name__ == "__main__":
    run()
