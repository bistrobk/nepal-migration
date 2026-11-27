"""Story section for the dashboard: summary, key findings, the new finding (N11),
and the full report.md rendered as HTML. Imported by build_dashboard.py."""
import base64, html, io, json, re
from pathlib import Path

import pandas as pd
from PIL import Image

ESC = html.escape


# ------------------------------------------------------------------ images
def img_uri(path: Path, max_w=1100) -> str:
    im = Image.open(path).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    im = im.quantize(256, method=Image.Quantize.MEDIANCUT)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def figure(root, name, alt, caption=""):
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return (f'<figure class="st-fig"><img loading="lazy" alt="{ESC(alt)}" '
            f'src="{img_uri(root / "charts" / name)}">{cap}</figure>')


# ------------------------------------------------------------------ markdown
def inline(s: str) -> str:
    s = ESC(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    return s


def md_to_html(md: str, root: Path, shown: set) -> str:
    out, lines, i = [], md.splitlines(), 0
    para, lst = [], None  # lst = ("ul"|"ol", [items])

    def flush():
        nonlocal para, lst
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []
        if lst:
            tag, items = lst
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            lst = None

    while i < len(lines):
        ln = lines[i].rstrip()
        s = ln.strip()
        if not s:
            flush(); i += 1; continue
        m = re.match(r"^(#{1,3})\s+(.*)", s)
        if m:
            flush()
            lvl = len(m.group(1)) + 2  # '#' -> h3 inside the page
            if lvl == 3:  # report title: skip, the details summary names it
                i += 1; continue
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>"); i += 1; continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", s)
        if m:
            flush()
            name = Path(m.group(2)).name
            if name in shown:
                out.append(f'<p class="note">[{ESC(m.group(1))}: chart shown above]</p>')
            else:
                shown.add(name)
                out.append(figure(root, name, m.group(1)))
            i += 1; continue
        if s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            head, body = rows[0], [r for r in rows[1:] if not re.match(r"^:?-+:?$", r[0] or "-")]
            t = "<div class='st-tbl'><table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
            t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(t + "</tbody></table></div>"); continue
        m = re.match(r"^(-|\d+\.)\s+(.*)", s)
        if m:
            if para: flush()
            tag = "ul" if m.group(1) == "-" else "ol"
            if lst and lst[0] != tag: flush()
            if not lst: lst = (tag, [])
            lst[1].append(m.group(2)); i += 1; continue
        if lst and ln.startswith("  "):  # continuation of a list item
            lst[1][-1] += " " + s; i += 1; continue
        if lst: flush()
        para.append(s); i += 1
    flush()
    return "\n".join(out)


# ------------------------------------------------------------------ SVG charts
SHORT = {
    "Remote mountains, low migration": "Remote mountains",
    "Western hills, Gulf-bound": "Western hills",
    "Far-west, India-bound": "Far-west",
    "East and inner Terai, average": "East & inner Terai",
    "Madhesh plains, men only": "Madhesh plains",
    "Cities and connected": "Cities",
}


def tip(title, rows):
    return ESC(json.dumps(dict(t=title, r=rows)), quote=True)


def svg_shrink(df: pd.DataFrame) -> str:
    """Grouped horizontal bars: % of districts in each cluster that lost people."""
    g = (df.assign(a=df.g_0111 < 0, b=df.g_1121 < 0)
           .groupby("cluster_label").agg(n=("district", "size"), a=("a", "sum"), b=("b", "sum")))
    g["pa"], g["pb"] = 100 * g.a / g.n, 100 * g.b / g.n
    g = g.sort_values(["pb", "pa"], ascending=False)
    W, L, R, bh, gap, top = 600, 140, 52, 12, 2, 8
    rowh = 2 * bh + gap + 16
    H = top + rowh * len(g) + 26
    x = lambda v: L + (W - L - R) * v / 100
    p = [f'<svg class="st-svg" viewBox="0 0 {W} {H}" role="img" aria-label="Share of districts that lost people, by cluster">']
    for t in (0, 25, 50, 75, 100):
        p.append(f'<line class="gr" x1="{x(t)}" x2="{x(t)}" y1="{top-4}" y2="{H-22}"/>'
                 f'<text class="ax" x="{x(t)}" y="{H-8}" text-anchor="middle">{t}%</text>')
    for k, (lab, r) in enumerate(g.iterrows()):
        y0 = top + k * rowh
        p.append(f'<text class="lb" x="{L-10}" y="{y0+bh+gap/2+4}" text-anchor="end">{ESC(SHORT.get(lab, lab))}</text>')
        rows = [["var(--c1)", "2001–11", f"{int(r.a)} of {int(r.n)} ({r.pa:.0f}%)"],
                ["var(--c2)", "2011–21", f"{int(r.b)} of {int(r.n)} ({r.pb:.0f}%)"]]
        for j, (v, cls) in enumerate(((r.pa, "s1"), (r.pb, "s2"))):
            yy = y0 + j * (bh + gap)
            w = max(x(v) - L, 0)
            if w > 0:
                p.append(f'<rect class="{cls}" x="{L}" y="{yy}" width="{w:.1f}" height="{bh}" rx="3"/>')
            else:
                p.append(f'<line class="{cls}-z" x1="{L}" x2="{L}" y1="{yy}" y2="{yy+bh}"/>')
            if j == 1:
                p.append(f'<text class="vl" x="{L+w+6:.1f}" y="{yy+bh-2}">{v:.0f}%</text>')
        p.append(f'<rect class="hit" x="0" y="{y0-4}" width="{W}" height="{rowh-4}" data-tip="{tip(lab, rows)}"/>')
    p.append("</svg>")
    return "".join(p)


def svg_shift(n10: pd.DataFrame) -> str:
    """Diverging bars: change in people abroad 2011→2021 by cluster."""
    d = n10.sort_values("abs_chg", ascending=False)
    W, L, R, bh, top = 600, 140, 60, 16, 8
    rowh = bh + 12
    H = top + rowh * len(d) + 26
    lo, hi = -100_000, 150_000
    x = lambda v: L + (W - L - R) * (v - lo) / (hi - lo)
    p = [f'<svg class="st-svg" viewBox="0 0 {W} {H}" role="img" aria-label="Change in people abroad 2011 to 2021, by cluster">']
    for t in range(-100_000, 150_001, 50_000):
        cls = "zr" if t == 0 else "gr"
        p.append(f'<line class="{cls}" x1="{x(t)}" x2="{x(t)}" y1="{top-4}" y2="{H-22}"/>'
                 f'<text class="ax" x="{x(t)}" y="{H-8}" text-anchor="middle">{"+" if t > 0 else ""}{t//1000}k</text>')
    for k, r in enumerate(d.itertuples()):
        y0 = top + k * rowh
        v = r.abs_chg
        x0, x1 = sorted((x(0), x(v)))
        cls = "up" if v > 0 else "dn"
        p.append(f'<text class="lb" x="{L-10}" y="{y0+bh-4}" text-anchor="end">{ESC(SHORT.get(r.cluster, r.cluster))}</text>')
        p.append(f'<rect class="{cls}" x="{x0:.1f}" y="{y0}" width="{max(x1-x0,1.5):.1f}" height="{bh}" rx="3"/>')
        lx, anc = (x1 + 6, "start") if v > 0 else (x0 - 6, "end")
        p.append(f'<text class="vl" x="{lx:.1f}" y="{y0+bh-4}" text-anchor="{anc}">{v/1000:+.0f}k</text>')
        rows = [[None, "People abroad 2011", f"{r.abs_2011:,}"], [None, "People abroad 2021", f"{r.abs_2021:,}"],
                [None, "Change", f"{v:+,}"], [None, "Share of all abroad", f"{r.share_2011:.1f}% → {r.share_2021:.1f}%"],
                [None, "Population change", f"{r.pop_chg:+.1f}%"]]
        p.append(f'<rect class="hit" x="0" y="{y0-4}" width="{W}" height="{rowh}" data-tip="{tip(r.cluster, rows)}"/>')
    p.append("</svg>")
    return "".join(p)


CAUSE_ORDER = [("Province", "Region (province)"), ("Janajati", "Caste mix: Janajati share"), ("Migration level", "Earlier migration"),
               ("Women's share", "Women's share of absentees"), ("Literacy", "Literacy"), ("Dalit", "Caste mix: Dalit share"),
               ("Road density", "Roads"), ("Mobile phones", "Mobile phones"), ("Electricity", "Electricity"),
               ("Income", "Income"), ("Conflict deaths", "Conflict deaths")]


def read_dominance(root: Path) -> dict:
    """Parse the two dominance tables in results/n12_missed.md (falls back to n8_roads.md)
    -> {label: {"a": pct 2001-11, "b": pct 2011-21}}."""
    f = root / "results" / "n12_missed.md"
    txt = (f if f.exists() else root / "results" / "n8_roads.md").read_text()
    out, cur = {}, None
    for ln in txt.splitlines():
        if ln.startswith("### "):
            cur = "b" if "2011 → 2021" in ln else "a" if "2001 → 2011" in ln else None
            continue
        if ln.startswith("## ") or ln.startswith("### Robust"):
            cur = None
        m = re.match(r"\|\s*([^|*]+?)\s*\|\s*([\d.]+)\s*\|\s*(\d+)%\s*\|", ln)
        if cur and m:
            for key, lab in CAUSE_ORDER:
                if m.group(1).startswith(key):
                    out.setdefault(lab, {})[cur] = int(m.group(3))
    return out


def svg_causes(dom: dict) -> str:
    """Grouped horizontal bars: % of the explained change each factor accounts for, both decades."""
    labs = [lab for _, lab in CAUSE_ORDER if lab in dom]
    W, L, R, bh, gap, top = 600, 140, 70, 10, 2, 8
    rowh = 2 * bh + gap + 12
    H = top + rowh * len(labs) + 26
    x = lambda v: L + (W - L - R) * v / 70
    p = [f'<svg class="st-svg" viewBox="0 0 {W} {H}" role="img" aria-label="Share of the change in migration explained by each factor">']
    for t in (0, 10, 20, 30, 40, 50, 60, 70):
        p.append(f'<line class="gr" x1="{x(t)}" x2="{x(t)}" y1="{top-4}" y2="{H-22}"/>'
                 f'<text class="ax" x="{x(t)}" y="{H-8}" text-anchor="middle">{t}%</text>')
    for k, lab in enumerate(labs):
        y0 = top + k * rowh
        d = dom[lab]
        p.append(f'<text class="lb" x="{L-10}" y="{y0+bh+gap/2+4}" text-anchor="end">{ESC(lab)}</text>')
        rows = []
        for j, (key, cls, per) in enumerate((("a", "s1", "2001–11"), ("b", "s2", "2011–21"))):
            yy = y0 + j * (bh + gap)
            v = d.get(key)
            rows.append([f"var(--c{j+1})", per, "not tested" if v is None else f"{v}% of explained"])
            if v is None:
                p.append(f'<text class="vl" x="{L+4}" y="{yy+bh-1}">not tested</text>')
                continue
            w = x(v) - L
            if w > 0:
                p.append(f'<rect class="{cls}" x="{L}" y="{yy}" width="{w:.1f}" height="{bh}" rx="3"/>')
            else:
                p.append(f'<line class="{cls}-z" x1="{L}" x2="{L}" y1="{yy}" y2="{yy+bh}"/>')
            p.append(f'<text class="vl" x="{L+w+6:.1f}" y="{yy+bh-1}">{v}%</text>')
        p.append(f'<rect class="hit" x="0" y="{y0-4}" width="{W}" height="{rowh-2}" data-tip="{tip(lab, rows)}"/>')
    p.append("</svg>")
    return "".join(p)


# ------------------------------------------------------------------ the story
def build_story(root: Path) -> str:
    n11 = pd.read_csv(root / "results" / "n11_depopulation.csv")
    n10 = pd.read_csv(root / "results" / "n10_shift.csv")
    shrank_a, shrank_b = int((n11.g_0111 < 0).sum()), int((n11.g_1121 < 0).sum())
    both = int(((n11.g_0111 < 0) & (n11.g_1121 < 0)).sum())
    q = n11.absent_per100_2011 >= n11.absent_per100_2011.quantile(0.75)
    top_pct = round(100 * (n11[q].g_1121 < 0).mean())
    rest_pct = round(100 * (n11[~q].g_1121 < 0).mean())
    wh = n10.set_index("cluster").loc["Western hills, Gulf-bound"]
    fw = n10.set_index("cluster").loc["Far-west, India-bound"]

    shown = set()

    def fig(name, alt, cap=""):
        shown.add(name)
        return figure(root, name, alt, cap)

    findings = [
        ("1", "Migration doubled in the 2000s, then levelled off",
         "In 2001 about 3.7 people were abroad for every 100 at home in the average district. By 2011 it was 7.7. "
         "In 2021 it was still 7.7. The big jump came during and just after the civil war, together with the Gulf and Malaysia job boom.",
         "Nepal is no longer in a fast rise. Migration is now a stable, large part of life.",
         fig("01_timeline.png", "National timeline of migration and remittances")),
        ("2", "Where you live matters most",
         "We tested many possible reasons side by side. The province a district is in explains about half of the "
         "differences in the 2001–11 change (52%) and almost two-thirds in 2011–21 (64%). Once caste mix and other factors "
         "are added, province still comes first (35% and then 45%), and caste mix comes second. "
         "Literacy mattered in the first wave, then faded.",
         "Migration runs through networks: once people from one area find work abroad, neighbours follow the same route.",
         fig("12_what_explains.png", "How much each factor explains the rise")),
        ("3", "The war and roads explain very little",
         "Districts with more conflict deaths did not send more people abroad: conflict explains 3% and then 0% (2% and 1% in the fuller model). "
         "Roads seem to help at first, but the effect disappears once we account for neighbouring districts being alike.",
         "The usual stories (\"people fled the war\", \"roads opened the door\") do not show up in the district data.",
         fig("11_roads.png", "Roads and migration")),
        ("4", "Six kinds of migration district",
         "Grouping districts by their migration pattern gives six types. The far-west sends the most (12.8 per 100) and 92% go to India. "
         "The western hills are close behind (12.4) but go to the Gulf and Malaysia. Remote mountains send the fewest (3.8).",
         "There is no single \"Nepali migrant\". Policy for the far-west (India, no permit) and the hills (Gulf, permits) has to differ.",
         fig("08_clusters.png", "Map of the six district clusters")),
        ("5", "Richer districts send students, poorer districts send workers",
         "Students were 9.6% of people abroad in 2021, up from 4.2% in 2001. Kathmandu sends 27.5 students per 1,000 people; "
         "in Dailekh students are under 1% of those abroad. 38% of students are women, against 11% of workers.",
         "Study abroad is growing fastest and is the main way Nepali women leave.",
         fig("09_study_map.png", "Map of student share of absentees")),
    ]

    f_html = "".join(
        f'<article class="st-find"><div class="st-num">{n}</div><div class="st-body"><h3>{t}</h3><p>{body}</p>'
        f'<p class="st-mean"><b>What it means:</b> {mean}</p>{img}</div></article>'
        for n, t, body, mean, img in findings)

    dom = read_dominance(root)
    report = md_to_html((root / "report.md").read_text(), root, shown)

    return f"""
<section class="st-hero" id="top">
  <p class="st-kicker">Nepal migration project · censuses 2001, 2011, 2021 · 75 districts</p>
  <h1>Why Nepal Left</h1>
  <p class="st-lede">One in every thirteen Nepalis lives abroad, and the money they send home is about a quarter of the economy.
  This project asks which districts send people, why, and what happens to the places they leave.
  The short answer: <b>where you live predicts migration far better than war, roads or income</b>, and the districts that sent people first are now starting to empty.</p>
  <div class="st-stats">
    <div class="st-stat"><b>2.19M</b><span>Nepalis abroad in 2021</span></div>
    <div class="st-stat"><b>7.5</b><span>abroad for every 100 at home</span></div>
    <div class="st-stat"><b>{dom["Region (province)"]["b"] + dom["Caste mix: Janajati share"]["b"] + dom["Caste mix: Dalit share"]["b"]}%</b><span>of the 2011–21 change explained by region and caste mix</span></div>
    <div class="st-stat"><b>{shrank_b} of 75</b><span>districts lost people in 2011–21</span></div>
  </div>
</section>

<nav class="st-nav" aria-label="Sections"><a href="#how">Method</a><a href="#findings">Findings</a><a href="#new">New</a><a href="#causes">Causes</a><a href="#limits">Limits</a><a href="#report" onclick="document.getElementById('report').open=true">Report</a><a href="#explore">Explore</a></nav>

<section class="st-sec" id="how">
  <h2>How this was done</h2>
  <ul class="st-how">
    <li><b>Data:</b> published census tables of people absent abroad for 2001, 2011 and 2021, joined to conflict deaths, literacy, income, roads, phones, labour permits and caste mix. 2021 districts are merged back to the 75 of 2011.</li>
    <li><b>Methods:</b> regressions with robust errors, a test of how much each factor explains (dominance analysis, now with caste mix and women's share of absentees), a spatial model that allows neighbours to be alike, and k-means to group similar districts.</li>
    <li><b>Read with care:</b> 75 districts and three censuses is a small sample. Everything here is a pattern, not proof of cause.</li>
  </ul>
</section>

<section class="st-sec" id="findings">
  <h2>Five key findings</h2>
  {f_html}
</section>

<section class="st-sec st-new" id="new">
  <h2>New: the districts that sent people first are now emptying</h2>
  <p>Most work on Nepal counts who leaves. We also looked at what happens next. Nepal's population grew 10% in 2011–21,
  yet <b>{shrank_b} of 75 districts got smaller</b> (up from {shrank_a} in 2001–11), and {both} shrank in both decades.
  The shrinking districts are the ones that had high migration ten years before:
  of the quarter of districts with the most people abroad in 2011, <b>{top_pct}% lost population by 2021</b>, against {rest_pct}% of the rest.</p>
  <div class="st-two">
    <figure class="st-card">
      <h3>Share of districts that lost people</h3>
      <div class="legend"><span class="key"><i style="background:var(--c1)"></i>2001–11</span><span class="key"><i style="background:var(--c2)"></i>2011–21</span></div>
      {svg_shrink(n11)}
      <figcaption>Hover a row for counts. Labels show 2011–21.</figcaption>
    </figure>
    <figure class="st-card">
      <h3>Change in people abroad, 2011 → 2021</h3>
      <div class="legend"><span class="key"><i style="background:var(--d5)"></i>more abroad</span><span class="key"><i style="background:var(--d1)"></i>fewer abroad</span></div>
      {svg_shift(n10)}
      <figcaption>Number of people absent abroad. Hover a row for details.</figcaption>
    </figure>
  </div>
  <p><b>What this shows.</b> The western hills (Baglung, Gulmi, Syangja and others) were Nepal's first big Gulf-migration area.
  There, the number of people abroad actually <i>fell</i> by {-wh.abs_chg/1000:.0f}k between 2011 and 2021, while the population also fell ({wh.pop_chg:+.1f}%)
  and households got smaller. That points to whole families leaving, for Kathmandu, the Terai or abroad, rather than one man going and coming back.
  The far-west looks like the hills did ten years earlier: people abroad rose by {fw.abs_chg/1000:.0f}k, and {int((n11[n11.cluster_label=='Far-west, India-bound'].g_1121<0).sum())} of its 9 districts shrank for the first time.</p>
  <p><b>Why it matters.</b> Migration seems to come in stages: first one person goes, then the family follows, then the village empties.
  If that is right, the far-west is the next place where schools, farms and local services will lose people.
  <span class="muted">Caveat: this is a pattern in census totals. Falling births and moves inside Nepal also shrink districts and are not separated here.</span></p>
</section>

<section class="st-sec st-cause" id="causes">
  <h2>So what caused it?</h2>
  <p class="st-lede-s">Census data can show patterns, not prove causes. But it can rule some ideas out, and history fills in the rest.
  The chart shows how much of the change in migration each factor explains, once the others are taken into account.
  It uses the fuller model, which adds caste mix and other factors, so province's share is lower here than in the main model
  (52% and then 64%).</p>
  <figure class="st-fig">
    <h3>Share of the explained change, by factor</h3>
    <div class="legend"><span class="key"><i style="background:var(--c1)"></i>2001–11</span><span class="key"><i style="background:var(--c2)"></i>2011–21</span></div>
    {svg_causes(dom)}
    <figcaption>Dominance analysis of district regressions. Phones, electricity and women's share were only tested for 2011–21. Hover a row for details.</figcaption>
  </figure>
  <div class="st-two">
    <div class="st-card st-out">
      <h3>What the data rules out</h3>
      <p><b>War.</b> Conflict deaths explain {dom["Conflict deaths"]["a"]}% and then {dom["Conflict deaths"]["b"]}%. Rolpa and Rukum, where the war was worst, do not send more people.</p>
      <p><b>Roads.</b> {dom["Roads"]["a"]}% and then {dom["Roads"]["b"]}%, and the effect disappears once neighbouring districts are allowed to look alike.</p>
    </div>
    <div class="st-card st-in">
      <h3>What the data points to</h3>
      <p><b>Region.</b> Even with caste and other factors added, province explains {dom["Region (province)"]["a"]}% and then {dom["Region (province)"]["b"]}%. Where you live matters most.</p>
      <p><b>Caste mix.</b> Janajati share explains {dom["Caste mix: Janajati share"]["a"]}% and then {dom["Caste mix: Janajati share"]["b"]}%.
      Districts with more Magar, Tamang, Rai, Gurung or Tharu people saw smaller rises; Khas-Arya-heavy hill districts saw bigger ones.
      Caste and region overlap, so part of "region" is really caste networks.</p>
      <p><b>A head start.</b> Districts that already sent people kept sending more ({dom["Earlier migration"]["b"]}%).
      In the first wave literacy mattered too ({dom["Literacy"]["a"]}%): better-educated districts were the first to go.</p>
      <p><b>Women leaving.</b> Where more of the absentees were women in 2011, migration rose more by 2021 ({dom["Women's share of absentees"]["b"]}%).</p>
    </div>
  </div>
  <div class="st-card">
    <h3>By caste group <span class="muted">(pick “Caste group” in Level)</span></h3>
    <p>Districts are grouped by the caste that is over half their people. <b>Khas-Arya districts</b> (19, mostly far-west hills)
    went from 4.2 to 9.5 absent per 100 and kept rising after 2011; 82% of their absentees are in <b>India</b>.
    <b>Janajati districts</b> (29) peaked in 2011 (7.2) and fell to 6.6, with 43% in the Gulf.
    <b>Madhesi districts</b> (9, Terai) send the fewest (5.1), almost all men (95%), and 59% go to the <b>Gulf</b>.
    No district is Dalit-majority, but the third with the most Dalit people has the most households with someone abroad (29% vs 20%).</p>
    <p class="muted">This compares districts, not people: the census does not count absentees by caste.</p>
  </div>
  <h3 class="st-sub">The likely causes <span class="muted">(from history, not proven here)</span></h3>
  <ol class="st-causes">
    <li><b>Too few jobs at home.</b> Small farms and low farm income, and little work outside farming.</li>
    <li><b>Demand abroad.</b> The Gulf and Malaysia hired on a large scale from the 2000s. The open border made India the easy choice for the far-west.</li>
    <li><b>Easier rules.</b> Passports and licensed recruitment agencies after 1990, then the Foreign Employment Act in 2007.</li>
    <li><b>Networks.</b> Friends, relatives, loans and agents in the same villages. This is why region shows up so strongly.</li>
    <li><b>Remittances.</b> Money sent home, about a quarter of GDP, pays for the next person to go.</li>
  </ol>
  <p class="st-note"><b>A missed signal: moves inside Nepal.</b> Districts where more people were born in another district had bigger rises
  (+1.2 abroad per 100 for one step up, p = 0.001), even after all the factors above. People who already moved once inside Nepal seem
  more likely to move abroad. <span class="muted">Measured in 2021, so it may partly be a result of migration. Young-male share showed no clear link.</span></p>
  <p class="st-take"><b>In one line:</b> no jobs at home, demand abroad, and networks that make leaving easy. War and roads mattered much less than people think.</p>
</section>

<section class="st-sec" id="limits">
  <h2>Limits</h2>
  <ul class="st-how">
    <li><b>COVID count.</b> The 2021 census was taken in November 2021, during COVID. Many workers had come home or could not leave, so people abroad are undercounted, and by different amounts in different districts.</li>
    <li><b>Region is a stand-in.</b> "Province" hides the real drivers: the open India border, long migration history (Gorkha soldiers, old hill routes), poor hill farmland and caste and village networks.</li>
    <li><b>Districts, not people.</b> We compare districts. A district pattern need not hold for each family.</li>
    <li><b>Cause can run both ways.</b> Money sent home pays for school, phones and houses, so 2011 literacy and phones may partly be results of earlier migration.</li>
    <li><b>Reported by the family.</b> People abroad are counted by the household at home. Families who all left are missed.</li>
    <li><b>Caste is from 2021</b> and is used as a slow-changing background. <b>Land was not tested:</b> district farm-size data could not be downloaded.</li>
    <li>75 districts and three censuses: small sample, patterns only. No district remittance data; income is a 2011 estimate. Labour permits miss India.</li>
  </ul>
</section>

<details class="st-report" id="report">
  <summary>Read the full report <span class="muted">(methods, tables, references)</span></summary>
  <div class="st-rep-body">{report}</div>
</details>
"""
