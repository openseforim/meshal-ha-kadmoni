# Isaac ibn Sahula, *Meshal ha-Kadmoni*: Hebrew and English

*The Fable of the Ancient One* (Castile, 1281): animal fables, stories and debates in Hebrew rhymed prose, with poems and pictures. In each of its five gates an
objector speaks against a virtue, and the author answers him with a tale. Hebrew text with an English translation row by row.

**Read it:** <https://openseforim.org/meshal-ha-kadmoni/>

## Status

| Part | Content | Images | State |
|---|---|---|---|
| 1 | Title page, opening poem and preface | 8–11 | translated, reviewed |
| 2 | The author's introduction | 11–14 | translated, reviewed |
| 3 | Gate 1: the sage who played the fool | 14–17 | translated, reviewed |
| 4 | Gate 1: the lion, the fox and the deer | 17–22 | translated, reviewed |
| – | The rest of Gate 1, and Gates 2 to 5 | 22–135 | not started |

About 10% of the work, counted in words. The translation is by Claude (Anthropic), directed and reviewed by Ezra Brand. A second agent compared each part with the
Hebrew, and doubtful letters were compared with the images of the print.

## The Hebrew text

**Hebrew text: [Baal Shem Tov House Press](https://baalshemtovhouse.com/manuscripts/mashal-hakadmoni-venice-1546)** (December 2026, CC BY-SA 4.0), used with permission. It
follows one copy of the Venice print of about 1546: Library of Congress, [Rosenwald 845](https://hdl.loc.gov/loc.rbc/Rosenwald.0845). It was read with the help of AI
tools and tested. The reader has a note for each word that the press corrected, for letters that are hard to see, and for words that may be misprints. The rows are ours.

**Images of the print:** the scan panel shows another copy of the same print, [HebrewBooks 45890](https://hebrewbooks.org/45890), trimmed (`docs/scans/`), because it
is easier to read. The link above the panel opens the color image of the copy that the text follows: Library of Congress, Rare Book and Special Collections Division.
"Image 14" is the Library's number of the image.

## Corrections

A mistake in the text or the translation: [open an issue](https://github.com/openseforim/meshal-ha-kadmoni/issues). A mistake in the Hebrew also goes to the press.

## Licence

Text and translation: CC BY-SA 4.0. Please keep the credit line of the Hebrew text, with its address.

## For developers

| File | Use |
|---|---|
| `scripts/extract_hebrew.py` | the source in `source/` and the rows in `data/part-NN.he.txt` → `data/he_all.json` and the notes on the print; `--check NN` compares every letter with the source |
| `scripts/config.py`, `scripts/build_site.py` | settings, build (`oskit.play` of the [build kit](https://github.com/openseforim/kit)); `--show NN`, `--check NN` |
| `scripts/verses.py`, `scripts/serve_preview.py` | Bible references; local preview |
| `scripts/make_figures.py`, `data/pictures.json` | the woodcuts in `docs/figures/`, cut out of the same PDF, and the row under which each one stands |
| `scripts/make_scans.py` | the page images in `docs/scans/` from the PDF of HebrewBooks 45890 |
| `BRIEF.md` | the rules for a part |

The pages are built and published by GitHub Actions; `docs/*.html` and `docs/work.json` are not committed. The survey of the sources is in `RESEARCH.md`.
