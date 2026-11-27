"""Build data/destination_2021.csv: each district's 2021 absentees by destination (India share).

Source: NPHC 2021 International Migration report, Annex 25 (77 districts).
Usage: python src/build_destination_2021.py <report text file from pypdf>

Zero cells are blank in the PDF, so short rows lose column positions. Only the first
number (India) and the last (total) are safe; middle_east (4th column) is kept only for
full 14-number rows. Each row is checked: the other numbers must sum to the total.
Nawalparasi East+West and Rukum East+West are merged to match the 75-district panel.
"""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
text = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
start = max(i for i, l in enumerate(text) if l.startswith("Annex 25:"))  # skip the contents page
end = next(i for i, l in enumerate(text[start + 1:], start + 1) if l.startswith("Annex 26"))
rx = re.compile(r"^([A-Za-z][A-Za-z ()\-]*?)\s+([\d,]+(?:\s+[\d,]+)*)$")

rows, carry = {}, ""
for ln in text[start:end]:
    ln = ln.strip()
    if re.fullmatch(r"[A-Za-z][A-Za-z ]*", ln) and carry == "":
        carry = ln  # name split over two lines, e.g. "Nawalparasi" / "(East) 9,118 ..."
        m = None
    else:
        m = rx.match(f"{carry} {ln}".strip())
        carry = ""
    if not m:
        continue
    name = re.sub(r"\s+", " ", m.group(1)).strip()
    if name.lower().startswith(("total", "district", "nepal")):
        continue
    nums = [int(x.replace(",", "")) for x in m.group(2).split()]
    if len(nums) < 3 or sum(nums[:-1]) != nums[-1]:
        continue
    rows[name.upper()] = dict(india=nums[0], total=nums[-1],
                              middle_east=nums[3] if len(nums) == 14 else None)
assert len(rows) == 77, f"parsed {len(rows)} districts, expected 77"

key = list(csv.DictReader(open(ROOT / "data/district_key.csv")))
alias = {"NAWALPARASI (EAST)": "NAWALPARASI (BARDAGHAT SUSTA EAST)",
         "NAWALPARASI (WEST)": "NAWALPARASI (BARDAGHAT SUSTA WEST)",
         "TEHRATHUM": "TERHATHUM", "KAPILVASTU": "KAPILBASTU"}
rows = {alias.get(k, k): v for k, v in rows.items()}
out = []
for k in key:
    parts = [p.strip() for p in k["names_2021"].split(";")]
    vals = [rows.pop(p) for p in parts]  # KeyError = name mismatch
    india, total = sum(v["india"] for v in vals), sum(v["total"] for v in vals)
    me = None if any(v["middle_east"] is None for v in vals) else sum(v["middle_east"] for v in vals)
    out.append(dict(district=k["district"], india=india, middle_east=me, total=total,
                    india_share=round(100 * india / total, 2)))
assert not rows, f"unmatched: {list(rows)}"
assert len(out) == 75

with open(ROOT / "data/destination_2021.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)
print("India", sum(r["india"] for r in out), "total", sum(r["total"] for r in out))
