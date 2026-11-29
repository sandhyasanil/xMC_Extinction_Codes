"""T8.1-T8.2: manuscript figures (MNRAS: single column 84 mm, double 174 mm; PDF + PNG preview) from the stage outputs
and the adopted coefficients. Output: figures/*.pdf, figures/*.png."""
from __future__ import annotations

import json

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402

import adopt                      # noqa: E402
import fitlib as F                # noqa: E402
from _common import ccm89, ccm_optical_nir   # noqa: E402
from lib import CFG, FIG, OUT     # noqa: E402
from t8_tables import nice        # noqa: E402
from scipy.stats import binned_statistic

MM = 1 / 25.4
W1, W2 = 84 * MM, 174 * MM
# COL = {"SMC": "#c0392b", "LMC": "#1f4e9c", "LMC2": "#1e8449"}
COL = {"SMC": "tab:red", "LMC": "tab:blue", "LMC2": "tab:green"}
EDG = {"SMC": "firebrick", "LMC": "mediumblue", "LMC2": "darkgreen"}
MRK = {"SMC": "o", "LMC": "s", "LMC2": "d"}
FAMS = ("SMC", "LMC", "LMC2")
XM = CFG["gate1"]["C11_x_max"]
# plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "legend.fontsize": 6.5, "xtick.labelsize": 7,
                    #  "ytick.labelsize": 7, "lines.linewidth": 1.0, "savefig.dpi": 200, "font.family": "serif",
                    #  "mathtext.fontset": "dejavuserif"})
XL = r"$x$ ($\mu$m$^{-1}$)"
YL = r"$A(x)/A(V)$"


def load(n):
    f = OUT / n
    return json.loads(f.read_text()) if f.exists() else None


def P(fam):
    return adopt.adopted(fam)["p"]


def curve(fam, x, R, p=None):
    a, b = F.ab_full(x, P(fam) if p is None else p, fam)
    return a + b / R


def save(fig, name):
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(FIG / f"{name}.png", bbox_inches="tight")
    plt.close(fig)


def shade_beyond(ax):
    ax.axvspan(XM, 9.0, color="0.85", lw=0, zorder=0)


# ---------------------------------------------------------------- Fig 2: optical-NIR averages vs CCM
def fig2():
    font = {'family': 'sans', 'weight': 'normal', 'size': 15} #Set font type to sans-serif, normal font (not bold) and font size.
    plt.rc('font', **font) #Setting the plot parameters to the ones we've set above
    mpl.rcParams['axes.linewidth'] = 1.5
    fig, ax = plt.subplots(figsize=(7, 6))
    for axis in ['top','bottom','left','right']:
        ax.spines[axis].set_linewidth(1.5)
    x = np.linspace(0.3, 3.3, 300)
    drop = CFG["gate1"]["C2_full_chi2_drop"]
    for fam in FAMS:
        xa, ya, ea = F.average(fam, "main", full=True)
        m = xa <= 3.3
        R = CFG["families"][fam]["rv_nominal"]
        a, b = ccm_optical_nir(x)
        ax.plot(x, a + b / R, color=COL[fam], lw=0.9)
        dm = np.isin(np.round(xa, 3), np.round(drop.get(fam, []), 3)) & m
        ok = m & ~dm
        ax.errorbar(xa[ok], ya[ok], yerr=None if ea is None else ea[ok], fmt=MRK[fam], ms=7, color=COL[fam],
                    label=f"{fam}, $R(V) = {R:.2f}$", capsize=5)
        if dm.any():
            ax.errorbar(xa[dm], ya[dm], yerr=None if ea is None else ea[dm], fmt=MRK[fam], ms=7, mfc="white",
                        color=COL[fam], capsize=5)
    ax.tick_params(direction='in', length=5, width=1.5)
    ax.tick_params(direction='in', which='minor', length=3.5, width=1.5)
    ax.set_yticks([0, 0.5, 1, 1.5, 2])
    ax.yaxis.set_ticks_position('both')
    ax.xaxis.set_ticks_position('both')
    ax.legend(frameon = False)
    ax.set_xlabel(XL)
    ax.set_ylabel(YL)
    ax.legend(frameon=False)
    ax.set_xlim(0.3, 3.4)
    ax.set_ylim(top = 2.1)
    save(fig, "fig2_opt_nir_ccm")    


# ---------------------------------------------------------------- Fig 3: A(2400)/A(V) vs 1/R
def fig3():
    t6 = load("t6_ccm.json")["families"]
    xr = CFG["t6_ccm"]["regression_x"]
    st = CFG["c14_fig3_ref"]["style"]
    font = {"family": "sans", "weight": "normal", "size": 18}  
    plt.rc("font", **font)  
    mpl.rcParams["axes.linewidth"] = 1.5  
    fig, axs = plt.subplots(1, 3, figsize=(21, 6))
    fig.subplots_adjust(wspace=0.12)
    for axis in ["top", "bottom", "left", "right"]:
        axs[0].spines[axis].set_linewidth(1.5)
        axs[1].spines[axis].set_linewidth(1.5)
        axs[2].spines[axis].set_linewidth(1.5)
    # fig, axs = plt.subplots(1, 3, figsize=(W2, 0.36 * W2), sharey=True)
    for ax, fam in zip(axs, FAMS):
        ref = t6[fam]["fig3_reference"]          # window means (C14 settings = the former Fig. 3 window)
        u = [1 / r["rv_pub"] for r in ref["points"]]
        y = [r["y"] for r in ref["points"]]
        ax.plot(u, y, MRK[fam], color=COL[fam],mec = EDG[fam] ,ms=8, mew = 1.5, label="sightlines")
        lo, hi = CFG["families"][fam]["rv_range"]
        uu = np.linspace(1 / 8, 1 / 1.5, 50)
        cal = (uu >= 1 / hi) & (uu <= 1 / lo)
        a, b = F.ab_full(np.array([xr]), P(fam), fam)
        ax.plot(uu[cal], a + b * uu[cal], color="k", label="this work", lw = 2)
        ax.plot(uu, a + b * uu, color="k", ls=":", lw=2)
        reg = np.array(t6[fam]["regression"])
        i = np.argmin(np.abs(reg[:, 0] - xr))
        ax.plot(uu, reg[i, 1] + reg[i, 2] * uu, color=COL[fam], ls="--", lw=2, label="per-$x$ regression")
        ax.plot(uu, 1 + ref["kbar"] * uu, color=st["color"], ls=st["ls"], lw=2, label=st["label"])   # C14
        ax.tick_params(direction='in', length=5, width=1.5)
        ax.tick_params(direction='in', which='minor', length=3.5, width=1.5)
        ax.yaxis.set_ticks_position("both")
        ax.xaxis.set_ticks_position("both")
        ax.set_title(fam)
        ax.set_xlabel(r"$1/R(V)$")
    axs[0].set_ylabel(r"$A(2400\,\mathrm{\AA})/A(V)$")
    axs[0].legend(frameon=False, fontsize = 17)
    save(fig, "fig3_regression_2400")


# ---------------------------------------------------------------- Fig 4: CCM regression method vs the averages
def fig4():
    # t6 = load("t6_ccm.json")["families"]
    # fig, axs = plt.subplots(2, 3, figsize=(W2, 0.5 * W2), sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1]))
    # x = np.linspace(3.3, XM, 300)
    # for j, fam in enumerate(FAMS):
    #     R = CFG["families"][fam]["rv_nominal"]
    #     xa, ya, ea = F.average(fam, "main")
    #     pr = np.array(t6[fam]["p"])
    #     ax = axs[0, j]
    #     ax.errorbar(xa, ya, yerr=ea, fmt=MRK[fam], color=COL[fam], ms=3, capsize=1.5, elinewidth=0.6, label="published average")
    #     ax.plot(x, curve(fam, x, R, pr), color="k", ls="--", label="CCM-style regression")
    #     ax.plot(x, curve(fam, x, R), color="k", lw=0.7, label="this work")
    #     ax.set_title(f"{fam}, $R(V) = {R:.2f}$", fontsize=8)
    #     a, b = F.ab_full(xa, pr, fam)
    #     axs[1, j].axhline(0, color="0.5", lw=0.6)
    #     axs[1, j].plot(xa, (ya - a - b / R) / ea, MRK[fam], color=COL[fam], ms=3)
    #     axs[1, j].set_xlabel(XL)
    # axs[0, 0].set_ylabel(YL)
    # axs[1, 0].set_ylabel(r"(data $-$ regression)/$\sigma$")
    # axs[0, 0].legend(frameon=False)
    # save(fig, "fig4_ccm_method")
    t6 = load("t6_ccm.json")["families"]
    font = {"family": "sans", "weight": "normal", "size": 18}  
    plt.rc("font", **font)
    fig, axs = plt.subplots(1, 3, figsize=(21, 6))
    fig.subplots_adjust(wspace=0.12)
    fig.subplots_adjust(hspace=0.12)
    x = np.linspace(3.3, XM, 300)
    for j, fam in enumerate(FAMS):
        R = CFG["families"][fam]["rv_nominal"]
        xa, ya, ea = F.average(fam, "main")
        pr = np.array(t6[fam]["p"])
        ax = axs[j]
        for axis in ["top", "bottom", "left", "right"]:
            ax.spines[axis].set_linewidth(1.5)
        ax.errorbar(xa, ya, yerr=ea, fmt=MRK[fam], color=COL[fam], mec=EDG[fam], mew = 1.5, ms=8, capsize=5, label="published average", ecolor = EDG[fam])
        ax.plot(x, curve(fam, x, R, pr), color="k", ls="--", label="CCM-style regression", linewidth = 2)
        ax.plot(x, curve(fam, x, R), color="k", label="this work", linewidth = 2)
        ax.set_title(f"{fam}, $R(V) = {R:.2f}$")
        a, b = F.ab_full(xa, pr, fam)
        # axs[1, j].axhline(0, color="k", linestyle = '--', lw=2)
        # axs[1, j].plot(xa, (ya - a - b / R) / ea, MRK[fam], color=COL[fam], ms=8, mew = 1.5, mec = EDG[fam])
        ax.set_xlabel(XL)
        ax.tick_params(direction='in', length=5, width=1.5)
        ax.tick_params(direction='in', which='minor', length=3.5, width=1.5)
        ax.yaxis.set_ticks_position("both")
        ax.xaxis.set_ticks_position("both")
    axs[0].set_ylabel(YL)
    # axs[1, 0].set_ylabel(r"(data $-$ regression)/$\sigma$")
    axs[0].legend(frameon=False)
    save(fig, "fig4_ccm_method")

# ---------------------------------------------------------------- Fig 5: adopted curves and averages
def fig5():
    t3 = load("t3_summary.json")["variants"]["main"]
    font = {'family': 'sans', 'weight': 'normal', 'size': 18} #Set font type to sans-serif, normal font (not bold) and font size.
    plt.rc('font', **font) #Setting the plot parameters to the ones we've set above
    mpl.rcParams['axes.linewidth'] = 1.5 #Here we set the line width of the axes. 
    fig, axs = plt.subplots(1, 3, figsize=(21, 6))
    fig.subplots_adjust(wspace=0.12)
    x = np.linspace(0.3, 8.7, 500)
    for ax, fam in zip(axs, FAMS):
        for axis in ['top','bottom','left','right']:
            ax.spines[axis].set_linewidth(1.5)
        xa, ya, ea = F.average(fam, "main", full=True)
        R = CFG["families"][fam]["rv_nominal"]
        lo, hi = CFG["families"][fam]["rv_range"]
        shade_beyond(ax)
        ax.errorbar(xa, ya, yerr=ea, fmt=MRK[fam], color=COL[fam], capsize=5, zorder=3)
        ax.plot(x, curve(fam, x, R), color="k", label=f"$R(V) = {R:.2f}$", linewidth = 2)
        ax.plot(x, curve(fam, x, lo), color="k", ls="--", label=f"$R(V) = {lo:g}$", linewidth=2)
        ax.plot(x, curve(fam, x, hi), color="k", ls=":", label=f"$R(V) = {hi:g}$", linewidth=2)
        bs = t3[fam].get("bootstrap")
        if bs:
            for env in bs["envelope"].values():
                ax.fill_between(env["x"], env["p16"], env["p84"], color=COL[fam], alpha=0.25, lw=0)
        ax.set_title(fam)
        ax.set_xlabel(XL)
        ax.set_xlim(0.3, 8.7)
        ax.tick_params(direction='in', length=5, width=1.5)
        ax.tick_params(direction='in', which='minor', length=3.5, width=1.5)
        ax.yaxis.set_ticks_position('both')
        ax.xaxis.set_ticks_position('both')
        ax.legend(frameon=False)
    axs[0].set_ylabel(YL)
    save(fig, "fig5_average_curves")

# ---------------------------------------------------------------- Fig 6: residuals at R_phot
def fig6():
    # t3 = load("t3_summary.json")["variants"]["main"]
    # fig, axs = plt.subplots(3, 1, figsize=(W1, 1.25 * W1), sharex=True)
    # for ax, fam in zip(axs, FAMS):
    #     p = P(fam)
    #     for s in F.sightlines(fam):
    #         m = (s["x"] > F.X_MIN) & (s["x"] <= XM)
    #         a, b = F.ab_full(s["x"][m], p, fam)
    #         ax.plot(s["x"][m], s["y"][m] - a - b / s["rv_pub"], color="0.75", lw=0.3)
    #     sc = t3[fam]["scatter"]
    #     g = np.array(sc["grid"])
    #     ax.fill_between(g, sc["p16"], sc["p84"], color=COL[fam], alpha=0.3, lw=0)
    #     ax.plot(g, sc["median"], color=COL[fam], lw=1.2, label=fam)
    #     ax.axhline(0, color="k", lw=0.5)
    #     ax.set_ylabel(r"$\Delta A(x)/A(V)$")
    #     ax.legend(frameon=False, loc="upper left")
    #     ax.set_ylim(-1.2, 1.2)
    # axs[-1].set_xlabel(XL)
    # axs[-1].set_xlim(3.3, XM)
    # save(fig, "fig6_residuals")
    t3 = load("t3_summary.json")["variants"]["main"]
    font = {'family': 'sans', 'weight': 'normal', 'size': 18} #Set font type to sans-serif, normal font (not bold) and font size.
    plt.rc('font', **font) #Setting the plot parameters to the ones we've set above
    mpl.rcParams['axes.linewidth'] = 1.5 #Here we set the line width of the axes.
    fig, axs = plt.subplots(1, 3, figsize=(21, 6), sharey=True)
    fig.subplots_adjust(wspace=0.09)
    edges = np.arange(F.X_MIN, XM + 0.1, 0.02)
    cent = 0.5 * (edges[:-1] + edges[1:])
    for ax, fam in zip(axs, FAMS):
        for axis in ['top','bottom','left','right']:
            ax.spines[axis].set_linewidth(1.5)
        p = P(fam)
        # print(fam)
        if (fam=='SMC'):
            for s in F.sightlines(fam):
                m = (s["x"] > F.X_MIN) & (s["x"] <= XM)
                a, b = F.ab_full(s["x"][m], p, fam)                
                resid = s["y"][m] - a - b / s["rv_pub"]
                binned, _, _ = binned_statistic(s["x"][m], resid, statistic="mean", bins=edges)
                ax.plot(cent, binned, color="0.75", lw=0.5, alpha=0.5)

                # ax.plot(s["x"][m], s["y"][m] - a - b / s["rv_pub"], color="0.75", lw=0.5, alpha=0.3)
        else:
            for s in F.sightlines(fam):
                            m = (s["x"] > F.X_MIN) & (s["x"] <= XM)
                            a, b = F.ab_full(s["x"][m], p, fam)
                            ax.plot(s["x"][m], s["y"][m] - a - b / s["rv_pub"], color="0.75", lw=0.7, alpha=0.7)
        sc = t3[fam]["scatter"]
        g = np.array(sc["grid"])
        if (fam=='SMC'):
            ax.fill_between(g, sc["p16"], sc["p84"], color=COL[fam], alpha=0.35, lw=0)
        else:
            ax.fill_between(g, sc["p16"], sc["p84"], color=COL[fam], alpha=0.3, lw=0)
        ax.plot(g, sc["median"], color=COL[fam], lw=2.5, label=fam)
        ax.axhline(0, color="k", lw=0.8, ls=":")
        ax.tick_params(direction='in', length=5, width=1.5)
        ax.tick_params(direction='in', which='minor', length=3.5, width=1.5)
        ax.yaxis.set_ticks_position('both')
        ax.xaxis.set_ticks_position('both')
        # ax.set_ylabel(r"$\Delta A(x)/A(V)$")
        ax.legend(frameon=False)
        ax.set_ylim(-1.2, 1.2)
        ax.set_xlabel(XL)
        ax.set_xlim(3.3, XM)
    axs[0].set_ylabel(r"$\Delta A(x)/A(V)$")
    # axs[-1].set_xlabel(XL)
    # axs[-1].set_xlim(3.3, XM)
    save(fig, "fig6_residuals")



# ---------------------------------------------------------------- Fig 7: R(V) recovery in k-space
def fig7():
    # t4 = load("t4_kspace.json")["families"]
    # fig, axs = plt.subplots(1, 3, figsize=(W2, 0.36 * W2))
    # for ax, fam in zip(axs, FAMS):
    #     rows = t4[fam]["per_sightline"]
    #     rp = np.array([r["rv_pub"] for r in rows])
    #     re = np.array([r["rv_err"] for r in rows])
    #     lo, hi = min(rp - re) * 0.9, max(rp + re) * 1.1
    #     lo, hi = min(lo, 1.0), max(hi, 6.0) if fam == "SMC" else max(hi, 4.5)
    #     g = np.linspace(lo, hi, 2)
    #     ax.fill_between(g, 0.9 * g, 1.1 * g, color="0.88", lw=0)
    #     ax.plot(g, g, color="k", lw=0.6)
    #     ax.errorbar(rp, [r["axav_uv"]["rv_fit"] for r in rows], xerr=re, fmt="s", ms=2.5, color="0.55", elinewidth=0.4,
    #                 label=r"$A/A(V)$, UV")
    #     ax.errorbar(rp, [r["k_uv"]["rv_fit"] for r in rows], xerr=re, yerr=[r["k_uv"]["sig"] for r in rows], fmt=MRK[fam],
    #                 ms=3.5, color=COL[fam], elinewidth=0.5, label=r"$E(x-V)/E(B-V)$, UV")
    #     ax.plot(rp, [r["k_optnir"]["rv_fit"] for r in rows], "^", mfc="none", color=COL[fam], ms=4,
    #             label=r"$E(x-V)/E(B-V)$, opt+NIR")
    #     ax.set_xlim(lo, hi)
    #     ax.set_ylim(0.8, 8.2)
    #     ax.set_title(fam, fontsize=8)
    #     ax.set_xlabel(r"photometric $R(V)$")
    # axs[0].set_ylabel(r"best-fit $R(V)$")
    # axs[1].legend(frameon=False, loc="upper left")
    # save(fig, "fig7_rv_recovery_k")
    t4 = load("t4_kspace.json")["families"]
    font = {'family': 'sans', 'weight': 'normal', 'size': 18} #Set font type to sans-serif, normal font (not bold) and font size.
    plt.rc('font', **font) #Setting the plot parameters to the ones we've set above
    mpl.rcParams['axes.linewidth'] = 1.5 #Here we set the line width of the axes.
    fig, axs = plt.subplots(1, 3, figsize=(21, 6))
    fig.subplots_adjust(wspace=0.12)
    for ax, fam in zip(axs, FAMS):
        for axis in ['top','bottom','left','right']:
            ax.spines[axis].set_linewidth(1.5)        
        rows = t4[fam]["per_sightline"]
        rp = np.array([r["rv_pub"] for r in rows])
        re = np.array([r["rv_err"] for r in rows])
        lo, hi = min(rp - re) * 0.9, max(rp + re) * 1.1
        lo, hi = min(lo, 1.0), max(hi, 6.0) if fam == "SMC" else max(hi, 4.5)
        g = np.linspace(lo, hi, 2)
        ax.fill_between(g, 0.9 * g, 1.1 * g, color=COL[fam], lw=0, alpha = 0.2)
        ax.plot(g, g, color="k", lw=2.5)
        ax.errorbar(rp, [r["axav_uv"]["rv_fit"] for r in rows], xerr=re, fmt="s", ms=8.5, color="0.55",
                    label=r"$A/A(V)$, UV")
        ax.errorbar(rp, [r["k_uv"]["rv_fit"] for r in rows], xerr=re, yerr=[r["k_uv"]["sig"] for r in rows], fmt=MRK[fam],
                    ms=8.5, color=COL[fam], mec=EDG[fam],  mew=1.5, label=r"$E(x-V)/E(B-V)$, UV")
        ax.plot(rp, [r["k_optnir"]["rv_fit"] for r in rows], "^", mfc="none", color=COL[fam], ms=9, mew = 1.5, mec=EDG[fam], 
                label=r"$E(x-V)/E(B-V)$, opt+NIR")
        ax.tick_params(direction='in', length=5, width=1.5)
        ax.tick_params(direction='in', which='minor', length=3.5, width=1.5)
        ax.yaxis.set_ticks_position('both')
        ax.xaxis.set_ticks_position('both')
        # ax.set_xlim(lo, hi)
        # ax.set_ylim(0.8, 8.2)
        ax.set_title(fam)
        ax.set_xlabel(r"photometric $R(V)$")
    axs[0].set_ylabel(r"best-fit $R(V)$")
    axs[1].legend(frameon=False)
    save(fig, "fig7_rv_recovery_k")


# ---------------------------------------------------------------- Fig 8: AzV 456 worked example
def fig8():
    """C12: AzV 456 in E(x-V)/E(B-V) with the (b) best-fit curves (k = R (a - 1) + b, UV fit), residuals in the same units."""
    c = load("t7_external.json")["azv456_c12"]
    b = c["binned_k"]
    xb, kb, eb = map(np.array, (b["x"], b["y"], b["e"]))
    font = {"family": "sans", "weight": "normal", "size": 13}  
    plt.rc("font", **font)
    fig, axs = plt.subplots(2, 1, figsize=(6, 8), sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1]))
    fig.subplots_adjust(hspace=0.12)
    # fig, axs = plt.subplots(2, 1, figsize=(W1, 1.05 * W1), sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1]))
    x = np.linspace(3.3, 8.7, 400)
    sty = {"SMC": ("-.", COL["SMC"]), "LMC": ("--", COL["LMC"]), "LMC2": ("-", COL["LMC2"]), "CCM89": (":", "#7d3c98")}
    from t7_external import ccm_ab

    def kmod(name, xx, R):
        aa, bb = ccm_ab(xx) if name == "CCM89" else F.ab_full(xx, P(name), name)
        return R * (aa - 1) + bb

    m = xb > 3.3
    axs[0].errorbar(xb[m], kb[m], yerr=eb[m], fmt="o", ms=2.5, color="0.55", elinewidth=0.6)
    for name in sorted(c["fits"], key=lambda q: c["fits"][q]["uv"]["chi2"]):
        R = c["fits"][name]["uv"]["rv_fit"]
        lab = ("Milky Way (CCM)" if name == "CCM89" else name) + f", $R(V)={R:.2f}$"
        axs[0].plot(x, kmod(name, x, R), ls=sty[name][0], color=sty[name][1], label=lab, lw = 1.8)
        axs[1].plot(xb[m], kb[m] - kmod(name, xb[m], R), ls=sty[name][0], color=sty[name][1], lw=1.8)
    for ax in axs:
        shade_beyond(ax)
    axs[1].axhline(0, color="k", lw=0.5)
    axs[0].set_ylabel(r"$E(x-V)/E(B-V)$")
    axs[1].set_ylabel("residual")
    axs[1].set_xlabel(XL)
    axs[0].tick_params(direction='in', length=5, width=1.5)
    axs[0].tick_params(direction='in', which='minor', length=3.5, width=1.5)
    axs[0].yaxis.set_ticks_position('both')
    axs[0].xaxis.set_ticks_position('both')
    axs[1].tick_params(direction='in', length=5, width=1.5)
    axs[1].tick_params(direction='in', which='minor', length=3.5, width=1.5)
    axs[1].yaxis.set_ticks_position('both')
    axs[1].xaxis.set_ticks_position('both')
    axs[1].axhline(0, color="k", lw=0.5)
    axs[0].set_ylabel(YL)
    axs[1].set_ylabel("Residual")
    axs[1].set_xlabel(XL)
    axs[1].set_xlim(3.3, 8.7)
    axs[1].set_xlim(3.3, 8.7)
    axs[0].legend(frameon=False, fontsize = 12.5)
    save(fig, "fig8_azv456")


# ---------------------------------------------------------------- Figs B1-B3: sightlines
def figB(fam, name, extra=()):
    # S = F.sightlines(fam) + [s for s in extra]
    # rec = adopt.adopted(fam)
    # fits = {r["name"]: r["rv_fit"] for r in rec["per_sightline"]}
    # n = len(S)
    # nc = 4 if n > 9 else 3
    # nr = int(np.ceil(n / nc))
    # fig, axs = plt.subplots(nr, nc, figsize=(W2, 0.25 * W2 * nr), sharex=True, squeeze=False)
    # fig.subplots_adjust(hspace=0.3, wspace=0.3)
    # x = np.linspace(0.3, 8.7, 400)
    # for ax, s in zip(axs.flat, S):
    #     if s["name"] in fits:
    #         R = fits[s["name"]]
    #     else:      # reference-only sightline: fitted here, not used in the calibration
    #         R = F.Pack([s], XM).fit(P(fam), fam)[0][0]
    #     shade_beyond(ax)
    #     ax.plot(s["x"], s["y"], ".", ms=1.2, color=COL[fam], alpha=0.6)
    #     ax.plot(x, curve(fam, x, R), color="k", lw=0.8)
    #     ax.plot(x, curve(fam, x, s["rv_pub"]), color="k", lw=0.6, ls="--")
    #     tag = "" if s["name"] in fits else " (not used)"
    #     ax.set_title(nice(s["name"]).replace("~", " ").replace("$-$", "\u2212") + tag, fontsize=7, pad=2)
    #     ax.text(0.97, 0.05, f"$R_{{\\rm fit}} = {R:.2f}$\n$R_{{\\rm phot}} = {s['rv_pub']:.2f}$", transform=ax.transAxes,
    #             ha="right", va="bottom", fontsize=6)
    # for ax in axs.flat[n:]:
    #     ax.axis("off")
    # for ax in axs[-1]:
    #     ax.set_xlabel(XL)
    # for ax in axs[:, 0]:
    #     ax.set_ylabel(YL)
    # save(fig, name)
    S = F.sightlines(fam) + [s for s in extra]
    rec = adopt.adopted(fam)
    fits = {r["name"]: r["rv_fit"] for r in rec["per_sightline"]}
    n = len(S)
    # nc = 4 if n > 9 else 3
    nc = 3
    nr = int(np.ceil(n / nc))
    fig, axs = plt.subplots(nr, nc, figsize=(W2, 0.3 * W2 * nr), sharex=True) # LMC and LMC2
    # fig, axs = plt.subplots(nr, nc, figsize=(W2, 0.23 * W2 * nr), sharex=True)
    # fig.subplots_adjust(hspace=0.3, wspace=0.3)
    x = np.linspace(0.3, 8.7, 400)
    for ax, s in zip(axs.flat, S):
        for axis in ["top", "bottom", "left", "right"]:
            ax.spines[axis].set_linewidth(0.8)
        if s["name"] in fits:
            R = fits[s["name"]]
        else:      # reference-only sightline: fitted here, not used in the calibration
            R = F.Pack([s], XM).fit(P(fam), fam)[0][0]
        shade_beyond(ax)
        ax.plot(s["x"], s["y"], ".", ms=1.2, color=COL[fam], alpha=0.6)
        ax.plot(x, curve(fam, x, R), color="k", lw=0.8)
        ax.plot(x, curve(fam, x, s["rv_pub"]), color="k", lw=0.6, ls="--")
        tag = "" if s["name"] in fits else " (not used)"
        ax.set_title(nice(s["name"]).replace("~", " ").replace("$-$", "\u2212") + tag, fontsize=7, pad=2)
        ax.text(0.97, 0.05, f"$R_{{\\rm fit}} = {R:.2f}$\n$R_{{\\rm phot}} = {s['rv_pub']:.2f}$", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=7)
        ax.yaxis.set_ticks_position('both')
        ax.xaxis.set_ticks_position('both')
        ax.tick_params(direction='in', length=3, width=1)
        ax.tick_params(direction='in', which='minor', length=2, width=1)
        ax.yaxis.set_ticks_position('both')
        ax.set_xlim(right=9.3)
    for ax in axs.flat[n:]:
        ax.axis("off")
    for ax in axs[-1]:
        ax.set_xlabel(XL, fontsize = 7)
    for ax in axs[:, 0]:
        ax.set_ylabel(YL, fontsize = 7)
    save(fig, name)

def figs_B():
    figB("LMC", "figB1_lmc_sightlines")
    pub = F.published_rv("LMC2")
    r = pub[pub.sightline == "Sk 69 256"].iloc[0]
    import pandas as pd                        # Sk -69 256 (excluded): digitised E(x-V)/E(B-V), kept for this panel only
    d = pd.read_csv(F.DATA / "reference" / "lmc2_Sk_69_256_digitised_k.csv", float_precision="round_trip")
    R0 = float(r.rv_pub)
    ref = dict(name="Sk 69 256", x=d.x.values, y=d.k.values / R0 + 1, e=None, k=d.k.values, unc=None, band=None,
               rv_pub=R0, rv_err=float(r.rv_pub_err), n_cut=0)
    figB("LMC2", "figB2_lmc2_sightlines", extra=[ref])
    figB("SMC", "figB3_smc_sightlines")


# ---------------------------------------------------------------- permutation test (T5.2)
def fig_perm():
    t5 = load("t5_null.json")["families"]
    if any(t5[f]["permutation"] is None for f in FAMS):
        print("fig_perm: permutation runs incomplete; skipped")
        return
    t3 = load("t3_summary.json")["variants"]["main"]
    fig, axs = plt.subplots(2, 3, figsize=(W2, 0.55 * W2))
    fig.subplots_adjust(hspace=0.5, wspace=0.3)
    for j, fam in enumerate(FAMS):
        pm = t5[fam]["permutation"]
        for i, (vals, real, lab) in enumerate(((pm["values"], t3[fam]["dR"], r"$A/A(V)$"),
                                               (pm["values_k"], t3[fam]["dR_k"], r"$E(x-V)/E(B-V)$"))):
            ax = axs[i, j]
            ax.hist(100 * np.array(vals), bins=25, color=COL[fam], alpha=0.6)
            ax.axvline(100 * real, color="k", lw=1.0)
            ax.set_xlabel(r"$\Delta_R$ (%), " + lab)
            if i == 0:
                ax.set_title(fam, fontsize=8)
    for ax in axs[:, 0]:
        ax.set_ylabel("permutations")
    save(fig, "fig_permutation")


def run():
    for f in (fig2, fig3, fig4, fig5, fig6, fig7, fig8, figs_B, fig_perm):
        f()
        print("done", f.__name__)


if __name__ == "__main__":
    run()
