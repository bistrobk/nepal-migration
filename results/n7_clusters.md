# N7: district clusters and labour permits

Run by `src/clusters_n7.py`.

## 1. District clusters

k-means on 6 standardised features: absentees per 100 (2021), change 2011→21, literacy % (2021), internet % (2021), India share of absentees %, female % of absentees.
Silhouette by k: k=3 0.27, k=4 0.27, k=5 0.28, k=6 0.29. Chosen k = **6**.

| Cluster | n | absentees per 100 (2021) | change 2011→21 | literacy % (2021) | internet % (2021) | India share of absentees % | female % of absentees |
|---|---|---|---|---|---|---|---|
| 1. Far-west, India-bound | 9 | 12.8 | 4.1 | 74.8 | 19.7 | 91.5 | 24.1 |
| 2. Western hills, Gulf-bound | 12 | 12.4 | -2.5 | 80.5 | 40.2 | 31.9 | 12.8 |
| 3. Cities and connected | 8 | 7.8 | 0.4 | 84.1 | 61.5 | 9.6 | 30.7 |
| 4. East and inner Terai, average | 27 | 6.2 | -0.7 | 77.5 | 27.2 | 26.6 | 15.2 |
| 5. Madhesh plains, men only | 8 | 4.9 | 0.8 | 63.7 | 21.4 | 17.6 | 5.2 |
| 6. Remote mountains, low migration | 11 | 3.8 | 0.3 | 69.5 | 12.9 | 42.8 | 27.9 |

- **1. Far-west, India-bound** (9): Achham, Baitadi, Bajhang, Bajura, Dadeldhura, Dailekh, Doti, Kailali, Kanchanpur
- **2. Western hills, Gulf-bound** (12): Arghakhanchi, Baglung, Dhankuta, Gulmi, Lamjung, Myagdi, Nawalparasi, Palpa, Parbat, Pyuthan, Syangja, Tanahu
- **3. Cities and connected** (8): Bhaktapur, Chitawan, Jhapa, Kaski, Kathmandu, Lalitpur, Manang, Mustang
- **4. East and inner Terai, average** (27): Banke, Bardiya, Bhojpur, Dang, Darchula, Dhading, Gorkha, Ilam, Kapilbastu, Kavrepalanchok, Khotang, Makwanpur, Morang, Okhaldhunga, Panchthar, Rolpa, Rukum, Rupandehi, Salyan, Sankhuwasabha, Sindhuli, Solukhumbu, Sunsari, Surkhet, Taplejung, Terhathum, Udayapur
- **5. Madhesh plains, men only** (8): Bara, Dhanusa, Mahottari, Parsa, Rautahat, Saptari, Sarlahi, Siraha
- **6. Remote mountains, low migration** (11): Dolakha, Dolpa, Humla, Jajarkot, Jumla, Kalikot, Mugu, Nuwakot, Ramechhap, Rasuwa, Sindhupalchok

## 2. Labour permits (new, excluding India)

| FY | Male | Female | Total | Female % |
|---|---|---|---|---|
| 2008/09 | 162,484 | 1,402 | 163,886 | 0.9 |
| 2009/10 | 221,760 | 3,440 | 225,200 | 1.5 |
| 2010/11 | 237,951 | 3,026 | 240,977 | 1.3 |
| 2011/12 | 253,534 | 6,496 | 260,030 | 2.5 |
| 2012/13 | 378,485 | 17,176 | 395,661 | 4.3 |
| 2013/14 | 426,427 | 14,690 | 441,117 | 3.3 |
| 2014/15 | 431,869 | 16,651 | 448,520 | 3.7 |
| 2015/16 | 352,456 | 14,465 | 366,921 | 3.9 |
| 2016/17 | 337,339 | 16,643 | 353,982 | 4.7 |
| 2022/23 | 436,260 | 52,226 | 488,486 | 10.7 |
| 2023/24 | 400,527 | 59,547 | 460,074 | 12.9 |

New permits rose 2.8× from 2008/09 to 2023/24; the dip in 2015/16–2016/17 follows the 2015 earthquake and the 'free visa, free ticket' rule.

**Do permits match the census?** Correlation of permits per 1,000 people with census absentees per 100:
- 2008/09–2010/11 permits vs 2011 census: r = 0.36
- 2022/23–2023/24 permits vs 2021 census: r = 0.14
- Same districts send the most over time (Spearman 2008–11 vs 2022–24): ρ = 0.81
- 2021 absentees ~ permits + India share: permits 0.176 (p=0.002), India share 0.074 (p=0.000), R² 0.26. Permits miss India migration, so India-corridor districts sit above the line.

**Top 10 districts by new permits per 1,000 people (2022–24 average):**

| District | Permits / 1,000 / yr | Absentees / 100 (2021) | Cluster |
|---|---|---|---|
| Baglung | 36.4 | 13.7 | Western hills, Gulf-bound |
| Bhojpur | 36.2 | 5.8 | East and inner Terai, average |
| Khotang | 34.5 | 6.4 | East and inner Terai, average |
| Arghakhanchi | 33.5 | 16.9 | Western hills, Gulf-bound |
| Sindhupalchok | 31.8 | 6.7 | Remote mountains, low migration |
| Dhankuta | 31.4 | 6.4 | Western hills, Gulf-bound |
| Ramechhap | 31.3 | 5.8 | Remote mountains, low migration |
| Panchthar | 30.5 | 6.8 | East and inner Terai, average |
| Manang | 30.2 | 5.6 | Cities and connected |
| Gorkha | 29.8 | 9.2 | East and inner Terai, average |

**Permits by cluster (mean of districts):**

| Cluster | per 1,000 2008–11 | 2014–17 | 2022–24 | Female % of permits 2022–24 |
|---|---|---|---|---|
| 1. Far-west, India-bound | 2.2 | 4.7 | 11.1 | 6.5 |
| 2. Western hills, Gulf-bound | 11.9 | 19.9 | 26.8 | 10.1 |
| 3. Cities and connected | 6.3 | 8.0 | 12.9 | 22.6 |
| 4. East and inner Terai, average | 10.1 | 18.8 | 22.2 | 13.0 |
| 5. Madhesh plains, men only | 9.9 | 19.0 | 16.5 | 3.1 |
| 6. Remote mountains, low migration | 4.9 | 10.4 | 17.7 | 16.5 |

## 3. Destinations (new approvals, 2022/23 + 2023/24)

| Country | New approvals | Share % | Female % |
|---|---|---|---|
| Malaysia | 300,736 | 31.5 | 2.8 |
| UAE | 190,178 | 19.9 | 17.2 |
| Saudi Arabia | 128,884 | 13.5 | 0.3 |
| Qatar | 81,448 | 8.5 | 13.7 |
| Kuwait | 60,184 | 6.3 | 29.4 |
| South Korea | 34,707 | 3.6 | 7.6 |
| Romania | 25,837 | 2.7 | 14.1 |
| Croatia | 21,426 | 2.2 | 23.3 |
| Japan | 16,339 | 1.7 | 24.9 |
| Malta | 10,369 | 1.1 | 24.4 |
| Cyprus | 10,205 | 1.1 | 75.4 |
| Maldives | 9,951 | 1.0 | 39.1 |

Share by group: 2022/23: Gulf 39.2%, Malaysia 44.4%, Other 16.5%; 2023/24: Gulf 61.3%, Malaysia 17.7%, Other 21.1%

Europe (13 countries listed) took 80,296 new approvals in the two years (8.4%).

