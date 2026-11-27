"""N3: district maps of migration, 2011 vs 2021 -> charts/02_*.png

Run: .venv/bin/python src/maps.py
"""
import re
from pathlib import Path

import geopandas as gpd
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import BoundaryNorm, ListedColormap

ROOT = Path(__file__).resolve().parents[1]
SURF, INK, INK2, EDGE = "#fcfcfb", "#0b0b0b", "#52514e", "#ffffff"
plt.rcParams.update({"font.family": "Helvetica Neue", "font.size": 10})

# Classed (binned) colour scales: a few clear steps read better on a map than a smooth gradient.
# Blue steps are the validated sequential ramp (100 -> 700); orange is the second sequential hue;
# the diverging scale is blue <-> red with a grey "about the same" class in the middle.
BLUE_STEPS = ["#cde2fb", "#86b6ef", "#3987e5", "#256abf", "#184f95", "#0d366b"]
ORANGE_STEPS = ["#fde3d6", "#f8b393", "#f28457", "#eb6834", "#c24e1f", "#8c3512"]
DIV_STEPS = ["#184f95", "#3987e5", "#9ec5f4", "#f0efec", "#f3b3b2", "#e34948", "#a82a29"]

def classed(steps, bounds):
    return ListedColormap(steps), BoundaryNorm(bounds, len(steps))

norm = lambda s: re.sub(r"[^a-z]", "", str(s).lower())
geo = gpd.read_file(ROOT / "data/districts_75_official.geojson").rename(columns={"district": "NAME_3"})[["NAME_3", "geometry"]]
geo["key"] = geo.NAME_3.map(norm)
d11 = pd.read_csv(ROOT / "data/districts_2011.csv", index_col=0)
d21 = pd.read_csv(ROOT / "data/districts_2021.csv", index_col=0)
df = pd.DataFrame({"absent_2011": d11.absent_per100, "absent_2021": d21.absent_per100,
                   "india_2021": d21.dest_india_pct, "born_other_2021": d21.born_other_district_pct,
                   "gulf_2021": d21.dest_middle_east_pct})
df["change"] = df.absent_2021 - df.absent_2011
df["key"] = df.index.map(norm)
g = geo.merge(df.reset_index(), on="key", validate="1:1")
assert len(g) == 75
g = g.to_crs(32645)  # UTM 45N: correct shapes for Nepal
g["pt"] = g.geometry.representative_point()

def label(ax, names, col, fmt):
    for _, r in g[g.district.isin(names)].iterrows():
        ax.annotate(f"{r.district}\n{fmt.format(r[col])}", (r.pt.x, r.pt.y), ha="center", va="center",
                    fontsize=7.5, color=INK, path_effects=[pe.withStroke(linewidth=2.5, foreground="white")])

def panel(fig, rect, col, cmap, nrm, title, names, fmt, cbar_label, ticks):
    """Draw one map in figure coordinates rect=(left, bottom, width, height), with a small colour bar
    tucked into the empty bottom-left corner of the map (below the far-west Terai)."""
    ax = fig.add_axes(rect)
    g.plot(column=col, cmap=cmap, norm=nrm, edgecolor=EDGE, linewidth=0.6, ax=ax)
    ax.set_axis_off()
    ax.set_aspect("equal")
    ax.text(0.0, 1.02, title, transform=ax.transAxes, fontsize=12.5, fontweight="bold", color=INK, va="bottom")
    label(ax, names, col, fmt)
    cax = ax.inset_axes([0.02, 0.10, 0.34, 0.035])
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=nrm)
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal", ticks=ticks, spacing="uniform")
    cb.outline.set_visible(False)
    cb.ax.set_xticklabels([f"{t:+g}" if min(ticks) < 0 and t != 0 else f"{t:g}" for t in ticks])
    cb.ax.tick_params(labelsize=8.5, colors=INK2, length=0)
    cax.set_title(cbar_label, fontsize=8.5, color=INK2, loc="left", pad=3)
    return ax

def header(fig, title, sub, source):
    fig.text(0.04, 0.985, title, ha="left", va="top", fontsize=15, fontweight="bold", color=INK)
    if sub:
        fig.text(0.04, 0.958, sub, ha="left", va="top", fontsize=10.5, color=INK2)
    fig.text(0.04, 0.008, source, ha="left", va="bottom", fontsize=8, color=INK2)

# ---------------------------------------------------------------- figure 1: absentees 2011, 2021, change
fig = plt.figure(figsize=(11, 15), facecolor=SURF)
header(fig, "Nepal's migration moved west between 2011 and 2021",
       "The far-west hills overtook the western hills. 2011 and 2021 use the same colour scale, so they compare directly.",
       "Source: Nepal Census 2011 (CBS, via HDX) and 2021 (NSO); boundaries: Nepal Survey Department official map (2020), via National GeoPortal; 75 districts (2015 splits merged). Chart: Bishnu Khulal.")
A_B = [0, 3, 6, 9, 12, 15, 21]
CH_B = [-8, -4, -2, -0.5, 0.5, 2, 4, 8]
panel(fig, (0.04, 0.645, 0.92, 0.27), "absent_2011", *classed(BLUE_STEPS, A_B), "2011: people abroad per 100 residents",
      ["Gulmi", "Syangja", "Kathmandu", "Dolpa"], "{:.1f}", "people abroad per 100 residents", A_B)
panel(fig, (0.04, 0.335, 0.92, 0.27), "absent_2021", *classed(BLUE_STEPS, A_B), "2021: people abroad per 100 residents",
      ["Achham", "Bajhang", "Gulmi", "Kathmandu", "Dolpa"], "{:.1f}", "people abroad per 100 residents", A_B)
panel(fig, (0.04, 0.025, 0.92, 0.27), "change", *classed(DIV_STEPS, CH_B),
      "Change 2011 to 2021: red = more people abroad, blue = fewer",
      ["Achham", "Bajhang", "Kanchanpur", "Gulmi", "Syangja"], "{:+.1f}", "change per 100 residents (grey = within ±0.5)", CH_B)
fig.savefig(ROOT / "charts/02_maps_absent.png", dpi=200, bbox_inches="tight", facecolor=SURF)

# ---------------------------------------------------------------- figure 2: where they go, and internal migration
fig = plt.figure(figsize=(11, 10.2), facecolor=SURF)
header(fig, "Two migrations: the far west goes to India, the rest goes overseas",
       "Inside Nepal, people move to Kathmandu Valley and the Terai (Census 2021).",
       "Source: Nepal Census 2021 (NSO); boundaries: Nepal Survey Department official map (2020), via National GeoPortal; 75 districts (2015 splits merged). Chart: Bishnu Khulal.")
panel(fig, (0.04, 0.50, 0.92, 0.40), "india_2021", *classed(ORANGE_STEPS, [0, 10, 25, 50, 75, 90, 100]), "Share of each district's absentees who are in India",
      ["Achham", "Bajhang", "Kathmandu", "Jhapa"], "{:.0f}%", "% of absentees living in India", [0, 10, 25, 50, 75, 90, 100])
panel(fig, (0.04, 0.035, 0.92, 0.40), "born_other_2021", *classed(BLUE_STEPS, [0, 5, 10, 20, 30, 45, 60]), "Residents born in another district (internal migration)",
      ["Kathmandu", "Chitawan", "Kailali", "Achham", "Manang"], "{:.0f}%", "% of residents born in another district", [0, 5, 10, 20, 30, 45, 60])
fig.savefig(ROOT / "charts/02_maps_destination.png", dpi=200, bbox_inches="tight", facecolor=SURF)
print("saved charts/02_maps_absent.png, charts/02_maps_destination.png")
