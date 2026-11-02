"""check_nov task 6 (optional): zero-information injection test for the SMC (exploration only).

Synthetic sightline i (i = 1..15) sits on real sightline i's UV grid (3.3 < x <= 8) with its UNC:
    k_i(x) = A_i <k>(x) + N(0, UNC_i(x)),
<k> = unweighted mean of the 15 calibrating curves (linear interpolation, covered x only; t5_null.kbar_on),
A_i ~ N(mean, sd) of the real UV amplitudes A_j = sum(w k_j <k>) / sum(w <k>^2), w = 1/UNC_j^2,
R_i = the real R_phot values in a random order (with their sigma). The UV shape carries no R(V) information by construction.
A/A(V) = k/R_i + 1, err = UNC/R_i, and the 30 % cut, as the calibration data rules.
Then t3_fit.run_job, unchanged, for step 1 and step 2 with seeds 1-5 (P2-P5) and P4 adoption, as an in-memory variant
(guide exercise 5). The only wrapper: fitlib.sightlines is replaced in this process by a function returning the synthetic set
(fitlib itself is not edited). Runs land in revision/runs/exploration_injection/SMC/ (as asked).
Output: check_nov/task6_injection.json, check_nov/task6_synthetic.npz."""
from __future__ import annotations

import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))          # revision/

import adopt                                      # noqa: E402
import fitlib as F                                # noqa: E402
import t3_fit                                     # noqa: E402
import t5_null as N                               # noqa: E402
from lib import CFG, provenance, write_json       # noqa: E402

C = yaml.safe_load((HERE / "config_check_nov.yaml").read_text())["injection"]
FAM, VAR = C["family"], C["variant"]
X0, X1 = C["x_range"]
REAL_SIGHTLINES = F.sightlines                    # the original function, kept for building the synthetic set


def build():
    S = REAL_SIGHTLINES(FAM)
    rng = np.random.default_rng(C["rng_seed"])
    grid, kb, amp = [], [], []
    for s in S:
        m = (s["x"] > X0) & (s["x"] <= X1)
        k_mean, n = N.kbar_on(s["x"][m], S)
        if np.any(n == 0):
            raise SystemExit(f"{s['name']}: <k> undefined at some x; not filled in")
        w = 1 / s["unc"][m] ** 2
        amp.append(float(np.sum(w * s["k"][m] * k_mean) / np.sum(w * k_mean ** 2)))
        grid.append(m)
        kb.append(k_mean)
    amp = np.array(amp)
    mu, sd = float(amp.mean()), float(amp.std(ddof=1))
    if C["amplitude_draw"] != "normal":
        raise SystemExit("only amplitude_draw: normal is implemented")
    A = rng.normal(mu, sd, len(S))
    if np.any(A <= 0):
        raise SystemExit(f"non-positive amplitude drawn: {A}; stop (no redraw)")
    noise = [rng.normal(0.0, s["unc"][m]) for s, m in zip(S, grid)]
    perm = rng.permutation(len(S))
    syn, n_cut = [], 0
    for i, (s, m) in enumerate(zip(S, grid)):
        R, sR = S[perm[i]]["rv_pub"], S[perm[i]]["rv_err"]
        k = A[i] * kb[i] + noise[i]
        unc = s["unc"][m]
        y, e = k / R + 1.0, unc / R
        keep = np.abs(e / y) <= CFG["data"]["smc_quality_cut"]
        n_cut += int((~keep).sum())
        syn.append(dict(name=f"syn{i:02d}", x=s["x"][m][keep], y=y[keep], e=e[keep], k=k[keep], unc=unc[keep],
                        band=np.array([None] * keep.sum()), rv_pub=float(R), rv_err=float(sR), n_cut=int((~keep).sum()),
                        grid_from=s["name"], amplitude=float(A[i])))
    meta = dict(real_amplitudes=dict(zip([s["name"] for s in S], amp)), amp_mean=mu, amp_sd=sd, drawn_amplitudes=A,
                rphot_order=perm, rphot_assigned=[t["rv_pub"] for t in syn], n_cut_30pc=n_cut,
                corr_amplitude_vs_R=float(np.corrcoef(A, [t["rv_pub"] for t in syn])[0, 1]))
    return syn, meta


SYN, META = build()


def patched_sightlines(family, names=None):
    if family != FAM or names is not None:
        raise RuntimeError("injection wrapper: only the SMC calibrating set is available in this process")
    return [dict(s) for s in SYN]


F.sightlines = patched_sightlines                 # in this process only; fitlib.py is not edited
CFG["variants"][VAR] = {"families": [FAM]}        # in memory only (guide exercise 5)


def main():
    np.savez(HERE / "task6_synthetic.npz", **{f"{s['name']}_{q}": s[q] for s in SYN for q in ("x", "k", "unc", "y", "e")})
    seeds = CFG["optimiser"]["seeds"]
    for stage in ("step1", "step2"):
        with Pool(C["procs"]) as pool:
            for msg in pool.imap_unordered(t3_fit.run_job, [dict(family=FAM, variant=VAR, stage=stage, seed=s) for s in seeds]):
                print(msg, flush=True)
    ad = adopt.adopted(FAM, VAR)
    s2 = adopt.step2(FAM, VAR)
    nul = N.null_fits(SYN)
    med = lambda k: float(np.median([abs(r[k]) for r in nul]))
    real = adopt.adopted(FAM, "main")
    out = dict(provenance=provenance(), settings=C, synthetic=META,
               adopted=dict(seed=ad["seed"], dR=ad["dR"], dR_k=ad["dR_k"], chi2=ad["chi2"], chi2_min=ad["chi2_min"],
                            success=ad["success"], coef_at_bound=ad["coef_at_bound"], rv_bound_hits=ad["rv_bound_hits"],
                            flags=adopt.flags(ad), per_sightline=ad["per_sightline"], coefficients=ad["coefficients"]),
               seeds=[dict(seed=r["seed"], dR=r["dR"], dR_k=r["dR_k"], chi2=r["chi2"], success=r["success"],
                           flags=adopt.flags(r)) for r in s2],
               null_on_synthetic=dict(dR=med("dev"), dR_k=med("dev_k")),
               real=dict(dR=real["dR"], dR_k=real["dR_k"], seed=real["seed"]))
    write_json(HERE / "task6_injection.json", out)
    print(json.dumps(dict(adopted_seed=ad["seed"], dR=100 * ad["dR"], dR_k=100 * ad["dR_k"],
                          seed_range_dR=[100 * min(r["dR"] for r in s2), 100 * max(r["dR"] for r in s2)],
                          flags=adopt.flags(ad), null_synth=[100 * med("dev"), 100 * med("dev_k")],
                          real=[100 * real["dR"], 100 * real["dR_k"]], amp=[META["amp_mean"], META["amp_sd"]],
                          corr_A_R=META["corr_amplitude_vs_R"], n_cut=META["n_cut_30pc"]), indent=None))


if __name__ == "__main__":
    main()
