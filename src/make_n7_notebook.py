"""Build the N7 notebook (PLAN week 7): notebooks/06_clusters_permits.ipynb
District clusters (k-means) + labour permits by district and destination.
Run src/build_permits.py and src/clusters_n7.py first, then this, then
jupyter nbconvert --execute --inplace notebooks/06_clusters_permits.ipynb."""
from make_n6_notebooks import build  # noqa: E402  (reuses the same cell builder)

SETUP = """
import pandas as pd, matplotlib.pyplot as plt
from IPython.display import Image, Markdown, display
pd.set_option("display.width", 160); pd.set_option("display.max_columns", 30); pd.set_option("display.precision", 1)
D, CH, R = "../data", "../charts", "../results"
w = pd.read_csv(f"{D}/panel_n7.csv")
pd_ = pd.read_csv(f"{D}/permits_by_district.csv")
de = pd.read_csv(f"{D}/permits_by_destination.csv")
print(w.shape, pd_.shape, de.shape)
"""

build("06_clusters_permits.ipynb", [
    ("md", """
# 06 · District clusters and labour permits
PLAN week 7. Two questions:
1. Which districts look alike on migration? (k-means on six 2021 census measures)
2. What do Department of Foreign Employment labour permits add to the census? (by district 2008/09–2023/24, by destination 2022/23–2023/24)

Built by `src/build_permits.py` and `src/clusters_n7.py`. Permits exclude India (no permit needed) and use fiscal years
(mid-July to mid-July). District permits for 2017/18–2021/22 are not used.
"""),
    ("code", SETUP),
    ("md", "## 1. Clusters\nSix standardised features, k-means (n_init=50, seed 42). Silhouette rises slowly with k "
           "(0.27 at k=3 to 0.29 at k=6), so there is no sharp best k; k is capped at 6 to keep groups readable."),
    ("code", """
FEAT = ["absent_per100_2021", "d_absent_per100", "literacy_pct_2021", "internet_pct_2021", "india_share", "absent_female_pct_2021"]
prof = w.groupby(["cluster", "cluster_label"])[FEAT].mean().round(1)
prof.insert(0, "n", w.groupby(["cluster", "cluster_label"]).size())
prof
"""),
    ("code", 'display(Image(f"{CH}/08_clusters.png"))'),
    ("code", 'for (c, l), g in w.groupby(["cluster", "cluster_label"]): print(f"{c}. {l}: {\', \'.join(sorted(g.district))}")'),
    ("md", "## 2. Labour permits over time"),
    ("code", """
nat = pd_[pd_.type == "new"].groupby("fy")[["male", "female", "total"]].sum().astype(int)
nat["female_pct"] = (100 * nat.female / nat.total).round(1)
nat
"""),
    ("code", 'display(Image(f"{CH}/08_permits.png"))'),
    ("md", "## 3. Do permits match the census?"),
    ("code", """
cols = ["district", "cluster_label", "permits_pk_2224", "absent_per100_2021", "india_share"]
print("r(permits 2022-24, absentees 2021) =", round(w.permits_pk_2224.corr(w.absent_per100_2021), 2))
print("rank persistence 2008-11 vs 2022-24 =", round(w.permits_pk_0810.corr(w.permits_pk_2224, method="spearman"), 2))
w.nlargest(10, "permits_pk_2224")[cols]
"""),
    ("code", 'display(Image(f"{CH}/08_permits_map.png"))'),
    ("md", "## 4. Destinations"),
    ("code", """
d = de.groupby("country")[["new_total", "new_female"]].sum()
d["share_pct"] = 100 * d.new_total / d.new_total.sum()
d["female_pct"] = 100 * d.new_female / d.new_total
d.sort_values("new_total", ascending=False).head(12).round(1)
"""),
    ("md", "## 5. Full results and findings"),
    ("code", 'display(Markdown(open(f"{R}/n7_clusters.md").read()))'),
])
