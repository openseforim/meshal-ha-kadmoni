"""A page of a print as a picture, to look at a doubtful word. For reading only: the Brescia images are not to be published.

  py -3.13 -X utf8 scripts/print_page.py brescia 20 out.png [--band 0.3 0.5]        page 20 of the first edition, Brescia about 1491 (Florence, Magl. M.6.27)
  py -3.13 -X utf8 scripts/print_page.py brescia2 20 out.png                        the other copy (Magl. 22.B.6.32)
  py -3.13 -X utf8 scripts/print_page.py venice 23 out.png [--band 0.3 0.5]         image 23 of our Venice print (HebrewBooks 45890)
  py -3.13 -X utf8 scripts/print_page.py loc 23 out.png                             the same page, color photo of the copy that the press read (82, 101, 103 are damaged)
The Brescia pages count from the front of the book (the PDF runs backwards; the script turns the count). --band A B = the part of the height (0 = top, 1 = bottom).
Which Brescia page has which image of ours: reports/brescia-map.md."""
import io
import sys

import pymupdf
from PIL import Image, ImageFile

ImageFile.LOAD_TRUNCATED_IMAGES = True
D = "D:/Claude/judaica/openseforim-scans/scans/meshal-ha-kadmoni/"
which, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
if which == "loc":
    im = Image.open(f"{D}venice-1546-loc/{n:04d}.jpg").convert("L")
else:
    f = {"brescia": "brescia-1491-bncf-magl-m627/ita-bnc-in2-00001319-001.pdf", "brescia2": "brescia-1491-bncf-magl-22b632/ita-bnc-in1-00000318-001.pdf",
         "venice": "venice-1546-hebrewbooks-45890/45890.pdf"}[which]
    d = pymupdf.open(D + f)
    p = d[n - 8 if which == "venice" else len(d) - n]
    im = Image.open(io.BytesIO(p.get_pixmap(matrix=pymupdf.Matrix(1900 / p.rect.width, 1900 / p.rect.width), colorspace=pymupdf.csGRAY).tobytes("png")))
if "--band" in sys.argv:
    k = sys.argv.index("--band")
    im = im.crop((0, int(im.height * float(sys.argv[k + 1])), im.width, int(im.height * float(sys.argv[k + 2]))))
im.thumbnail((1900, 1900))
im.save(out)
print(out, im.size)
