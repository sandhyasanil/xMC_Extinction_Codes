"""check_nov task 2: FM07-style look at A(2400)/A(V) vs 1/R for the calibrating sightlines (exploration only).

k at 2400 A: the Fig. 3 window, mean of k over |x - 4.167| <= 0.05 micron^-1 (1/UNC^2-weighted for the SMC, plain mean for the
digitised LMC/LMC2 curves). Neither nearest point nor interpolation. Since A/A(V) = k/R + 1 is linear in k, this equals the
Fig. 3 A/A(V) value exactly.
Panels (per family):
 (a) A/A(V) vs 1/R: true R_phot (red), and perm-stage replicate rep (blue) with A/A(V) = k/R_perm + 1; line 1 + <k>/R.
 (b) the same permutation with A/A(V) NOT recomputed (y = k/R_phot + 1 re-paired with 1/R_perm): "re-pairing only - not the test".
 (c) k vs R, true and permuted labels.
 (d) Pearson r of panel (a), recomputed, over all 200 perm-stage permutations; true r marked.
Output: check_nov/fig_fm07_<fam>.pdf/.png and check_nov/task2_fm07.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402
import matplotlib.ticker           # noqa: E402,F401
import numpy as np                # noqa: E402
import yaml                       # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))          # revision/

import adopt                                      # noqa: E402
import fitlib as F                                # noqa: E402
import t3_fit                                     # noqa: E402
from lib import CFG, provenance, write_json       # noqa: E402

C = yaml.safe_load((HERE / "config_check_nov.yaml").read_text())["fm07"]
MM = 1 / 25.4
RED, BLUE, GREY = "#c0392b", "#1f4e9c", "#555555"
plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "legend.fontsize": 6.5, "xtick.labelsize": 7,
                     "ytick.labelsize": 7, "savefig.dpi": 200, "font.family": "serif", "mathtext.fontset": "dejavuserif"})


def k2400(s):
    m = np.abs(s["x"] - C["x_center"]) <= C["half_width"]
    if not m.any():
        return np.nan, 0
    if s["unc"] is None:
        return float(s["k"][m].mean()), int(m.sum())
    return float(np.average(s["k"][m], weights=1 / s["unc"][m] ** 2)), int(m.sum())


def pearson(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def fve(y, u, kbar):
    """Fraction of the variance of y explained by the fixed (not fitted) line 1 + <k> u."""
    return float(1 - np.sum((y - (1 + kbar * u)) ** 2) / np.sum((y - y.mean()) ** 2))


def family(fam):
    S = F.sightlines(fam)
    vals = [k2400(s) for s in S]
    bad = [s["name"] for s, (v, n) in zip(S, vals) if n == 0]
    if bad:
        raise SystemExit(f"{fam}: no point within the 2400 A window for {bad}; not filled in (report as UNVERIFIED)")
    k = np.array([v for v, _ in vals])
    npts = [n for _, n in vals]
    R = np.array([s["rv_pub"] for s in S])
    n = len(S)
    kbar = float(k.mean())
    rep = C["perm_rep_for_panels"]
    rec = adopt.load("main", fam, "perm", CFG["resampling"]["de_seed_per_replicate"], rep=rep)
    perm = np.array(rec["permutation"])
    assert np.array_equal(perm, t3_fit.replicate(fam, "perm", rep, n))
    Rp = R[perm]
    y_true, y_perm, y_repair = k / R + 1, k / Rp + 1, k / R + 1
    res = dict(n=n, n_points_in_window=dict(zip([s["name"] for s in S], npts)), kbar=kbar, perm_rep=rep,
               permutation=perm,
               r=dict(a_true=pearson(1 / R, y_true), a_perm=pearson(1 / Rp, y_perm), b_repair=pearson(1 / Rp, y_repair),
                      c_true=pearson(R, k), c_perm=pearson(Rp, k)),
               fve=dict(a_true=fve(y_true, 1 / R, kbar), a_perm=fve(y_perm, 1 / Rp, kbar),
                        b_repair=fve(y_repair, 1 / Rp, kbar)))
    # all 200 perm-stage permutations
    ra, rb, rc, fa = [], [], [], []
    for r in range(CFG["resampling"]["n_permutation"]):
        pr = np.array(adopt.load("main", fam, "perm", CFG["resampling"]["de_seed_per_replicate"], rep=r)["permutation"])
        Rq = R[pr]
        ra.append(pearson(1 / Rq, k / Rq + 1))
        rb.append(pearson(1 / Rq, y_true))
        rc.append(pearson(Rq, k))
        fa.append(fve(k / Rq + 1, 1 / Rq, kbar))
    ra, rb, rc, fa = map(np.array, (ra, rb, rc, fa))
    pc = lambda v: dict(median=float(np.median(v)), p16=float(np.percentile(v, 16)), p84=float(np.percentile(v, 84)),
                        min=float(v.min()), max=float(v.max()))
    res["perm_all"] = dict(r_a_recomputed=pc(ra), r_b_repairing_only=pc(rb), r_c_k_vs_R=pc(rc), fve_a_recomputed=pc(fa),
                           frac_r_a_ge_true=float(np.mean(ra >= res["r"]["a_true"])), values_r_a=ra)

    # ---------------------------------------------------------------- figure
    fig, axs = plt.subplots(2, 2, figsize=(174 * MM, 140 * MM))
    fig.subplots_adjust(hspace=0.42, wspace=0.28, left=0.08, right=0.98, top=0.93, bottom=0.08)
    uu = np.linspace(min((1 / R).min(), (1 / Rp).min()) * 0.95, max((1 / R).max(), (1 / Rp).max()) * 1.05, 50)
    ax = axs[0, 0]
    ax.plot(uu, 1 + kbar * uu, color=GREY, lw=0.9, label=r"$1 + \langle k\rangle/R$")
    ax.plot(1 / R, y_true, "o", color=RED, ms=4.5, label=fr"true $R_{{\rm phot}}$ ($r$ = {res['r']['a_true']:.3f})")
    ax.plot(1 / Rp, y_perm, "s", mfc="none", mec=BLUE, ms=5, mew=1.0,
            label=fr"permuted, $k/R_{{\rm perm}}+1$ ($r$ = {res['r']['a_perm']:.3f})")
    ax.set_xlabel(r"$1/R(V)$")
    ax.set_ylabel(r"$A(2400\,\mathrm{\AA})/A(V)$")
    ax.set_title(f"(a) {fam}: A/A(V) recomputed for the permuted labels (rep {rep})", fontsize=7.5)
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo, hi + 0.45 * (hi - lo))
    ax.legend(frameon=False, loc="upper left")
    ax = axs[0, 1]
    ax.plot(uu, 1 + kbar * uu, color=GREY, lw=0.9, label=r"$1 + \langle k\rangle/R$")
    ax.plot(1 / Rp, y_repair, "s", mfc="none", mec=BLUE, ms=5, mew=1.0,
            label=fr"$k/R_{{\rm phot}}+1$ vs $1/R_{{\rm perm}}$ ($r$ = {res['r']['b_repair']:.3f})")
    ax.set_xlabel(r"$1/R(V)$ (permuted label)")
    ax.set_ylabel(r"$A(2400\,\mathrm{\AA})/A(V)$")
    ax.set_title("(b) re-pairing only - not the test", fontsize=7.5)
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo, hi + 0.3 * (hi - lo))
    ax.legend(frameon=False, loc="upper left")
    ax = axs[1, 0]
    ax.plot(R, k, "o", color=RED, ms=4.5, label=fr"true $R_{{\rm phot}}$ ($r$ = {res['r']['c_true']:.3f})")
    ax.plot(Rp, k, "s", mfc="none", mec=BLUE, ms=5, mew=1.0, label=fr"permuted ($r$ = {res['r']['c_perm']:.3f})")
    ax.set_xlabel(r"$R(V)$")
    ax.set_ylabel(r"$k(2400\,\mathrm{\AA}) = E(\lambda-V)/E(B-V)$")
    ax.set_title(r"(c) $k$ vs $R$ ($k$ does not change under the permutation)", fontsize=7.5)
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo, hi + 0.35 * (hi - lo))
    ax.legend(frameon=False, loc="upper left", ncol=2)
    ax = axs[1, 1]
    ax.hist(ra, bins=25, color=BLUE, alpha=0.55, edgecolor="white", linewidth=0.5,
            label=f"{len(ra)} perm-stage permutations")
    ax.axvline(res["r"]["a_true"], color=RED, lw=1.5, label=fr"true $r$ = {res['r']['a_true']:.3f}")
    ax.set_xlabel(r"Pearson $r$, $A(2400)/A(V)$ vs $1/R$ (as in a)")
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    ax.set_ylabel("permutations")
    ax.set_title(f"(d) {len(ra)} permutations; red line: true $r$ = {res['r']['a_true']:.3f}", fontsize=7.5)
    for ext in ("pdf", "png"):
        fig.savefig(HERE / f"fig_fm07_{fam}.{ext}")
    plt.close(fig)
    return res


def main():
    out = dict(provenance=provenance(), settings=C, families={})
    for fam in ("SMC", "LMC", "LMC2"):
        r = family(fam)
        out["families"][fam] = r
        pa = r["perm_all"]
        print(f"{fam} n={r['n']} <k>={r['kbar']:.3f} r: " + " ".join(f"{k}={v:+.3f}" for k, v in r["r"].items())
              + " | FVE: " + " ".join(f"{k}={v:+.3f}" for k, v in r["fve"].items()))
        print(f"    200 perms: r_a median {pa['r_a_recomputed']['median']:+.3f} (16-84 {pa['r_a_recomputed']['p16']:+.3f}"
              f"..{pa['r_a_recomputed']['p84']:+.3f}); frac r_a >= true {pa['frac_r_a_ge_true']:.3f}; "
              f"r_b median {pa['r_b_repairing_only']['median']:+.3f}; r_c median {pa['r_c_k_vs_R']['median']:+.3f}; "
              f"FVE_a median {pa['fve_a_recomputed']['median']:+.3f}")
        print("    points in window:", r["n_points_in_window"])
    write_json(HERE / "task2_fm07.json", out)


if __name__ == "__main__":
    main()
