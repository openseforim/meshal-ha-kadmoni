"""The page images of the scan panel: docs/scans/p08.png ... p135.png from the PDF of HebrewBooks 45890 (another copy of the Venice print), trimmed to the text.

    py -3.13 -X utf8 scripts/make_scans.py <the PDF>        (needs pymupdf, numpy, Pillow; about a minute)

The number is the Library of Congress's number of the image: page 1 of the PDF = image 8.
"""
import io
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "docs" / "scans"


def one(k, pdf=None):
    d = pymupdf.open(pdf or sys.argv[1])
    im = Image.open(io.BytesIO(pymupdf.Pixmap(d, d[k].get_images()[0][0]).tobytes("png"))).convert("L")
    if np.asarray(im).mean() < 128:
        im = Image.fromarray(255 - np.asarray(im))
    w, h = im.size
    a = np.asarray(im.resize((w // 8, h // 8), Image.BOX)) < 200
    H, W = a.shape
    mx, my = int(W * .05), int(H * .03)      # the lines of the scanner at the edges
    a[:my] = a[-my:] = 0
    a[:, :mx] = a[:, -mx:] = 0
    r, c = np.where(a.sum(1) > W * .02)[0], np.where(a.sum(0) > H * .012)[0]
    im = im.crop((max(0, c[0] * 8 - 50), max(0, r[0] * 8 - 50), min(w, c[-1] * 8 + 58), min(h, r[-1] * 8 + 58)))
    im = im.resize((1100, round(im.height * 1100 / im.width)), Image.LANCZOS)
    im.quantize(4).save(OUT / f"p{k + 8:02d}.png", optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(3) as x:
        list(x.map(one, range(128)))
    print(len(list(OUT.glob("p*.png"))), "page images")
