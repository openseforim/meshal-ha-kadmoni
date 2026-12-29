"""Build the Meshal ha-Kadmoni reader: docs/part-NN.html, docs/index.html, docs/work.json.

Usage: py -3.13 -I scripts/build_site.py              the whole reader
       py -3.13 -I scripts/build_site.py --show NN    print the Hebrew of part NN as the build sees it
       py -3.13 -I scripts/build_site.py --check NN   check part NN (counts, note calls, ⚠ marks); writes no file
The builder is in the build kit (openseforim/kit, module oskit.play: its first lines describe the files in data/ and the settings).
The gates are its "acts" and the parts its "scenes". The Hebrew comes from scripts/extract_hebrew.py: run that first.
"""
import json
import re
import struct
import sys
import tempfile
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import config as C  # noqa: E402
from oskit import play  # noqa: E402


def percent_done():
    """The share of the work that is done, in words of the Hebrew."""
    he = json.loads((ROOT / "data" / "he_all.json").read_text(encoding="utf-8"))
    done = {C.PARTS[k][2] for k in C.PARTS if (ROOT / "data" / f"part-{k:02d}.en.txt").exists()}
    n = sum(len(t.replace("/", " ").split()) for b in he if (b["act"], b["scene"]) in done for t in b["lines"])
    return round(100 * n / C.WORDS)


def print_picture_rows(t):
    """For scripts/merge_parts.py: the ID, the image number and the words of each row with the words of a picture."""
    for m in re.finditer(r'<div class="row" id="(h\d+)" data-label="[^"]*words of a picture[^"]*">.*?<p class="en">(.*?)</p>.*?</div>', t):
        page = re.findall(r">image (\d+)</a>", t[:m.end()])[-1]
        words = re.sub(r"<[^>]+>", "", m[2]).replace("\n", " ")
        print(m[1], page, words, sep="\t")


def add_pictures(t, stem, docs):
    """Put each woodcut under the row with its words (data/pictures.json: the ID of the row -> docs/figures/<name>.png)."""
    pics = json.loads((ROOT / "data" / "pictures.json").read_text(encoding="utf-8")).get(stem, {})
    seen, before = [], []

    def one(m):
        seen.append(m[2])
        if m[2] not in pics:
            sys.exit(f"{stem}: no picture in data/pictures.json for the words of a picture in row {m[2]}")
        words = re.sub(r'<a class="(?:ed|warn)".*?</a>|<span class="ref">.*?</span>', "", m[3])
        words = " ".join(re.sub(r"<[^>]+>", "", words).replace(" :", ":").split())
        if not pics[m[2]]:              # "": the words go on in the next row, and the picture stands there
            before.append(words)
            return m[1]
        words = " ".join([*before, words])
        before.clear()
        name = f"figures/{pics[m[2]]}.png"
        w, h = struct.unpack(">II", (docs / name).read_bytes()[16:24])
        return (f'{m[1]}\n<figure class="fig{" tall" if h > w else ""}"><img src="{name}" alt="Woodcut. {escape(words)}" width="{w}" height="{h}" loading="lazy"></figure>')
    t = re.sub(r'(<div class="row" id="(h\d+)" data-label="[^"]*words of a picture[^"]*">.*?<p class="en">(.*?)</p>.*?</div>)', one, t)
    if set(seen) != set(pics):
        sys.exit(f"{stem}: data/pictures.json names rows that are not the words of a picture: {sorted(set(pics) - set(seen))}")
    return t


def num_of(n):
    """The number of a note on the page: 3 for 5003; B3 for 5503, a reading of the Brescia edition."""
    n = int(n) % 1000
    return f"B{n - 500}" if n > 500 else str(n)


class Builder(play.Builder):
    def fmt_en(self, text):
        return re.sub(r"\*([^*<>]+)\*", r"<i>\1</i>", super().fmt_en(text))

    def verse_label(self, h, n, page):
        return f"Part {h['scene']}, row {n} (image {page})"

    def block_label(self, h, kind, page):
        return f"Part {h['scene']}, {'words of a picture' if kind == 'stage' else 'heading'} (image {page})"

    def part_page(self, num, *args, **kw):
        n = super().part_page(num, *args, **kw)
        f = self.docs / f"part-{num:02d}.html"
        if kw.get("write", True):
            t = f.read_text(encoding="utf-8")
            poems = iter([h["poem"] for h in self.hebrew_blocks(*C.PARTS[num][2:])])
            t = re.sub(r'<section class="blk (\w+)', lambda m: f'<section class="blk {m[1]}{" poem" if next(poems) else ""}', t)
            t = re.sub(r'data-scan-img="scans/p(\d+)\.jpg" data-scan-label="p\. (\d+)"',
                       lambda m: f'data-scan-img="{C.SCAN_IMG.format(int(m[1]))}" data-scan-label="image {m[2]}"', t)
            t = re.sub(r'(<a class="pg"[^>]*>)p\. (\d+)</a>', r"\1image \2</a>", t)
            # the scan label stands before the Hebrew of the row, as in the other readers (owner, 29-Dec-2026)
            t = re.sub(r'(<p class="he"[^>]*>)((?:(?!</p>).)*?)(<a class="pg"[^>]*>[^<]*</a>)', r"\1\3 \2", t)
            t = re.sub(r'(class="ed" href="#e)(\d+)("[^>]*>)\d+</a>', lambda m: f"{m[1]}{m[2]}{m[3]}{num_of(m[2])}</a>", t)
            t = re.sub(r'(<a class="back" href="#c\d+"[^>]*><b>)(\d+)</b>', lambda m: f"{m[1]}{num_of(m[2])}</b>", t)
            t = re.sub(r"note (\d+) on the print", lambda m: f"note {num_of(m[1])} on the print", t)
            t = t.replace("<h2>Uncertain renderings</h2>", "<h2>Uncertain renderings and word plays</h2>")
            if "--rows" in sys.argv:
                return print_picture_rows(t)
            f.write_text(add_pictures(t, f.stem, self.docs), encoding="utf-8")
        return n

    def index_page(self):
        keep, C.PLAN = C.PLAN, f"{C.PLAN} About {percent_done()}% of the work is done, counted in words." if C.LIVE < max(C.STARTS) else C.PLAN
        super().index_page()
        C.PLAN = keep
        f = self.docs / "index.html"
        t = f.read_text(encoding="utf-8")
        assert t.count("<article>") == 1
        f.write_text(t.replace("<article>", f"<article>\n<h2>Before you read</h2>\n<p>{C.BEFORE}</p>"), encoding="utf-8")


B = Builder(ROOT, C)

if __name__ == "__main__":
    if "--rows" in sys.argv:        # --rows NN: the rows with the words of a picture; writes nothing in docs
        with tempfile.TemporaryDirectory() as d:
            B.docs = Path(d)
            notes = [json.loads((B.data / f"ed_notes.{x}.json").read_text(encoding="utf-8")) for x in ("he", "en")]
            notes[1].update(B.extra["ed"])
            sys.stdout.reconfigure(encoding="utf-8")
            B.part_page(int(sys.argv[2]), *notes)
        sys.exit()
    if len(sys.argv) == 1:
        C.PARTS = {k: v for k, v in C.PARTS.items() if k <= C.LIVE}
    B.run()
