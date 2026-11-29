"""check_nov task 5: t8_check on Sandhya's 2 Nov draft, which exists only as a PDF
(/home/vikram/dust/MC_Extinction_Sandaya_Nov2.pdf, md5 24e3f299c74b11590ea2b9c100b2e46d).

(1) t8_check.run() on the pdftotext output (draft_nov2/nov2_raw.txt), with its output redirected to check_nov/t8_out/
    (revision/out/t8_check.json is not touched). With a PDF, the macro-use count is meaningless (macros are expanded) and
    every table cell, page number and reference counts as a literal; recorded as asked, with that caveat.
(2) More useful for a PDF: every decimal or percentage in the body (abstract to Data Availability, references and the
    appendix tables excluded) matched against the registry texts in numbers.json (paper = True and all). Unmatched tokens are
    listed with their line, as candidates for stale literals.
Output: check_nov/t8_out/t8_check.json, check_nov/task5_registry_match.json."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))          # revision/

import t8_check                                   # noqa: E402
from lib import REV, write_json                   # noqa: E402

TXT = HERE / "draft_nov2" / "nov2_raw.txt"


def main():
    (HERE / "t8_out").mkdir(exist_ok=True)
    t8_check.OUT = HERE / "t8_out"
    t8_check.run(str(TXT))
    lines = TXT.read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == "ABSTRACT")
    stop = next(i for i, l in enumerate(lines) if l.strip() == "REFERENCES")
    reg = json.loads((REV / "numbers.json").read_text())["numbers"]
    texts = {}
    for k, v in reg.items():
        if v["text"] is not None:
            texts.setdefault(str(v["text"]).lstrip("+"), []).append(k)
    tok = re.compile(r"(?<![\w.])[-+−]?\d+\.\d+(?![\w.])|(?<![\w.])\d+(?:\.\d+)?\s?(?:%|per cent)")
    rows = []
    for i in range(start, stop):
        for m in tok.finditer(lines[i]):
            t = m.group(0).replace("−", "-").replace("per cent", "").replace("%", "").strip().lstrip("+")
            hit = texts.get(t) or texts.get(t.lstrip("-"))
            rows.append(dict(line=i + 1, token=m.group(0), matched=hit, context=lines[i].strip()[:150]))
    un = [r for r in rows if not r["matched"]]
    write_json(HERE / "task5_registry_match.json", dict(source=str(TXT), n_tokens=len(rows), n_unmatched=len(un),
                                                         unmatched=un, matched=[r for r in rows if r["matched"]]))
    print(f"registry match: {len(rows)} decimal/percent tokens in the body, {len(un)} not equal to any registry text")


if __name__ == "__main__":
    main()
