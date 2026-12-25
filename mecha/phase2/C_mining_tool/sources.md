# Package C sources
Grade A read at source, B search excerpt only, C trade or marketing data. Read on 24 Dec 2026 unless on file.

| ID | Source | Used for | Grade |
|---|---|---|---|
| S2b | KEMROC catalogue 2026-09 (on file) | EK 160: 150 kW, 80 kN and 34 000 Nm at 380 bar, 350 l/min advised, 3 650 kg at 800 mm width, 120 MPa in the table. The same catalogue gives 15-80 MPa for mining | A |
| S-C1 | www.kemroc.com, EK 160 product page | "Verified cutting capacity up to 120 MPa UCS"; 35-50 t excavator; 425 l/min and 400 bar maximum; 44 drum and 63 chain picks at 800 mm; pick ER 19/75/70/30 Q; LB40 hole pattern. The page gives both 60 and 65 rpm, and both 290-330 and 350 l/min | A |
| S-C2 | www.kemroc.com/en/applications/quarrying/ | EK and KR are "purpose-built for mining materials up to 80 MPa UCS". **Conflicts with S-C1 and S2b. Not resolved** | A |
| S-C3 | www.kemroc.com job reports: Abu Dhabi (EK 160, 50 MPa limestone, 72 m3 in 90 min), Greece (EK 160, limestone, UCS not given), Riyadh (EK 150) and others | Field check on output; pick use of 1 to 4 per 100 m3 from 20 to 70 MPa, up to 20 in abrasive sandstone (EK 160). Highest strength found for an EK job: 50-60 MPa | C (maker marketing, read at source) |
| S-C4 | PMC8598057 (pick wear review) | More than 0.2 and up to 1.0 pick/m3 in hard abrasive rock | B |
| S-C5 | Kennametal 30 mm shank pick list price, USD 11.87 | Pick price range GBP 12-30 (my estimate) | B |
| S-C6 | NIOSH 2015-105 (www.cdc.gov) | Milling drums: water 6 to 12 gpm cut respirable dust by 50 %, 12.5 to 18.8 gpm by 41 % | A |
| S-C7 | NIOSH 2021-119 (www.cdc.gov) | More water on the drum: at least 40 % less dust; full-cone nozzles wet the drum best; above 100 psi exposure rose by up to 25 % | A |
| S-C8 | Actuators 11(3) 83 | Pick force scatter follows a chi-square distribution with 2 degrees of freedom | B |
| S-C9 | EN 1993-1-9, detail categories and curve shape | Fatigue check. Quoted from general knowledge, standard not read: TO VERIFY | - |
| S-C11 | IIW guidance on weld toe grinding and TIG dressing (class x 1.3); crack growth constants of the BS 7910 type (5.21e-13, exponent 3) | Boom weld fix, inspection interval. General knowledge, documents not read: TO VERIFY | - |
| S-C12 | Packages B and E reports | Final relief settings (RV9), 100 ms guaranteed stop, arm shut-off, leg stiffness 14.8 MN/m vertical, dual-channel pin class | - |
| S-C10 | Cerchar index of Turkish limestones, below 1.72 and mostly 0.2-1 | Reason to expect low pick wear; the client's rock is not tested | B |
| S-C13 | Fatigue class 125 for machined forgings; gain from expanded (cold-worked) bushes | Stick tail, hitch, pin holes. General knowledge, not read: TO VERIFY. No credit taken for the bushes | - |
| S-C14 | Yield of S690 plate 50-100 mm thick (650 MPa) and of 42CrMo4 QT at 100-160 mm (550 MPa) | Accidental case in `overload.py`. General knowledge, not read: TO VERIFY | - |
| S-C1b | KEMROC catalogue 2026-09 and product pages: EK 220, EK 240, KRC 160, KRC 220/240, KR 165, KR 200/250 | Cutter study: power, torque, force, oil, mass, rock limit, LB40 hole pattern | A |
| S-C15 | Antraquip AQ-5 data sheets (arag-bau.ch and companywrench.com PDFs) | 200 kW, 53 300 Nm and 127.7 kN at 400 bar, 360-610 l/min, 3 355-3 560 kg, 1 345 mm wide, 50-80 t carrier. No rock limit given for the AQ-5 | A (dealer copies) |
| S4 | Antraquip AQ-4XL data (on file) | 160 kW, 38 125 Nm, 107 kN, 245-495 l/min, 2 220 kg | A |
| S3 | Erkat brochure (on file) | ER 3000: 200 kW, 98.5 kN, 45 800 Nm, 450/500 l/min, 3 500 kg | A |
| S-C16 | Trade press on an AQ-4XL in Tennessee limestone of 110-152 MPa, about 19-23 t/h; an ER 3000 in 109 MPa limestone in Kentucky | Only field reports found above 100 MPa. Search excerpts, pages not opened: **TO VERIFY**, not used in any number | B |
| S-C18 | EP 2324158 B2 (KEMROC type cutter with chain between two heads), data.epo.org | Chain is driven by two pinions with driver pins between chain and heads; chain and head picks form one cylinder. Search excerpt; gives no pick angles, pin count or loop length | B |
| S-C19 | Cheluszka, Dolipski, Sobota, Mining - Informatics, Automation and Electrical Engineering 2 (2017) 59-68; Actuators 11(3) 83 | Roadheader heads: the drive load has parts tied to head speed and pick spirals. Search excerpts, no amplitudes found; not used in any number | B |
| S-C17 | Review D (`phase2/reviews/review_D/REVIEW.md`) and package D leg stiffness 1.1 MN/m | Field factors 0.47 / 0.78 / 0.90, sliding case, return pressure | - |
| S-B4, S-B5, S-B6 | Package B sources | Holding valves; cylinder ranges and UK maker | B, C |
| Phase 1 model | `phase1/common/firstpass.py`, used unchanged | Output, stability, walking margins | - |

## Hosts this session could not reach
| Host | Needed for |
|---|---|
| pmc.ncbi.nlm.nih.gov | Pick wear review (S-C4) and pick force statistics at source |
| www.liebherr.com | Cylinder range and closed lengths |
| epiroc.com | Epiroc ER and ERC cutter data at source (answered 403, not worked around) |
| www.constructionequipmentguide.com | AQ-4XL Knoxville job report (S-C16) at source |
| www.mdpi.com, journals.pan.pl, www.matec-conferences.org, fe.up.pt | Roadheader load spectra at source (S-C19 and similar): size of the part at 4 x head speed |
| kemroc.com (without www) | Nothing further: www.kemroc.com works |

The EN and IIW fatigue documents are paid or not looked for online; they need buying, not a network change.
