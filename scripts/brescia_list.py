"""Read the "## Brescia list" of reports/part-NN.review.md into data/brescia/NN.json, make the notes, and show where their calls are missing in the English.
  py -3.13 -X utf8 -I scripts/brescia_list.py NN"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding="utf-8")
k = f"{int(sys.argv[1]):02d}"
rep = (ROOT / "reports" / f"part-{k}.review.md").read_text(encoding="utf-8")
if "## Brescia list" not in rep:
    sys.exit("no heading ## Brescia list")
rows = sorted((json.loads(x.strip().rstrip(",")) for x in rep.split("## Brescia list")[-1].splitlines() if x.strip().startswith("[")), key=lambda r: (r[0], r[1]))
assert all(len(r) == 5 for r in rows)
f = ROOT / "data" / "brescia" / f"{k}.json"
f.write_bytes(("[\n" + ",\n".join(" " + json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n").encode("utf-8"))
out = subprocess.run([sys.executable, "-X", "utf8", "-I", str(ROOT / "scripts" / "extract_hebrew.py")], capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=100)
print("\n".join(x for x in (out.stdout + out.stderr).splitlines() if f"part {int(k)}:" in x or "part" not in x or f"{k}.json" in x))
if out.returncode:
    sys.exit("extract_hebrew.py stopped")
show = subprocess.run([sys.executable, "-X", "utf8", "-I", str(ROOT / "scripts" / "build_site.py"), "--show", k], capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=60).stdout
en = (ROOT / "data" / f"part-{k}.en.txt").read_text(encoding="utf-8")
notes = json.loads((ROOT / "data" / "ed_notes.en.json").read_text(encoding="utf-8"))
print("Calls that the English does not have yet (the Hebrew row, then the note):")
calls, i = {}, 0
for line in show.splitlines():
    if line.startswith("--- block"):
        m = re.search(r"note\): (\[\[.*\]\])", line)
        calls, i = {}, 0
        for at, n in json.loads(m[1]) if m else []:
            calls.setdefault(at, []).append(n)
        if calls and re.search(r"line\(s\)", line) is None:
            print(line[:200])
        continue
    for n in calls.pop(i, []) if line.strip() else []:
        if "{" + str(n) + "}" not in en:
            print(line.strip(), "\n     ", n, notes.get(str(n), ""))
    i += 1
missing = [n for n in notes if int(n) // 1000 == int(k) and "{" + n + "}" not in en]
print("missing:", *missing)
