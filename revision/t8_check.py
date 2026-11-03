"""T8.6 consistency checker. For a manuscript .tex (default: the draft named in config):
- every macro in numbers.tex: is it used in the manuscript?
- every literal number left in the text (comments, labels, refs, citations, environment options, includegraphics and \\input
  lines skipped): listed with its line, so it can be replaced by a macro or justified (years, equation constants, x breaks).
Usage: python t8_check.py [path/to/manuscript.tex] [--out name.json]. Output: out/t8_check.json (or --out) and a summary
on stdout."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from lib import CFG, OUT, REV, md5, path_from_cfg

NUM = re.compile(r"(?<![A-Za-z\\{_^])[-+]?\d+(?:\.\d+)?(?:\s*\\?%)?")
SKIP_CMDS = re.compile(r"\\(?:label|ref|eqref|cite[pt]?|citetalias|citep|citet|citealt|includegraphics|input|bibliography|"
                       r"bibliographystyle|usepackage|documentclass|begin|end|pubyear|title|author|vspace|hspace|"
                       r"setlength|resizebox)\*?(?:\[[^\]]*\])*\{[^}]*\}")


# Capitalised LaTeX/package/template commands that are not registry macros (for the undefined-macro scan).
NOT_REGISTRY = {"Delta", "Gamma", "Lambda", "Omega", "Phi", "Pi", "Psi", "Sigma", "Theta", "Upsilon", "Xi", "AA", "VAN",
                "VANthebibliography", "DeclareRobustCommand", "large", "Large", "LARGE", "Huge", "S", "P", "L", "O", "H", "Re", "Im"}


def strip(line):
    line = re.sub(r"(?<!\\)%.*", "", line)          # comments
    line = SKIP_CMDS.sub(" ", line)
    line = re.sub(r"\$[^$]*\$", lambda m: m.group(0), line)
    return line


def run(tex=None, out_name="t8_check.json"):
    tex = Path(tex).resolve() if tex else path_from_cfg("draft_tex")
    if not tex.exists():
        out = dict(manuscript=str(tex), skipped=True,
                   reason="manuscript not found; run: python revision/t8_check.py path/to/manuscript.tex")
        (OUT / out_name).write_text(json.dumps(out, indent=1))
        print("t8_check SKIPPED:", out["reason"])
        return out
    text = tex.read_text()
    macros = re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", (REV / "numbers.tex").read_text())
    used = {m: bool(re.search(r"\\" + m + r"(?![A-Za-z])", text)) for m in macros}
    literals = []
    in_table = False
    for i, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if s.startswith("%"):
            continue
        if re.search(r"\\begin\{(table|tabular)", s):
            in_table = True
        if in_table:
            if re.search(r"\\end\{table", s):
                in_table = False
            continue                                   # tables are generated (tables/*.tex) and \input
        line = strip(raw)
        for m in NUM.finditer(line):
            tok = m.group(0).strip()
            v = tok.rstrip("%\\ ")
            try:
                fv = float(v)
            except ValueError:
                continue
            if fv.is_integer() and 1900 <= fv <= 2030:
                continue                                # years
            literals.append(dict(line=i, token=tok, context=raw.strip()[:160]))
    undefined = sorted({m for m in re.findall(r"\\([A-Z][A-Za-z]+)(?![A-Za-z])", "\n".join(
        re.sub(r"(?<!\\)%.*", "", l) for l in text.splitlines())) if m not in macros and m not in NOT_REGISTRY})
    h = md5(tex)
    out = dict(manuscript=str(tex), md5=h,
               md5_matches_config=(h == CFG["baseline"].get("draft_tex_md5")) if tex == path_from_cfg("draft_tex") else None,
               registry_like_macros_not_in_numbers_tex=undefined, n_macros=len(macros), n_used=sum(used.values()),
               unused=[m for m, u in used.items() if not u], n_literals=len(literals), literals=literals)
    (OUT / out_name).write_text(json.dumps(out, indent=1))
    print(f"{tex.name}: {out['n_used']}/{len(macros)} macros used; {len(literals)} literal numbers outside tables/comments; "
          f"capitalised macros not in numbers.tex: {undefined or 'none'} -> out/{out_name}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tex", nargs="?")
    ap.add_argument("--out", default="t8_check.json")
    a = ap.parse_args()
    run(a.tex, a.out)
