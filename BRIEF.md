# Brief: translating a part of *Meshal ha-Kadmoni*

Isaac ibn Sahula, Castile, 1281: rhymed prose (maqama) and poems; animal fables; almost every clause is made of words of the Bible, many of the Talmud and Midrash.
Read first: `C:\Users\ezrab\Ezra Brandt\Claude\judaica\openseforim-kit\docs\TRANSLATION-RULES.md` (the rules for the English), then this file. The sister work in the
same genre is Taḥkemoni: read 60 lines of `...\judaica\tahkemoni\data\gate-01.en.txt` beside `gate-01.he.json` for the tone.

## Files of part NN (in `...\judaica\meshal-ha-kadmoni\data\`): edit only these three
1. `part-NN.he.txt`: the Hebrew in rows. A script made a first division; **you make the right one.** You may only move row breaks and block breaks, join the words that a poem
   splits between columns, take out `|` and the final `:`, and add or drop ` / ` inside a row. Every letter, vowel point and mark of abbreviation stays.
   - A row is one unit of sense that can be translated by itself: mostly a rhymed pair or triple of clauses, 5 to 16 words. Keep ` / ` between the clauses inside a row.
     In long passages without strokes find the rhymes and the sense yourself, and break there.
   - `@prose`, `@poem`, `@title` (headings), `@caption` (the words above a woodcut) start a block; a blank line ends one. A new paragraph of the print (the big opening words) starts a block. When a
     caption stands in the middle of a sentence of the prose, keep it where it is.
   - `<p12>` (image 12 starts here) stays before the same word.
   - A line of a poem = one row, with ` / ` between its two halves (door and lock) when you can see them.
   - Check: `py -3.13 -I scripts/extract_hebrew.py --check NN </dev/null` must say "letters equal to the source".
2. `part-NN.en.txt`: exactly one English line for each Hebrew row, a blank line between blocks (no @ marks here).
   Marks: `[Ps 45:2]` a Bible reference; `[Sanhedrin 97a]` a rabbinic one; `⚠n` a note, numbered from 1 in the order of the part; the calls `{1002}` of the notes on the print, which you see in the Hebrew
   block list of `--show NN`: put each into the English of the same row.
3. `part-NN.notes.json`: `{"1": {"he": "the Hebrew words", "note": "..."}, ...}` for the ⚠ marks: a doubtful sense, a word play, an allusion that the English cannot show, a thing of the period without
   which the row cannot be understood. About one for 60 to 100 words here; no more than needed.

When 1 is done: `py -3.13 -I scripts/extract_hebrew.py </dev/null` writes the Hebrew for the build (other agents run it too: if it fails for a part that is not yours, wait a minute and run it again), then
`py -3.13 -I scripts/build_site.py --show NN </dev/null` and, after 2 and 3, `--check NN`. Do not run the full build. Then `py -3.13 -I -m oskit.lint . --part NN </dev/null` (points at places; judge each).

## The English
- Natural and close, row for row: all that the author says, in English that an educated reader enjoys. No rhyme. Present the wit: the comedy of animals who quote Scripture must come through.
- Verses keep the wording of the JPS/RSV tradition where it fits the row, in modern English ("you", not "thou").
- **Ibn Sahula twists his verses.** First ask where a phrase comes from, then what it means here. The reference goes where the reader gains by it: clear quotations and echoes of a whole phrase (three words, or two
  rare ones). `cf.` for a turned verse. Not every common word.
- Abbreviated words (ולבו׳ = ולבות or the like) are read out by the sense and the rhyme.
- Names in the whole book: המקשה "the objector"; המחבר "the author"; השער "gate"; המשכיל "the sage"; השועל "the fox"; הצבי "the deer"; הארי "the lion"; השור "the ox"; הפרא "the wild ass"; שכל "reason";
  חכמה "wisdom"; בינה "understanding"; משל "fable", "parable" or "tale" by the sense; מליצה "eloquence", "fine speech"; אלדים (so in the print) "God". Title: *Meshal ha-Kadmoni*, "The Fable of the
  Ancient One" (1 Sam 24:14). אדום, ישמעאל, הגרים, מואב in the preface are the peoples of the author's time under biblical names: see the rules on names.
- Dates: creation era with the CE year in brackets.

## References and doubts
- Check every reference on disk: `py -3.13 -I scripts/verses.py check data/part-NN.en.txt </dev/null` for the Bible (also `show "Judg 14:3"`, `find "כפיר אריות"`), and
  `py -3.13 -I "C:\Users\ezrab\Ezra Brandt\Claude\judaica\tools\corpus_find.py" "<words>" [--in Bavli] </dev/null` for the Talmud, Midrash and Maimonides (`--batch <file>` for many). None from memory.
- A strange phrase is first a quotation, then an error: search before you call it a misprint. The Hebrew follows one worn copy of a print of about 1546, where ה/ח, ב/כ, ד/ר, ו/י look alike. Where you think that another letter
  was meant, keep the Hebrew, translate the sense, and say so in a ⚠ note (and in your report, with page and line: the press wants to hear of it).
- The first edition (Brescia, about 1491): `py -3.13 -X utf8 scripts/print_page.py brescia <page> <out.png>`; which page: `reports\brescia-map.md`. For reading only.
- Raphael Loewe's English translation (Littman, 2004) is in copyright: do not look for it, and do not use wording that you remember from it.

## Work rules
Python only from a script file, `py -3.13 -I file.py </dev/null` with a `timeout`; never `py -`, `py -I -`, an empty `-c` or an empty heredoc (they hang for hours). Start scripts that print Hebrew with
`sys.stdout.reconfigure(encoding="utf-8")`. No git, no publishing, no other files changed, nothing left running. No web access is needed.
The report goes to `reports/part-NN.<maker|review>.md`: uncertain places; suspected misprints (page and line of the press's file, the print, the reading, why); "Works needed on disk".
