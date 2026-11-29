"""Builds REVISION_REPORT.md from report_template.md. Every number in the report comes from a placeholder
{{path|fmt}} resolved against the stage outputs (out/*.json), never typed by hand.

Paths: t0.<..> out/t0_inventory.json; t1.<..> out/t1_values.json; t1r.<..> out/t1_report.json;
       t2.<..> out/t2_audit.json; cfg.<..> config.yaml; n.<key> the stage number registries. Keys containing dots are matched greedily.
Formats: Python format specs ('.2f', 'd', '.3g'); '%' multiplies by 100 and uses .1f; 'len' gives a length.
"""
from __future__ import annotations

import json
import re

import pandas as pd

from lib import CFG, OUT, REV

SRC = {"t0": "t0_inventory.json", "t1": "t1_values.json", "t1r": "t1_report.json", "t2": "t2_audit.json",
       "t3": "t3_summary.json", "t4": "t4_kspace.json", "t5": "t5_null.json", "t6": "t6_ccm.json", "t7": "t7_external.json",
       "t8c": "t8_check.json", "t9e": "t9_edits_check.json", "t5i": "t5_injection.json",
       "t8p": "t8_check_preview.json"}


def load():
    d = {k: json.loads((OUT / f).read_text()) for k, f in SRC.items() if (OUT / f).exists()}
    d["cfg"] = CFG
    d["n"], d["nt"] = {}, {}
    for f in OUT.glob("*_numbers.json"):
        num = json.loads(f.read_text())["numbers"]
        d["n"].update({k: v["value"] for k, v in num.items()})
        d["nt"].update({k: v["text"] for k, v in num.items()})
    return d


def get(data, path):
    root, rest = path.split(".", 1)
    obj = data[root]
    parts = rest.split(".")
    i = 0
    while i < len(parts):
        for j in range(len(parts), i, -1):
            key = ".".join(parts[i:j])
            m = re.match(r"(.+)\[(.+)\]$", key)
            if m and isinstance(obj, dict) and m.group(1) in obj:
                obj = next(r for r in obj[m.group(1)] if str(r.get("sightline")) == m.group(2))
                i = j
                break
            if isinstance(obj, dict) and key in obj:
                obj = obj[key]
                i = j
                break
            if isinstance(obj, list) and key.isdigit():
                obj = obj[int(key)]
                i = j
                break
        else:
            raise KeyError(f"{path}: cannot resolve at {'.'.join(parts[i:])}")
    return obj


def fmt(v, spec):
    if isinstance(v, (list, dict)) and not v and spec != "len":
        return "none"
    if spec == "len":
        return str(len(v))
    if spec == "%":
        return f"{100 * v:.1f}"
    if spec.startswith("%"):
        return format(100 * v, spec[1:])
    if spec == "abs":
        return f"{abs(v):.2f}"
    return format(v, spec) if spec else str(v)


def render(text, data):
    def sub(m):
        path, _, spec = m.group(1).partition("|")
        try:
            return fmt(get(data, path.strip()), spec.strip())
        except (KeyError, StopIteration):
            if path.strip().startswith(("nt.", "t5i.")):
                return "**pending**"          # registry value not yet computed (e.g. bootstrap still running)
            raise
    return re.sub(r"\{\{(.+?)\}\}", sub, text)


def tables(data):
    """Generated blocks inserted at <<NAME>> markers."""
    blocks = {}
    if "t1r" in data:
        prose = pd.DataFrame(data["t1r"]["prose"])
        counts = prose.status.value_counts()
        blocks["T1_STATUS_COUNTS"] = "\n".join(f"| {k} | {v} |" for k, v in counts.items())
        blocks["T1_TABLE"] = (OUT / "t1_table.md").read_text()
        rows = []
        for tab, s in data["t1r"]["tables"].items():
            mm = "; ".join(f"{m['id']} {m['row']} / {m['col']}: draft {m['draft']}, computed {m['computed']:.4g}"
                           for m in s["mismatch"]) or "none"
            rows.append(f"| {tab} | {s['cells']} | {s['checked']} | {s['match']} | {mm} |")
        blocks["T1_TABLE_CHECKS"] = "\n".join(rows)
        for st in ["STALE-v21", "CONFLICT", "MISLABEL", "UNVERIFIED"]:
            sub = prose[prose.status == st].groupby(["quantity", "why"], sort=False)
            blocks[f"T1_{st.replace('-', '_')}"] = "\n".join(
                f"- **{q}** ({', '.join(g.id)}; draft {', '.join(g.draft)}). {w}" for (q, w), g in sub)
    if "t2" in data:
        b = pd.DataFrame(data["t2"]["T2.1+T2.3"]["bands"])
        cols = ["sightline", "J", "H", "K", "iue_kept", "iue_kept_flagged_npts0", "iue_cut_frac",
                "iue_cut_above_truncation_unflagged", "x_last_kept"]
        blocks["T2_BANDS"] = b[cols].to_markdown(index=False, floatfmt=".3f")
        v = data["t2"]["T2.2"]["variants"]
        blocks["T2_STAR9"] = "\n".join(
            f"| {k} | {r['n']} | {r['dR_uv']:.2f} | {r['median_chi2_fixed']:.3f} | {r['n_chi2_lt2']} | {r['any_rv_bound']} |"
            for k, r in v.items())
        e = data["t2"]["T2.9+T2.10"]
        blocks["T2_ERRS"] = "\n".join(
            f"| {k} | {e[k]['dR_uv']:.2f} | {e[k]['median_chi2_fixed']:.3f} | {e[k]['n_chi2_lt2']} | {e[k]['any_rv_bound']} |"
            for k in ["baseline", "no_npts0", "stat_err", "no_npts0_stat_err"] if "dR_uv" in e[k])
        rows = []
        for fam in ("LMC", "LMC2"):
            for r in data["t2"]["T2.8"][fam]["per_sightline"]:
                if "n" in r:
                    rows.append(f"| {fam} | {r['sightline']} | {r['n']} | {r['mean_axav']:+.3f} | {r['rms_axav']:.3f} | "
                                f"{r['mean_k']:+.3f} | {r['rms_k']:.3f} | {'yes' if r['in_repo'] else 'no'} |")
        blocks["T2_DIG"] = "\n".join(rows)
        rows = []
        for k in ["LMC_K", "LMC2_H", "LMC2_K"]:
            r = data["t2"]["T2.6"][k]
            rows.append(f"| {k.replace('_', ' ')} | {r['g03_printed']} | {r['mean']:.3f} +- {r['sem']:.3f} (n = {r['n']}) |")
        blocks["T2_NIR"] = "\n".join(rows)
    if "t3" in data:
        import yaml
        cat = pd.read_csv(REV / "inputs" / "draft_numbers.csv", dtype=str).set_index("id")
        rows = []
        for e in yaml.safe_load((REV / "t9_oldnew.yaml").read_text()):
            dv = "; ".join(f"{cat.loc[i, 'value']} ({cat.loc[i, 'location']})" for i in e["ids"] if i in cat.index)
            new = data["nt"].get(e["new"], "**missing**")
            rows.append(f"| {e['quantity']} | {dv} | {new} | `{e['new']}` | {e['why']} |")
        blocks["OLD_NEW"] = "\n".join(rows)
        t3 = data["t3"]
        rows = []
        for var, fams in t3["variants"].items():
            for fam, r in fams.items():
                rows.append(f"| {var} | {fam} | {r['adopted_seed']} | {100 * r['dR']:.2f} | {100 * r['dR_seed_range'][0]:.2f}–"
                            f"{100 * r['dR_seed_range'][1]:.2f} | {100 * r['dR_k']:.1f} | {r['chi2_min']:.4f} | {r['chi2']:.4f} | "
                            f"{100 * r['curve_seed_maxrel']:.1f} | {', '.join(r['flags']) or 'none'} |")
        blocks["T3_RUNS"] = "\n".join(rows)
        rows = []
        for fam, r in t3["variants"]["main"].items():
            a, b, g = r["table1"]["a"], r["table1"]["b"], r["table1"]["gamma"]
            rows.append(f"| {fam} new | " + " | ".join(f"{v:.5g}" for v in a + b + [g]) + " |")
            dt = CFG["draft_table1"][fam]
            rows.append(f"| {fam} draft | " + " | ".join(f"{v:.5g}" for v in dt["a"] + dt["b"] + [dt["gamma"]]) + " |")
        blocks["T3_COEFS"] = "\n".join(rows)
        st = t3["stops"]
        blocks["T3_STOPS"] = "\n".join(f"| {x['family']} | {x['variant']} | {x['stage']} | {x.get('leave') or ''} | {x['seed']} | "
                                        f"{x['flag']} | {'yes' if x['adopted'] else 'no'} |" for x in st) or "| none |"
        rows = []
        for fam, r in t3["variants"]["main"].items():
            for f in r["loo"]["folds"]:
                rows.append(f"| {fam} | {f['name']} | {f['seed']} | {100 * f['dev']:+.1f} | {100 * f['dev_k']:+.1f} | "
                            f"{100 * f['in_sample_dR']:.2f} | {', '.join(f['flags']) or ''} |")
        blocks["T6_LOO"] = "\n".join(rows)
    if "t7" in data:
        rows = []
        for r in data["t7"]["noncal"]:
            k = r["k"]
            fx = " ".join(f"{m}: {v['rv_fit']:.2f} / {v['chi2']:.1f}" for m, v in k["fits"].items())
            ax = "n/a: " + r.get("axav_reason", "") if r["axav"] is None else r["axav"]["best"]
            rows.append(f"| {r['name']} | {r['g24_class']} | {r['rv_g24']:.2f} ± {r['rv_g24_err']:.2f} | {k['best']} | {fx} | {ax} |")
        blocks["T7_EXT"] = "\n".join(rows)
    if "t8c" in data:
        c = data["t8c"]
        if c.get("skipped"):
            blocks["T8_CHECK"] = f"- SKIPPED: {c['reason']}"
        else:
            blocks["T8_CHECK"] = (f"- Manuscript checked: `{c['manuscript']}`\n- Macros in numbers.tex: {c['n_macros']}; used in the "
                              f"manuscript: {c['n_used']}\n- Literal numbers outside tables and comments: {c['n_literals']} "
                              f"(listed in `out/t8_check.json` with line numbers)\n- Registry-style macros used but not in numbers.tex: "
                              f"{c.get('registry_like_macros_not_in_numbers_tex', 'n/a')}")
            if "t8p" in data and not data["t8p"].get("skipped"):
                q = data["t8p"]
                blocks["T8_CHECK"] += (f"\n- After the edit package (`{q['manuscript'].split('/revision/')[-1]}`): {q['n_used']} macros used; "
                                       f"{q['n_literals']} literal numbers (`out/t8_check_preview.json`); registry-style macros not in "
                                       f"numbers.tex: {q.get('registry_like_macros_not_in_numbers_tex') or 'none'}")
    if "t0" in data:
        ext = pd.DataFrame(data["t0"]["external_inputs"])
        ext["group"] = ext.path.str.split("/").str[0]
        blocks["T0_EXT"] = "\n".join(f"| {g} | {len(x)} |" for g, x in ext.groupby("group"))
    return blocks


def run():
    data = load()
    text = (REV / "report_template.md").read_text()
    for name, block in tables(data).items():
        text = text.replace(f"<<{name}>>", block)
    out = render(text, data)
    (REV / "REVISION_REPORT.md").write_text(out)
    left = re.findall(r"<<[A-Z0-9_]+>>", out)
    if left:
        raise SystemExit(f"unfilled blocks: {left}")
    # T8.5: proposed README for the repo (applied at Gate 4 with the model files)
    (REV / "README_proposed.md").write_text(render((REV / "README_template.md").read_text(), data))


if __name__ == "__main__":
    run()
