"""Shared helpers for the task-04 revision scripts: paths, config, provenance, number registry."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import yaml

REV = Path(__file__).resolve().parent
REPO = REV.parent
# ROOT = where the model files, scripts/ and data/ are read from. The baseline stages (pipeline, T0-T2) set XMC_ROOT to a
# worktree of the a5a8671 baseline (make_all.py), so that they keep reproducing the 29 Oct draft after Gate 4 changed data/.
ROOT = Path(os.environ.get("XMC_ROOT", REPO)).resolve()
OUT = REV / "out"
FIG = REV / "figures"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

CFG = yaml.safe_load((REV / "config.yaml").read_text())


def path_from_cfg(key):
    """Resolve a baseline path from config (relative to the repo root)."""
    return (REPO / CFG["baseline"][key]).resolve()


def md5(path, chunk=1 << 20):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def provenance():
    import scipy
    import astropy
    try:
        import dust_extinction
        de_ver = dust_extinction.__version__
    except ImportError:
        de_ver = None
    git = lambda r, *a: subprocess.check_output(["git", "-C", str(r), *a], text=True).strip()
    return {
        "git_hash": git(REPO, "rev-parse", "HEAD"),
        "git_dirty": bool(git(REPO, "status", "--porcelain")),
        "data_root": "baseline a5a8671 worktree" if ROOT != REPO else "repo",
        "data_root_hash": git(ROOT, "rev-parse", "HEAD"),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "astropy": astropy.__version__,
        "dust_extinction": de_ver,
        "time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


def _clean(o):
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return _clean(o.tolist())
    return o


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_clean(obj), indent=1, allow_nan=True))
    return path


class Registry:
    """Collects the quantities one stage computes. Each entry carries the value, how it was
    computed and, for T1, the draft value(s) it is compared with. Saved to out/<stage>_numbers.json;
    make_all.py merges all stages into numbers.json and numbers.tex."""

    def __init__(self, stage):
        self.stage = stage
        self.items = {}

    def add(self, key, value, *, fmt="{:.3g}", desc="", source="", draft=None, where=None,
            note="", paper=False):
        if key in self.items:
            raise KeyError(f"duplicate number key {key}")
        self.items[key] = dict(value=value, text=(fmt.format(value) if value is not None and
                                                  not isinstance(value, str) else value),
                               desc=desc, source=source, draft=draft, where=where, note=note,
                               paper=paper, stage=self.stage)
        return value

    def save(self):
        return write_json(OUT / f"{self.stage}_numbers.json",
                          {"stage": self.stage, "provenance": provenance(), "numbers": self.items})


def macro_name(key):
    """numbers.json key -> LaTeX macro name (letters only): 'smc_dR_uv' -> 'SmcDRUv'."""
    parts = re.split(r"[^A-Za-z0-9]+", key)
    digits = dict(zip("0123456789", ["Zero", "One", "Two", "Three", "Four", "Five", "Six",
                                     "Seven", "Eight", "Nine"]))
    out = ""
    for p in parts:
        p = "".join(digits.get(c, c) for c in p)
        out += p[:1].upper() + p[1:]
    return out
