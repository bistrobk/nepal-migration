"""Write the filled N1 notebook (notebooks/01_timeline.ipynb). Run: .venv/bin/python src/fill_n1_notebook.py"""
import nbformat as nbf
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {"name": "nepal-migration", "display_name": "Python (nepal-migration)", "language": "python"}
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell

SHORT = '''short = {
    1990: "Democracy restored",
    1996: "War begins",
    2001: "Royal massacre",
    2005: "King's takeover",
    2006: "Peace deal",
    2007: "Foreign Employment Act",
    2008: "Republic",
    2015: "Earthquake + constitution",
    2020: "COVID-19",
}'''

nb.cells = [
md("""# N1 — Nepal's migration story, 1990–2024 (timeline chart)

**Goal:** one clear chart that tells the national story: remittances and labour migration rising, with the key political events marked.

Filled in by Claude on 17 Nov 2026 with explanations under each step. Read the *Why* notes so you can explain every line in an interview.

**Output:** `../charts/01_timeline.png`"""),
code("""import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("../data/national.csv")
df.head()"""),
md("## Step 1 — Look at the data"),
code("df.info()"),
code("# How many years have data in each column?\ndf.notna().sum()"),
code('df.loc[df["year"].isin([1993, 2002, 2024]), ["year", "remit_pct_gdp", "remit_usd_bn", "labour_permits_new_fy"]]'),
md("""**What we see**
- Remittances (World Bank) start in **1993**; electricity starts in **1996**.
- Labour permits exist only for 10 years: the yearly series for 2004–2021 is only in chart images in the government reports (see `../data/README.md`).
- Remittances were **1.5% of GDP in 1993** and **26% in 2024**.

*Why this step:* before plotting, always check what's missing. A line through missing years would invent data."""),
md("## Step 2 — First line chart"),
code("""fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(df["year"], df["remit_pct_gdp"], color="tab:blue", lw=2.5)
ax.set_ylabel("Remittances (% of GDP)")
ax.set_title("Remittances received, % of GDP")
plt.show()"""),
md("*Why:* the simplest version first. The big story is already visible: almost nothing until about 2000, then a climb to a quarter of the economy."),
md("## Step 3 — Shade the civil war"),
code("""fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(df["year"], df["remit_pct_gdp"], color="tab:blue", lw=2.5)
ax.axvspan(1996, 2006, color="grey", alpha=0.15)
ax.text(2001, 28, "Civil war\\n1996–2006", ha="center", va="top", color="dimgrey")
ax.set_ylabel("Remittances (% of GDP)")
plt.show()"""),
md("*Why:* `axvspan` shades a range on the x-axis. The take-off in remittances happens **during** the war, the first link between your drivers."),
md("## Step 4 — Add labour permits on a second axis"),
code("""fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(df["year"], df["remit_pct_gdp"], color="tab:blue", lw=2.5, label="Remittances (% of GDP)")
ax.axvspan(1996, 2006, color="grey", alpha=0.15)
ax.set_ylabel("Remittances (% of GDP)", color="tab:blue")

ax2 = ax.twinx()   # second y-axis sharing the same x-axis
permits = df.dropna(subset=["labour_permits_new_fy"])
ax2.scatter(permits["year"], permits["labour_permits_new_fy"] / 1000, color="tab:orange", s=45, zorder=3,
            label="New labour permits (thousands)")
ax2.set_ylabel("New labour permits per year (thousands)", color="tab:orange")

h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper left")
plt.show()"""),
md("""*Why:* the two series have different units (percent vs. hundreds of thousands), so they need two y-axes (`twinx`).
Permits are **dots, not a line**, because there are gaps; joining them would pretend we know the missing years.
Dividing by 1,000 keeps the axis labels short."""),
md("## Step 5 — Mark the events"),
code(SHORT + """
fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(df["year"], df["remit_pct_gdp"], color="tab:blue", lw=2.5)
for year, label in short.items():
    ax.axvline(year, ls=":", lw=0.8, color="black", alpha=0.6)
    ax.text(year + 0.2, 29.5, label, rotation=90, va="top", fontsize=8)
ax.set_ylim(0, 30)
plt.show()"""),
md("*Why:* dotted lines and rotated labels stop the text overlapping. Short labels are kept in a dictionary so the chart stays readable; the full text is still in the CSV."),
md("""## Step 6 — Final chart (redesigned)

The first version put remittances and permits on **two y-axes** in one plot. That is a classic chart mistake: the reader can't tell
which line belongs to which scale, and the crossing points mean nothing. The final version uses **small multiples** instead:
four panels stacked on the **same time axis**, one measure each, with the war band and event lines running through all of them.

The drawing code lives in `../src/chart_timeline.py` so the notebook stays short. Open it to see each panel."""),
code("""%run ../src/chart_timeline.py
from IPython.display import Image
Image("../charts/01_timeline.png", width=900)"""),
md("""*Why these choices:*
- **One measure per panel, shared x-axis**: every panel reads on its own scale, and events line up vertically.
- **Event strip on top**: labels sit in their own row (two levels where years are close, e.g. 2005-2008) so nothing overlaps the data.
- **Selective labels**: only the start, peak and latest values are labelled, not every point.
- **Permits as dots**: gaps stay honest; a note says 2004-2021 is not yet extracted.
- **Colour**: one blue for single-measure panels; blue + orange only where two lines share a panel (colour-blind-safe palette).
- **Title states the finding**, subtitle gives the second point, source line credits the data."""),
md("""## Step 7 — What the chart shows (3 sentences)

1. Remittances were a tiny part of Nepal's economy in the early 1990s (about 1.5% of GDP), but took off during the Maoist civil war (1996–2006), and new work permits rose from about 28,000 in 1999/2000 to 105,000 in 2001/02.
2. The growth did not stop when the war ended: after the peace deal and the republic, remittances climbed to around a quarter of GDP by 2015 and permits peaked near 520,000 in 2013/14, dipped in 2018–19 and the COVID years, then reached new highs of about 500,000 a year.
3. Caveats: part of the 2001→2002 jump reflects money moving from informal (hundi) to formal channels rather than a real one-year surge, and permits leave out migration to India, so they undercount total migration.

**So what:** conflict may have *started* the exodus, but money (and later connectivity) kept it going. That is what the district analysis (N2–N6) will test."""),
md("""*Connectivity and democracy are now panels 3 and 4 of the main chart.* Mobile phones went from zero to more than one per person between 2005 and 2016, the same years migration became mass migration. Democracy fell during the war and the King's takeover and recovered after 2008 (the 2012-13 dip is the period with no elected parliament); migration kept rising through both, so democracy alone doesn't explain the trend."""),
]
nbf.write(nb, ROOT / "notebooks/01_timeline.ipynb")
print("written")
