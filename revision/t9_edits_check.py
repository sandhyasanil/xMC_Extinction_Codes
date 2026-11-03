"""Checks the edit package against the draft and builds a preview of the edited paper.

Draft, edit package and support files come from config `baseline`: draft_tex, paper_edits (default PAPER_EDITS.md) and
draft_support_dir (mnras.cls/.bst, example.bib, figs/; default: the draft's own folder).
1. Every FIND (and FIND_END) occurs exactly once in the draft outside % comments; edits do not overlap. An edit whose
   replacement text is already in the draft is reported as already applied and skipped (so a partly edited draft can be
   checked again without inserting text twice).
2. All edits are applied to a copy in paper_preview/ (git-ignored: it contains the unpublished draft), together with
   numbers.tex, tables/ and the figures, and the copy is compiled (pdflatex, bibtex, pdflatex x2). The unedited draft is
   compiled in the same folder with the same files, so problems the edits introduce can be told from those already there.
3. Reports LaTeX errors, undefined control sequences, references and citations, and the abstract word count (macros
   expanded). The draft itself is never modified. Output: out/t9_edits_check.json."""
from __future__ import annotations

import json
import re
import shutil
import subprocess

from lib import CFG, OUT, REPO, REV, md5, path_from_cfg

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


def compile_tex(job):
    """pdflatex, bibtex, pdflatex x2 on PREVIEW/<job>.tex -> errors, undefined control sequences, refs, cites, pages."""
    run_ = lambda *c: subprocess.run(c, cwd=PREVIEW, capture_output=True, text=True, errors="replace")
    run_("pdflatex", "-interaction=nonstopmode", f"{job}.tex")
    bib = run_("bibtex", job)
    for _ in range(2):
        run_("pdflatex", "-interaction=nonstopmode", f"{job}.tex")
    log = (PREVIEW / f"{job}.log").read_text(errors="replace")
    # the first context line after the error ends with the offending control sequence (also inside a macro argument)
    undef = sorted({(re.findall(r"\\([A-Za-z@]+)", m.group(1).rstrip()) or [m.group(1).strip()[-40:]])[-1]
                    for m in re.finditer(r"^! Undefined control sequence\.\n(.*)$", log, re.M)})
    pages = re.search(rf"Output written on {job}.pdf \((\d+) pages", log)
    return dict(latex_errors=sorted(set(re.findall(r"^! (.*)$", log, re.M))), undefined_cs=undef,
                undefined_refs=sorted(set(re.findall(r"Reference `([^']+)' on page \d+ undefined", log))),
                undefined_cites=sorted(set(re.findall(r"Citation `([^']+)' on page \d+ undefined", log))),
                pdf_pages=int(pages.group(1)) if pages else None, bibtex_warnings=bib.stdout.count("Warning"))


def run():
    B = CFG["baseline"]
    tex_path = path_from_cfg("draft_tex")
    edits_file = REV / B.get("paper_edits", "PAPER_EDITS.md")
    T = tex_path.read_text()
    M = masked(T)
    edits = parse(edits_file.read_text())
    problems, spans, already = [], [], []
    for e in edits:
        if e["action"] == "FLAG":
            continue
        if e["block"] and e["block"].strip() and pattern(e["block"].strip()).search(M):
            already.append(e["id"])        # the replacement text is already in the draft: applied before, skip it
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
    src = path_from_cfg("draft_support_dir") if B.get("draft_support_dir") else tex_path.parent
    shutil.copytree(src / "figs", PREVIEW / "figs")
    for f in ("mnras.cls", "mnras.bst", "example.bib"):
        shutil.copy(src / f, PREVIEW / f)
    for f in (REV / "figures").glob("*.pdf"):
        shutil.copy(f, PREVIEW / "figs" / f.name)
    shutil.copytree(REV / "tables", PREVIEW / "tables")
    shutil.copy(REV / "numbers.tex", PREVIEW / "numbers.tex")
    (PREVIEW / "paper.tex").write_text(out)
    (PREVIEW / "draft.tex").write_text(T)
    edited, unedited = compile_tex("paper"), compile_tex("draft")
    # abstract word count with macros expanded
    V = macros()
    ab = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", out, re.S).group(1)
    ab = re.sub(r"(?<!\\)%.*", "", ab)
    ab = re.sub(r"\\textcolor\{[^}]*\}", "", ab)
    ab = re.sub(r"\\([A-Za-z]+)", lambda m: V.get(m.group(1), " " if m.group(1) in ("citet", "AA") else ""), ab)
    words = len([w for w in re.sub(r"[{}$\\~]", " ", ab).split() if re.search(r"[A-Za-z0-9]", w)])
    new = {k: sorted(set(edited[k]) - set(unedited[k])) for k in ("latex_errors", "undefined_cs", "undefined_refs",
                                                                     "undefined_cites")}
    fixed = {k: sorted(set(unedited[k]) - set(edited[k])) for k in new}
    res = dict(draft=str(tex_path.relative_to(REPO.parent)) if tex_path.is_relative_to(REPO.parent) else str(tex_path),
               draft_md5=md5(tex_path), draft_md5_matches_config=md5(tex_path) == B.get("draft_tex_md5", md5(tex_path)),
               edits_file=edits_file.name, support_dir=str(src),
               n_edits=len(edits), n_applied=len(spans), already_applied=already, problems=problems,
               latex_errors=edited["latex_errors"], undefined_cs=edited["undefined_cs"],
               undefined_refs=edited["undefined_refs"], undefined_cites=edited["undefined_cites"],
               abstract_words=words, pdf_pages=edited["pdf_pages"], bibtex_warnings=edited["bibtex_warnings"],
               unedited_draft=unedited, introduced_by_edits=new, removed_by_edits=fixed)
    write = OUT / "t9_edits_check.json"
    write.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "unedited_draft"}, indent=1))


if __name__ == "__main__":
    run()
