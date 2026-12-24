# Package A sources
Grade A = read at the maker's own page or document. B = seen only in a search excerpt. "Knowledge" = quoted from general engineering knowledge, clause or table not opened.

| ID | Source | Used for | Grade |
|---|---|---|---|
| S-A1 | Liebherr product page KUD01800-050VJ15-900-000 and *Product Catalogue Slewing Bearings* (metric), pp. 32, 60-65, 91, on www.liebherr.com | 762 kg; outside 1 971, bore 1 554, height 109 mm; raceway 1 800; 36 x M30 on each ring at 1 905 and 1 695 mm; static rating 13 028 kN, dynamic 1 168 kN; limiting-load curve; static method; K_rep 1.8 for hydraulic excavators; radial load above 0.25 x axial needs a separate Liebherr check | **A**. Curve points read off the plot: (0; 2 540), (3 580; 4 230), (13 028; 0) kN; kNm, about +/-50 kNm |
| S-A1b | Liebherr *General instructions, installation, lubrication, maintenance*, table 2 | Seat flatness for a four-point ring, raceway 1 500-2 000 mm: 0.23 mm; at most 0.05 mm over 100 mm | **A** |
| S-A2 | thyssenkrupp rothe erde selection pages | Load factor 1.25 or 1.45 by crane duty. Superseded here by the Liebherr method | B |
| S-A3 | SSAB Strenx 700 E/F product page, www.ssab.com | Thickness 4-160 mm (E), 4-130 mm (F). Yield 700 MPa to 53 mm, 650 above. E: 69 J at -40 deg C, meets S690QL. F: 27 J at -60 deg C, meets S690QL1. CET/CEV maximum for E 0.32/0.49 at 5-30 mm, 0.36/0.52 at 30-60 mm | **A** |
| S-A4 | SSAB *Welding of Strenx* (2018), pp. 8-9, 14 and post-weld section | Minimum preheat for Strenx 700: none (20 deg C) to 30 mm, 75 deg C to about 44 mm (chart), 100 deg C above; heat input 1.7 kJ/mm or more; 25 deg C more if clamped, damp, below 5 deg C or 1.0-1.6 kJ/mm; hydrogen 5 ml/100 g at most; interpass 300 deg C at most; stress relief possible but seldom needed, temperature from SSAB | **A** |
| S-A4b | SSAB welding page, search excerpt | 140/175/190 deg C for 10-20/20-40/over 40 mm when the consumable is above 700 MPa yield | B, TO VERIFY with WeldCalc |
| S-A5 | GGB filament-wound comparison table, hosted by prema.com.pl | GAR-MAX 210 MPa static, 140 dynamic, 0.13 m/s dry; HSG 415 static, 140 dynamic | B (distributor copy) |
| S-A6 | GGB HSG page and Motion listing | Pressure x speed 1.05 MPa.m/s, 0.13 m/s; 415 MPa | B. **www.ggbearings.com refused automated access (403); not pursued** |
| S-A7 | Swiss Steel datasheet 1.6582 (34CrNiMo6 +QT to EN 10083-3) | Yield 700 MPa for 100-160 mm, 600 MPa for 160-250 mm; 800 MPa for 40-100 mm is knowledge | B |
| S-A7b | 36NiCrMo16 (1.6773) +QT to EN 10083-3: Lucefin datasheet (lucefin.com), copy of the standard on scribd.com, trader listing | Yield 800 MPa, strength 1 000-1 200 MPa for 160-250 mm; trader listing gives 800 for 100-160 mm too. Now used for all pins | B, search excerpts; confirm on the mill certificate |
| S-A3b | SSAB Strenx 960 E/F product page, www.ssab.com | Yield 960 MPa for 4-53 mm; E: 40 J at -40 deg C, meets S960QL. Used for the cab mount beams | B, search excerpt |
| S-A8 | EPFL paper by Nussbaumer (excerpt) | EN 1993-1-9:2005 Table 3.1 factors 1.00/1.15 damage tolerant, 1.15/1.35 safe life. A 2025 edition exists; the 2005 one is withdrawn in 2028; national annexes differ (Danish up to 1.88) | B |
| S-A9 | SKF PWM filament-wound bushing pages, www.skf.com | 140 MPa dynamic, 200 static, 0.5 m/s; sizes seen to 110 mm bore. The pages build their tables by script, so I could not read them directly. Pin seals: no size matched | B |
| S-A10 | IIW/HFMI papers, link.springer.com s40194-020-00914-2 | As-welded fatigue strength does not depend on yield strength; peening gains do, and shrink as stress ratio rises (none claimed above 0.4 without tests) | B |
| S-A11 | EN 1993-1-9 detail categories 71, 80, 90, 100, 125, 160 and curve shape (m = 3, 5; cut-off at 1e8) | Fatigue | Knowledge, TO VERIFY |
| S-A12 | EN 1993-1-10 thickness limits for S690QL; EN 1090-2 EXC3; ISO 5817 B; ISO 17640, 17638, 12944 | Toughness, workmanship, tests, paint | Knowledge, TO VERIFY |
| S-A13 | ISO 2867 excerpts (withdrawn editions) | First step at most 700 mm, 400 mm preferred | B; buy the 2011 edition |
| S-A14 | Liebherr *Hydraulic cylinder series-production range according to ISO 6022*, p. 16 table and drawing (MP3/MP5), 250 bar | Rod shoulder to base eye, less stroke (L2 + L10): 690 mm at 180 bore, 756 at 200, 903 at 220. The rod eye is extra. No 190 bore | **A** |
| S-A14b | Liebherr cylinder brochure and 260 bar page | Mobile ranges: 380 bar, bore 100-220; 260 bar, bore 90-230. No lengths are published there | **A** |
| S-A15 | Package B, C, D and E reports; C arm_data.json and brace_data.json; E gait model | Loads, poses, interfaces | Internal |

**Refused or blocked:** www.ggbearings.com (403, stopped). www-assets.liebherr.com is outside the session's network settings; the same catalogue was on www.liebherr.com.
**Still wanted:** bush sizes and wear in grit (GGB or SKF), a mobile-cylinder maker's length table, 36NiCrMo16 datasheet at source.
