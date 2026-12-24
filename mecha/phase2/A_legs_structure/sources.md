# Package A sources
Every maker site I tried is blocked from this session, so no datasheet was read at source. Grade B = figure seen only in a search excerpt. "Knowledge" = quoted from general engineering knowledge, clause or table not opened.

| ID | Source | Used for | Grade |
|---|---|---|---|
| S-A1 | Liebherr product pages, liebherr.com/en-fr/p/kud01800050vj15900000-4106541 and en-cz/p/...-3944112 | KUD01800-050VJ15-900-000: 762 kg, raceway 1 800 mm, height 109 mm, bore 1 554 mm, outside 1 971 mm (label inferred), M30 x 36 on each ring, pitch circles 1 905 and 1 695 mm, 112 teeth module 14, static rating 13 028 kN, dynamic 1 168 kN. Load direction of the ratings not stated | B |
| S-A2 | thyssenkrupp rothe erde selection documents | Static check against a limiting-load curve with load factor 1.25 or 1.45 by application | B |
| S-A3 | SSAB Strenx 700 E/F product pages | Yield 650-700 MPa by thickness; E: 69 J at -40 deg C (meets S690QL); F: 27 J at -60 deg C (meets S690QL1) | B |
| S-A4 | SSAB welding pages | Interpass 210 deg C maximum; above 580 deg C the delivery properties are lost; stress relief at 550-580 deg C listed for Strenx 700; preheat 140/175/190 deg C for 10-20/20-40/over 40 mm with consumables above 700 MPa | B |
| S-A5 | GGB filament-wound comparison table, hosted by prema.com.pl | GAR-MAX 210 MPa static, 140 dynamic, 0.13 m/s dry; HSG 415 static, 140 dynamic | B (distributor copy) |
| S-A6 | GGB HSG page, ggbearings.com; Motion listing | Pressure x speed 1.05 MPa.m/s, 0.13 m/s; 415 MPa | B |
| S-A7 | Swiss Steel datasheet 1.6582 (34CrNiMo6 +QT to EN 10083-3) | Yield 700 MPa for 100-160 mm, 600 MPa for 160-250 mm; 800 MPa for 40-100 mm is knowledge | B |
| S-A8 | EPFL paper by Nussbaumer (excerpt) | EN 1993-1-9:2005 Table 3.1 factors 1.00/1.15 damage tolerant, 1.15/1.35 safe life. A 2025 edition exists; the 2005 one is withdrawn in 2028; national annexes differ (Danish up to 1.88) | B |
| S-A9 | SKF and Trelleborg off-highway seal pages | Pin joint lip seals exist; no size matched | B |
| S-A10 | IIW/HFMI papers, link.springer.com s40194-020-00914-2 | As-welded fatigue strength does not depend on yield strength; peening gains do | B |
| S-A11 | EN 1993-1-9 detail categories 71, 80, 90, 100, 125, 160 and curve shape (m = 3, 5; cut-off at 1e8) | Fatigue | Knowledge, TO VERIFY |
| S-A12 | EN 1993-1-10 thickness limits for S690QL; EN 1090-2 EXC3; ISO 5817 B; ISO 17640, 17638, 12944 | Toughness, workmanship, tests, paint | Knowledge, TO VERIFY |
| S-A13 | ISO 2867 excerpts (withdrawn editions) | First step at most 700 mm, 400 mm preferred | B; buy the 2011 edition |
| S-A14 | Ball-bearing maximum load formula (Fa + 4M/D + 2Fr tan a), widely published, e.g. NREL DG03 | Slew ring static factor | Knowledge |
| S-A15 | Package B report (cylinder sizes, slew lug radius, oil), package C arm_data.json and brace_data.json | Loads on the torso, interfaces | Internal |

**Hosts that refused access:** www.liebherr.com, assets-cdn.liebherr.com.
**Hosts still wanted, not tried:** ggbearings.com (GAR-MAX and HSG datasheets, sizes, wear), www.ssab.com (Strenx 700 datasheet, welding handbook), swisssteel-group.com (34CrNiMo6), www.skf.com and www.trelleborg.com (pin seals, spherical bearings), www.thyssenkrupp-rotheerde.com and ucpcdn.thyssenkrupp.com (second source for the ring).
