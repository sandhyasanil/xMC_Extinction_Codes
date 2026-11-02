"""T3 / T6 / T3.8 / T5.2 runs: one scripted, seeded procedure for all families (P2-P6, Gate 1 decisions).

    python t3_fit.py --phase step1            # step 1, every family x variant, seeds 1-5
    python t3_fit.py --phase step2            # step 2 + leave-one-out (needs step 1)
    python t3_fit.py --phase resample         # bootstrap (T3.8) + permutation (T5.2), adopted variant only (needs step 2)
    python t3_fit.py --phase inject           # C13 injection sets (variant 'injection'; needs main step 1)
    python t3_fit.py --phase all

Stages:
  step1 : minimise chi2_avg (UV, 3.3 < x <= x_max, nominal R(V)) s.t. bump >= 0
  step2 : minimise dR (median |R_fit/R_phot - 1|, A/A(V), UV) s.t. chi2_avg <= 1.05 chi2_min and bump >= 0
  loo   : step 2 without one sightline (seeds 1-5; adopted per P4 in the summary)
  boot  : step 2 on a bootstrap resample of sightlines (seed 1; rng 2026)
  perm  : step 2 with R_phot permuted and A/A(V) re-derived from k (seed 1; rng 2026; DECISIONS 2026-10-30)
  inj   : step 2 on a synthetic zero-information SMC set (C13; variant 'injection', rep = generator seed, DE seeds 1-5;
          step 1 reused from the variant named in step1_from; generator in t5_injection.py)
One JSON per run in runs/<variant>/<family>/. An existing finished record is not rerun (resume); delete it to rerun.
"""
from __future__ import annotations

import argparse
import json
import time
from multiprocessing import Pool

import numpy as np
from scipy.optimize import NonlinearConstraint, differential_evolution

import fitlib as F
from lib import CFG, REV, provenance, write_json

RUNS = REV / "runs"
OPT = CFG["optimiser"]
RS = CFG["resampling"]
SETTINGS = dict(strategy=OPT["strategy"], init=OPT["init"], popsize=OPT["popsize"], mutation=tuple(OPT["mutation"]),
                recombination=OPT["recombination"], tol=OPT["tol"], atol=OPT["atol"], maxiter=OPT["maxiter"],
                polish=OPT["polish"], workers=OPT["workers"], updating=OPT["updating"])


def name_of(j):
    n = f"{j['family']}_{j['stage']}_seed{j['seed']}"
    if j.get("leave"):
        n += "_leave_" + j["leave"].replace(" ", "_")
    if j.get("rep") is not None:
        n += f"_rep{j['rep']:03d}"
    return n


def path_of(j):
    return RUNS / j["variant"] / j["family"] / f"{name_of(j)}.json"


def chi2_min(family, variant):
    src = CFG["variants"][variant].get("step1_from", variant)      # C13: the injection variant reuses main's step 1
    recs = []
    for s in OPT["seeds"]:
        f = RUNS / src / family / f"{family}_step1_seed{s}.json"
        if not f.exists():
            raise SystemExit(f"step 1 missing: {f}")
        recs.append(json.loads(f.read_text()))
    best = min(recs, key=lambda r: r["chi2"])
    return best["chi2"], best["seed"], [r["chi2"] for r in recs], [r["success"] for r in recs]


def replicate(family, kind, rep, n):
    """Replicate rep of the bootstrap (indices with replacement) or permutation. Independent stream per
    family and kind, so results do not depend on run order."""
    tag = {"boot": 1, "perm": 2}[kind] * 10 + {"SMC": 1, "LMC": 2, "LMC2": 3}[family]
    rng = np.random.default_rng([RS["rng_seed"], tag])
    for _ in range(rep + 1):
        r = rng.integers(0, n, n) if kind == "boot" else rng.permutation(n)
    return r


def run_job(j):
    out = path_of(j)
    if out.exists() and json.loads(out.read_text()).get("status") in ("done", "failed_generator"):
        return f"skip {out.name}"
    t0 = time.time()
    fam, var = j["family"], j["variant"]
    vc = F.variant_cfg(var, fam)
    avg = F.average(fam, var)
    to_p = lambda q: F.full_p(q, fam, var)
    cons = [NonlinearConstraint(lambda q: F.bump_amplitudes(to_p(q), fam), 0.0, np.inf)]
    rec = dict(family=fam, variant=var, stage=j["stage"], seed=j["seed"], leave=j.get("leave"), rep=j.get("rep"),
               x_max=vc["x_max"], fixed=vc["fixed"], avg_weight=vc["avg_weight"], pnames=F.PNAMES[fam],
               free=F.free_names(fam, var), coef_bounds=F.bounds(fam, var), rv_bounds=[F.RV_LO, F.RV_HI],
               optimiser="scipy.optimize.differential_evolution", optimiser_settings=SETTINGS,
               bump_rv_range=CFG["families"][fam]["rv_range"], provenance=provenance())
    if j["stage"] == "step1":
        obj = lambda q: F.chi2avg(avg, to_p(q), fam)
    else:
        S = F.sightlines(fam)
        if j["stage"] == "loo":
            held = [s for s in S if s["name"] == j["leave"]]
            if len(held) != 1:
                raise SystemExit(f"{j['leave']} not a {fam} calibrating sightline")
            S = [s for s in S if s["name"] != j["leave"]]
        elif j["stage"] == "boot":
            idx = replicate(fam, "boot", j["rep"], len(S))
            S = [S[i] for i in idx]
            rec["indices"] = idx
        elif j["stage"] == "perm":
            perm = replicate(fam, "perm", j["rep"], len(S))
            rvs = [s["rv_pub"] for s in S]
            S = [F.rederive(s, rvs[perm[i]]) for i, s in enumerate(S)]
            rec["permutation"] = perm
        elif j["stage"] == "inj":
            import t5_injection as INJ
            S, meta = INJ.synthetic_set(j["rep"])
            rec["synthetic"] = meta
            if S is None:                     # generator failure (C13): recorded, no redraw
                rec.update(status="failed_generator", success=False, FLAG=meta["failure"], runtime_s=time.time() - t0)
                write_json(out, rec)
                return f"{out.parent.parent.name}/{out.name}: GENERATOR FAILED ({meta['failure']})"
        c2min, c2seed, c2seeds, c2ok = chi2_min(fam, var)
        cap = OPT["chi2_tolerance"] * c2min
        rec.update(chi2_min=c2min, chi2_min_seed=c2seed, chi2_step1_seeds=c2seeds, step1_success=c2ok, chi2_cap=cap,
                   chi2_min_from=CFG["variants"][var].get("step1_from", var))
        cons.append(NonlinearConstraint(lambda q: F.chi2avg(avg, to_p(q), fam), -np.inf, cap))
        P = F.Pack(S, vc["x_max"], "axav")
        obj = lambda q: P.dR(to_p(q), fam)
    res = differential_evolution(obj, F.bounds(fam, var), constraints=tuple(cons), seed=j["seed"], **SETTINGS)
    p = to_p(res.x)
    a, b, g = F.table1_row(p, fam)
    rec.update(status="done", success=bool(res.success), message=str(res.message), nit=int(res.nit),
               nfev=int(res.nfev), p=p, coefficients=dict(zip(F.PNAMES[fam], p)), table1=dict(a=a, b=b, gamma=g),
               objective=float(res.fun), chi2=F.chi2avg(avg, p, fam), bump_amplitudes=F.bump_amplitudes(p, fam),
               bump_ok=bool(np.all(F.bump_amplitudes(p, fam) >= -1e-12)), coef_at_bound=F.coef_bound_hits(p, fam, var))
    if j["stage"] != "step1":
        Pk = F.Pack(S, vc["x_max"], "k")
        R, hit = P.fit(p, fam)
        Rk, hitk = Pk.fit(p, fam)
        rec.update(chi2_ok=bool(rec["chi2"] <= cap * (1 + 1e-9)), dR=P.dR(p, fam), dR_k=Pk.dR(p, fam),
                   n_sightlines=len(S), per_sightline=[dict(name=n, rv_pub=r0, rv_fit=r, rv_fit_k=rk, hit=bool(h), hit_k=bool(hk))
                                                       for n, r0, r, rk, h, hk in zip(P.names, P.rv, R, Rk, hit, hitk)],
                   rv_bound_hits=[n for n, h in zip(P.names, hit) if h])
        if j["stage"] == "loo":
            H = F.Pack(held, vc["x_max"], "axav")
            Hk = F.Pack(held, vc["x_max"], "k")
            rh, hh = H.fit(p, fam)
            rk, hk = Hk.fit(p, fam)
            rec["held_out"] = dict(name=j["leave"], rv_pub=float(H.rv[0]), rv_fit=float(rh[0]), rv_fit_k=float(rk[0]),
                                   dev=float(rh[0] / H.rv[0] - 1), dev_k=float(rk[0] / H.rv[0] - 1),
                                   hit=bool(hh[0]), hit_k=bool(hk[0]))
    if not res.success:
        rec["FLAG"] = "not converged at maxiter"
    rec["runtime_s"] = time.time() - t0
    write_json(out, rec)
    return f"{out.parent.parent.name}/{out.name}: obj={res.fun:.5g} chi2={rec['chi2']:.4f} nit={res.nit} ok={res.success} " \
           f"bound={rec['coef_at_bound']} t={rec['runtime_s']:.0f}s"


def jobs(phase):
    J = []
    for var, vc in CFG["variants"].items():
        if vc.get("kind") == "injection":     # C13: only the inject phase, never step 1 / step 2 on the real data
            if phase == "inject":
                import t5_injection as INJ
                J += [dict(family=fam, variant=var, stage="inj", seed=s, rep=g)
                      for fam in vc["families"] for g in INJ.gen_seeds() for s in OPT["seeds"]]
            continue
        for fam in vc["families"]:
            base = dict(family=fam, variant=var)
            if phase == "step1":
                J += [dict(base, stage="step1", seed=s) for s in OPT["seeds"]]
            elif phase == "step2":
                J += [dict(base, stage="step2", seed=s) for s in OPT["seeds"]]
                if var == "main":
                    for s in F.sightlines(fam):
                        J += [dict(base, stage="loo", seed=sd, leave=s["name"]) for sd in OPT["seeds"]]
            elif phase == "resample" and var == "main":
                J += [dict(base, stage=k, seed=RS["de_seed_per_replicate"], rep=r)
                      for k, n in (("boot", RS["n_bootstrap"]), ("perm", RS["n_permutation"])) for r in range(n)]
    # SMC first (slowest)
    return sorted(J, key=lambda j: j["family"] != "SMC")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["step1", "step2", "resample", "inject", "all"], required=True)
    ap.add_argument("--procs", type=int, default=16)
    a = ap.parse_args()
    for ph in (["step1", "step2", "resample", "inject"] if a.phase == "all" else [a.phase]):
        J = jobs(ph)
        print(f"=== {ph}: {len(J)} runs on {a.procs} processes", flush=True)
        with Pool(a.procs) as pool:
            for msg in pool.imap_unordered(run_job, J):
                print(msg, flush=True)


if __name__ == "__main__":
    main()
