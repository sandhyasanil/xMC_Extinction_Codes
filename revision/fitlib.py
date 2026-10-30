"""Model, data and objectives for T3-T7 (the adopted procedure after the Gate 1 decisions).

Adapted from task-01 autocal/common.py (copied, not imported; P1). Differences, all from config.yaml / DECISIONS.md:
- SMC sightlines rebuilt from the G24 FITS: NPTS = 0 dropped (C9), err = UNC/R (C10), 30 % cut on that error,
  Star 9 excluded (C1). LMC/LMC2 sightlines: repo CSVs (= digitised k / R_phot + 1); k recovered exactly.
- Fit range 3.3 < x <= x_max (8.0, C11; 8.7 in the comparison variant).
- LMC/LMC2 average from G03 arXiv Table A4, weighted by the sightline scatter (C6) unless the variant says otherwise.
- Optional fixed coefficients (SMC 7-parameter variant, T3.7).
Every fit is vectorised over the concatenated sightline points (closed-form R(V) per sightline).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from lib import CFG, ROOT
from _common import A_BREAK, B_BREAK, OPT_BREAK, ccm_optical_nir   # noqa: E402  (repo root on sys.path via lib)
from data_io import G03, g24

DATA = ROOT / "data"
PNAMES = {"LMC": ["a2", "a3", "b2", "b3", "f1", "f2", "gamma"],
          "LMC2": ["a2", "a3", "b2", "b3", "f1", "f2", "gamma"],
          "SMC": ["a2", "a3", "b2", "b3", "fa1", "fa2", "fb1", "fb2", "gamma"]}
X0_BUMP, X0_FUV = CFG["model"]["bump_x0"], CFG["model"]["fuv_x0"]
RV_LO, RV_HI = CFG["rv_fit"]["bounds"]
X_MIN = CFG["rv_fit"]["uv_x_min_exclusive"]


# ---------------------------------------------------------------- variants and parameters
def variant_cfg(variant, family):
    v = CFG["variants"][variant]
    if family not in v["families"]:
        raise KeyError(f"variant {variant} not defined for {family}")
    return dict(x_max=v.get("x_max", CFG["gate1"]["C11_x_max"]), fixed=v.get("fixed", {}),
                avg_weight=v.get("avg_weight", CFG["gate1"]["C6_avg_weight"] if family != "SMC" else "g24"))


def free_names(family, variant):
    fixed = variant_cfg(variant, family)["fixed"]
    return [n for n in PNAMES[family] if n not in fixed]


def bounds(family, variant):
    b = CFG["coef_bounds"][family]
    lohi = dict(zip(b["names"], zip(b["lo"], b["hi"])))
    return [lohi[n] for n in free_names(family, variant)]


def full_p(q, family, variant):
    """Free vector q -> full PNAMES vector (fixed coefficients inserted)."""
    fixed = variant_cfg(variant, family)["fixed"]
    it = iter(q)
    return np.array([fixed[n] if n in fixed else next(it) for n in PNAMES[family]], float)


def unpack(p, family):
    """-> a2, a3, b2, b3, fa1, fa2, fb1, fb2, gamma"""
    if family == "SMC":
        return tuple(p)
    a2, a3, b2, b3, f1, f2, g = p
    return a2, a3, b2, b3, f1, f2, f1, f2, g


def a1b1(p, family):
    a2, a3, b2, b3, *_, g = unpack(p, family)
    D = 1.0 / ((OPT_BREAK - X0_BUMP) ** 2 + g)
    return A_BREAK - a2 * OPT_BREAK - a3 * D, B_BREAK - b2 * OPT_BREAK - b3 * D


def ab_uv(x, p, family):
    a2, a3, b2, b3, fa1, fa2, fb1, fb2, g = unpack(p, family)
    a1, b1 = a1b1(p, family)
    D = 1.0 / ((x - X0_BUMP) ** 2 + g)
    dx = np.where(x >= X0_FUV, x - X0_FUV, 0.0)
    return (a1 + a2 * x + a3 * D + fa1 * dx ** 2 + fa2 * dx ** 3,
            b1 + b2 * x + b3 * D + fb1 * dx ** 2 + fb2 * dx ** 3)


def ab_full(x, p, family):
    x = np.asarray(x, float)
    a, b = ccm_optical_nir(x)
    m = x > OPT_BREAK
    if np.any(m):
        a[m], b[m] = ab_uv(x[m], p, family)
    return a, b


def table1_row(p, family):
    """(a1..a5), (b1..b5), gamma in the paper's Table 1 order."""
    a2, a3, b2, b3, fa1, fa2, fb1, fb2, g = unpack(p, family)
    a1, b1 = a1b1(p, family)
    return [a1, a2, a3, fa1, fa2], [b1, b2, b3, fb1, fb2], g


def p_from_table1(t):
    """config draft_table1 entry -> PNAMES vector (family inferred from Fa == Fb)."""
    a, b, g = t["a"], t["b"], t["gamma"]
    return np.array([a[1], a[2], b[1], b[2], a[3], a[4], b[3], b[4], g])


def bump_amplitudes(p, family):
    a2, a3, b2, b3, *_ = unpack(p, family)
    lo, hi = CFG["families"][family]["rv_range"]
    return np.array([a3 + b3 / lo, a3 + b3 / hi])


def coef_bound_hits(p, family, variant):
    tol = CFG["tolerances"]["coef_bound_rel"]
    out = []
    for n, v, (lo, hi) in zip(free_names(family, variant), [p[PNAMES[family].index(n)] for n in free_names(family, variant)],
                              bounds(family, variant)):
        t = tol * (hi - lo)
        if v - lo < t or hi - v < t:
            out.append(f"{n}@{'lo' if v - lo < t else 'hi'}")
    return out


# ---------------------------------------------------------------- data
def published_rv(family):
    f = {"SMC": "smc_published_rv.csv", "LMC": "lmc_published_rv.csv", "LMC2": "lmc2_published_rv.csv"}[family]
    d = pd.read_csv(DATA / f)
    d["sightline"] = d.sightline.astype(str).str.strip()
    return d


def smc_sightline(name, x_max=None):
    """G24 forecor curve with the Gate 1 rules. Full x range kept; fits select 3.3 < x <= x_max themselves.
    After Gate 4 the calibrating curves are read from data/smc_sightlines (written by gate4_apply.py from the FITS with
    these same rules); non-calibrating curves (T7) are always built from the FITS here."""
    f = DATA / "smc_sightlines" / f"{name}.csv"
    if CFG["data"]["smc_sightlines"] == "data" and f.exists():
        d = pd.read_csv(f, keep_default_na=False, float_precision="round_trip")
        rv = published_rv("SMC").set_index("sightline").loc[name]
        num = lambda c: d[c].astype(float).values
        return dict(name=name, x=num("x"), y=num("axav"), e=num("err"), k=num("k"), unc=num("unc"),
                    band=d.band.astype(str).values, rv_pub=float(rv.rv_pub), rv_err=float(rv.rv_pub_err), n_cut=None)
    ext = DATA / "smc_external" / f"{name}.csv"
    if CFG["data"]["smc_sightlines"] == "data" and ext.exists():
        # non-calibrating G24 curve from data/ (NPTS = 0 rows already removed at Gate 4); same rules as below
        t = pd.read_csv(ext, float_precision="round_trip")
        rv = pd.read_csv(DATA / "smc_external_rv.csv", float_precision="round_trip").set_index("sightline").loc[name]
        R, sR = float(rv.rv_pub), float(rv.rv_pub_err)
        t["band"] = None
    else:
        t, h = g24(name, keep_flagged=not CFG["gate1"]["C9_drop_npts0"])
        R, sR = float(h["RV"]), float(h["RV_UNC"])
    y = t.k.values / R + 1.0
    e = t.unc.values / R
    keep = np.abs(e / y) <= CFG["data"]["smc_quality_cut"]
    if np.any(~np.isfinite(e[keep])) or np.any(e[keep] <= 0):
        raise RuntimeError(f"SMC {name}: non-positive or missing uncertainties after the cut")
    return dict(name=name, x=t.x.values[keep], y=y[keep], e=e[keep], k=t.k.values[keep], unc=t.unc.values[keep],
                band=t.band.values[keep], rv_pub=R, rv_err=sR, n_cut=int((~keep).sum()))


def lmc_sightline(family, name, rv, rv_err):
    sub = {"LMC": "lmc_sightlines", "LMC2": "lmc2_sightlines"}[family]
    d = pd.read_csv(DATA / sub / (name.replace(" ", "_") + ".csv")).sort_values("x")
    x, y = d.x.values.astype(float), d.axav.values.astype(float)
    return dict(name=name, x=x, y=y, e=None, k=rv * (y - 1.0), unc=None, band=None, rv_pub=rv, rv_err=rv_err, n_cut=0)


def sightlines(family, names=None):
    """Calibrating sightlines (exclusions from config). names: an explicit list (e.g. T7) overrides."""
    pub = published_rv(family)
    excl = set(CFG["exclude"].get(family, []))
    out = []
    for _, r in pub.iterrows():
        n = r.sightline
        if names is None and n in excl:
            continue
        if names is not None and n not in names:
            continue
        if family == "SMC":
            s = smc_sightline(n)
            if abs(s["rv_pub"] - r.rv_pub) > 1e-6:
                raise RuntimeError(f"SMC {n}: FITS RV {s['rv_pub']} != published csv {r.rv_pub}")
        else:
            s = lmc_sightline(family, n, float(r.rv_pub), float(r.rv_pub_err))
        out.append(s)
    return out


def rederive(s, R_new):
    """Same curve, A/A(V) and errors re-derived with another R_phot (T4.4, T5.2)."""
    t = dict(s)
    t["y"] = s["k"] / R_new + 1.0
    t["e"] = None if s["unc"] is None else s["unc"] / R_new
    t["rv_pub"] = R_new
    return t


def g03_average(family):
    if CFG["data"]["lmc_average"] == "data":
        d = pd.read_csv(DATA / {"LMC": "lmc_average_g03.csv", "LMC2": "lmc2_average_g03.csv"}[family])
        return pd.DataFrame({"x": d.x, "y": d.axav, "e_g03": d.err}).sort_values("x").reset_index(drop=True)
    a = pd.read_csv(G03 / "g03_average_curves.csv")
    col = {"LMC": "LMC_Average", "LMC2": "LMC2_Supershell"}[family]
    d = pd.DataFrame({"x": a.x_inv_um, "y": a[f"{col}_AlamAV"], "e_g03": a[f"{col}_err"]}).dropna(subset=["y"])
    return d.sort_values("x").reset_index(drop=True)


def scatter_errors(family, x):
    """C6: std(ddof=1)/sqrt(n) of the calibrating sightlines' A/A(V) at each x (linear interpolation, covered x only)."""
    S = sightlines(family)
    vals = np.full((len(S), len(x)), np.nan)
    for i, s in enumerate(S):
        m = (x >= s["x"].min()) & (x <= s["x"].max())
        vals[i, m] = np.interp(x[m], s["x"], s["y"])
    n = np.sum(np.isfinite(vals), axis=0)
    e = np.nanstd(vals, axis=0, ddof=1) / np.sqrt(np.maximum(n, 1))
    e[n < 2] = np.nan
    return e, n


def average(family, variant, full=False):
    """The family's average curve as (x, y, e) over 3.3 < x <= x_max (full=True: all x, for the full-curve chi2).
    e is None for the unweighted variant."""
    vc = variant_cfg(variant, family)
    if family == "SMC":
        d = pd.read_csv(DATA / "smc_average_g24.csv").sort_values("x")
        x, y, e = d.x.values, d.axav.values, d.err.values
    else:
        d = g03_average(family)
        x, y = d.x.values, d.y.values
        e = {"scatter": lambda: scatter_errors(family, x)[0], "g03": lambda: d.e_g03.values,
             "none": lambda: None}[vc["avg_weight"]]()
    m = np.ones_like(x, bool) if full else (x > X_MIN) & (x <= vc["x_max"])
    if e is not None and not (np.all(np.isfinite(e[m])) and np.all(e[m] > 0)):
        bad = x[m][~(np.isfinite(e[m]) & (e[m] > 0))]
        raise RuntimeError(f"{family} average ({variant}): no valid error at x = {bad}")
    return x[m], y[m], (None if e is None else e[m])


# ---------------------------------------------------------------- fitting
class Pack:
    """Concatenated points (x_lo < x <= x_max; default the UV, 3.3 < x) of a list of sightlines, for vectorised
    closed-form R(V) fits. x_lo = 0 gives the full curve; x_lo = 0, x_max = 3.3 the optical + NIR (T4)."""

    def __init__(self, S, x_max, space="axav", x_lo=X_MIN):
        xs, ys, ws, idx = [], [], [], []
        self.names, self.rv, self.rv_err = [], [], []
        self.uv = x_lo >= OPT_BREAK
        for i, s in enumerate(S):
            m = (s["x"] > x_lo) & (s["x"] <= x_max)
            if m.sum() < 2:
                raise RuntimeError(f"{s['name']}: fewer than 2 points in {x_lo} < x <= {x_max}")
            xs.append(s["x"][m])
            ys.append((s["y"] if space == "axav" else s["k"])[m])
            if s["e"] is None:
                ws.append(np.ones(m.sum()))
            else:
                ws.append(1.0 / ((s["e"] if space == "axav" else s["unc"])[m]) ** 2)
            idx.append(np.full(m.sum(), i))
            self.names.append(s["name"])
            self.rv.append(s["rv_pub"])
            self.rv_err.append(s["rv_err"])
        self.x, self.y, self.w = map(np.concatenate, (xs, ys, ws))
        self.i = np.concatenate(idx)
        self.starts = np.r_[0, np.cumsum([len(v) for v in xs])[:-1]]
        self.rv, self.rv_err = np.array(self.rv), np.array(self.rv_err)
        self.space = space
        self.weighted = S[0]["e"] is not None

    def fit(self, p, family):
        """Per-sightline R(V) (clipped to [1, 8]) and bound flags. A/A(V): y = a + b u (u = 1/R);
        k-space: k = R (a - 1) + b."""
        a, b = (ab_uv if self.uv else ab_full)(self.x, p, family)
        sw = lambda v: np.add.reduceat(self.w * v, self.starts)
        if self.space == "axav":
            u = sw(b * (self.y - a)) / sw(b * b)
            R = 1.0 / np.clip(u, 1.0 / RV_HI, 1.0 / RV_LO)
        else:
            R = np.clip(sw((a - 1.0) * (self.y - b)) / sw((a - 1.0) ** 2), RV_LO, RV_HI)
        hit = np.isclose(R, RV_LO, atol=CFG["tolerances"]["rv_bound_atol"]) | \
            np.isclose(R, RV_HI, atol=CFG["tolerances"]["rv_bound_atol"])
        return R, hit

    def fit_err(self, p, family):
        """R(V), its statistical error, bound flags, and the reduced chi2 (weighted; dof N - 1) or RMS (unweighted)
        at the best fit. Error from the linearised least squares, 1/sqrt(sum w (dm/dR)^2); for unweighted fits
        scaled by the residual RMS (dof N - 1)."""
        R, hit = self.fit(p, family)
        a, b = (ab_uv if self.uv else ab_full)(self.x, p, family)
        Ri = R[self.i]
        if self.space == "axav":
            r, d = self.y - a - b / Ri, b / Ri ** 2
        else:
            r, d = self.y - Ri * (a - 1.0) - b, a - 1.0
        sw = lambda v: np.add.reduceat(self.w * v, self.starts)
        n = np.add.reduceat(np.ones_like(self.x), self.starts)
        sig = 1.0 / np.sqrt(sw(d * d))
        q = sw(r * r) / (n - 1)
        if self.weighted:
            return R, sig, hit, q
        return R, sig * np.sqrt(q), hit, np.sqrt(np.add.reduceat(r * r, self.starts) / n)

    def dR(self, p, family):
        R, _ = self.fit(p, family)
        return float(np.median(np.abs(R / self.rv - 1.0)))


def chi2avg(avg, p, family, rv=None):
    x, y, e = avg
    rv = CFG["families"][family]["rv_nominal"] if rv is None else rv
    a, b = ab_full(x, p, family)
    r = y - (a + b / rv)
    if e is not None:
        r = r / e
    return float(np.sum(r ** 2) / (len(x) - CFG["chi2_avg"]["dof_subtract"]))


def fit_rv_numeric(x, y, w, p, family, space="axav"):
    """1-D bounded minimisation of the same chi2 (verification ladder rung 3)."""
    from scipy.optimize import minimize_scalar
    a, b = ab_full(x, p, family)
    if space == "axav":
        f = lambda R: np.sum(w * (y - a - b / R) ** 2)
    else:
        f = lambda R: np.sum(w * (y - R * (a - 1) - b) ** 2)
    r = minimize_scalar(f, bounds=(RV_LO, RV_HI), method="bounded", options={"xatol": 1e-8})
    return float(r.x)
