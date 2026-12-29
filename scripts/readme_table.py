"""Write the table of the parts in README.md from scripts/config.py: py -3.13 -X utf8 -I scripts/readme_table.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import config as C  # noqa: E402

lines = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
at = [i for i, x in enumerate(lines) if x.startswith("| ") and not x.startswith("| Part")]
starts = {**{k: v[1:] for k, v in C.STARTS.items()}, max(C.STARTS) + 1: (136, 1)}
rows = []
for k in range(1, C.LIVE + 1):
    a, b = starts[k][0], starts[k + 1]
    rows.append(f"| {k} | {C.PARTS[k][0]} | {a}–{b[0] - (b[1] == 1)} | translated, reviewed |")
if C.LIVE < max(C.STARTS):
    rows.append(f"| – | The rest | {starts[C.LIVE + 1][0]}–135 | in work |")
lines[at[0]:at[-1] + 1] = rows
(ROOT / "README.md").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
