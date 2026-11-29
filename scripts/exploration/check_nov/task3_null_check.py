"""check_nov task 3: document the T5.1 null model (t5_null.py, read-only) with numbers.

Checks:
 - t5_null.null_fits reproduces out/t5_null.json (no stale output);
 - A/A(V) null: R_null = R_phot * sum(w kbar^2) / sum(w kbar k), so R_null/R_phot does not depend on R_phot
   (shown by re-deriving A/A(V) with an arbitrary R and refitting);
 - coverage: how many other sightlines enter kbar at each point (min, median), and the x range actually used;
 - k-space null = median R_phot of the others.
Output: check_nov/task3_null_check.json. Writes nothing else."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))          # revision/

import fitlib as F                                # noqa: E402
import t5_null as N                               # noqa: E402
from lib import OUT, write_json                   # noqa: E402


def main():
    stored = json.loads((OUT / "t5_null.json").read_text())["families"]
    out = {}
    for fam in ("SMC", "LMC", "LMC2"):
        S = F.sightlines(fam)
        rows = N.null_fits(S)
        st = {r["name"]: r for r in stored[fam]["null"]}
        maxdiff = max(max(abs(r["rv_null"] - st[r["name"]]["rv_null"]), abs(r["rv_null_k"] - st[r["name"]]["rv_null_k"]))
                      for r in rows)
        # closed form and R_phot invariance
        ratio_err, inv_err, nmin, nmed, xlo, xhi, npts_dropped = 0.0, 0.0, [], [], [], [], 0
        for j, s in enumerate(S):
            others = [t for i, t in enumerate(S) if i != j]
            m = (s["x"] > F.X_MIN) & (s["x"] <= N.XM)
            kb, n = N.kbar_on(s["x"][m], others)
            ok = n >= 1
            npts_dropped += int((~ok).sum())
            w = np.ones(ok.sum()) if s["unc"] is None else 1 / s["unc"][m][ok] ** 2
            ratio = np.sum(w * kb[ok] ** 2) / np.sum(w * kb[ok] * s["k"][m][ok])
            ratio_err = max(ratio_err, abs(rows[j]["rv_null"] / s["rv_pub"] - ratio))
            # another R: A/A(V) re-derived with 0.9 R_phot, refitted; the deviation must not change
            # (skipped where either fit sits at the [1, 8] clip, which breaks the identity by construction)
            S2 = list(S)
            S2[j] = F.rederive(s, 0.9 * s["rv_pub"])
            r2 = N.null_fits(S2)[j]
            if not (r2["hit"] or rows[j]["hit"]):
                inv_err = max(inv_err, abs(r2["dev"] - rows[j]["dev"]))
            else:
                print(f"   {fam} {s['name']}: invariance test skipped (R bound)")
            nmin.append(int(n[ok].min()))
            nmed.append(float(np.median(n[ok])))
            xlo.append(float(s["x"][m][ok].min()))
            xhi.append(float(s["x"][m][ok].max()))
        med = lambda k: float(np.median([abs(r[k]) for r in rows]))
        out[fam] = dict(n=len(S), recompute_vs_stored_maxdiff=maxdiff, dR_null=med("dev"), dR_null_k=med("dev_k"),
                        closed_form_ratio_maxdiff=ratio_err, rphot_invariance_maxdiff=inv_err,
                        others_per_point_min=min(nmin), others_per_point_median_of_medians=float(np.median(nmed)),
                        points_without_coverage=npts_dropped, x_used=[min(xlo), max(xhi)],
                        weighted=S[0]["e"] is not None, rows=rows)
        print(f"{fam}: recompute vs stored {maxdiff:.1e}; dR_null {100 * out[fam]['dR_null']:.1f} % / k {100 * out[fam]['dR_null_k']:.1f} %;"
              f" R_null/R_phot = sum(w kb^2)/sum(w kb k) to {ratio_err:.1e}; invariant to R_phot to {inv_err:.1e};"
              f" others per point min {min(nmin)} (of {len(S) - 1}); uncovered points {npts_dropped};"
              f" x used {min(xlo):.3f}-{max(xhi):.3f}; weighted {out[fam]['weighted']}")
    write_json(HERE / "task3_null_check.json", out)


if __name__ == "__main__":
    main()
