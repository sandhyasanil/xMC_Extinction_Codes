"""T0: environment record and data inventory (with md5 checksums and sources)."""
from __future__ import annotations

import subprocess
import sys

from lib import CFG, OUT, REV, ROOT, md5, path_from_cfg, provenance, write_json

SOURCES = {
    "data/smc_sightlines": "G24 (Zenodo 11187458), converted to A/A(V) by scripts/build_data.py (deleted 20 Oct; in git history)",
    "data/smc_bumps": "G24 bump sightlines, binned to 10 A",
    "data/smc_average_g24.csv": "G24 SMC average curve",
    "data/smc_published_rv.csv": "G24 photometric R(V)",
    "data/smc_bumps_published_rv.csv": "G24 photometric R(V), bump sightlines",
    "data/lmc_sightlines": "G03 LMC average sample, digitised from G03 figs 3-4 (plot digitizer)",
    "data/lmc2_sightlines": "G03 LMC2 supershell sample, digitised from G03 figs 3-4",
    "data/lmc_average_g03.csv": "G03 Table 4 (ApJ) LMC average, hard-coded in build_data.py",
    "data/lmc2_average_g03.csv": "G03 Table 4 (ApJ) LMC2 average, hard-coded in build_data.py",
    "data/lmc_published_rv.csv": "G03 photometric R(V) (Sandhya's 'LMC ext params.xlsx')",
    "data/lmc2_published_rv.csv": "G03 photometric R(V) (Sandhya's 'LMC ext params.xlsx')",
}


def inventory():
    rows = []
    for p in sorted((ROOT / "data").rglob("*")):
        if p.is_file() and not p.name.startswith(".~lock"):
            rel = p.relative_to(ROOT).as_posix()
            src = next((v for k, v in SOURCES.items() if rel.startswith(k)), "UNVERIFIED: source not documented")
            rows.append({"path": rel, "md5": md5(p), "bytes": p.stat().st_size, "source": src})
    ext = []
    for key in ("g24_dir", "g03_dir"):
        d = path_from_cfg(key)
        if not d.exists():
            ext.append({"path": str(d), "md5": None, "source": f"MISSING ({key})"})
            continue
        for p in sorted(d.rglob("*")):
            if p.is_file():
                ext.append({"path": str(p.relative_to(d.parent)), "md5": md5(p), "bytes": p.stat().st_size,
                            "source": key})
    locks = [p.relative_to(ROOT).as_posix() for p in (ROOT / "data").rglob(".~lock*")]
    return rows, ext, locks


def run():
    env = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout
    (REV / "environment.txt").write_text(f"# python {sys.version}\n# {sys.executable}\n" + env)
    rows, ext, locks = inventory()
    out = write_json(OUT / "t0_inventory.json", {"provenance": provenance(), "repo_data": rows,
                                                 "external_inputs": ext, "stray_lock_files": locks})
    print(f"T0: {len(rows)} repo data files, {len(ext)} external input files; lock files: {locks}")
    print(f"wrote {out} and {REV / 'environment.txt'}")


if __name__ == "__main__":
    run()
