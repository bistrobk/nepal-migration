"""Read rotated (landscape) annex tables from pdfplumber pages.

Each table row becomes a list of cell strings. Cells are split where the gap
between characters along the row is larger than `cell_gap` points; spaces and
commas inside numbers (thousand separators) are dropped.
"""
from collections import defaultdict


def rotated_rows(page, tol=2.5, cell_gap=7.0):
    rows = defaultdict(list)
    for c in page.chars:
        if c["upright"]:
            continue
        b = c["matrix"][1]
        cx, cy = (c["x0"] + c["x1"]) / 2, (c["top"] + c["bottom"]) / 2
        along, across = (-cy, cx) if b > 0 else (cy, -cx)
        rows[round(across / tol)].append((along, c["text"]))
    out = []
    for k in sorted(rows):
        cells, cur, prev = [], "", None
        for along, t in sorted(rows[k]):
            if prev is not None and along - prev > cell_gap and cur.strip():
                cells.append(cur.strip()); cur = ""
            cur += t; prev = along
        if cur.strip():
            cells.append(cur.strip())
        out.append(cells)
    return out


def num(s):
    s = s.replace(" ", "").replace(",", "")
    if s in ("-", "–", ""):
        return 0
    return int(s) if s.isdigit() else None


def split_row(cells):
    """Return (name, [ints]) or None. Name = leading non-numeric cells."""
    name, nums = [], []
    for c in cells:
        v = num(c)
        if v is None and not nums:
            name.append(c)
        elif v is not None:
            nums.append(v)
        else:
            return None
    return (" ".join(name), nums) if name and nums else None
