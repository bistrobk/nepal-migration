> **Update 2026-11-26:** IPUMS is no longer used. The 2001 district absentees now come from Sharma (2014) Annex 2 (`data/absentees_2001_2011_sharma.csv`, built by `src/build_absentees_2001.py`). IPUMS mentions below are kept as a record of the original search.

# Data check: "Why Nepal Left" (1990–2024)

Checked on 2026-11-17. Every item below is marked as one of:

- **CONFIRMED**: I opened the page, file or API myself and saw the table or variable.
- **SEEN**: I only saw it in search results or a secondary source, or the page would not load.
- **MEMORY**: from my background knowledge, not checked today. Verify it before you rely on it.

Note on Nepal government sites: on 2026-11-17 these refused connections or timed out, both from this Mac (Ireland) and from the web-fetch tool: `censusnepal.cbs.gov.np`, `docs.censusnepal.cbs.gov.np`, `microdata.nsonepal.gov.np`, `data.nsonepal.gov.np`, `moless.gov.np`, `dor.gov.np`, `www.dofe.gov.np`. They may block foreign IP addresses or just be down. These sites did work: `nsonepal.gov.np`, `censusresults.nsonepal.gov.np`, `nrb.org.np` and `feb.gov.np`. Try the blocked ones again later, through a VPN with a Nepal exit, or ask a contact in Nepal to fetch the files.

---

## 1. Summary verdict

**The project can be done, but not exactly as designed.** The national time series (1990–2024) is easy. The district panel is strong for **2011 and 2021**, workable for **2001**, and weak for **1991**.

What is solid:
- **2021 census**: clean CSVs for all 77 districts and 753 local units. They cover absentees (by sex, age, destination and reason), birthplace, literacy, education, lighting source and household facilities. CONFIRMED.
- **2011 census**: a district Excel file with absentee households and persons, literacy, education, lighting and facilities (mobile and internet) for 75 districts. CONFIRMED.
- **Population and literacy by district for 1971–2021**, all six censuses, in one table in the Statistical Year Book 2025 PDF. The PDF has a text layer, so the tables can be extracted. CONFIRMED.
- **Conflict**: the UCDP GED v26.1 has 5,656 Nepal events and 12,357 deaths (best estimate), coded to district. CONFIRMED (Nepal subset downloaded). INSEC also publishes deaths by district for all 75 districts (Nepali-language PDF). CONFIRMED.
- **Labour permits by district**: district-by-year tables exist for 2008/09–2016/17 and 2019/20–2023/24, as text-layer PDF annexes. NRB has monthly district Excel files from 2021/22. CONFIRMED.
- **Money, democracy, connectivity (national)**: WDI, NRB and V-Dem all cover 1990–2024 and download cleanly. CONFIRMED.

What needs changes:
1. **1991 district absentee data**: no microdata exists (the IHSN catalogue says "Microdata is not available"). I found no digital district table. The national total is known (658,290). **Change:** make the panel's core **2001–2011–2021** (three waves), and use 1991 for national context only. Add 1991 districts later only if you find the CBS 1991 table ZIP or a scanned table (Section 4).
2. **2001 district absentee data**: there is no clean CSV. Options are IPUMS 2001 (free, but you register and describe your project; the variable is "any household member abroad") or the published CBS 2001 tables (PDF). Medium.
3. **Remittances by district**: **this does not exist as a clean series.** The census never asked about remittances (the 2021 table list has no remittance item; CONFIRMED). NLSS surveys are only representative at region or province level. **Change:** use "share of households with someone abroad" from the census as the district proxy. Use NRB and WDI remittances for the national story, and NLSS IV province shares (35.6% of households nationally) for 2022/23.
4. **Road length by district over time**: there is no clean historical series. The Year Book 2025 gives national highways by district for 2026 only. **Change:** use the national road series (1951–2023, Year Book Table 8.1), the 2015/16 strategic road network (SRN) district CSV (CONFIRMED), Do & Iyer's 1990 road density, and census electricity, mobile and internet by district (2011, 2021) as "connectivity".
5. **Labour permits before 2008/09**: these exist only as national totals by destination, from 1993/94. Permits by district begin in 2008/09.
6. **District split (75 to 77)**: easy. Work in **75 districts** and add the two halves of Nawalparasi and of Rukum back together in the 2021 data. All the older data, GADM and INSEC use 75.

Suggested revised design: (1) national series for 1990–2024, as planned; (2) a district panel of 75 districts × 2001, 2011 and 2021, with the conflict "shock" (1996–2006) falling between 2001 and 2011; (3) a yearly district panel of labour permits, 2008/09–2023/24, with a gap in 2017/18–2018/19.

---

## 2. Feasibility table

| # | Dataset | Best source | Years | Level | Format | Access | Feasibility | Confirmed? |
|---|---|---|---|---|---|---|---|---|
| 1a | Absentees abroad 2021 | NSO census results portal | 2021 | district + palika | CSV | free | **Easy** | CONFIRMED (downloaded) |
| 1b | Absentees abroad 2011 | HDX "Census 2011 District Profiles" xls (CBS tables) | 2011 | district (75) | XLS | free | **Easy** | CONFIRMED (downloaded) |
| 1c | Absentees abroad 2001 | IPUMS-I NP2001A (`NP2001A_ABROAD`, `MIGN`), or CBS 2001 report tables | 2001 | district | microdata / PDF | IPUMS registration | **Medium** | CONFIRMED (variables listed); CBS table SEEN; UNFPA Monograph 2014 Vol I/II and PSA checked 2026-11-26: national only; NPHC 2021 International Migration report checked 2026-11-26: 2001 only national and by age, districts 2021 only (Annex 25) |
| 1d | Absentees abroad 1991 | CBS 1991 census tables (ZIP on NSO NADA, catalog 55) | 1991 | district? | ZIP / scanned PDF | site down | **Hard / maybe not available** | SEEN only; national total CONFIRMED |
| 2 | Lifetime / internal migration | 2021 CSV (birthplace), IPUMS 2001 and 2011 (`BPLDIST`, `DIST5YR`) | 2001, 2011, 2021 | district (origin and destination via IPUMS) | CSV / microdata | free / IPUMS registration | 2021 Easy; 2001 and 2011 Medium; 1991 Hard | CONFIRMED |
| 3 | District population | Statistical Year Book 2025, Table 1.3 | 1971–2021 | district (75 + 2 new) | PDF with text layer | free | **Easy–Medium** | CONFIRMED |
| 4a | Labour permits, national, by destination | DoFE via Economic Survey / labour migration reports; NRB | 1993/94– | national × country | PDF / XLSX | free | **Medium** | SEEN (series start); CONFIRMED (2008/09+) |
| 4b | Labour permits by district | Status Report 2015–17 Annex I; LMR 2022 Annex 12; LMR 2024 Annex 5; NRB Excel | 2008/09–2016/17, 2019/20–2023/24, monthly 2021/22– | district | PDF with text layer / XLSX | free | **Medium** | CONFIRMED |
| 5 | Remittances (USD, % GDP) | WDI API; NRB balance of payments Excel | WDI 1993–2024; NRB 1974/75– | national | API / XLSX | free | **Easy** | CONFIRMED (downloaded) |
| 6a | GDP per capita | WDI `NY.GDP.PCAP.CD` | 1990–2024 | national | API | free | **Easy** | CONFIRMED |
| 6b | District HDI / income | NHDR 2014 (2011 data); Open Data Nepal CSV of life expectancy and per-capita income | 2011 (plus 2001 from NHDR 2004?) | district | CSV / PDF | free | 2011 **Easy**; others **Hard** | 2011 CONFIRMED; 2001 SEEN / MEMORY |
| 7 | Households receiving remittances | NLSS I–IV microdata (NSO NADA / World Bank) | 1995/96, 2003/04, 2010/11, 2022/23 | region / province (not district) | microdata | terms + login | **Medium** (not valid by district) | NLSS III terms CONFIRMED; NLSS IV province table CONFIRMED |
| 8a | Conflict deaths (UCDP GED) | UCDP GED v26.1 | 1989–2025 | event → district | CSV | free, CC BY 4.0 | **Easy** | CONFIRMED (Nepal subset saved) |
| 8b | Conflict deaths (INSEC) | INSEC Conflict Victims' Profile, "List by District" | 1996–2006 | district (75) | PDF (Nepali) | free, non-profit use | **Medium** | CONFIRMED (downloaded) |
| 9 | Literacy by district | Year Book 2025, Table 6.2; 2011 xls; 2021 CSV | 1971–2021 | district | PDF / XLS / CSV | free | **Easy–Medium** | CONFIRMED |
| 9b | Educational attainment by district | 2021 CSV; 2011 xls; IPUMS 2001 | 2001, 2011, 2021 | district | CSV / XLS / microdata | free / registration | **Easy–Medium** (1991 Hard) | CONFIRMED |
| 10a | Road length by district | Year Book 2025, Table 8.3 (2026); SRN 2015/16 CSV; Do & Iyer (1990) | snapshots only | district | PDF / CSV | free | **Hard** (as a time series) | CONFIRMED (snapshots) |
| 10b | Mobile, internet, electricity (national) | WDI `IT.CEL.SETS.P2`, `IT.NET.USER.ZS`, `EG.ELC.ACCS.ZS` | 1990–2024 (electricity from 1996) | national | API | free | **Easy** | CONFIRMED |
| 10c | Electricity, mobile, internet by district | census lighting and facilities tables | 2001 (IPUMS), 2011, 2021 | district | XLS / CSV | free | **Easy** | CONFIRMED |
| 11a | V-Dem | V-Dem v16 (March 2026); OWID mirror | 1789–2025 | national | CSV | free, CC BY-SA 4.0 | **Easy** | CONFIRMED |
| 11b | Freedom House | FH data request / OWID FH charts | 1973– | national | XLSX / CSV | free for academic use | **Easy–Medium** | CONFIRMED (OWID chart, FH terms) |
| 11c | Polity5 | Center for Systemic Peace `p5v2018.xls` | to 2018 only | national | XLS | free, no redistribution | **Easy** (but ends 2018) | CONFIRMED |
| 11d | Fraser Economic Freedom of the World | fraserinstitute.org dataset page | Nepal from about 2000 (MEMORY) | national | XLSX | free | **Easy–Medium** | NOT confirmed (403) |
| 12a | 77-district boundaries | HDX COD-AB Nepal (Survey Department / UN) | current | admin 0–3 | SHP / GeoJSON / GDB | free, CC BY-IGO | **Easy** | CONFIRMED (77 districts, 775 local units) |
| 12b | 75-district boundaries | GADM 4.1, Nepal level 3 | pre-2015 | district (75) | GeoJSON | free, non-commercial | **Easy** | CONFIRMED (75 features) |

---

## 3. Details and URLs per dataset

### A1. Census absentee population by district

**2021 (Easy, CONFIRMED)**
- Portal: https://censusresults.nsonepal.gov.np/ (NSO). Downloads page: https://censusresults.nsonepal.gov.np/downloads/census-dataset
- Files (long-format CSV; rows at nation, province, district (77) and palika level):
  - `/files/longform-dataset/Hhld17_AbsentHousehold.csv`: total households, absent households, absent persons by sex. Nepal: 2,190,592 absent from 1,555,961 households. **77 districts confirmed.**
  - `Hhld18_AbsentPopnBySex.csv` (age at enumeration), `Hhld19_AbsentPopnByCountry.csv` (India, SAARC, ASEAN, Middle East, Europe, North America and others), `Hhld20_AbsentPopnByReasonOfAbsence.csv` (salary/job, study, job seeking and others), `Hhld22_AbsentPopnByAgeAtDeparture.csv`, `Hhld23_AbsentPopnByLevelOfEdu.csv`.
- Licence: none stated on the portal. Cite NSO, National Population and Housing Census 2021.

**2011 (Easy, CONFIRMED)**
- HDX: https://data.humdata.org/dataset/nepal-census-2011-district-profiles-demography
  - File: "Nepal Household and Population data at District Level Census 2011 .xls" (1.5 MB), sheet `Hhld_Table11` "Population absent from household". It gives, for 75 districts plus ecological belts and regions: total households, absent households, absent persons (male and female). Nepal: 1,921,494 absent, 1,378,678 households.
  - Licence on HDX: "Other". The original source is CBS.
- Also on Open Data Nepal: https://opendatanepal.com/dataset/absent-household-and-population-population-census-2011-central-bureau-of-statistics (CSV, CC BY). SEEN; the CSV link appears in the API.
- Destination by district (2011): in CBS 2011 Volume 04 "Household Tables", Tables 15–20. SEEN only (`docs.censusnepal.cbs.gov.np` was down). IPUMS 2011 has `NP2011A_ABSANY` and `NP2011A_NABSENT` (number of household members abroad). CONFIRMED in the variable list.

**2001 (Medium)**
- IPUMS International sample NP2001A (8.9%, 2,067,609 persons; smallest geography is the district): variables `NP2001A_ABROAD` ("Any absent member of the household living abroad") and `NP2001A_MIGN` ("Number of people who migrated"). CONFIRMED in the IPUMS variable list: https://international.ipums.org/international-action/variables/samples?id=np2001a
- Access: free, but you need an IPUMS account and a short project description, and you may not redistribute the data. CONFIRMED via the World Bank mirror page: https://microdata.worldbank.org/catalog/523
- Published district table: CBS "Population Census 2001: National Report" has an absentee-by-district table. SEEN. Pitamber Sharma (2014), *Some Aspects of Nepal's Social Demography* (Social Science Baha), has the tables "Total Number of Absentees Abroad by District, 2001" and "...2011". SEEN in the table of contents: https://soscbaha.org/wp-content/uploads/2019/11/some-aspects-on-nepals-social-demography.pdf (403 to automated fetch; open it in a browser).
- ICIMOD/CBS (2003), *Mapping Nepal Census Indicators 2001 and Trends*, has an indicator "Absentee Population (Abroad)" by district (map). SEEN: https://lib.icimod.org/record/21217

**1991 (Hard / maybe not available)**
- National total 658,290 (3.6% of population). CONFIRMED in Statistical Year Book 2025, Table 1.1.
- The IHSN catalogue says the 1991 census enumerated absentees, with destination and reason, but **"Microdata is not available"**. CONFIRMED: https://datacatalog.ihsn.org/catalog/476
- NSO NADA catalogue 55 lists "National Population Census 1991, Table Download [ZIP, 16.89 MB]": https://microdata.nsonepal.gov.np/index.php/catalog/55/related-materials. SEEN only (site down). This is the best hope for a 1991 district absentee table.

### A2. Internal / lifetime migration by district
- **2021** (Easy, CONFIRMED): `Indv22_PopulationByPlaceOfBirth.csv`. It splits each district or palika's population into born in the same palika, another palika, another district (by mountain, hill or Tarai) or abroad. `Indv25_PopulationByPlaceOfStay.csv` (previous residence), `Indv23`/`Indv27` (migrants by province of origin), `Indv28`–`Indv32` (length and reason of stay). **Limitation:** these give inflows to a district but not district-to-district flows. Lifetime out-migration by district of birth is only available at province level.
- **2001 and 2011** (Medium, CONFIRMED variables): IPUMS NP2001A (`BPLDIST` district of birth, `DIST5YR` district five years ago, `DURRES`, `RSTAY`) and NP2011A (`BPLDIST`, `RESDUR`, `STAYREAS`). The harmonised `BPLNP` and `MIG2_5_NP` let you build full 75×75 origin-destination matrices. IPUMS `GEO2_NP` uses consistent district boundaries across 2001 and 2011, but merges Kalikot into Jumla. CONFIRMED: https://international.ipums.org/international-action/variables/GEO2_NP
- **1991** (Hard): IHSN says prior-residence migration was published as a 75-district × 15-region matrix (CBS 1991 tables / Population Monograph 1995). There is no digital copy found.

### A3. District population totals
- **Statistical Year Book of Nepal 2025** (NSO), Table 1.3 "Population and Households by Districts, 1971–2021", pp. 20–23. CONFIRMED and extracted. The text layer is clean (for example, Taplejung: 120,053 in 1991; 134,698 in 2001; 127,461 in 2011; 120,590 in 2021). Asterisks mark boundary-adjusted values.
  PDF: https://giwmscdnone.gov.np/media/pdf_upload/NEPAL%20STATISTICAL%20YEAR%20BOOK%202025_gmwl5dv.pdf (7.9 MB). Page: https://nsonepal.gov.np/content/13516/nepal-statistical-year-book-2025/
- 2021 is also in `Indv01_PopulationBySex.csv` (CSV, CONFIRMED). 2011 is in the HDX xls `Indv_Table12` (CONFIRMED).
- National: WDI `SP.POP.TOTL` for 1990–2024 (CONFIRMED).

### A4. Labour permits (DoFE)
- **Yearly by district, 75 districts, 2008/09–2016/17, by sex**: *Labour Migration for Employment: A Status Report for Nepal 2015/16–2016/17* (MoLESS), Annex I "Dataset 1". CONFIRMED and extracted. Thousands are separated by spaces ("6 136"), so parse carefully. Copy: https://asiafoundation.org/wp-content/uploads/2018/05/Nepal-Labor-Migration-status-report-2015-16-to-2016-17.pdf. Footnote: DoFE recorded 75 districts and split values for new districts equally.
- *Status Report 2014/15*: annexes cover 2008/09–2014/15. CONFIRMED: https://asiafoundation.org/wp-content/uploads/2016/09/Labor-Migration-for-Employment-A-Status-Report-for-Nepal-2014-2015.pdf
- *Nepal Labour Migration Report 2020*: covers 2017/18–2018/19 by district **only as maps** (Figures 10–11). CONFIRMED. Copy: https://www.developmentaid.org/api/frontend/cms/file/2020/12/Migration-Report-2020-English.pdf. **Gap for 2017/18–2018/19.**
- *Nepal Labour Migration Report 2022*: Annex 12 "Labour Approvals by Sex and District (2019/20–2021/22)"; Annexes 9–11 by destination country. CONFIRMED: https://feb.gov.np/multimedia_upload/6820522a9659d_labour%20migration%20report%202022.pdf
- *Nepal Labour Migration Report 2024* (MoLESS / CESLAM / ILO): Annex 5 "Labour Approvals 2022/23–2023/24 by sex and district" (new, and new plus renewed); Annexes 3–4 and 8–9 by destination. CONFIRMED: https://ceslam.org/wp-content/uploads/2025/12/Nepal-Labour-Migration-Report-2024.pdf (19 MB). Table 4.8 gives the share of households receiving remittances by province (NLSS IV).
- **NRB Excel, monthly by district and by country, 2021/22 to now**: https://www.nrb.org.np/contents/uploads/2026/09/Migrant-workers.xlsx. Sheets: `district`, `Country`, `Source District wise`, and `Migrant Worker` (monthly new and renewed permits from Aug 2012). CONFIRMED.
- One-year district × country CSV for 2015/16 (FY 2072/73): Open Data Nepal (CC BY). CONFIRMED.
- **Before 2008/09**: records start in FY 2050/51 (1993/94) at national level, by destination (Economic Survey). SEEN. There are no district data before 2008/09. Figure 3.2 in LMR 2024 and the LMR 2020 tables give national totals from 2008/09.

### B5. Remittances
- WDI API (CONFIRMED, saved):
  - `https://api.worldbank.org/v2/country/NPL/indicator/BX.TRF.PWKR.CD.DT?format=json&date=1990:2024&per_page=100`: personal remittances received, current US$. **Data run 1993–2024; 1990–1992 are missing.** Values: 2000 = $111.5 million; 2010 = $3.46 billion; 2024 = $11.25 billion.
  - `BX.TRF.PWKR.DT.GD.ZS`: % of GDP, 1993–2024 (2000: 2.0%; 2010: 21.7%; 2015: 27.6%; 2024: 26.0%).
  - WDI licence: CC BY 4.0 (MEMORY).
- NRB (CONFIRMED, saved): yearly balance of payments, BPM5, https://www.nrb.org.np/contents/uploads/2026/09/Balance-of-Payments-BPM5-1-3.xlsx. Sheets cover 1974/75–2000 ("Private Remittances") and 2000/01 onward ("Workers' remittances", NPR million). BPM6 yearly: https://www.nrb.org.np/contents/uploads/2026/09/Balance-of-Payments-BPM6-1.xlsx. **These fill the 1990–92 WDI gap** (convert with NRB exchange rates). Index page: https://www.nrb.org.np/database-on-nepalese-economy/external-sector/

### B6. GDP per capita and district income / HDI
- WDI `NY.GDP.PCAP.CD`: 1990–2024 complete. CONFIRMED.
- **District 2011**: NHDR 2014 (NPC/UNDP) has district HDI and per-capita income for 75 districts. Open Data Nepal CSV "Life Expectancy and Per Capita Income by District" (75 rows, CC BY). CONFIRMED: https://opendatanepal.com/dataset/life-expectancy-income-of-nepal-by-district. The HDX/OpenNepal "District wise HDI 2011" CSV link is dead (data.opennepal.net is down). The NHDR 2014 PDF is on undp.org/nepal (403 to automated fetch) and planipolis.iiep.unesco.org (did not load).
- **NHDR 2020**: provincial HDI only. SEEN. The PDF exists (CONFIRMED, 20.9 MB): https://nepal.un.org/sites/default/files/2020-12/UNDP-NP-NHDR-2020.pdf
- **NHDR 2001 and 2004**: believed to include district HDI annexes for about 1996 and about 2001. MEMORY / SEEN, not confirmed. NHDR 1998 first published district HDI. Treat as Hard (PDF tables).

### B7. Households receiving remittances
- **NLSS III (2010/11)**: World Bank Microdata Library NPL_2010_LSS-III_v01_M. "Anonymized public use dataset", for research only; no redistribution; confidentiality declaration needed. CONFIRMED: https://microdata.worldbank.org/catalog/1000
- **NLSS IV (2022/23)**: NSO NADA catalogue 149 (https://microdata.nsonepal.gov.np/index.php/catalog/149). SEEN (site down). The report says 35.6% of households receive remittances; the province range is 26.3% (Bagmati) to 44.5% (Lumbini). CONFIRMED in LMR 2024, Table 4.8.
- NLSS I (1995/96) and II (2003/04): also on NADA and the World Bank library. MEMORY.
- **Important:** NLSS samples (3,000–9,600 households) are representative for regions or provinces, not districts. District means would be noisy. Use them at ecological-development-region or province level, or as household-level models.
- **Census**: no remittance question in 2011 or 2021 (CONFIRMED by the 2021 table list). The nearest proxy is "household with an absent member abroad" (2001 IPUMS, 2011 xls, 2021 CSV).

### C8. Conflict deaths by district
- **UCDP GED v26.1** (Easy, CONFIRMED): https://ucdp.uu.se/downloads/ (CSV ZIP, 39 MB). Licence CC BY 4.0; cite Sundberg & Melander (2013) and Davies, Pettersson & Öberg (2026). The API now needs an access token (CONFIRMED), so use the file.
  - Nepal subset saved: 5,656 events; best-estimate deaths 12,357. Peaks: 2002 = 4,432; 2004 = 2,456; 2003 = 1,732. 5,596 events have `where_prec`=3 (located to district level only), so aggregate to districts and not lower. `adm_2` holds 73 unique district names.
- **INSEC Conflict Victims' Profile** (Medium, CONFIRMED): http://www.insec.org.np/victim/reports.php, then "List by District" (http://www.insec.org.np/victim/reports/district.pdf, 38 KB). It gives disabled, disappeared, killed and total for all 75 districts (for example, Rolpa 805 killed, Kalikot 536, Rukum 562). It is in Nepali script and a few rows lost spaces in extraction ("27476"), so check them by hand. Terms: free for non-profit use with acknowledgement.
- **Joshi & Pyakurel (2015)** have individual-level data on about 15,000 victims, 1996–2006, built from INSEC, with district and village (VDC). I found no public download. SEEN. *International Interactions* 41(3): 601–619, doi:10.1080/03050629.2015.987345.
- **Do & Iyer (2010)**: INSEC deaths by district (from the yearbooks), 1991 census population, NLSS-I poverty, roads per km² in 1990 (from Sharma & Subedy 1994). CONFIRMED from the paper's data appendix. No replication files found.

### D9. Literacy and education by district
- **Statistical Year Book 2025, Table 6.2** "Literacy Rate of Five Years and Above by Districts, 1971–2021", male, female and total, all six censuses (p. 193). CONFIRMED and extracted. 1991 is starred (a definition note).
- 2021: `Indv17_PopulationByLiteracyStatus.csv` and `Indv18_PopulationByEduLevel.csv` by district, palika, sex and age. CONFIRMED.
- 2011: HDX xls `IndTab25` (literacy) and `IndTab26` (attainment), plus the HDX "household_facilities_2011.xlsx". CONFIRMED.
- 2001: IPUMS `NP2001A_LIT` and `EDLEVEL` (CONFIRMED). Digital Himalaya offers 2001 literacy by VDC for 75 districts (XLS, TXT or HTML): https://digitalhimalaya.com/collections/nepalcensus/form.php (CONFIRMED). 1991 attainment by district: Hard.

### E10. Connectivity
- National (WDI, CONFIRMED, saved): `IT.CEL.SETS.P2` 1990–2024 (2010: 33.6; 2024: 99.8 per 100 people); `IT.NET.USER.ZS` 1990–2024 (2024: 46.3%); `EG.ELC.ACCS.ZS` **1996–2024 only** (1996: 17.9%; 2024: 97.9%).
- National road length: Year Book 2025, Table 8.1 "Total Length of Roads in Nepal, 1951 to 2022/23" (blacktop, gravel, earthen). CONFIRMED.
- District roads:
  - Year Book 2025, Table 8.3: national highways by district, 2026 snapshot (CONFIRMED).
  - Open Data Nepal "Total SRN Length, Influenced Population and Area in Districts" (DoR, SSRN 2015/16; 77 rows; CC BY). CONFIRMED: https://opendatanepal.com/dataset/total-srn-length-influenced-population-and-area-in-districts
  - DoR SSRN editions (about 2004, 2008, 2011, 2013/14, 2015/16, 2017/18): SEEN / MEMORY; dor.gov.np is down.
  - HDX road network shapefile (Survey Department, 2015, CC BY-IGO, 123 MB): CONFIRMED listing; not downloaded.
- District electricity, mobile and internet: 2021 `Hhld08_SourceOfLighting.csv` and `Hhld10_HouseholdFacility.csv` (mobile, internet, computer). 2011 xls `Hhld_Table07` (lighting) and `Hhld_Table09` (mobile, internet, phone). 2001 IPUMS `LIGHTING`. All CONFIRMED.

### F11. Democracy indices
- **V-Dem v16** (March 2026): https://www.v-dem.net/data/the-v-dem-dataset/. CSV, Stata, R and SPSS; free; CC BY-SA 4.0. CONFIRMED. Nepal `v2x_polyarchy` via the OWID mirror, saved: 1989 = 0.112, 1990 = 0.258, 1991 = 0.383, 2002–06 ≈ 0.22 (royal takeover), 2008 = 0.478, 2014 = 0.625, 2024 = 0.669. The V-Dem file also carries Freedom House and Polity copies (`e_fh_*`, `e_polity2`). MEMORY.
- **Freedom House**: Excel files on request, free for academic and non-profit use (https://freedomhouse.org/data-request). CONFIRMED. OWID charts (CSV) exist: https://ourworldindata.org/grapher/political-rights-score-fh. CONFIRMED.
- **Polity5**: covers 1946–**2018 only**. http://www.systemicpeace.org/inscr/p5v2018.xls; no redistribution without permission. CONFIRMED.
- **Fraser Economic Freedom of the World**: https://www.fraserinstitute.org/economic-freedom/dataset (returned 403); 2026 report PDF SEEN. Nepal coverage believed to be about 2000 onward. MEMORY; not confirmed.

### G12. Boundaries and the 75 → 77 split
- **77 districts**: HDX COD-AB "Nepal – Subnational Administrative Boundaries" (Survey Department of Nepal / UN RCO), updated 2026-08-14, CC BY-IGO. SHP (54 MB), GeoJSON (60 MB), GDB, plus an XLSX P-code list. CONFIRMED (xlsx saved: 7 provinces, 77 districts, 775 local units): https://data.humdata.org/dataset/cod-ab-npl
- **75 districts**: GADM 4.1 Nepal level 3 (75 features, including "Nawalparasi" and "Rukum"; 463 KB GeoJSON). CONFIRMED, saved: https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_NPL_3.json. GADM licence: free for academic and non-commercial use; no redistribution (MEMORY).
- Also: geoBoundaries Nepal on HDX (SEEN); the IPUMS GEO2_NP harmonised shapefile (CONFIRMED that it exists).
- **The split**: in 2015 Nawalparasi became Nawalparasi (Bardaghat Susta East) in Gandaki and Nawalparasi (Bardaghat Susta West) in Lumbini, and Rukum became Rukum East (Lumbini) and Rukum West (Karnali). Both spellings appear in the 2021 CSV (CONFIRMED).
- **How to harmonise**: build the panel on 75 districts. For 2021, add East + West for each split district (counts are additive; recompute rates from summed numerators and denominators). For maps, use GADM level 3. For 2021-only maps, use HDX with 77. Check for small 2017 local-level boundary changes by comparing 2011 totals with sums of 2021 palikas. The HDX MoFALD "spatial code conversion" xlsx covers only 31 districts.

---

## 4. Gaps and workarounds

| Gap | Workaround |
|---|---|
| 1991 district absentees (no microdata; table not found) | (a) Retry NSO NADA catalog 55, "Table Download" ZIP (16.9 MB), through a VPN or a contact in Kathmandu; (b) CBS *Population Monograph of Nepal 1995* / 2003 Vol. 2 (international migration chapters); (c) Sharma (2014) or ICIMOD 2003 trend maps; (d) if none works, drop 1991 from the district panel and keep the national total (658,290). |
| 2001 district absentees not in CSV | IPUMS NP2001A: share of households with someone abroad by district (needs registration; just a project description). Or type in the CBS 2001 table (75 rows, about one hour) from Sharma (2014). |
| Measures differ by year | 2001 IPUMS gives *households* with absentees; 2011 and 2021 give persons **and** households. Use **share of households with an absentee** as the common outcome. Also use absentees per 100 residents for 2011 and 2021. |
| No district remittance data | Use the absentee-household share as the proxy. Show NLSS-IV province shares as a check (correlate with census absentee shares by province). |
| Permits by district missing 2017/18–2018/19 and pre-2008 | Interpolate or leave the gap; or ask the Foreign Employment Board / DoFE for FEIMS extracts. Before 2008 use national totals by destination only. |
| Roads by district over time | Use the 1990 road density (Do & Iyer's source, Sharma & Subedy 1994), SRN 2015/16 and 2026 snapshots, and "district headquarters connected to the road network" if you find it. Better: use census **electricity / mobile / internet** by district as the connectivity variable. |
| District HDI only for 2011 | Use literacy and electricity as development controls in all waves; use HDI 2011 for one cross-section. |
| WDI remittances start in 1993; electricity in 1996 | Fill remittances for 1990–92 from the NRB BPM5 sheet (NPR → USD with NRB exchange rates). Leave electricity for 1990–95 missing, or use census lighting data for 1991 and 2001. |
| Nepal government sites unreachable | Mirrors: HDX, Open Data Nepal, nepalindata.com, Asia Foundation / CESLAM / feb.gov.np report copies, the World Bank Microdata Library, IPUMS. |
| UCDP coded only to district level | Fine for the district panel. If you later want VDC-level data, Sharma & Gibson geocoded INSEC deaths to VDCs (ask the authors). |

---

## 5. Key studies

1. **Bohra-Mishra, P. & Massey, D. S. (2011).** "Individual Decisions to Migrate During Civil Conflict." *Demography* 48(2): 401–424. doi:10.1007/s13524-011-0016-5. https://ideas.repec.org/a/spr/demogr/v48y2011i2p401-424.html
   *Data:* Chitwan Valley Family Study (CVFS), a monthly panel in western Chitwan. *Finding:* violence has a non-linear effect; low to moderate violence lowers moves, high violence raises them, more so for longer moves. Not district data, but a useful hypothesis to test across districts. (CONFIRMED via search; paywalled.)
2. **Do, Q.-T. & Iyer, L. (2010).** "Geography, Poverty and Conflict in Nepal." *Journal of Peace Research* 47(6): 735–748. PDF: https://sites.nd.edu/lakshmi-iyer/files/2022/03/Do_Iyer_Nepal_JPR.pdf
   *Data* (CONFIRMED from the appendix): INSEC conflict deaths by district; 1991 census population and literacy; NLSS-I (1995/96) poverty; road length per km² in 1990 and elevation (Sharma & Subedy 1994); forest cover (Japan Forest Technology Association 2001); 2001 caste and language shares. *Finding:* poorer, mountainous and forested districts had more deaths; roads were linked to fewer.
3. **Williams, N. E., Ghimire, D. J., Axinn, W. G., Jennings, E. A. & Pradhan, M. S. (2012).** "A Micro-Level Event-Centered Approach to Investigating Armed Conflict and Population Responses." *Demography* 49(4): 1521–1546. https://econpapers.repec.org/RePEc:spr:demogr:v:49:y:2012:i:4:p:1521-1546
   *Data:* CVFS plus dated conflict events. *Finding:* violent events increased migration; political events (strikes, for example) slowed it. Related: Williams, O'Brien & Yao (2021), "How Armed Conflict Influences Migration", *Population and Development Review* 47(3): 781–811 (agent-based model of Nepal).
4. **Sharma, H. & Gibson, J. (2019).** "Civil War and International Migration from Nepal: Evidence from a Spatial Durbin Model." University of Waikato Working Paper in Economics 6/19. https://repec.its.waikato.ac.nz/wai/econwp/1906.pdf. **This is the closest to your design.**
   *Data* (CONFIRMED from the text): INSEC deaths (15,021) geocoded to 3,982 VDCs (97% success); 2001 and 2011 census extracts from CBS (about 1 in 10 households, all VDCs) for emigration rates; DMSP night lights. *Finding:* district-level conflict data cause measurement error, because variation within districts is three times larger than variation between them. Companion paper: Sharma & Gibson (2020), "Escalation of civil war in Nepal: the role of poverty, inequality and caste polarisation", MPRA 101450, https://mpra.ub.uni-muenchen.de/101450/. It uses NLSS-1996 + 2001 census small-area poverty, and reports a mean 2001 emigration rate of 38.8 per 1,000 by VDC.
5. **Shrestha, M. (2017).** "Push and Pull: A Study of International Migration from Nepal." World Bank Policy Research Working Paper 7965. https://openknowledge.worldbank.org/entities/publication/9e1cddb7-c95c-5546-a4b1-c8b535fe3873
   *Data:* panel of 452 villages (NLSS/NLFS rounds in the 2000s), conflict deaths, rainfall shocks, growth in destination countries. *Finding:* conflict raised migration abroad, especially from urban areas; rainfall shocks raised migration to India. (SEEN via abstract.)
6. Also useful: **Joshi & Pyakurel (2015)** for the victims dataset; **Valente (2014)**, "Education and Civil Conflict in Nepal", *World Bank Economic Review*, which uses INSEC district fatalities and DHS (SEEN). The **labour migration status reports 2014/15 and 2015–17** are themselves good descriptive sources (district trends, far-west rise).

---

## 6. Recommended data plan: week 1

Day 1–2 (all Easy, already partly in `raw/`):
1. **National series 1990–2024**: pull WDI by API (remittances in USD and % of GDP, GDP per capita, population, mobile, internet, electricity). Add NRB BPM5 remittances for 1990–92. Add V-Dem (`v2x_polyarchy`, `v2x_libdem`) from the V-Dem v16 CSV. Build `national.csv` and the first timeline chart, marking 1990 (democracy), 1996–2006 (war), 2006 (peace), 2008 (republic), 2015 (constitution and earthquake), 2020 (COVID).
2. **District skeleton**: load GADM level 3 (75 districts) and create a master district key (name variants, 2021 codes, the 77→75 crosswalk).

Day 3–4:
3. **2021 census district file**: from the CSVs, compute absentee persons per 100 residents, share of households with an absentee, destination mix, literacy, attainment, lighting and mobile/internet. Collapse 77 to 75.
4. **2011 census district file**: parse the HDX xls (absentee, literacy, attainment, lighting, facilities).
5. **Year Book 2025 tables**: extract Table 1.3 (population 1971–2021) and Table 6.2 (literacy 1971–2021) with `pdfplumber`. Check against the CSV and xls values.

Day 5:
6. **Conflict**: aggregate UCDP GED Nepal (saved) to district deaths for 1996–2006, matching `adm_2` names to the key. Transcribe or parse the INSEC district PDF and compare the two sources.
7. **Labour permits by district**: parse Annex I of the Status Report 2015–17 (2008/09–2016/17), plus LMR 2022 Annex 12 and LMR 2024 Annex 5.

Next week: register with IPUMS International (you do this, not me) for 2001 and 2011 samples (household absentee share, birthplace matrices), and retry the NSO NADA 1991 table ZIP.

---

## Files downloaded (all in `/Users/bishnukhulal/nepal-migration/raw/`, about 73 MB total)

| File | What | Size |
|---|---|---|
| `wdi_*.json` (7 files) | WDI API responses for Nepal, 1990–2024 | about 8 KB each |
| `census2021/*.csv` (7 files) | NSO 2021 census: absentees (3), population, literacy, education, birthplace | 23 MB |
| `census2011_hdx/district_hh_pop_2011.xls`, `household_facilities_2011.xlsx` | 2011 census district tables (HDX) | 1.9 MB |
| `syb/Nepal-Statistical-Year-Book-2025.pdf` | NSO Year Book 2025 | 7.9 MB |
| `lmr/*.pdf` (5 files) | Labour migration reports 2014/15, 2015–17, 2020, 2022, 2024 | 37 MB |
| `nrb/*.xlsx` (3 files) | NRB migrant workers (monthly, district, country) and balance of payments (BPM5, BPM6) | 0.6 MB |
| `ucdp_ged261_nepal.csv` | UCDP GED v26.1, Nepal rows only (5,656 events); the full file was streamed and not kept | 2.6 MB |
| `insec/insec_victims_by_district.pdf` | INSEC victims by district (Nepali) | 38 KB |
| `gadm41_NPL_3.json` | GADM 4.1, 75 districts | 463 KB |
| `hdx_npl_admin_boundaries.xlsx` | HDX COD-AB P-code list (77 districts, 775 local units) | 249 KB |
| `owid_vdem_electoral_democracy_NPL.csv` | V-Dem electoral democracy index, Nepal (via OWID) | 6 KB |
| `opendatanepal/*.csv` (3 files) | District per-capita income and life expectancy (2011), SRN road length by district (2015/16), permits by district × country (2015/16) | 32 KB |

Nothing was registered for. Large files not downloaded: HDX boundary shapefiles (54–60 MB), the HDX road network (123 MB), the HDX 2011 district profile ZIP (19 MB) and the NHDR 2020 PDF (21 MB).
