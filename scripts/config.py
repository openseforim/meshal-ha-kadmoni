"""Settings of the Meshal ha-Kadmoni reader, used by build_site.py and extract_hebrew.py."""
import json
from pathlib import Path

SLUG = "meshal-ha-kadmoni"
TITLE_HE = "משל הקדמוני"
PRESS = "https://baalshemtovhouse.com/manuscripts/mashal-hakadmoni-venice-1546"
CREDIT = "Hebrew text: Baal Shem Tov House Press"
SRC_LINK = (PRESS, CREDIT)
BY_ID, BY_ANCHORS = None, {}    # not from Project Ben-Yehuda
SCAN_ITEM = "https://hdl.loc.gov/loc.rbc/Rosenwald.0845"
SCAN = "https://tile.loc.gov/image-services/iiif/service:rbc:rbc0001:2020:2020rosen0845:{:04d}/full/1600,/0/default.jpg"
# image n of the Library's scan = @PAGE n of the press's file. The scan panel shows a clearer copy of the same print, HebrewBooks 45890, trimmed
# (scripts/make_scans.py; page 1 of its PDF = image 8); the link above the panel opens the Library's color image.
SCAN_IMG = "scans/p{:02d}.png"
SCAN_TITLE = "image {page} of the scan of the Venice print: show the scan"
PDF_OFFSET = 0
SKIP_EMPTY = True
PAGES, FIXES = {}, []           # the page starts are in data/part-NN.he.txt
# places where we read the print otherwise than the press's file: (page, line): (the file, our reading). The files in source/ stay as the press sent them.
READINGS = {(62, 25): ("ר[?ג]ל[?וי]", "בגלוי"), (118, 20): ("והיה לנו", "ויהיה לנו")}     # clear in HebrewBooks 45890; worn in the Library's copy

GATES = {0: "Title page and preface", 1: "Gate 1: Reason and Wisdom", 2: "Gate 2: Repentance", 3: "Gate 3: Good Counsel",
         4: "Gate 4: Humility", 5: "Gate 5: The Fear of God"}

# the first line of each part in the press's file: number: (gate, page, line), a line as the press counts it, after @PAGE. A part ends where the next one starts.
STARTS = {1: (0, 8, 1), 2: (1, 11, 25), 3: (1, 14, 14), 4: (1, 17, 13), 5: (1, 22, 26), 6: (1, 28, 1), 7: (1, 32, 1),
          8: (2, 36, 12), 9: (2, 41, 16), 10: (2, 44, 24), 11: (2, 48, 11), 12: (2, 53, 5), 13: (2, 58, 14), 14: (2, 62, 13),
          15: (3, 66, 1), 16: (3, 69, 31), 17: (3, 73, 4), 18: (3, 76, 5),
          19: (4, 81, 15), 20: (4, 86, 7), 21: (4, 89, 13), 22: (4, 94, 4), 23: (4, 97, 36), 24: (4, 100, 34),
          25: (5, 103, 23), 26: (5, 108, 1), 27: (5, 112, 20), 28: (5, 115, 20), 29: (5, 119, 8), 30: (5, 124, 21), 31: (5, 129, 6), 32: (5, 132, 1)}
_TITLES = json.loads((Path(__file__).resolve().parents[1] / "data" / "titles.json").read_text(encoding="utf-8"))     # "05": [title, subtitle]
# number: (title, subtitle, first (gate, part), last (gate, part))
PARTS = {k: (*_TITLES.get(f"{k:02d}", [f"{GATES[g]} (part {k})", ""]), (g, k), (g, k)) for k, (g, _, _) in STARTS.items()}
PLAN = ""                       # the line of oskit.play about the parts to come: none, the work is complete

BEFORE = """<i>Meshal ha-Kadmoni</i> ("The Fable of the Ancient One") is a book of Hebrew fables in rhymed prose, with poems and pictures, by Isaac ibn Sahula of
Castile, who dates his turn to writing to 1281. It has five gates, on reason, repentance, good counsel, humility and the fear of God. In each gate an
objector (<i>ha-makshe</i>) first speaks against the virtue and tells a tale to prove his point; then the author (<i>ha-meḥabber</i>) answers him with a tale of his
own, in which the animals know the Bible and the Talmud. Nearly every line is built from words of the Bible."""

ABOUT = """Isaac ibn Sahula wrote <i>Meshal ha-Kadmoni</i> in Castile. In the preface he says that Jews of his time took their pleasure in the tales of other
nations, and that he wrote these fables to give them a Hebrew book of the same kind, drawn from the Bible and the Talmud."""

INDEX_BODY = f"""<h2>The Hebrew text</h2>
<ul>
<li><b><a href="{PRESS}">{CREDIT}</a></b> (the edition of 29 December 2026, CC BY-SA 4.0), used with the kind permission of the press. It follows
one copy of the Venice print of about 1546: <a href="https://hdl.loc.gov/loc.rbc/Rosenwald.0845">Rosenwald 845</a> of the Library of
Congress. The press compared it with the first edition: where Venice has a slip and the first edition the right word, the text has the right word; where both
make sense, Venice stands; where both have the same doubtful word, it stands, and a note says "perhaps".</li>
<li><b>The first edition</b>, Brescia, about 1491. The notes with a B (B1, B2 …) give its readings where they correct, change or confirm a word. They were read from the page
images of two copies in the Biblioteca Nazionale Centrale, Florence (Magl. M.6.27 and Magl. 22.B.6.32). The notes say what the Venice print has where the text was corrected,
and where the translation follows the first edition against the text on the page.</li>
<li><b>Images of the print.</b> The scan panel shows another copy of the same print, <a href="https://hebrewbooks.org/45890">HebrewBooks 45890</a>, because it is
easier to read; a letter can look a little different there. The link above the panel opens the color image of the copy that the text follows: Library of Congress,
Rare Book and Special Collections Division.</li>
<li><b>Corrections.</b> A small number in the text is the call of a note on the print: a misprint that the press corrected, a letter that is hard to see,
or a word that may be a misprint and stands as printed. The whole list of the press, with the readings of both editions:
<a href="corrections.html">Corrections: Baal Shem Tov House Press</a>.</li>
<li><b>Pictures.</b> The words above a woodcut have a row of their own, and the woodcut stands under it, cut out of HebrewBooks 45890 and straightened. "Image 14" is the start of a page of the print, by the Library's number of the image; it shows the whole page.</li>
</ul>

<h2>Method</h2>
<ul>
<li><b>Rows.</b> The print runs on, with slanted strokes between many of the rhymed clauses. One row here is a pair or a small group of clauses. The division into
rows is ours. In the poems the print divides words between two columns; they are joined here.</li>
<li><b>English.</b> Close to the Hebrew, row for row; rhyme and meter are not kept.</li>
<li><b>Biblical and rabbinic phrases.</b> References in gray brackets identify them; each was checked against the Hebrew or Aramaic text. Verse numbers are
those of the Hebrew Bible.</li>
<li><b>Uncertain renderings</b> and word plays have the mark ⚠ and a note at the end of the page.</li>
<li><b>Translator.</b> The translation is by Claude (Anthropic), directed and reviewed by Ezra Brand.</li>
</ul>"""

WORK = {"schema": 1, "slug": SLUG, "order": 29, "kind": "translation",
        "title": "Isaac ibn Sahula, *Meshal ha-Kadmoni*", "short_title": "*Meshal ha-Kadmoni*",
        "doi": "10.5281/zenodo.25801406", "title_he": TITLE_HE, "author": "Isaac ibn Sahula (13th century)", "source_lang": "Hebrew",
        "status_label": "Complete · the preface, the introduction and the five gates",
        "start": "part-01.html", "start_label": "Preface",
        "summary": "Hebrew animal fables and debates in rhymed prose, Castile, about 1281: Hebrew with an English translation row by row.",
        "base_edition": {"label": "Venice, about 1546 (Library of Congress, Rosenwald 845); Hebrew text: Baal Shem Tov House Press (2026)", "scan_url": SCAN_ITEM},
        "method": "Row-aligned Hebrew and English; the Hebrew text of Baal Shem Tov House Press (CC BY-SA 4.0).",
        "cite": "Isaac ibn Sahula, *Meshal ha-Kadmoni*, Hebrew text (Baal Shem Tov House Press) with English translation, ed. Ezra Brand. Open Seforim",
        "url": "https://openseforim.org/meshal-ha-kadmoni/",
        "repo": "https://github.com/openseforim/meshal-ha-kadmoni",
        "text_credit": {"label": CREDIT, "url": PRESS},
        "licence": {"name": "CC BY-SA 4.0", "url": "https://creativecommons.org/licenses/by-sa/4.0/"}}

# --- the names and lines of the pages (read by the build kit's builder, oskit.play) ---
SHORT = "Ibn Sahula, Meshal ha-Kadmoni"
TITLE_HTML = "Isaac ibn Sahula, <i>Meshal ha-Kadmoni</i>"
SUBTITLE = "The Fable of the Ancient One: Hebrew fables in rhymed prose, with an English translation row by row"
BACKGROUND_BLURB = "Isaac ibn Sahula and his book: the author, the form, the world of the fables, the prints and their pictures"
ED_NOTE = "note {n} on the print"
ED_HEAD = "Notes on the Venice print"
PART_ABOUT = f"""{{n}} rows. <a href="{PRESS}">{CREDIT}</a> (CC BY-SA 4.0), after the Venice print of about 1546. One row is a pair or a small group of
rhymed clauses. References in <span class="ref">[gray brackets]</span> are the translator's identifications of biblical and rabbinic phrases, each checked against
the source. <a class="warn" href="#notes">⚠</a> marks an uncertain rendering or a word play. A small number is the call of a note on the print.
"Image 14" is the start of a page of the print, by the number of the Library's image."""
