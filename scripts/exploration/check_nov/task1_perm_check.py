"""check_nov task 1: verify, record by record, what the perm stage of t3_fit.py did (read-only).

For every stored permutation run (runs/main/<fam>/<fam>_perm_seed1_repNNN.json, 200 per family):
 (a) the stored permutation equals t3_fit.replicate(fam, "perm", rep, n), and per_sightline rv_pub = R_phot[perm[i]];
 (b) the stored dR / dR_k are reproduced from the stored coefficients only when A/A(V) is rebuilt as k/R_perm + 1
     (fitlib.rederive); the re-pairing-only alternative (A/A(V) left at k/R_phot + 1) is computed for contrast;
 (c) chi2_min equals the step-1 minimum of runs/main (unchanged), chi2_cap = 1.05 chi2_min, and the stored chi2 is
     reproduced on the unchanged average;
 (d) dR is the median |R_fit/R_perm - 1| (against R_perm, not R_phot).
Output: check_nov/task1_perm_check.json and a summary on stdout. Writes nothing else."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))          # revision/

import adopt                                      # noqa: E402
import fitlib as F                                # noqa: E402
import t3_fit                                     # noqa: E402
from lib import CFG, write_json                   # noqa: E402

XM = CFG["gate1"]["C11_x_max"]


def main():
    out = {}
    for fam in ("SMC", "LMC", "LMC2"):
        S = F.sightlines(fam)
        n = len(S)
        rphot = np.array([s["rv_pub"] for s in S])
        avg = F.average(fam, "main")
        s1 = adopt.step1(fam, "main")
        c2min = min(r["chi2"] for r in s1)
        worst = dict(perm_mismatch=0, rv_pub_maxdiff=0.0, dR_maxdiff=0.0, dRk_maxdiff=0.0, chi2min_maxdiff=0.0,
                     cap_maxdiff=0.0, chi2_maxdiff=0.0, dR_vs_rphot_maxdiff=0.0)
        rows = []
        for rep in range(CFG["resampling"]["n_permutation"]):
            r = adopt.load("main", fam, "perm", CFG["resampling"]["de_seed_per_replicate"], rep=rep)
            perm = t3_fit.replicate(fam, "perm", rep, n)
            worst["perm_mismatch"] += int(not np.array_equal(perm, np.array(r["permutation"])))
            Rperm = rphot[perm]
            names = [d["name"] for d in r["per_sightline"]]
            assert names == [s["name"] for s in S]
            worst["rv_pub_maxdiff"] = max(worst["rv_pub_maxdiff"],
                                          float(np.max(np.abs(np.array([d["rv_pub"] for d in r["per_sightline"]]) - Rperm))))
            # (b) rebuilt as in t3_fit (fitlib.rederive) vs re-paired only
            Sp = [F.rederive(s, R) for s, R in zip(S, Rperm)]
            Sr = [dict(s, rv_pub=R) for s, R in zip(S, Rperm)]            # y = k/R_phot + 1 kept; label swapped
            p = r["p"]
            P, Pk, Pr = F.Pack(Sp, XM, "axav"), F.Pack(Sp, XM, "k"), F.Pack(Sr, XM, "axav")
            dR, dRk, dR_repair = P.dR(p, fam), Pk.dR(p, fam), Pr.dR(p, fam)
            Rfit, _ = P.fit(p, fam)
            dR_vs_rphot = float(np.median(np.abs(Rfit / rphot - 1)))       # (d) the alternative target, for contrast
            worst["dR_maxdiff"] = max(worst["dR_maxdiff"], abs(dR - r["dR"]))
            worst["dRk_maxdiff"] = max(worst["dRk_maxdiff"], abs(dRk - r["dR_k"]))
            worst["dR_vs_rphot_maxdiff"] = max(worst["dR_vs_rphot_maxdiff"], abs(dR_vs_rphot - r["dR"]))
            # (c) step 1 unchanged
            worst["chi2min_maxdiff"] = max(worst["chi2min_maxdiff"], abs(r["chi2_min"] - c2min))
            worst["cap_maxdiff"] = max(worst["cap_maxdiff"], abs(r["chi2_cap"] - CFG["optimiser"]["chi2_tolerance"] * c2min))
            worst["chi2_maxdiff"] = max(worst["chi2_maxdiff"], abs(F.chi2avg(avg, p, fam) - r["chi2"]))
            rows.append(dict(rep=rep, dR=r["dR"], dR_k=r["dR_k"], dR_recomputed=dR, dR_k_recomputed=dRk,
                             dR_repairing_only=dR_repair, dR_vs_rphot=dR_vs_rphot, success=r["success"]))
        # error re-derivation: the closed-form R fit is invariant to a per-sightline constant scale of the weights
        P_e_phot = F.Pack([dict(F.rederive(s, R), e=None if s["e"] is None else s["e"]) for s, R in zip(S, rphot[t3_fit.replicate(fam, "perm", 0, n)])], XM, "axav")
        r0 = adopt.load("main", fam, "perm", 1, rep=0)
        out[fam] = dict(n_sightlines=n, n_perm=len(rows), chi2_min_step1=c2min, checks=worst,
                        dR_with_errors_unc_over_Rphot_rep0=P_e_phot.dR(r0["p"], fam), dR_stored_rep0=r0["dR"],
                        median_dR_repairing_only=float(np.median([x["dR_repairing_only"] for x in rows])),
                        median_dR_stored=float(np.median([x["dR"] for x in rows])), rows=rows)
        print(fam, json.dumps({k: (f"{v:.2e}" if isinstance(v, float) else v) for k, v in worst.items()}))
        print(f"   median dR stored {100 * out[fam]['median_dR_stored']:.2f} %, "
              f"re-pairing-only {100 * out[fam]['median_dR_repairing_only']:.2f} %; rep0 dR with errors left at UNC/R_phot: "
              f"{100 * out[fam]['dR_with_errors_unc_over_Rphot_rep0']:.4f} % (stored {100 * r0['dR']:.4f} %)")
    write_json(HERE / "task1_perm_check.json", out)


if __name__ == "__main__":
    main()
