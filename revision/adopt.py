"""Reading the T3 run records and applying P4 (adopt the lowest-dR seed; ties < 0.01 pp -> lowest seed)."""
from __future__ import annotations

import json

import numpy as np

import fitlib as F
from lib import CFG, REV

RUNS = REV / "runs"
OPT = CFG["optimiser"]


def load(variant, family, stage, seed, leave=None, rep=None):
    n = f"{family}_{stage}_seed{seed}"
    if leave:
        n += "_leave_" + leave.replace(" ", "_")
    if rep is not None:
        n += f"_rep{rep:03d}"
    f = RUNS / variant / family / f"{n}.json"
    if not f.exists():
        raise FileNotFoundError(f)
    r = json.loads(f.read_text())
    r["p"] = np.array(r["p"])
    return r


def choose(recs):
    """P4. Records must all be step-2-type (have 'dR')."""
    best = min(r["dR"] for r in recs)
    tie = OPT["seed_tie_pp"] / 100.0
    return min((r for r in recs if r["dR"] - best < tie), key=lambda r: r["seed"])


def step2(family, variant="main"):
    return [load(variant, family, "step2", s) for s in OPT["seeds"]]


def step1(family, variant="main"):
    return [load(variant, family, "step1", s) for s in OPT["seeds"]]


def adopted(family, variant="main"):
    return choose(step2(family, variant))


def loo(family, leave):
    return choose([load("main", family, "loo", s, leave=leave) for s in OPT["seeds"]])


def flags(rec):
    """Stop conditions (task-04) for one record."""
    out = []
    if not rec["success"]:
        out.append("not converged")
    if rec.get("coef_at_bound"):
        out.append("coef at bound: " + ",".join(rec["coef_at_bound"]))
    if rec.get("rv_bound_hits"):
        out.append("R(V) bound: " + ",".join(rec["rv_bound_hits"]))
    if rec.get("chi2_ok") is False:
        out.append("chi2 cap violated")
    if not rec.get("bump_ok", True):
        out.append("bump < 0")
    return out


def sightline_stats(s, p, family, R, x_max=None, dof_sub=0):
    """chi2 (weighted; reduced, dof N - dof_sub) and RMS of the A/A(V) residuals over 3.3 < x <= x_max at R."""
    x_max = CFG["gate1"]["C11_x_max"] if x_max is None else x_max
    m = (s["x"] > F.X_MIN) & (s["x"] <= x_max)
    a, b = F.ab_full(s["x"][m], p, family)
    r = s["y"][m] - (a + b / R)
    out = dict(n=int(m.sum()), rms=float(np.sqrt(np.mean(r ** 2))))
    if s["e"] is not None:
        out["chi2"] = float(np.sum((r / s["e"][m]) ** 2) / (m.sum() - dof_sub))
    return out
