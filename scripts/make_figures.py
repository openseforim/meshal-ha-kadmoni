"""The woodcuts of the Venice print, cut out and straightened: docs/figures/pNN-1.png (NN = the Library's number of the image; -2 = the second one on the page).

    py -3.13 -X utf8 scripts/make_figures.py <the PDF of HebrewBooks 45890>      (needs pymupdf, numpy, scipy, Pillow; about a minute)

A woodcut is a large joined shape (its frame). The lines of the frame are found by voting, for the slope and for the cut. The lampstand of the title page has
no frame: its place is given by hand. Expected: 81 pictures. data/pictures.json says under which row each one stands.
"""
import io
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "figures"


def edge(a, side):
    """The line of the frame near one side: (share of ink on it, slope, distance from the side)."""
    b = {"t": a, "b": a[::-1], "l": a.T, "r": a.T[::-1]}[side]
    n, depth = b.shape[1], min(b.shape[0] // 2, 430 if side in "tb" else 170)
    x, best = np.arange(n), (-1, 0, 0)
    for slope in np.arange(-.04, .0401, .002):
        off = np.round((x - n / 2) * slope).astype(int)
        v = np.array([b[np.clip(off + d, 0, b.shape[0] - 1), x].mean() for d in range(0, depth, 2)])
        i = int(v.argmax())
        if v[i] > best[0]:
            best = (v[i], slope, i * 2)
    return best


def save(im, name, width):
    im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).quantize(4).save(OUT / name, optimize=True)


def one(k):
    d = pymupdf.open(sys.argv[1])
    im = Image.open(io.BytesIO(pymupdf.Pixmap(d, d[k].get_images()[0][0]).tobytes("png"))).convert("L")
    if np.asarray(im).mean() < 128:
        im = Image.fromarray(255 - np.asarray(im))
    w, h = im.size
    a = np.asarray(im.resize((w // 4, h // 4), Image.BOX)) < 215
    H, W = a.shape
    mx, my = int(W * .05), int(H * .03)
    a[:my] = a[-my:] = 0
    a[:, :mx] = a[:, -mx:] = 0
    boxes = [(x.start * 4, y.start * 4, x.stop * 4, y.stop * 4) for y, x in nd.find_objects(nd.label(nd.binary_closing(a, np.ones((3, 3))))[0])
             if x.stop - x.start > W * .33 and y.stop - y.start > H * .08]
    for i, b in enumerate(boxes, 1):
        c = im.crop((b[0] - 30, b[1] - 30, b[2] + 30, b[3] + 30))
        ink = np.asarray(c) < 128
        t, u = edge(ink, "t"), edge(ink, "b")
        c = c.rotate(np.degrees(np.arctan(t[1] if t[0] > u[0] else -u[1])), Image.BICUBIC, fillcolor=255)
        ink = np.asarray(c) < 128
        q = {s: edge(ink, s)[2] - 14 for s in "tblr"}
        save(c.crop((max(0, q["l"]), max(0, q["t"]), min(c.width, c.width - q["r"]), min(c.height, c.height - q["b"]))), f"p{k + 8:02d}-{i}.png", 1000)
    return len(boxes)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as x:
        n = sum(x.map(one, range(128)))
    page = Image.open(ROOT / "docs" / "scans" / "p08.png").convert("L")      # the lampstand (make_scans.py first)
    save(page.crop((230, 862, 970, 1895)), "p08-1.png", 600)
    print(n + 1, "pictures")
