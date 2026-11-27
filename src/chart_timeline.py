"""Timeline small multiples for Nepal 1990-2024 -> charts/01_timeline.png (used by notebook N1)."""
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/national.csv")

SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e1"
S1, S2 = "#2a78d6", "#eb6834"          # categorical slots 1-2 (validated palette)
WAR = "#efeeea"
plt.rcParams.update({"font.family": "Helvetica Neue", "font.size": 10, "axes.edgecolor": GRID,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})

events = [(1990, "Democracy restored", 0), (1996, "War begins", 0), (2001, "Royal massacre", 0),
          (2005, "King's takeover", 1), (2006, "Peace deal", 0), (2008, "Republic", 1),
          (2015, "Earthquake +\nconstitution", 0), (2020, "COVID-19", 0)]

fig = plt.figure(figsize=(12, 11), facecolor=SURF)
gs = fig.add_gridspec(5, 1, height_ratios=[0.55, 2.2, 1.6, 1.6, 1.3], hspace=0.38, top=0.925, bottom=0.08)
axE = fig.add_subplot(gs[0]); axes = [fig.add_subplot(gs[i], sharex=axE) for i in range(1, 5)]

def style(ax, title, sub=None):
    ax.set_facecolor(SURF)
    ax.axvspan(1996, 2006, color=WAR, zorder=0, lw=0)
    for y, _, _ in events:
        ax.axvline(y, color="#d9d8d3", lw=0.7, zorder=1)
    ax.grid(axis="y", color=GRID, lw=1); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    ax.set_title(title, loc="left", fontsize=11.5, color=INK, fontweight="bold", pad=4)
    if sub: ax.text(0, 1.0, sub, transform=ax.transAxes, fontsize=9, color=INK2, va="bottom", ha="left",
                    position=(0.0, 1.13))

# event strip
axE.set_facecolor(SURF); axE.axis("off"); axE.set_ylim(0, 2)
axE.axvspan(1996, 2006, ymin=0, ymax=0.35, color=WAR, lw=0)
axE.text(2001, 0.35, "Civil war 1996–2006", ha="center", va="center", fontsize=9, color=INK2, style="italic")
for y, lab, row in events:
    axE.plot([y, y], [0.75, 0.95 + row * 0.6], color="#bdbcb6", lw=0.8)
    axE.text(y, 1.0 + row * 0.6, lab, ha="center", va="bottom", fontsize=8.5, color=INK)

# A remittances
a = axes[0]; style(a, "Remittances received, % of GDP")
r = df.dropna(subset=["remit_pct_gdp"])
a.fill_between(r.year, r.remit_pct_gdp, color=S1, alpha=0.10, lw=0)
a.plot(r.year, r.remit_pct_gdp, color=S1, lw=2, solid_capstyle="round")
for yr in (1993, 2015, 2024):
    v = r.loc[r.year == yr, "remit_pct_gdp"].item()
    a.plot(yr, v, "o", ms=7, color=S1, mec=SURF, mew=2, zorder=4)
    a.annotate(f"{v:.1f}%", (yr, v), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9, color=INK)
a.set_ylim(0, 32); a.set_yticks([0, 10, 20, 30]); a.set_yticklabels(["0%", "10%", "20%", "30%"])
a.annotate("2002 jump partly a recording change\n(informal to formal channels)", (2002, 11.2), xytext=(2003.3, 4.5),
           fontsize=8, color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7))

# B labour permits
b = axes[1]; style(b, "New labour permits to work abroad, per fiscal year (thousands, excludes India)")
p = df.dropna(subset=["labour_permits_new_fy"])
b.plot(p.year, p.labour_permits_new_fy / 1000, "o", ms=8, color=S1, mec=SURF, mew=2, zorder=4)
for yr, dy in ((1994, 9), (2000, 9), (2002, 9), (2014, 9), (2019, -16), (2023, 9)):
    v = p.loc[p.year == yr, "labour_permits_new_fy"].item() / 1000
    b.annotate(f"{v:,.0f}K" if v >= 10 else f"{v:,.1f}K", (yr, v), xytext=(0, dy), textcoords="offset points",
               ha="center", fontsize=9, color=INK)
b.set_ylim(0, 620); b.set_yticks([0, 200, 400, 600]); b.set_yticklabels(["0", "200K", "400K", "600K"])
b.text(2007.0, 120, "2004–2021: yearly values not yet extracted\n(only shown in report charts)", fontsize=8, color=INK2)

# C connectivity
c = axes[2]; style(c, "Connectivity")
c.plot(df.year, df.mobile_per100, color=S1, lw=2); c.plot(df.year, df.internet_pct, color=S2, lw=2)
c.text(2018.3, 143, "Mobile subscriptions per 100 people", fontsize=9, color=INK, ha="center")
c.text(2021.3, 58, "Internet users, % of people", fontsize=9, color=INK, ha="center", va="bottom")
c.set_ylim(0, 160); c.set_yticks([0, 50, 100, 150])
hl, = c.plot([], [], color=S1, lw=2, label="Mobile per 100"); h2, = c.plot([], [], color=S2, lw=2, label="Internet %")
c.legend(handles=[hl, h2], loc="upper left", frameon=False, fontsize=8.5, labelcolor=INK2)

# D democracy
d = axes[3]; style(d, "Electoral democracy (V-Dem index, 0–1)")
d.plot(df.year, df.vdem_electoral_democracy, color=S1, lw=2)
d.set_ylim(0, 1); d.set_yticks([0, 0.5, 1])
d.annotate("No elected parliament 2012–13", (2013, 0.28), xytext=(2014.3, 0.12), fontsize=8, color=INK2,
           arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7))

for ax in axes[:-1]: plt.setp(ax.get_xticklabels(), visible=False)
axes[-1].set_xlim(1989.3, 2025); axes[-1].set_xticks(range(1990, 2025, 5))

fig.suptitle("Nepal, 1990–2024: remittances grew from 1.5% to 26% of GDP as work migration took off",
             x=0.125, y=0.975, ha="left", fontsize=15, fontweight="bold", color=INK)
fig.text(0.125, 0.950, "Migration rose during the civil war and kept rising after peace, alongside the mobile-phone boom",
         ha="left", va="top", fontsize=11, color=INK2)
fig.text(0.125, 0.045, "Source: World Bank WDI; V-Dem (via Our World in Data); Nepal Labour Migration Reports (MoLESS); "
         "Nepal Rastra Bank. Chart: Bishnu Khulal.", fontsize=8, color=INK2)
fig.savefig(ROOT / "charts/01_timeline.png", dpi=200, bbox_inches="tight", facecolor=SURF)
print("saved")
