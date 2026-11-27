"""N3: interactive district map (plotly) -> charts/02_map_interactive.html

One full-width map with a dropdown to switch measure; hover any district to see all its numbers.
Run: .venv/bin/python src/maps_interactive.py   (or import build_figure() in a notebook)
"""
import json
import re
from pathlib import Path

import geopandas as gpd
import pandas as pd
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
norm = lambda s: re.sub(r"[^a-z]", "", str(s).lower())

BLUE = ["#cde2fb", "#86b6ef", "#3987e5", "#256abf", "#184f95", "#0d366b"]
ORANGE = ["#fde3d6", "#f8b393", "#f28457", "#eb6834", "#c24e1f", "#8c3512"]
DIV = ["#184f95", "#3987e5", "#9ec5f4", "#f0efec", "#f3b3b2", "#e34948", "#a82a29"]

MEASURES = [  # column, label, colours, class bounds, value format
    ("absent_2021", "2021: people abroad per 100 residents", BLUE, [0, 3, 6, 9, 12, 15, 21], "{:.1f}"),
    ("absent_2011", "2011: people abroad per 100 residents", BLUE, [0, 3, 6, 9, 12, 15, 21], "{:.1f}"),
    ("change", "Change 2011 to 2021 (per 100 residents)", DIV, [-8, -4, -2, -0.5, 0.5, 2, 4, 8], "{:+.1f}"),
    ("india_2021", "2021: % of absentees in India", ORANGE, [0, 10, 25, 50, 75, 90, 100], "{:.0f}%"),
    ("gulf_2021", "2021: % of absentees in the Gulf", ORANGE, [0, 10, 25, 40, 55, 70, 85], "{:.0f}%"),
    ("born_other_2021", "2021: % of residents born in another district", BLUE, [0, 5, 10, 20, 30, 45, 60], "{:.0f}%"),
    ("internet_2021", "2021: % of households with internet", BLUE, [0, 10, 20, 30, 45, 60, 80], "{:.0f}%"),
    ("literacy_2021", "2021: literacy, % of people aged 5+", BLUE, [55, 65, 70, 75, 80, 85, 90], "{:.0f}%"),
]

def stepped_scale(colors, bounds):
    """Plotly colourscale with hard steps at the class bounds (so the map shows clear classes)."""
    lo, hi = bounds[0], bounds[-1]
    pos = [(b - lo) / (hi - lo) for b in bounds]
    scale = []
    for i, c in enumerate(colors):
        scale += [[pos[i], c], [pos[i + 1], c]]
    return scale

def load():
    geo = gpd.read_file(ROOT / "data/districts_75_official.geojson").rename(columns={"district": "NAME_3"})[["NAME_3", "geometry"]]
    geo["key"] = geo.NAME_3.map(norm)
    d11 = pd.read_csv(ROOT / "data/districts_2011.csv", index_col=0)
    d21 = pd.read_csv(ROOT / "data/districts_2021.csv", index_col=0)
    df = pd.DataFrame({
        "absent_2011": d11.absent_per100, "absent_2021": d21.absent_per100,
        "india_2021": d21.dest_india_pct, "gulf_2021": d21.dest_middle_east_pct,
        "born_other_2021": d21.born_other_district_pct, "internet_2021": d21.internet_pct,
        "literacy_2021": d21.literacy_pct, "pop_2021": d21.population, "abroad_2021": d21.absent_pop})
    df["change"] = df.absent_2021 - df.absent_2011
    df["key"] = df.index.map(norm)
    g = geo.merge(df.reset_index(), on="key", validate="1:1")
    g["geometry"] = g.geometry.simplify(0.002)  # lighter file, same look
    # plotly (d3) needs polygon rings wound clockwise, otherwise a district fills the whole map
    from shapely.geometry import MultiPolygon, Polygon
    from shapely.geometry.polygon import orient
    def cw(geom):
        if isinstance(geom, Polygon):
            return orient(geom, sign=-1.0)
        if isinstance(geom, MultiPolygon):
            return MultiPolygon([orient(p, sign=-1.0) for p in geom.geoms])
        polys = [p for p in getattr(geom, "geoms", []) if isinstance(p, (Polygon, MultiPolygon))]
        return cw(MultiPolygon([q for p in polys for q in (p.geoms if isinstance(p, MultiPolygon) else [p])]))
    g["geometry"] = g.geometry.apply(cw)
    return g

def build_figure(height=None):
    g = load()
    gj = json.loads(g[["district", "geometry"]].to_json())
    hover = ("<b>%{customdata[0]}</b><br>"
             "Abroad per 100: %{customdata[1]:.1f} (2011) → %{customdata[2]:.1f} (2021)<br>"
             "People abroad 2021: %{customdata[3]:,.0f} of %{customdata[4]:,.0f} residents<br>"
             "In India: %{customdata[5]:.0f}%  ·  In the Gulf: %{customdata[6]:.0f}%<br>"
             "Born in another district: %{customdata[7]:.0f}%<br>"
             "Internet: %{customdata[8]:.0f}% of households  ·  Literacy: %{customdata[9]:.0f}%<extra></extra>")
    custom = g[["district", "absent_2011", "absent_2021", "abroad_2021", "pop_2021", "india_2021", "gulf_2021",
                "born_other_2021", "internet_2021", "literacy_2021"]].values

    fig = go.Figure()
    for i, (col, label, colors, bounds, fmt) in enumerate(MEASURES):
        fig.add_trace(go.Choropleth(
            geojson=gj, featureidkey="properties.district", locations=g.district, z=g[col].clip(bounds[0], bounds[-1]),
            zmin=bounds[0], zmax=bounds[-1], colorscale=stepped_scale(colors, bounds),
            marker_line_color="white", marker_line_width=0.8, customdata=custom, hovertemplate=hover,
            visible=(i == 0), name=label,
            colorbar=dict(title=dict(text=label, side="top", font=dict(size=12, color="#52514e")),
                          orientation="h", x=0.0, xanchor="left", y=-0.02, yanchor="top", len=0.45, thickness=14,
                          tickvals=bounds, ticktext=[f"{b:+g}" if bounds[0] < 0 and b != 0 else f"{b:g}" for b in bounds],
                          tickfont=dict(size=11, color="#52514e"), outlinewidth=0)))
    buttons = [dict(label=label, method="update",
                    args=[{"visible": [j == i for j in range(len(MEASURES))]}])
               for i, (_, label, *_r) in enumerate(MEASURES)]
    fig.update_geos(visible=False, projection_type="mercator", bgcolor="#fcfcfb",
                    lonaxis_range=[80.0, 88.25], lataxis_range=[26.3, 30.5], domain=dict(x=[0, 1], y=[0.06, 1]))
    fig.update_layout(
        autosize=True, height=None, margin=dict(l=10, r=10, t=110, b=90), paper_bgcolor="#fcfcfb",
        font=dict(family="Helvetica Neue, Helvetica, Arial, sans-serif", color="#0b0b0b"),
        title=dict(text="<b>Why Nepal Left: district map, Census 2011 and 2021</b><br>"
                        "<span style='font-size:13px;color:#52514e'>Choose a measure from the menu. Hover over a district for all its numbers.</span>",
                   x=0.01, y=0.97, font=dict(size=20)),
        updatemenus=[dict(buttons=buttons, direction="down", x=0.01, xanchor="left", y=1.06, yanchor="top",
                          bgcolor="white", bordercolor="#d9d8d3", font=dict(size=12))],
        annotations=[dict(text="Source: Nepal Census 2011 (CBS, via HDX) and 2021 (NSO); boundaries: Nepal Survey Department official map (2020), via National GeoPortal; 75 districts. Chart: Bishnu Khulal.",
                          x=1.0, xanchor="right", y=-0.1, yanchor="top", xref="paper", yref="paper", showarrow=False,
                          font=dict(size=10, color="#52514e"))])
    if height:
        fig.update_layout(height=height)
    return fig

if __name__ == "__main__":
    fig = build_figure()
    out = ROOT / "charts/02_map_interactive.html"
    fig.write_html(out, include_plotlyjs="cdn", full_html=True, config={"responsive": True, "displaylogo": False},
                   default_width="100%", default_height="92vh")
    print("saved", out)
