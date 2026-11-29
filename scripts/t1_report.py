"""T1 report: the draft-vs-reproduced table for every mapped prose number, plus an automatic cell-by-cell check
of Tables 1, 2, 3 and 5 against the re-computed values. Writes out/t1_table.md and out/t1_report.json.

A claimed status in t1_map.yaml is verified: OK must equal the draft-coefficient value at the printed precision;
STALE-v21 must equal the v21 value and not the draft value. Failures are listed, not hidden.
"""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd
import yaml

from lib import CFG, OUT, REV, path_from_cfg, write_json

CAT = pd.read_csv(REV / "inputs" / "draft_numbers.csv").set_index("id")
T1 = json.loads((OUT / "t1_values.json").read_text())
T2 = json.loads((OUT / "t2_audit.json").read_text())
AUTOCAL = path_from_cfg("autocal_dir")
LEDGER = pd.read_csv(AUTOCAL / "package" / "numbers_ledger.csv").set_index("id")


def _resolve_dotted(path):
    """resolve() with keys that themselves contain dots: try longest-prefix matches."""
    if path is None:
        return None
    if path.startswith("ledger."):
        return float(LEDGER.loc[path.split(".", 1)[1], "recomputed_value"])
    if path.startswith("autocal_bestseed_chi2:"):
        fam = path.split(":")[1]
        d = json.loads((AUTOCAL / "results/autocal" / f"{fam}_summary.json").read_text())["dev_uv"]
        return float(d["chi2_seeds"][int(np.argmin(d["mad_seeds"]))])
    root, rest = path.split(".", 1)
    obj = {"t1": T1, "t2": T2}[root]
    parts = rest.split(".")
    i = 0
    while i < len(parts):
        for j in range(len(parts), i, -1):
            key = ".".join(parts[i:j])
            m = re.match(r"(.+)\[(.+)\]$", key)
            if m and isinstance(obj, dict) and m.group(1) in obj:
                obj = next(r for r in obj[m.group(1)] if r["sightline"] == m.group(2))
                i = j
                break
            if isinstance(obj, dict) and key in obj:
                obj = obj[key]
                i = j
                break
        else:
            raise KeyError(f"{path}: cannot resolve at {'.'.join(parts[i:])}")
    return obj


def leading_number(s):
    m = re.search(r"[-+]?\d*\.?\d+", str(s).replace("−", "-"))
    return (float(m.group()), len(m.group().split(".")[1]) if "." in m.group() else 0) if m else (None, None)


def matches(draft_val, computed, scale=1.0, approx=False):
    """Equal at the printed precision; approx: |computed| within 15 % of the printed value ('about', 'within')."""
    v, dp = leading_number(draft_val)
    if v is None or computed is None or isinstance(computed, (list, dict, str, bool)):
        return None
    c = float(computed) * scale
    if approx:
        return bool(abs(abs(c) - abs(v)) <= 0.15 * abs(v) or (("within" in str(draft_val)) and abs(c) <= abs(v)))
    return bool(abs(round(c, dp) - v) < 0.5 * 10 ** -dp)


def prose_table():
    items = yaml.safe_load((REV / "t1_map.yaml").read_text())
    rows, problems = [], []
    for it in items:
        sc, ap, chk = it.get("scale", 1.0), it.get("approx", False), it.get("check", True)
        for i in it["ids"]:
            per = (it.get("per") or {}).get(i)
            if isinstance(per, list):
                now, v21 = _resolve_dotted(per[0]), _resolve_dotted(per[1])
            elif per:
                now, v21 = _resolve_dotted(per), None
            else:
                now, v21 = _resolve_dotted(it.get("now")), _resolve_dotted(it.get("v21"))
            c = CAT.loc[i]
            ok_now, ok_v21 = matches(c.value, now, sc, ap), matches(c.value, v21, sc, ap)
            st = it["status"]
            if chk and st == "OK" and ok_now is not True:
                problems.append(f"{i}: claimed OK but draft {c.value} vs {now}")
            if chk and st == "STALE-v21" and not (ok_v21 and not ok_now):
                problems.append(f"{i}: claimed STALE-v21 but draft {c.value}, now {now}, v21 {v21}")
            fmt = lambda v: "" if v is None else (f"{v * sc:.4g}" if isinstance(v, (int, float)) else
                                                  (str(v)[:40] if not isinstance(v, list) else "see T2"))
            rows.append(dict(id=i, line=int(c.line), location=c.location, quantity=it["q"], draft=str(c.value),
                             reproduced_draft_coeffs=fmt(now), v21_coeffs=fmt(v21), status=st, why=it["why"]))
    return pd.DataFrame(rows), problems


ROWMAP = {"2dFS 413": "2dfs0413", "2dFS 626": "2dfs0626", "2dFS 662": "2dfs0662", "2dFS 699": "2dfs0699",
          "2dFS 3014": "2dfs3014", "2dFS 3171": "2dfs3171", "BBB-SMC 280": "bbb-smc280", "MR12 Star 9": "mr12-star09",
          "SMC 5-398": "smc5-000398", "SMC 5-3739": "smc5-003739", "SMC 5-79264": "smc5-079264"}
COLMAP = {"Photometric R(V)": "rv_pub", "R(V)_UV": "rv_uv", "DeltaR(V)_UV %": "d_uv", "R(V)_opt": "rv_opt",
          "DeltaR(V)_opt %": "d_opt", "CCM R(V)_UV": "rv_uv_mw", "chi2_fixed": "chi2_fixed", "chi2_fit": "chi2_fitted",
          "RMS_fixed": "rms_fixed", "RMS_fit": "rms_fitted"}
T2COL = {"Best-fit R(V)": "rv_bestfit", "chi2_all": "redchi2_all", "chi2_UV": "redchi2_uv", "x_chi2": "worst_x",
         "chi2_x fraction": "worst_frac", "chi2_x removed": "redchi2_all_nolargest"}


def table_checks():
    out = {}
    cells = CAT[CAT.location.str.startswith(("Table 1", "Table 2", "Table 3", "Table 5"))]
    res = []
    for i, c in cells.iterrows():
        m = re.match(r"(Table \d) \(row (.*); col (.*)\)", c.location)
        if not m:
            continue
        tab, row, col = m.groups()
        comp = None
        try:
            if tab == "Table 1":
                fam, idx = row, ["a1", "a2", "a3", "fa1", "fa2", "b1", "b2", "b3", "fb1", "fb2", "gamma"].index(col)
                src = CFG["draft_table1"][fam]
                comp = (src["a"] + src["b"] + [src["gamma"]])[idx]
            elif tab == "Table 2" and col in T2COL:
                comp = T1["draft"]["averages"][row][T2COL[col]]
            elif tab == "Table 3":
                fam = {"LMC2 (this work)": "LMC2", "LMC (this work)": "LMC", "SMC (this work)": "SMC",
                       "Milky Way (CCM)": "CCM89"}[row]
                comp = T1["draft"]["azv456"][fam]["rv" if col.startswith("Best") else "chi2"]
            elif tab == "Table 5":
                fam, name = row.split(" ", 1)
                key = ROWMAP.get(name, name.replace("AzV ", "azv").replace("-", ""))
                key = " ".join(key.split())
                r = next(x for x in T1["draft"]["sightlines"][fam] if x["sightline"].lower() == key.lower())
                comp = r[COLMAP[col]]
        except (StopIteration, KeyError, ValueError):
            comp = None
        ok = matches(c.value, comp)
        res.append(dict(id=i, table=tab, row=row, col=col, draft=c.value, computed=comp, match=ok))
    t = pd.DataFrame(res)
    for tab, g in t.groupby("table"):
        out[tab] = dict(cells=len(g), checked=int(g.match.notna().sum()), match=int((g.match == True).sum()),
                        mismatch=g[g.match == False][["id", "row", "col", "draft", "computed"]].to_dict("records"),
                        unchecked=g[g.match.isna()][["id", "row", "col", "draft"]].to_dict("records"))
    return out


def run():
    prose, problems = prose_table()
    tables = table_checks()
    mapped = set(prose.id)
    scope = CAT[CAT.location.str.match(r"^(Abstract|Sec [2-7]|Fig|App|Summary)") &
                ~CAT.quantity.str.contains(r"\[external\]", regex=True)]
    unmapped = scope[~scope.index.isin(mapped)]
    write_json(OUT / "t1_report.json", dict(prose=prose.to_dict("records"), status_check_problems=problems,
                                            tables=tables, unmapped=unmapped.reset_index()[["id", "line", "location", "quantity", "value"]].to_dict("records")))
    md = ["| id | line | location | quantity | draft | reproduced (draft Table 1) | v21 SMC | status | explanation |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in prose.sort_values("line").itertuples():
        md.append(f"| {r.id} | {r.line} | {r.location} | {r.quantity} | {r.draft} | {r.reproduced_draft_coeffs} | "
                  f"{r.v21_coeffs} | {r.status} | {r.why} |")
    (OUT / "t1_table.md").write_text("\n".join(md) + "\n")
    print("status problems:", problems or "none")
    for tab, s in tables.items():
        print(tab, {k: v for k, v in s.items() if k not in ("mismatch", "unchecked")}, "mismatches:", s["mismatch"][:6])
    print("unmapped in scope:", len(unmapped))
    print(prose.status.value_counts().to_dict())


if __name__ == "__main__":
    run()
