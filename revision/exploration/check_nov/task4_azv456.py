"""check_nov task 4: AzV 456 (Table 4, Fig. 8) - which space, and the same four curves fitted in k-space.

(1) Table 4 as built by t7_external.fit_all: A/A(V) = k/R_G24 + 1 (R_G24 = 2.388 from data/smc_external_rv.csv), errors
    UNC/R_G24, 30 % cut, UV 3.3 < x <= 8, weights 1/err^2. Reproduced here to confirm the space.
(2) k = E(x-V)/E(B-V) fits, k = R (a - 1) + b, weights 1/UNC^2, UNC > 0, R free in [1, 8] (closed form, as t7_external.fit_k):
    (i) UV only, 3.3 < x <= 8; (ii) full curve, every point with x <= 8 (G24 BANDEXT K, H, J, V, B, U + the UV spectrum).
    For each fit: R, formal sigma = 1/sqrt(sum w (a-1)^2), sigma scaled by sqrt(chi2_red), chi2_red (dof N - 1), R-bound flag,
    and the largest single-point share of chi2.
Output: check_nov/task4_azv456.json. Writes nothing else."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))          # revision/

import adopt                                      # noqa: E402
import fitlib as F                                # noqa: E402
import t7_external as T7                          # noqa: E402
from lib import CFG, OUT, provenance, write_json  # noqa: E402

C = yaml.safe_load((HERE / "config_check_nov.yaml").read_text())["azv456"]
ATOL = CFG["tolerances"]["rv_bound_atol"]


def kfit(x, k, unc, models):
    w = 1 / unc ** 2
    out = {}
    for mod, ab in models.items():
        a, b = ab(x)
        R = float(np.clip(np.sum(w * (a - 1) * (k - b)) / np.sum(w * (a - 1) ** 2), F.RV_LO, F.RV_HI))
        r2 = w * (k - R * (a - 1) - b) ** 2
        chi2 = float(r2.sum() / (len(x) - 1))
        sig = float(1 / np.sqrt(np.sum(w * (a - 1) ** 2)))
        i = int(np.argmax(r2))
        on = x <= 3.3
        out[mod] = dict(rv_fit=R, sig_formal=sig, sig_scaled=sig * np.sqrt(chi2), chi2_red=chi2, n=int(len(x)),
                        optnir_chi2_share=float(r2[on].sum() / r2.sum()), optnir_n=int(on.sum()),
                        hit=bool(np.isclose(R, F.RV_LO, atol=ATOL) or np.isclose(R, F.RV_HI, atol=ATOL)),
                        worst_x=float(x[i]), worst_share=float(r2[i] / r2.sum()))
    rank = sorted(out, key=lambda m: out[m]["chi2_red"])
    return dict(fits=out, ranking=rank, best=rank[0])


def main():
    P = {f: adopt.adopted(f)["p"] for f in ("SMC", "LMC", "LMC2")}
    models = T7.models(P)
    name = C["name"]
    # (1) Table 4 space
    s = F.smc_sightline(name)
    tab4 = T7.fit_all(s, P)
    stored = __import__("json").loads((OUT / "t7_external.json").read_text())["azv456"]
    tab4_maxdiff = max(abs(tab4["fits"][m][q] - stored["fits"][m][q]) for m in tab4["fits"] for q in ("rv_fit", "chi2"))
    # (2) k-space
    t = pd.read_csv(F.DATA / "smc_external" / f"{name}.csv", float_precision="round_trip")
    if C["drop_nonpositive_unc"]:
        t = t[t.unc > 0]
    res = dict(provenance=provenance(), settings=C, rv_g24=s["rv_pub"], rv_g24_err=s["rv_err"],
               table4_space=dict(space="A/A(V) = k/R_G24 + 1, err = UNC/R_G24, 30 % cut, UV, weights 1/err^2",
                                 n_cut_by_30pc=s["n_cut"], recompute_vs_stored_maxdiff=tab4_maxdiff,
                                 fits={m: dict(rv_fit=v["rv_fit"], sig=v["sig"], chi2_red=v["chi2"], hit=v["hit"])
                                       for m, v in tab4["fits"].items()},
                                 ranking=sorted(tab4["fits"], key=lambda m: tab4["fits"][m]["chi2"])))
    # extra, for context only (not asked): the optical/NIR points alone (x <= 3.3)
    for lab, (lo, hi) in (("k_uv", C["uv"]), ("k_full", C["full"]), ("k_optnir_only_extra", (C["full"][0], 3.3))):
        m = (t.x > lo) & (t.x <= hi)
        res[lab] = kfit(t.x.values[m], t.k.values[m], t.unc.values[m], models)
        res[lab]["x_points_below_3p3"] = [float(v) for v in t.x.values[m] if v <= 3.3]
    write_json(HERE / "task4_azv456.json", res)
    print(f"Table 4 space reproduced to {tab4_maxdiff:.1e}; points cut by 30 %: {s['n_cut']}")
    for lab in ("table4_space", "k_uv", "k_full", "k_optnir_only_extra"):
        print(f"== {lab}: ranking {res[lab]['ranking']}")
        for mod, v in res[lab]["fits"].items():
            extra = (f" sig {v['sig_formal']:.4f} sig_scaled {v['sig_scaled']:.3f} worst x {v['worst_x']:.3f} "
                     f"({100 * v['worst_share']:.0f} %) opt/NIR n {v['optnir_n']} chi2 share {100 * v['optnir_chi2_share']:.1f} %"
                     if "sig_scaled" in v else f" sig {v['sig']:.4f}")
            print(f"   {mod:6s} R {v['rv_fit']:.3f} chi2_red {v['chi2_red']:.2f} hit {v['hit']}{extra}")


if __name__ == "__main__":
    main()
