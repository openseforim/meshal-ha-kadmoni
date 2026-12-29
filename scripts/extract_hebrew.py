"""The Hebrew of the reader, from the text file of Baal Shem Tov House Press (source/Mashal-HaKadmoni-text.txt).

  py -3.13 -I scripts/extract_hebrew.py --draft NN     write data/part-NN.he.txt, a first division into rows (never over a file that exists)
  py -3.13 -I scripts/extract_hebrew.py --check NN     compare the letters of data/part-NN.he.txt with the source; print each difference
  py -3.13 -I scripts/extract_hebrew.py                check every part; write data/he_all.json and the notes on the print

One printed line is no unit of the sense, so a person (or an agent) divides the text into rows in data/part-NN.he.txt:
  @title, @prose, @poem, @caption   the kind of the block that follows; a blank line ends a block; one row on a line
  <p12>                             image 12 of the scan starts here (in front of the word)
  /                                 the slanted stroke of the print, inside a row that holds more than one clause
Only the division may change. The letters, the vowel points, the signs over letters and the marks of abbreviation must be those of the
source: the check compares them all. Spaces, strokes, dots, | and { } are not compared (in the poems the print splits words
between two columns: join them). [?X], a letter that is hard to see, stands as X, with a note.

The parts are in scripts/config.py: STARTS (gate, page, line; a line as the press counts it, after @PAGE).
The readings of the first edition, Brescia about 1491, are in data/brescia/NN.json: [[page, line, word of our text, reading of Brescia, note in English or "", (the word of the
Venice print, when the text takes the word from Brescia)], ...]; their notes count from NN501 ("B1" on the page), so they move no other note."""
import csv
import json
import os
import re
import sys
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import config as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
SRC = ROOT / "source"
KEEP = re.compile("[\u0591-\u05bd\u05bf\u05c1\u05c2\u05c4-\u05c7\u05d0-\u05ea\u05f3\u05f4…]")   # what the check compares
LETTER = re.compile("[\u05d0-\u05ea]")
KINDS = {"@title": "title", "@prose": "verse", "@poem": "verse", "@caption": "stage"}


def source_lines():
    """[(page, line, text)], the line counted after @PAGE as in the press's list."""
    out, page, n = [], 0, 0
    for t in (SRC / "Mashal-HaKadmoni-text.txt").read_text(encoding="utf-8-sig").splitlines():
        if m := re.fullmatch(r"@PAGE (\d+)\s*", t):
            page, n = int(m[1]), 0
        elif page:
            n += 1
            if (page, n) in C.READINGS:
                old, new = C.READINGS[page, n]
                assert old in t, f"config.READINGS: {old} is not in p. {page} line {n}"
                t = t.replace(old, new)
            out.append((page, n, t))
    return out


def bounds(num):
    return C.STARTS[num][1:], C.STARTS[num + 1][1:] if num + 1 in C.STARTS else (999, 0)


def span(num):
    a, b = bounds(num)
    return [x for x in source_lines() if a <= (x[0], x[1]) < b and x[2].strip()]


def clean(t):
    return re.sub(r"\[\?([^\]]*)\]", r"\1", re.sub(r"^@(CAPTION|DIAGRAM)\s*", "", t))


def stream(items):
    """[(sign, place)] of the signs that the check compares; the points of a letter in one order."""
    out = []
    for t, place in items:
        out += [(c, place) for c in unicodedata.normalize("NFD", t) if KEEP.match(c)]
    return out


def blocks_of(num):
    """[{"kind", "poem", "lines", "pages"}] from data/part-NN.he.txt."""
    out, tag, cur = [], "@prose", None
    for t in (ROOT / "data" / f"part-{num:02d}.he.txt").read_text(encoding="utf-8").splitlines():
        t = t.strip()
        if not t or t in KINDS:
            cur, tag = None, t or tag
            continue
        if t.startswith("@"):
            sys.exit(f"part {num}: unknown mark {t}")
        if cur is None:
            cur = {"kind": KINDS[tag], "poem": tag == "@poem", "lines": [], "pages": []}
            out.append(cur)
        for p in re.findall(r"<p(\d+)>", t):
            cur["pages"].append([len(cur["lines"]), int(p)])
        cur["lines"].append(re.sub(r"\s+", " ", re.sub(r"<p\d+>", " ", t)).strip())
    return out


def check(num):
    src = stream([(clean(t), (p, n)) for p, n, t in span(num)])
    blocks = blocks_of(num)
    own = stream([(t, (b, i)) for b, x in enumerate(blocks) for i, t in enumerate(x["lines"])])
    bad = 0
    for k, (a, b) in enumerate(zip(src, own)):
        if a[0] != b[0]:
            near = lambda s: "".join(c for c, _ in s[max(0, k - 25):k + 15])  # noqa: E731
            print(f"part {num}: differs at p. {a[1][0]} line {a[1][1]}: source …{near(src)}… / ours …{near(own)}…")
            bad = 1
            break
    if not bad and len(src) != len(own):
        bad = 1
        print(f"part {num}: {len(src)} signs in the source, {len(own)} in ours; the end of the shorter one: "
              f"{''.join(c for c, _ in (src if len(src) < len(own) else own)[-30:])}")
    pages = [p for b in blocks for _, p in b["pages"]]
    want = sorted({p for p, _, _ in span(num)})
    if pages != want:
        bad = 1
        print(f"part {num}: page starts {pages}, expected {want}")
    rows = [t for b in blocks for t in b["lines"]]
    print(f"part {num}: {len(blocks)} blocks, {len(rows)} rows, {sum(len(t.replace('/', ' ').split()) for t in rows)} words, longest row "
          f"{max(len(t.split()) for t in rows)} words: {'NOT EQUAL to the source' if bad else 'letters equal to the source'}")
    return bad, blocks, src, own


def rhyme(t):
    x = "".join(LETTER.findall(t))
    return x[-2:]


def draft(num):
    f = ROOT / "data" / f"part-{num:02d}.he.txt"
    if f.exists():
        sys.exit(f"{f.name} exists; delete it by hand if you want a new draft")
    out, cola, tag, last = [], [], None, None

    def flush():
        """The clauses in rows: neighbours with one rhyme stand together, at most about 14 words."""
        nonlocal cola
        i = 0
        while i < len(cola):
            row = [cola[i]]
            while (i + 1 < len(cola) and rhyme(cola[i + 1]) == rhyme(row[0]) and
                   sum(len(c.split()) for c in row) + len(cola[i + 1].split()) <= 14):
                i += 1
                row.append(cola[i])
            out.append(" / ".join(row))
            i += 1
        cola = []
    pending, buf = "", ""
    for p, n, t in span(num):
        if p != last:
            pending, last = f"<p{p}> ", p
        new = "@caption" if t.startswith(("@CAPTION", "@DIAGRAM")) else "@poem" if t.count("|") > 3 else "@prose"
        t = clean(t)
        if new != tag or "{" in t:
            if buf.strip():
                cola.append(buf.strip())
            buf = ""
            flush()
            if out:
                out.append("")
            if new != tag or not out:
                out.append(new)
            tag = new
        t = t.replace("{", "").replace("}", "")
        if tag == "@poem":
            out.append(pending + re.sub(r"\s+", " ", t))
        elif tag == "@caption":
            out.append(pending + re.sub(r"\s*(//|\||/)\s*", " / ", t).strip(" /"))
        else:
            parts = re.split(r"//|/| :", (buf + " " if buf else "") + pending + t)
            cola += [c.strip() for c in parts[:-1] if c.strip()]
            buf = parts[-1].strip()
        pending = ""
    if buf:
        cola.append(buf)
    flush()
    f.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("wrote", f.name)


def words(t):
    return ["".join(LETTER.findall(w)) for w in t.split()]


FIRST = "the first edition (Brescia, about 1491)"


def notes_of(num, src, own, blocks, n, he, en):
    """The notes on the print. Two lists:
    - the press's table (source/...-corrections.tsv): the notes NN001.. ; the number of each stands in data/press_notes.json ("number": [page, line, the print, our text]),
      because the number is the lasting ID of the note: a new note takes the next free number, and the page shows its own count (build_site.py).
    - data/brescia/NN.json, the notes NN501.. ; an entry with a sixth field is a word that the text now takes from the first edition: the field is what the
      Venice print has ("misread": the Venice print has the word too, and an earlier version of the press's file had misread it)."""
    with (SRC / "Mashal-HaKadmoni-corrections.tsv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))[1:]
    s_let = [(c, pl) for c, pl in src if LETTER.match(c)]
    o_let = [(c, pl) for c, pl in own if LETTER.match(c)]
    a, b = bounds(num)

    def at(place, word, where):
        """The row of ours that holds the last letter of the word."""
        idx = [k for k, x in enumerate(s_let) if x[1] == place]
        text, want = "".join(s_let[k][0] for k in idx), "".join(LETTER.findall(clean(word)))
        if not want or want not in text or (where == "brescia" and text.count(want) != 1):
            sys.exit(f"{where}, part {num}: {word} stands {text.count(want) if want else 0} times in p. {place[0]} line {place[1]}")
        return o_let[idx[0] + text.index(want) + len(want) - 1][1]

    found, more = [], []
    bf = ROOT / "data" / "brescia" / f"{num:02d}.json"
    bres = json.loads(bf.read_text(encoding="utf-8")) if bf.exists() else []
    numbers = json.loads((ROOT / "data" / "press_notes.json").read_text(encoding="utf-8"))
    for no, (p, line, old, new) in numbers.items():
        if int(no) // 1000 != num:
            continue
        if (p, line) in C.READINGS and new in C.READINGS[p, line][1]:
            h, e = f"כך בדפוס: {new}", f"So the print, clear in another copy (HebrewBooks 45890); in the Library's copy the word is worn, and the press's file has {clean(old)}."
            found.append((at((p, line), new, "press_notes.json"), int(no), h, e))
            continue
        row = [r for r in rows if r[0] == str(p) and r[1] == str(line) and (r[3], r[4]) == (old, new)] or [r for r in rows if r[0] == str(p) and r[1] == str(line) and clean(new) in clean(r[4])]
        if not row:
            sys.exit(f"press_notes.json {no}: no such row in the press's table")
        found.append((at((p, line), new, "press_notes.json"), int(no), *press_note(row[0], old, clean(new))))
    for at_, no, h, e in found:
        he[no], en[no] = h, e
        blocks[at_[0]].setdefault("calls", []).append([at_[1], no])
    for p, line, word, bres_, note, *old in bres:
        if old and old[0] == "misread":
            h, e = f"כך גם בדפוס ברישיה: {bres_}", f"So the Venice print, and so {FIRST}{said(note)}"
        elif old:
            h, e = f"בדפוס ונציה: {old[0]}; תוקן על פי דפוס ברישיה: {bres_}", f"The print has {old[0]}; corrected from {FIRST}, which has {bres_}{said(note)}"
        else:
            h, e = f"דפוס ברישיה: {bres_}", f"T{FIRST[1:]} has {bres_}{said(note)}"
        more.append((at((p, line), word, "brescia"), h, e))
    n = num * 1000 + 500
    for at_, h, e in sorted(more, key=lambda x: x[0]):
        n += 1
        he[n], en[n] = h, e
        blocks[at_[0]].setdefault("calls", []).append([at_[1], n])
    for x in blocks:
        x.get("calls", []).sort(key=lambda c: (c[0], c[1] % 1000 > 500))
    return n


def press_note(row, old, new):
    """(Hebrew, English) of a note from one row of the press's table."""
    kind, remark, bres, decided = row[2], row[5].strip().rstrip("."), row[6].strip(), row[7]
    same = "".join(LETTER.findall(clean(new))) in "".join(LETTER.findall(bres))
    if kind.startswith("misprint"):
        if "against both" in decided:
            why = f", against {FIRST}, which has {bres}" if LETTER.search(bres) else f"; the word is not in {FIRST}"
        else:
            why = f", as in {FIRST}" if same else f"; {FIRST} has {bres}" if LETTER.search(bres) else ""
        return f"בדפוס: {old}", f"The print has {old}; corrected to {new}{why}." + (f" {remark}." if remark else "")
    if kind.startswith("perhaps"):
        both = f"So the print and {FIRST}" if same else f"So the print; {FIRST} has {bres}" if LETTER.search(bres) else "So the print"
        return f"כך בדפוס: {new}", f"{both}; {remark or 'perhaps a misprint'}."
    if kind.startswith("lost"):
        if same:
            return f"קריאה מסופקת, הושלמה על פי דפוס ברישיה: {new}", f"In {new} letters are lost or hard to see in the copy of the print that the text follows; they are filled in from {FIRST}."
        return f"קריאה מסופקת: {new}", f"In {new} letters are lost or hard to see in the copy of the print that the text follows; {FIRST} has {bres}."
    if kind.startswith("our file"):
        return f"כך בדפוס: {new}", f"So the print; an earlier version of this text had misread the word." if not LETTER.search(bres) else f"So the print and {FIRST}; an earlier version of this text had misread the word."
    if kind.startswith("unclear"):
        return f"קריאה מסופקת: {new}", f"A letter or a sign in {new} is hard to see in the print."
    if kind.startswith("the editions"):
        return f"דפוס ברישיה: {bres}", f"T{FIRST[1:]} has {bres}."
    return f"כך בדפוס: {new}", f"A mark at {new} was hard to see in the print; it was looked at again, and the word stands as it is here."


def said(note):
    """The note after the reading: `, “the esteemed way”; …` or `. As in …`"""
    note = re.sub(r'"([^"]*)"', r"“\1”", note.strip().rstrip("."))
    return f", {note}." if note.startswith("“") else f". {note}." if note else "."


def put(f, text):
    """Write in one step: many agents run this script at the same time."""
    t = f.with_name(f"{f.name}.{os.getpid()}")
    t.write_text(text, encoding="utf-8", newline="\n")
    for k in range(20):
        try:
            return os.replace(t, f)
        except PermissionError:
            time.sleep(.3)
    sys.exit(f"{f.name}: another program holds the file; run again")


def main():
    if len(sys.argv) > 2:
        num = int(sys.argv[2])
        if sys.argv[1] == "--draft":
            return draft(num)
        sys.exit(check(num)[0])
    all_, he, en, n, bad = [], {}, {}, 0, 0
    for num in sorted(C.PARTS):
        if not (ROOT / "data" / f"part-{num:02d}.he.txt").exists():
            continue
        b, blocks, src, own = check(num)
        if b:
            bad |= num <= C.LIVE        # a part in work that is not equal yet stops nobody else
            print(f"part {num} is left out")
            continue
        n = notes_of(num, src, own, blocks, num * 1000, he, en)      # the notes of each part count from NN001: a part added later moves none
        act, scene = C.PARTS[num][2]
        all_ += [{"kind": x["kind"], "act": act, "scene": scene, "poem": x["poem"], "lines": x["lines"], "calls": x.get("calls", []), "pages": x["pages"]}
                 for x in blocks]
    if bad:
        sys.exit("nothing written")
    dump = lambda name, d: put(ROOT / "data" / name, json.dumps(d, ensure_ascii=False, indent=1) + "\n")  # noqa: E731
    dump("he_all.json", all_)
    dump("ed_notes.he.json", he)
    dump("ed_notes.en.json", en)
    print(len(all_), "blocks,", len(he), "notes on the print")


if __name__ == "__main__":
    main()
