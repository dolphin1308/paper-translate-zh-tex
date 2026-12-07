"""Render every page of a paper PDF to PNG, dump its text, and report where
figures, captions and images sit, so crop boxes can be chosen.

Usage:
  python -I -X utf8 inspect_pdf.py paper.pdf WORKDIR [--dpi 110]

Writes WORKDIR/render/pNN.png and pNN.txt, and prints, per page, the bounding
boxes (PDF points, origin top-left) of caption-like text blocks, raster images
and the union of vector drawings.
"""
import argparse
import os

import fitz  # PyMuPDF


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("workdir")
    ap.add_argument("--dpi", type=int, default=110)
    a = ap.parse_args()
    out = os.path.join(a.workdir, "render")
    os.makedirs(out, exist_ok=True)
    d = fitz.open(a.pdf)
    print(f"pages={len(d)} size={d[0].rect}")
    for i, pg in enumerate(d, start=1):
        pg.get_pixmap(dpi=a.dpi).save(os.path.join(out, f"p{i:02d}.png"))
        with open(os.path.join(out, f"p{i:02d}.txt"), "w", encoding="utf-8") as f:
            f.write(pg.get_text())
        imgs = pg.get_image_info()
        draws = pg.get_drawings()
        caps = []
        for b in pg.get_text("blocks"):
            t = b[4].replace("\n", " ").replace(" ", " ").strip()
            if t.startswith("(") or t.startswith("Fig.") or t.startswith("TABLE"):
                caps.append(([round(x) for x in b[:4]], t[:70]))
        if not (imgs or draws or caps):
            continue
        print(f"=== page {i}: images={len(imgs)} drawings={len(draws)}")
        for bb, t in caps:
            print("  TEXT", bb, t)
        for im in imgs[:40]:
            print("  IMG ", [round(x) for x in im["bbox"]])
        if draws:
            r = draws[0]["rect"]
            for dr in draws[1:]:
                r |= dr["rect"]
            print("  DRAW union", [round(x) for x in r])


if __name__ == "__main__":
    main()
