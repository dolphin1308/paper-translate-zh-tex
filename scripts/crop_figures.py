"""Crop figure panels out of the source PDF as vector PDFs (no rasterising),
plus a PNG preview of each crop and one montage to check them at a glance.

Usage:
  python -I -X utf8 crop_figures.py paper.pdf crops.json WORKDIR

crops.json maps an output name to [page_number(1-based), x0, y0, x1, y1] in
PDF points (origin top-left, as printed by inspect_pdf.py):
  {"fig1a": [2, 72, 48, 345, 205], "fig2b": [4, 64, 244, 213, 372]}
Leave the original sub-captions ("(a) ...") OUTSIDE the box: they are
re-typeset in Chinese with \\subfloat.

Also saves embedded raster images of the pages listed in "photo_pages"
(optional key, e.g. author photos on the bio pages) as photo_pPP_I_X_Y.png.
"""
import json
import os
import sys

import fitz
from PIL import Image


def main():
    pdf, spec, work = sys.argv[1:4]
    src = fitz.open(pdf)
    crops = json.load(open(spec, encoding="utf-8"))
    photo_pages = crops.pop("photo_pages", [])
    out = os.path.join(work, "fig")
    os.makedirs(out, exist_ok=True)
    previews = []
    for name, (pn, x0, y0, x1, y1) in crops.items():
        r = fitz.Rect(x0, y0, x1, y1)
        d = fitz.open()
        p = d.new_page(width=r.width, height=r.height)
        p.show_pdf_page(p.rect, src, pn - 1, clip=r)
        d.save(os.path.join(out, f"{name}.pdf"))
        png = os.path.join(out, f"chk_{name}.png")
        p.get_pixmap(dpi=150).save(png)
        previews.append(png)
    for pn in photo_pages:
        pg = src[pn - 1]
        for i, info in enumerate(pg.get_image_info(xrefs=True)):
            pix = fitz.Pixmap(src, info["xref"])
            if pix.n - pix.alpha > 3:
                pix = fitz.Pixmap(fitz.csRGB, pix)
            x, y = round(info["bbox"][0]), round(info["bbox"][1])
            pix.save(os.path.join(out, f"photo_p{pn}_{i}_{x}_{y}.png"))
    if previews:
        ims = [Image.open(f) for f in previews]
        W = 1400
        x = y = rowh = 0
        pos = []
        for im in ims:
            if x + im.width > W:
                x, y, rowh = 0, y + rowh + 10, 0
            pos.append((x, y))
            x += im.width + 10
            rowh = max(rowh, im.height)
        M = Image.new("RGB", (W, y + rowh), "#888")
        for im, p in zip(ims, pos):
            M.paste(im, p)
        M.save(os.path.join(work, "render", "crops_montage.png"))
    print(f"cropped {len(previews)} panels -> {out}")


if __name__ == "__main__":
    main()
