"""Readers for the raw inputs used by the audit and the k-space fits.

- G24 FITS (Zenodo 11187458): E(lambda-V)/E(B-V) ('elvebv'), photometric bands + IUE (or STIS for the average).
- G03 arXiv tables (A2 sample, A3 FM90 parameters, A4 averages), parsed to CSV in revision_inputs/g03_arxiv/tables.
- Sandhya's original analysis tree (digitised G03 curves in k-space, before conversion to A/A(V)).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from lib import CFG, ROOT, path_from_cfg

G24 = path_from_cfg("g24_dir")
G03 = path_from_cfg("g03_dir") / "tables"
SRC = path_from_cfg("sandhya_source_dir")


def g24(name, kind="forecor", keep_flagged=False):
    """One G24 sightline. Returns (DataFrame[x, k, unc, npts, src, band], header dict).
    kind: 'forecor' (used by the paper), 'plain' (no foreground correction), 'plus'/'minus'.
    keep_flagged: also return rows with NPTS == 0 (G24: no valid measurement; UNC = 0 there)."""
    from astropy.io import fits
    suffix = {"forecor": "_ext_forecor_FM90", "plain": "_ext_FM90",
              "plus": "_ext_forecor_plus_FM90", "minus": "_ext_forecor_minus_FM90"}[kind]
    f = G24 / f"{name}{suffix}.fits"
    if not f.exists():
        raise FileNotFoundError(f)
    with fits.open(f) as h:
        hdr = {k: h[0].header[k] for k in h[0].header if k not in ("COMMENT", "HISTORY", "")}
        parts = []
        for e in h[1:]:
            if e.name == "MODEXT":
                continue
            d = e.data
            wl = np.asarray(d["WAVELENGTH"], float)
            parts.append(pd.DataFrame({
                "x": 1.0 / wl, "k": np.asarray(d["EXT"], float), "unc": np.asarray(d["UNC"], float),
                "npts": np.asarray(d["NPTS"], float), "src": e.name,
                "band": (np.asarray(d["NAME"]).astype(str) if "NAME" in d.columns.names else ""),
            }))
    t = pd.concat(parts, ignore_index=True)
    good = np.isfinite(t.k) if keep_flagged else (np.isfinite(t.k) & (t.npts > 0))
    t = t[good].sort_values("x").reset_index(drop=True)
    return t, hdr


def g24_names():
    return sorted(p.name.replace("_ext_forecor_FM90.fits", "") for p in G24.glob("*_ext_forecor_FM90.fits"))


def g03_table(which):
    f = {"sample": "g03_sample.csv", "fm90": "g03_fm90_params.csv", "avg": "g03_average_curves.csv"}[which]
    return pd.read_csv(G03 / f, dtype=str)


def num(s):
    return pd.to_numeric(s, errors="coerce")


def fm90_k(x, c1, c2, c3, c4, x0, gamma):
    """FM90 E(x-V)/E(B-V)."""
    x = np.asarray(x, float)
    d = x ** 2 / ((x ** 2 - x0 ** 2) ** 2 + (x * gamma) ** 2)
    y = x - 5.9
    f = np.where(x >= 5.9, 0.5392 * y ** 2 + 0.05644 * y ** 3, 0.0)
    return c1 + c2 * x + c3 * d + c4 * f


def digitised_raw(family, star):
    """Sandhya's plot-digitiser output for a G03 sightline: x and E(x-V)/E(B-V) (column ' y')."""
    sub = {"LMC": "LMC Fitting Codes/LMC plot digitizer", "LMC2": "LMC2 Fitting Codes/LMC2 plot digitizer"}[family]
    # Sandhya's raw file for G03's Sk -68 155 is named 'Sk 68 115' (see build_data.py note)
    fname = "Sk 68 115" if (family == "LMC2" and star == "Sk 68 155") else star
    f = SRC / sub / "Raw Sightline data" / f"{fname}.csv"
    if not f.exists():
        raise FileNotFoundError(f)
    d = pd.read_csv(f)
    d.columns = [c.strip() for c in d.columns]
    return d.rename(columns={"y": "k"})[["x", "k"]].sort_values("x").reset_index(drop=True)


def norm_star(s):
    """'Sk -69 206' / 'Sk 69 206' / 'Sk_69_206' -> 'Sk 69 206'."""
    return " ".join(str(s).replace("_", " ").replace("−", "-").replace("-", "").split())
