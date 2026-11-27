"""Interactive district maps, one per measure, with a designed hover card.

    from map_figures import MEASURES, build_map
    build_map("absent_2021").show()

Run directly to write charts/02_maps_interactive.html (all maps stacked on one page).
"""
from pathlib import Path

import json
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

from maps_interactive import BLUE, ORANGE, DIV, load, stepped_scale

ROOT = Path(__file__).resolve().parents[1]
SURF, INK, INK2, RULE = "#fcfcfb", "#0b0b0b", "#52514e", "#d9d8d3"
FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"
PROVINCES = {"1": "Koshi", "2": "Madhesh", "3": "Bagmati", "4": "Gandaki", "5": "Lumbini", "6": "Karnali",
             "7": "Sudurpashchim", "4/5": "Gandaki / Lumbini", "5/6": "Lumbini / Karnali"}

# column, title, takeaway, colours, class bounds, value format, unit shown under the big number
MEASURES = [
    ("absent_2021", "People abroad per 100 residents, 2021",
     "Highest in the far-west hills (Achham, Bajhang) and the western hills (Gulmi, Arghakhanchi).",
     BLUE, [0, 3, 6, 9, 12, 15, 21], "{:.1f}", "people abroad per 100 residents (2021)"),
    ("absent_2011", "People abroad per 100 residents, 2011",
     "In 2011 the western hills led: Gulmi 20.9, Arghakhanchi 20.2, Syangja 17.5.",
     BLUE, [0, 3, 6, 9, 12, 15, 21], "{:.1f}", "people abroad per 100 residents (2011)"),
    ("change", "Change in people abroad per 100 residents, 2011 to 2021",
     "Red = more people abroad, blue = fewer, grey = about the same. Migration moved west.",
     DIV, [-8, -4, -2, -0.5, 0.5, 2, 4, 8], "{:+.1f}", "change per 100 residents, 2011 to 2021"),
    ("india_2021", "Share of absentees living in India, 2021",
     "In the far west almost everyone abroad is in India; in Kathmandu only 4% are.",
     ORANGE, [0, 10, 25, 50, 75, 90, 100], "{:.0f}%", "of the district's absentees are in India"),
    ("gulf_2021", "Share of absentees living in the Gulf, 2021",
     "The Gulf dominates in the east, the Terai and the central hills.",
     ORANGE, [0, 10, 25, 40, 55, 70, 85], "{:.0f}%", "of the district's absentees are in the Gulf"),
    ("born_other_2021", "Residents born in another district, 2021",
     "Internal migration flows to Kathmandu Valley, Chitawan, Kaski and the Terai.",
     BLUE, [0, 5, 10, 20, 30, 45, 60], "{:.0f}%", "of residents were born in another district"),
    ("internet_2021", "Households with internet, 2021",
     "Connectivity is highest in Kathmandu Valley and lowest in the remote north-west.",
     BLUE, [0, 10, 20, 30, 45, 60, 80], "{:.0f}%", "of households have internet"),
    ("literacy_2021", "Literacy, people aged 5 and over, 2021",
     "Literacy is lowest in the Madhesh plains and the far-west mountains.",
     BLUE, [55, 65, 70, 75, 80, 85, 90], "{:.0f}%", "of people aged 5+ can read and write"),
]
BY_COL = {m[0]: m for m in MEASURES}

def _data():
    g = load()
    d21 = pd.read_csv(ROOT / "data/districts_21_extra.csv", index_col=0) if (ROOT / "data/districts_21_extra.csv").exists() else None
    full = pd.read_csv(ROOT / "data/districts_2021.csv", index_col=0)
    key = pd.read_csv(ROOT / "data/district_key.csv", index_col="district")
    g = g.merge(full[["dest_asean_pct", "dest_europe_pct", "electricity_pct", "province_2021"]],
                left_on="district", right_index=True)
    g["province"] = g.province_2021.astype(str).map(PROVINCES).fillna("")
    return g

def _context(g, col):
    """One short line of supporting facts, chosen for each map (only what is relevant to it)."""
    n = lambda v: f"{v:,.0f}"
    pct = lambda v: f"{v:.0f}%"
    one = lambda v: f"{v:.1f}"
    rows = {
        "absent_2021": lambda r: f"{n(r.abroad_2021)} people abroad  ·  {one(r.absent_2011)} in 2011",
        "absent_2011": lambda r: f"{one(r.absent_2021)} in 2021",
        "change": lambda r: f"{one(r.absent_2011)} in 2011  →  {one(r.absent_2021)} in 2021",
        "india_2021": lambda r: f"{n(r.abroad_2021)} people abroad  ·  Gulf {pct(r.gulf_2021)}",
        "gulf_2021": lambda r: f"{n(r.abroad_2021)} people abroad  ·  India {pct(r.india_2021)}",
        "born_other_2021": lambda r: f"{n(r.pop_2021)} residents",
        "internet_2021": lambda r: f"Electricity {pct(r.electricity_pct)} of households",
        "literacy_2021": lambda r: "",
    }
    return g.apply(rows[col], axis=1)

def _card(g, col, fmt, unit):
    rank = g[col].rank(ascending=False, method="min").astype(int)
    cd = pd.DataFrame({"name": g.district, "prov": g.province,
                       "big": g[col].map(lambda v: fmt.format(v)),
                       "sub": unit + "  ·  rank " + rank.astype(str) + " of 75",
                       "ctx": _context(g, col)})
    return cd.values

def _template(with_context=True):
    muted = f"color:{INK2}"
    t = ("<span style='font-size:14px'><b>%{customdata[0]}</b></span>"
         f"<span style='{muted}'>  ·  %{{customdata[1]}}</span><br>"
         "<span style='font-size:6px'> </span><br>"
         "<span style='font-size:20px'><b>%{customdata[2]}</b></span><br>"
         "<span style='font-size:4px'> </span><br>"
         f"<span style='{muted}'>%{{customdata[3]}}</span>")
    if with_context:
        t += "<br>%{customdata[4]}"
    return t + "<extra></extra>"

# no zooming, panning or toolbar: the maps stay put
CONFIG = {"scrollZoom": False, "doubleClick": False, "displayModeBar": False, "showTips": False, "responsive": True}

def show_map(col, height=680):
    build_map(col, height).show(config=CONFIG)

_G = None

def build_map(col, height=680):
    global _G
    if _G is None:
        _G = _data()
    g = _G
    col, title, takeaway, colors, bounds, fmt, unit = BY_COL[col]
    gj = json.loads(g[["district", "geometry"]].to_json())
    fig = go.Figure(go.Choropleth(
        geojson=gj, featureidkey="properties.district", locations=g.district,
        z=g[col].clip(bounds[0], bounds[-1]), zmin=bounds[0], zmax=bounds[-1],
        colorscale=stepped_scale(colors, bounds), marker_line_color="white", marker_line_width=0.8,
        customdata=_card(g, col, fmt, unit), hovertemplate=_template(col != "literacy_2021"),
        colorbar=dict(orientation="h", x=0.0, xanchor="left", y=0.0, yanchor="top", len=0.42, thickness=12,
                      tickvals=bounds, ticktext=[f"{b:+g}" if bounds[0] < 0 and b != 0 else f"{b:g}" for b in bounds],
                      tickfont=dict(size=11, color=INK2), outlinewidth=0,
                      title=dict(text=unit, side="top", font=dict(size=11, color=INK2)))))
    fig.update_geos(visible=False, projection_type="mercator", bgcolor=SURF,
                    lonaxis_range=[80.0, 88.25], lataxis_range=[26.3, 30.5], domain=dict(x=[0, 1], y=[0.08, 1]))
    fig.update_layout(
        height=height, autosize=True, dragmode=False, margin=dict(l=8, r=8, t=78, b=70), paper_bgcolor=SURF,
        font=dict(family=FONT, color=INK),
        title=dict(text=f"<b>{title}</b><br><span style='font-size:13px;color:{INK2}'>{takeaway}</span>",
                   x=0.01, y=0.97, font=dict(size=18)),
        hoverlabel=dict(bgcolor="white", bordercolor=RULE, align="left",
                        font=dict(family=FONT, size=12.5, color=INK)),
        annotations=[dict(text="Census 2011 (CBS) and 2021 (NSO) · Nepal Survey Department official map (2020) · Chart: Bishnu Khulal",
                          x=1.0, xanchor="right", y=-0.04, yanchor="top", xref="paper", yref="paper",
                          showarrow=False, font=dict(size=10, color=INK2))])
    return fig

if __name__ == "__main__":
    parts = []
    for i, m in enumerate(MEASURES):
        fig = build_map(m[0], height=700)
        parts.append(pio.to_html(fig, include_plotlyjs="cdn" if i == 0 else False, full_html=False,
                                 config=CONFIG, default_width="100%"))
    page = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Why Nepal Left: district maps</title>
<style>body{{margin:0;background:{SURF};font-family:{FONT};color:{INK}}} .wrap{{max-width:1400px;margin:0 auto;padding:16px}}
h1{{font-size:24px;margin:8px 0 4px}} p.sub{{color:{INK2};margin:0 0 12px}} .map{{border-top:1px solid {RULE};padding-top:8px;margin-top:8px}}</style>
</head><body><div class="wrap"><h1>Why Nepal Left: district maps, Census 2011 and 2021</h1>
<p class="sub">Hover over a district to see its value and rank.</p>
{''.join(f'<div class="map">{p}</div>' for p in parts)}
</div></body></html>"""
    out = ROOT / "charts/02_maps_interactive.html"
    out.write_text(page)
    print("saved", out)
