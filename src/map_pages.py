"""Interactive maps with a custom-designed hover card (HTML/CSS instead of plotly's built-in label).

Writes one page per map to charts/maps/<measure>.html and all of them on charts/02_maps_interactive.html.
The notebook shows the per-map pages full width.

Run: .venv/bin/python src/map_pages.py
"""
from pathlib import Path
import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

from map_figures import MEASURES, BY_COL, _data, _context, SURF, INK, INK2, RULE, FONT
from maps_interactive import stepped_scale

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "charts/maps"
CONFIG = {"scrollZoom": False, "doubleClick": False, "displayModeBar": False, "showTips": False, "responsive": True}

CSS = f"""
html,body{{margin:0;background:{SURF};font-family:{FONT};color:{INK}}}
.wrap{{max-width:1400px;margin:0 auto;padding:12px 16px}}
.tip{{position:fixed;z-index:10;pointer-events:none;display:none;min-width:220px;max-width:280px;
  background:#fff;border-radius:12px;box-shadow:0 6px 24px rgba(15,23,42,.14),0 1px 3px rgba(15,23,42,.08);
  overflow:hidden;font-size:13px;line-height:1.35}}
.tip .bar{{height:6px}}
.tip .body{{padding:12px 14px 12px}}
.tip .name{{font-size:15px;font-weight:600;letter-spacing:-.01em}}
.tip .prov{{font-size:12px;color:{INK2};margin-top:1px}}
.tip .val{{font-size:30px;font-weight:700;letter-spacing:-.02em;margin:10px 0 0;font-variant-numeric:tabular-nums}}
.tip .unit{{font-size:12px;color:{INK2};margin-top:2px}}
.tip .rank{{display:flex;align-items:center;gap:8px;margin-top:10px;font-size:12px;color:{INK2}}}
.tip .track{{flex:1;height:4px;border-radius:2px;background:#ecebe7;position:relative}}
.tip .dot{{position:absolute;top:-3px;width:10px;height:10px;border-radius:50%;border:2px solid #fff;
  box-shadow:0 0 0 1px rgba(0,0,0,.15);transform:translateX(-50%)}}
.tip .ctx{{margin-top:10px;padding-top:9px;border-top:1px solid #efeee9;font-size:12.5px;color:{INK}}}
"""

JS = """
(function(){
  var gd = document.getElementById('{plot_id}');
  var tip = document.getElementById('tip-{plot_id}');
  function place(ev){
    var w = tip.offsetWidth, h = tip.offsetHeight, x = ev.clientX + 18, y = ev.clientY + 18;
    if (x + w > window.innerWidth - 8) x = ev.clientX - w - 18;
    if (y + h > window.innerHeight - 8) y = ev.clientY - h - 18;
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  }
  gd.on('plotly_hover', function(e){
    var d = e.points[0].customdata;
    tip.querySelector('.bar').style.background = d[5];
    tip.querySelector('.name').textContent = d[0];
    tip.querySelector('.prov').textContent = d[1];
    tip.querySelector('.val').textContent = d[2];
    tip.querySelector('.unit').textContent = d[3];
    tip.querySelector('.rlabel').textContent = 'Rank ' + d[4] + ' of 75';
    var dot = tip.querySelector('.dot'); dot.style.left = d[6] + '%'; dot.style.background = d[5];
    var ctx = tip.querySelector('.ctx'); ctx.textContent = d[7]; ctx.style.display = d[7] ? 'block' : 'none';
    tip.style.display = 'block';
    if (e.event) place(e.event);
  });
  gd.on('plotly_unhover', function(){ tip.style.display = 'none'; });
  gd.addEventListener('mousemove', function(ev){ if (tip.style.display === 'block') place(ev); });
})();
"""

def tip_html(plot_id):
    return (f'<div class="tip" id="tip-{plot_id}"><div class="bar"></div><div class="body">'
            '<div class="name"></div><div class="prov"></div><div class="val"></div><div class="unit"></div>'
            '<div class="rank"><span class="rlabel"></span><div class="track"><div class="dot"></div></div></div>'
            '<div class="ctx"></div></div></div>')

_G = None

def figure(col, height=640):
    global _G
    if _G is None:
        _G = _data()
    g = _G
    col, title, takeaway, colors, bounds, fmt, unit = BY_COL[col]
    vals = g[col].clip(bounds[0], bounds[-1])
    cls = np.clip(np.digitize(vals, bounds[1:-1]), 0, len(colors) - 1)
    rank = g[col].rank(ascending=False, method="min").astype(int)
    pos = (100 * (75 - rank) / 74).round(1)                 # rank 1 -> right end of the track
    custom = pd.DataFrame({"name": g.district, "prov": g.province, "big": g[col].map(lambda v: fmt.format(v)),
                           "unit": unit, "rank": rank, "color": [colors[c] for c in cls], "pos": pos,
                           "ctx": _context(g, col)}).values
    gj = json.loads(g[["district", "geometry"]].to_json())
    fig = go.Figure(go.Choropleth(
        geojson=gj, featureidkey="properties.district", locations=g.district, z=vals,
        zmin=bounds[0], zmax=bounds[-1], colorscale=stepped_scale(colors, bounds),
        marker_line_color="white", marker_line_width=0.8, customdata=custom, hoverinfo="none",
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
        annotations=[dict(text="Census 2011 (CBS) and 2021 (NSO) · Nepal Survey Department official map (2020) · Chart: Bishnu Khulal",
                          x=1.0, xanchor="right", y=-0.04, yanchor="top", xref="paper", yref="paper",
                          showarrow=False, font=dict(size=10, color=INK2))])
    return fig

def fragment(col, plotly_js):
    div_id = f"map-{col}"
    html = pio.to_html(figure(col), include_plotlyjs=plotly_js, full_html=False, config=CONFIG,
                       default_width="100%", div_id=div_id, post_script=JS)
    return html + tip_html(div_id)

def page(body, title):
    return (f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{title}</title><style>{CSS}</style></head><body><div class="wrap">{body}</div></body></html>')

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for m in MEASURES:
        (OUT / f"{m[0]}.html").write_text(page(fragment(m[0], "cdn"), m[1]))
    parts = [fragment(m[0], "cdn" if i == 0 else False) for i, m in enumerate(MEASURES)]
    intro = (f'<h1 style="font-size:24px;margin:8px 0 4px">Why Nepal Left: district maps, Census 2011 and 2021</h1>'
             f'<p style="color:{INK2};margin:0 0 12px">Hover over a district to see its value and rank.</p>')
    sep = f'<div style="border-top:1px solid {RULE};margin:8px 0"></div>'
    (ROOT / "charts/02_maps_interactive.html").write_text(page(intro + sep.join(parts), "Why Nepal Left: district maps"))
    print(f"saved {len(MEASURES)} map pages in charts/maps/ and charts/02_maps_interactive.html")
