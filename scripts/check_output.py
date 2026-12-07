"""Render the compiled translation to page images plus 4-up montages, so the
layout can be checked visually, and list LaTeX problems from the log.

Usage:
  python -I -X utf8 check_output.py tex/main.pdf tex/main.log OUTDIR
"""
import os
import re
import sys

import fitz
from PIL import Image


def main():
    pdf, log, outdir = sys.argv[1:4]
    os.makedirs(outdir, exist_ok=True)
    d = fitz.open(pdf)
    files = []
    for i, p in enumerate(d, start=1):
        f = os.path.join(outdir, f"o{i:02d}.png")
        p.get_pixmap(dpi=80).save(f)
        files.append(f)
    for k in range(0, len(files), 8):
        ims = [Image.open(f) for f in files[k:k + 8]]
        w, h = ims[0].size
        rows = (len(ims) + 3) // 4
        M = Image.new("RGB", (w * 4 + 30, h * rows + 10 * rows), "#666")
        for i, im in enumerate(ims):
            M.paste(im, ((i % 4) * (w + 10), (i // 4) * (h + 10)))
        M.save(os.path.join(outdir, f"montage_{k // 8 + 1}.png"))
    print(f"pages={len(d)}")
    txt = open(log, encoding="utf-8", errors="replace").read()
    errs = re.findall(r"^! .*", txt, re.M)
    undef = sorted(set(re.findall(r"(?:Citation|Reference) `([^']+)' on page \d+ undefined", txt)))
    overfull = len(re.findall(r"Overfull \\hbox", txt))
    print(f"errors={len(errs)} undefined_refs={undef[:20]} overfull_hbox={overfull}")
    for e in errs[:10]:
        print(" ", e)


if __name__ == "__main__":
    main()
