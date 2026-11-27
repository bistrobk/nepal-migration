"""2001 and 2011 absentees abroad by district, from Sharma (2014), Annex 2.

Source: Pitamber Sharma (2014), "Some Aspects of Nepal's Social Demography:
Census 2011 Update", Social Science Baha, Annex 2 (book pp. 64-65).
https://soscbaha.org/wp-content/uploads/2019/11/some-aspects-on-nepals-social-demography.pdf
The figures come from CBS census tables. They were typed in by hand from the PDF.
Rukum's 2001 value is printed as 3,41x (last digit hidden), so it is solved from
the printed national total of 762,181.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ("Sharma 2014, Some Aspects of Nepal's Social Demography, Annex 2 "
       "(soscbaha.org)")
TOTAL_2001, TOTAL_2011 = 762_181, 1_921_494

NAME_FIX = {"Chitwan": "Chitawan", "Dhanusha": "Dhanusa",
            "Kavrepalanchowk": "Kavrepalanchok", "Sindhupalchowk": "Sindhupalchok"}

# district, abs_2001, pct_2001, abs_2011, pct_2011
ROWS = """Achham 21707 9.4 31015 12.0
Arghakhanchi 27413 13.2 39929 20.2
Baglung 30292 11.3 42623 15.9
Baitadi 12326 5.3 21039 8.4
Bajhang 13572 8.1 22845 11.7
Bajura 5166 4.7 8054 6.0
Banke 6329 1.6 21359 4.3
Bara 2023 0.4 12530 1.8
Bardiya 8168 2.1 25044 5.9
Bhaktapur 1027 0.5 10215 3.4
Bhojpur 6844 3.4 14863 8.1
Chitwan 14280 3.0 50421 8.7
Dadeldhura 6794 5.4 11670 8.2
Dailekh 9809 4.4 11221 4.3
Dang 16224 3.5 43160 7.8
Darchula 4053 3.3 6864 5.2
Dhading 10021 3.0 22537 6.7
Dhankuta 3967 2.4 14415 8.8
Dhanusha 13058 1.9 60400 8.0
Dolakha 2335 1.1 10121 5.4
Dolpa 153 0.5 447 1.2
Doti 15947 7.7 23544 11.1
Gorkha 16189 5.6 28104 10.4
Gulmi 44848 15.1 58561 20.9
Humla 161 0.4 682 1.3
Ilam 5160 1.8 21486 7.4
Jajarkot 556 0.4 4174 2.4
Jhapa 20801 3.0 80625 9.9
Jumla 611 0.7 1463 1.3
Kailali 17763 2.9 62644 8.1
Kalikot 136 0.1 2096 1.5
Kanchanpur 8707 2.3 38398 8.5
Kapilbastu 9217 1.9 29792 5.2
Kaski 26852 7.1 57305 11.6
Kathmandu 18358 1.7 99805 5.7
Kavrepalanchowk 2465 0.6 14531 3.8
Khotang 8030 3.5 17662 8.6
Lalitpur 4996 1.5 24386 5.2
Lamjung 12749 7.2 21161 12.6
Mahottari 7485 1.4 40541 6.5
Makwanpur 2467 0.6 16547 3.9
Manang 189 2.0 279 4.3
Morang 20934 2.5 70462 7.3
Mugu 444 1.0 699 1.3
Mustang 905 6.0 1425 10.6
Myagdi 9148 8.0 14314 12.6
Nawalparasi 26501 4.7 65335 10.2
Nuwakot 4255 1.5 14311 5.2
Okhaldhunga 4751 3.0 10552 7.1
Palpa 25196 9.4 39504 15.1
Panchthar 6516 3.2 17842 9.3
Parbat 16126 10.2 21735 14.8
Parsa 2502 0.5 8053 1.3
Pyuthan 23510 11.1 36858 16.2
Ramechhap 5527 2.6 11199 5.5
Rasuwa 352 0.8 3128 7.2
Rautahat 3323 0.6 9331 1.4
Rolpa 13592 6.5 23597 10.5
Rukum NA 1.8 13051 6.3
Rupandehi 20886 2.9 62904 7.1
Salyan 1163 0.5 14213 5.9
Sankhuwasabha 5516 3.5 12198 7.7
Saptari 2918 0.5 26433 4.1
Sarlahi 4526 0.7 21401 2.8
Sindhuli 2970 1.1 15287 5.2
Sindhupalchowk 5661 1.9 19712 6.8
Siraha 8981 1.6 45790 7.2
Solukhumbu 2334 2.2 5617 5.3
Sunsari 12799 2.0 50281 6.6
Surkhet 10454 3.6 23197 6.6
Syangja 40195 12.7 50476 17.5
Tanahu 25174 8.0 46387 14.3
Taplejung 4714 3.5 9793 7.7
Terhathum 3493 3.1 9791 9.6
Udayapur 4153 1.4 22060 6.9"""

def main():
    rows = [r.split() for r in ROWS.splitlines()]
    df = pd.DataFrame(rows, columns=["district", "abs_2001", "pct_2001", "abs_2011", "pct_2011"])
    df["abs_2001"] = pd.to_numeric(df["abs_2001"], errors="coerce")
    for c in ["pct_2001", "abs_2011", "pct_2011"]:
        df[c] = pd.to_numeric(df[c])
    df["district"] = df["district"].replace(NAME_FIX)
    assert len(df) == 75
    rukum = TOTAL_2001 - df["abs_2001"].sum()
    assert 3410 <= rukum <= 3419, f"Rukum solve gives {rukum}: a typo somewhere"
    df.loc[df.district == "Rukum", "abs_2001"] = rukum
    df["abs_2001"] = df["abs_2001"].astype(int)
    assert df["abs_2011"].sum() == TOTAL_2011, df["abs_2011"].sum()
    df["source"] = SRC
    out = ROOT / "data" / "absentees_2001_2011_sharma.csv"
    df.to_csv(out, index=False)
    print(f"wrote {out} | Rukum 2001 = {rukum} | 2011 sum ok")

if __name__ == "__main__":
    main()
