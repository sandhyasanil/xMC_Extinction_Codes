"""Builds GUIDE_FOR_SANDHYA.html (a self-contained page: fonts from Google Fonts, figures embedded) from
guide_template.html. Every {{...}} placeholder is filled from the stage outputs and the number registry, exactly as
report.py fills REVISION_REPORT.md; the build fails if any value is missing.
    python t9_guide.py                     # writes revision/GUIDE_FOR_SANDHYA.html
    python t9_guide.py --fragment PATH     # also writes the page body only (for publishing as an artifact)"""
from __future__ import annotations

import argparse
import base64
import collections
import json
import re
import subprocess
import time

import report
from lib import FIG, OUT, REPO, REV


def figure(name, caption):
    data = base64.b64encode((FIG / f"{name}.png").read_bytes()).decode()
    return (f'<figure><div class="plate"><img src="data:image/png;base64,{data}" alt="{caption.split(".")[0]}"></div>'
            f'<figcaption>{caption}</figcaption></figure>')


def build():
    d = report.load()
    prose = json.loads((OUT / "t1_report.json").read_text())["prose"]
    cnt = collections.Counter(p["status"] for p in prose)
    d["x"] = {f"t1_{k}": v for k, v in cnt.items()}
    d["x"]["t1_total"] = len(prose)
    d["x"]["n_numbers"] = len(json.loads((REV / "numbers.json").read_text())["numbers"])
    t = (REV / "guide_template.html").read_text()
    commit = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], text=True).strip()
    t = t.replace("<<COMMIT>>", commit).replace("<<DATE>>", time.strftime("%d %B %Y"))
    t = re.sub(r"<<FIG:([A-Za-z0-9_]+)\|(.+?)>>", lambda m: figure(m.group(1), m.group(2)), t, flags=re.S)
    out = report.render(t, d)
    left = re.findall(r"\*\*pending\*\*|<<[A-Z]+[^>]*>>|\{\{", out)
    if left:
        raise SystemExit(f"guide: unfilled placeholders {left[:5]}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fragment")
    a = ap.parse_args()
    body = build()
    head, rest = body.split("</style>", 1)
    page = ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
            + head + "</style>\n</head>\n<body>\n" + rest + "\n</body>\n</html>\n")
    (REV / "GUIDE_FOR_SANDHYA.html").write_text(page)
    if a.fragment:
        open(a.fragment, "w").write(body)
    print(f"GUIDE_FOR_SANDHYA.html: {len(page) / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
