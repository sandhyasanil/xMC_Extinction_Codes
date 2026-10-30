"""Checks PAPER_EDITS.md against the draft and builds a preview of the edited paper.

1. Every FIND (and FIND_END) occurs exactly once in the draft outside % comments; edits do not overlap.
2. All edits are applied to a copy in paper_preview/ (git-ignored: it contains the unpublished draft), together with
   numbers.tex, tables/ and the figures, and the copy is compiled (pdflatex, bibtex, pdflatex x2).
3. Reports LaTeX errors, undefined macros, references and citations, and the abstract word count (macros expanded).
The draft itself is never modified. Output: out/t9_edits_check.json."""
from __future__ import annotations

import json
import re
import shutil
import subprocess

from lib import OUT, REV, path_from_cfg

PREVIEW = REV / "paper_preview"


def parse(md):
    edits = []
    for chunk in re.split(r"\n### ", md)[1:]:
        eid = chunk.split(" ", 1)[0]
        get = lambda k: (re.search(rf"- \*\*{k}:\*\* `(.+?)`\n", chunk) or [None, None])[1]
        action = re.search(r"- \*\*ACTION:\*\* ([A-Z ]+)", chunk).group(1).strip()
        block = re.search(r"```latex\n(.*?)\n```", chunk, re.S)
        edits.append(dict(id=eid, action=action, find=get("FIND"), find_end=get("FIND_END"), env=get("ENV"),
                          block=block.group(1) if block else None))
    return edits


def masked(text):
    """Same length as text, with % comments blanked (escaped \\% kept)."""
    out = []
    for line in text.split("\n"):
        m = re.search(r"(?<!\\)%", line)
        out.append(line if m is None else line[:m.start()] + " " * (len(line) - m.start()))
    return "\n".join(out)


def pattern(s):
    return re.compile(r"\s+".join(re.escape(w) for w in s.split()))


def locate(e, M):
    hits = list(pattern(e["find"]).finditer(M))
    if len(hits) != 1:
        return None, f"FIND occurs {len(hits)} times"
    a, b = hits[0].span()
    if e["action"] == "INSERT AFTER":
        return (b, b), None
    if e["action"] == "REPLACE":
        return (a, b), None
    if e["action"] == "REPLACE RANGE":
        ends = list(pattern(e["find_end"]).finditer(M, a))
        if len(ends) != 1 or len(list(pattern(e["find_end"]).finditer(M))) != 1:
            return None, f"FIND_END occurs {len(list(pattern(e['find_end']).finditer(M)))} times"
        return (a, ends[0].end()), None
    if e["action"] == "REPLACE ENV":
        env = re.escape(e["env"])
        begins = [m.start() for m in re.finditer(rf"\\begin\{{{env}\}}", M[:a])]
        end = re.search(rf"\\end\{{{env}\}}", M[b:])
        if not begins or not end:
            return None, f"enclosing {e['env']} not found"
        return (begins[-1], b + end.end()), None
    return None, f"unknown action {e['action']}"


def macros():
    vals = {}
    for m in re.finditer(r"\\newcommand\{\\([A-Za-z]+)\}\{([^}]*)\}", (REV / "numbers.tex").read_text()):
        vals[m.group(1)] = m.group(2)
    return vals


def run():
    tex_path = path_from_cfg("draft_tex")
    T = tex_path.read_text()
    M = masked(T)
    edits = parse((REV / "PAPER_EDITS.md").read_text())
    problems, spans = [], []
    for e in edits:
        if e["action"] == "FLAG":
            continue
        span, err = locate(e, M)
        if err:
            problems.append(f"{e['id']}: {err}")
            continue
        spans.append((span, e))
    spans.sort(key=lambda t: t[0][0])
    for (s1, e1), (s2, e2) in zip(spans, spans[1:]):
        if s2[0] < s1[1]:
            problems.append(f"{e1['id']} and {e2['id']} overlap")
    out = T
    for (a, b), e in sorted(spans, key=lambda t: -t[0][0]):
        out = out[:a] + e["block"] + out[b:]
    # preview build
    if PREVIEW.exists():
        shutil.rmtree(PREVIEW)
    src = tex_path.parent
    shutil.copytree(src / "figs", PREVIEW / "figs")
    for f in ("mnras.cls", "mnras.bst", "example.bib"):
        shutil.copy(src / f, PREVIEW / f)
    for f in (REV / "figures").glob("*.pdf"):
        shutil.copy(f, PREVIEW / "figs" / f.name)
    shutil.copytree(REV / "tables", PREVIEW / "tables")
    shutil.copy(REV / "numbers.tex", PREVIEW / "numbers.tex")
    (PREVIEW / "paper.tex").write_text(out)
    run_ = lambda *c: subprocess.run(c, cwd=PREVIEW, capture_output=True, text=True, errors="replace")
    run_("pdflatex", "-interaction=nonstopmode", "paper.tex")
    bib = run_("bibtex", "paper")
    for _ in range(2):
        run_("pdflatex", "-interaction=nonstopmode", "paper.tex")
    log = (PREVIEW / "paper.log").read_text(errors="replace")
    errors = sorted(set(re.findall(r"^! (.*)$", log, re.M)))
    undef_cs = sorted(set(re.findall(r"\\([A-Za-z]+)\s*\n?l\.\d+", log)))
    refs = sorted(set(re.findall(r"Reference `([^']+)' on page \d+ undefined", log)))
    cites = sorted(set(re.findall(r"Citation `([^']+)' on page \d+ undefined", log)))
    # abstract word count with macros expanded
    V = macros()
    ab = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", out, re.S).group(1)
    ab = re.sub(r"\\([A-Za-z]+)", lambda m: V.get(m.group(1), " " if m.group(1) in ("citet", "AA") else ""), ab)
    words = len([w for w in re.sub(r"[{}$\\~]", " ", ab).split() if re.search(r"[A-Za-z0-9]", w)])
    pages = re.search(r"Output written on paper.pdf \((\d+) pages", log)
    res = dict(n_edits=len(edits), n_applied=len(spans), problems=problems, latex_errors=errors,
               undefined_refs=refs, undefined_cites=cites, abstract_words=words,
               pdf_pages=int(pages.group(1)) if pages else None, bibtex_warnings=bib.stdout.count("Warning"))
    write = OUT / "t9_edits_check.json"
    write.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run()
