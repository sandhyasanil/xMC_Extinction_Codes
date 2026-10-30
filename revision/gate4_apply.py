"""Gate 4 (approved by Vikram 2026-10-30): write the adopted coefficients into SMC.py / LMC.py / LMC2.py (5 significant
figures; DECISIONS 2026-10-30) and regenerate data/ with the Gate 1 rules, so that a clean clone reproduces the paper
without the external downloads.

data/ after this script:
  smc_sightlines/<name>.csv   x, axav, err, k, unc, band   (G24 forecor; C9, C10, 30 % cut; all 16, Star 9 excluded by config)
  smc_external/<name>.csv     x, k, unc                    (the 16 non-calibrating G24 curves, NPTS = 0 dropped; T7)
  smc_external_rv.csv         sightline, rv_pub, rv_pub_err (G24 header RV, RV_UNC)
  lmc_average_g03.csv, lmc2_average_g03.csv  x, axav, err  (G03 arXiv A4; fixes the repo typo at 5.875, adds 8.375)
  smc_npts0_counts.csv        sightline, n_rows, n_npts0   (C9 provenance)
Run once, from revision/: python gate4_apply.py. It refuses to run if config already reads the data from data/."""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

import adopt
import fitlib as F
from data_io import g24
from lib import CFG, REPO

SIG = 5


def sig(v):
    return float(f"{v:.{SIG}g}")


def coef_tuples(fam):
    p = np.array([sig(v) for v in adopt.adopted(fam)["p"]])
    a1, b1 = F.a1b1(p, fam)
    a2, a3, b2, b3, fa1, fa2, fb1, fb2, g = F.unpack(p, fam)
    return (sig(a1), a2, a3, fa1, fa2), (sig(b1), b2, b3, fb1, fb2), g


def write_model(fam):
    f = REPO / {"SMC": "SMC.py", "LMC": "LMC.py", "LMC2": "LMC2.py"}[fam]
    s = f.read_text()
    A, B, g = coef_tuples(fam)
    fmt = lambda t: "(" + ", ".join(repr(v) for v in t) + ")"
    s, n1 = re.subn(r"A_PARS = \([^)]*\)", f"A_PARS = {fmt(A)}", s)
    s, n2 = re.subn(r"B_PARS = \([^)]*\)", f"B_PARS = {fmt(B)}", s)
    s, n3 = re.subn(r"GAMMA = [0-9.eE+-]+", f"GAMMA = {g!r}", s)
    if (n1, n2, n3) != (1, 1, 1):
        raise RuntimeError(f"{f.name}: could not locate the coefficient lines")
    s = s.replace("RV_DEFAULT = 2.76          # reproduces the G03 LMC2 average (reduced chi2 = 1.1)",
                  "RV_DEFAULT = 2.76          # nominal R(V) of the G03 LMC2 average (fit quality: paper Table 2)")
    f.write_text(s)
    return A, B, g


def write_npts0_counts():
    """Provenance of C9: rows per G24 curve and how many were NPTS = 0 (removed). Read by t8_numbers.py, so that a clean
    clone does not need the G24 download."""
    rows = []
    for n in F.published_rv("SMC").sightline:
        t, _ = g24(n, keep_flagged=True)
        rows.append(dict(sightline=n, n_rows=len(t), n_npts0=int((t.npts <= 0).sum())))
    pd.DataFrame(rows).to_csv(REPO / "data" / "smc_npts0_counts.csv", index=False)


def write_data():
    out = REPO / "data"
    write_npts0_counts()
    for s in F.sightlines("SMC", names=set(F.published_rv("SMC").sightline)):
        pd.DataFrame(dict(x=s["x"], axav=s["y"], err=s["e"], k=s["k"], unc=s["unc"], band=s["band"])).to_csv(
            out / "smc_sightlines" / f"{s['name']}.csv", index=False, float_format="%.17g")
    (out / "smc_external").mkdir(exist_ok=True)
    import t7_external as T7
    rows = []
    for n in T7.NONCAL + ["mr12-star09"]:          # Star 9: excluded by C1, fitted in T7 (k-space, uncut)
        t, h = g24(n)
        t[["x", "k", "unc"]].to_csv(out / "smc_external" / f"{n}.csv", index=False, float_format="%.17g")
        rows.append(dict(sightline=n, rv_pub=float(h["RV"]), rv_pub_err=float(h["RV_UNC"])))
    pd.DataFrame(rows).to_csv(out / "smc_external_rv.csv", index=False)
    for fam, fn in (("LMC", "lmc_average_g03.csv"), ("LMC2", "lmc2_average_g03.csv")):
        d = F.g03_average(fam)
        pd.DataFrame(dict(x=d.x, axav=d.y, err=d.e_g03)).to_csv(out / fn, index=False)


def run():
    if CFG["data"]["smc_sightlines"] == "data":
        raise SystemExit("config already reads data/; gate4_apply.py has been run")
    for fam in ("SMC", "LMC", "LMC2"):
        print(fam, write_model(fam))
    write_data()
    print("data/ regenerated; now set config data.smc_sightlines / lmc_average to 'data' and verify (gate4_verify)")


if __name__ == "__main__":
    run()
