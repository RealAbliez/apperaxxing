# Package D sources
Grades: A read at source, B search excerpt only, C trade press. Read on 24 Dec 2026. S1, S2b, S6 and S12 are in `sources/SOURCES.md`.

## Standards
| ID | Source | Used for | Grade |
|---|---|---|---|
| S1 | ISO 3471:2008, law.resource.org/pub/us/cfr/ibr/004/iso.3471.2008.pdf | ROPS loads and energy, order of loading, scope, side to load, material Charpy values, bolt classes, 270 x 330 mm head size; ROPS definition (3.13), test on the frame it is mounted to (5.4.1), no break-away for 8 h | A |
| S-D1 | ISO 3164 (deflection-limiting volume), excerpts | 15 deg sideways tilt of the volume; other dimensions are my assumption | B |
| S-D2 | ISO 12117-2:2008 and Amd 1:2016, iso.org and webstore.ansi.org excerpts | Scope: excavators over 6 t to under 50 t, not barred above 50 t. **Load equations not read**; the figures in `calc.py` are the commonly quoted form | B, TO VERIFY |
| S-D3 | ISO 3449 excerpts | Level II 11 600 J, 227 kg object | B |
| S-D4 | ISO 6683:2025 title and scope | Seat belts and anchorages | B |
| S-D5 | ISO 7096:2020 preview excerpt | Excavator seats: fore-aft vibration dominates | B |
| S-D6 | ISO 23875:2021 with Amd 1:2022; EN 15695-1:2017 titles and excerpts | Operator enclosures; cab categories. **Numeric limits not read** | B, TO VERIFY |
| S-D7 | ISO 19014-1:2018 and 2026 edition, previews | Performance levels for earth-moving machinery | B |
| S-D8 | ISO 12100, ISO 13849-1 | Method and risk graph used from general knowledge; clause text not read | TO VERIFY |
| S-D9 | ISO 10262:1998 preview excerpts | Excavator front and top guards, level I 1 365 J, level II 11 600 J | B |

## UK law (legislation.gov.uk)
| ID | Source | Read | Grade |
|---|---|---|---|
| S-D10 | Supply of Machinery (Safety) Regulations 2008/1597 | regs 2-4, 7, 9-12; Sch 2 Annex I sections cited, Annex IV; Sch 3(h) | A |
| S-D11 | SI 2026/867, made 22 July 2026, in force 20 January 2027 | regs amending 2008/1597 for Great Britain (12A, 12B) | A |
| S-D12 | PUWER 1998/2306 (regs 3-6, 9, 10, 12, 14-18, 20, 24-26, 28 read; 11, 13, 19, 22 by title); LOLER 1998/2307 (2, 4, 9 read; 8 by title); Quarries 1999/2024 (6, 12-15, 18, 20, 22, 30-34, 43); COSHH 2002/2677 reg 7; Noise 2005/1643 reg 4; Vibration 2005/1093 reg 4; RIDDOR 2013/1471 Sch 2; PSSR 2000/128 reg 8 and Sch 1 item list; Outdoor Noise 2001/1701 Sch 1 | as listed | A |
| S-D13 | Work at Height 2005/735 reg 6; Electricity at Work 1989/635 reg 14 | contents list only | A for titles |

ISO 2631-1 weighting Wd in `vibration.py` is from general knowledge, TO VERIFY.

## Health and site guidance
| ID | Source | Used for | Grade |
|---|---|---|---|
| S-D14 | HSE QY11, QY2, QY0, QY3 (quarry silica sheets) | About 10 Pa cab pressure, HEPA to EN 1822, filter change at 250 h, H-class vacuum | A |
| S-D15 | HSE EH40/2005, 4th edition 2020 | Crystalline silica 0.1 mg/m3, 8 h; respirable dust 4 mg/m3 | A |
| S-D16 | HSE L118, quarry design and face-working pages, quarries self-build pages | Face over 15 m, edge protection 1.5 m, machines matched to face height with FOPS; law applies to machinery built for own use | A |
| S-D17 | HSE RR1156 (visibility of earth-moving machines) | Eye point, 12 m circle, 1 m perimeter, 0.2 m masking target | A |
| S-D18 | HSE L141, INDG242 | Typical vibration values; excavators on hard ground | A |
| S-D19 | NIOSH cab filtration papers, cdc.gov | Field protection factors 0-45 (dozers), 2.5-84 (drills) | A |
| S-D20 | Rockfall catch width, modified Ritchie, 0.2 H + 4.5 m; ASABE 42.5 m3/h per person | Stand-off, fresh air | B |

## Products
| ID | Source | Used for | Grade |
|---|---|---|---|
| S-D21 | Caterpillar 374 dealer pages (excerpts); Fecon guard page (excerpt) | 72-73 dB(A) in cab, 108 dB(A) outside; polycarbonate windows | B |
| S-D22 | Brigade Electronics and Orlaco pages (excerpts) | BN360-300, BE-970WFM, IP-7101C, IP69K cameras | B |
| S-D23 | Dafo Vehicle Fire Protection, mining-technology.com | Forrex, 5-25 l tanks, manual or automatic release, linear heat detection | C |
| S-D25 | Fortress Interlocks mGard and amGardpro brochures (search excerpts, fortress-safety.com) | Heavy-duty gate locks and trapped keys, maker claims Category 4 / PL e; stainless and solenoid key-release options. No outdoor rating or temperature found | B |
| S-D26 | Forests 12 (2021) 827, Summit Winch Assist study (excerpt) | Peak rope tension 296 kN at the harvester | B |
| S-D27 | Cattron Safe-E-Stop pages (excerpts) | SIL 3 to IEC 61508, 100 m range, five units; IP67 and IP30 both quoted; no response time found | B |
| S-D28 | ASABE seat guidance and US patent excerpts | 0.8 Hz practical lower limit for a seat suspension | B |
| S-D29 | Pilz and TUV SUD pages on ISO 13849-1:2023 (excerpts) | Low probability of the hazardous event may lower the required level by one, if justified and documented. Annex A itself not read | B |
| S-D30 | `legislation.gov.uk` SI 1999/2024 Part V (regs 24-29) as made; HSE L118, regs 25 and 28 and appendices (read) | Explosives rules, specification, misfire wait, cause and record; unfired explosives from earlier work | A |
| S-D31 | NIOSH 2021-119, chapter 5 (read): table 5.3 field studies, equation 5.1, table 5.4, pressure against wind | Cab protection factors 10-89 in this table; over 100 with three filters; 1 015 calculated example, which my form of the equation repeats | A |
| S-D32 | HSE COSHH sheets R3 and R4 (search excerpts, R4 from a copy) | Respirator factors: FFP3 20, powered hood TH3 40 | B |
| S-D33 | Caterpillar press releases, Cat Command for 349-395 excavators (excerpts) | Remote control to 400 m, stop on lost link; maker claim, no price | B |
| S-D34 | NSW Resources Regulator safety alert SA23-04 (search excerpt) | An unidentified misfired charge went off while an excavator dug blasted rock; fragments hit the cab | B |
| S-D35 | Package C `arm.py`, drum water sources S-C6 and S-C7 | Arm geometry and strokes; 40 to 50 % less dust with drum water | project |
| S-D24 | Package A (rev 4), B, C and E (P2-0.8) reports, `INTERFACES.md` P2-1.9 to P2-2.7, params P2-1.0 (decision D-31), package E report P2-0.9, `loads.json` and `light_mass_results.txt` P2-0.8, independent reviews A, B and C, all as found on 24 Dec 2026 | Limiter and relief forces, series-valve and controller failure rates, ladder clearance, oil and fuel volumes, flash point, burst losses, valve-fault claim, slew relief | project |
| S-D36 | Own calculation: `roll3d.py`, `roll_frame_fe.py` (CalculiX), `frame_study.py`, `roll_frame_fit.py` | Roll-over cases, frame strength, clearances, wind area. Strength of S690 (690/830 MPa) and S960 (960/1 040 MPa) are nominal values from general knowledge, TO VERIFY with the mill certificate. S960 is taken at 90 % for the weld zone (A) | project |
| S-D37 | Package H `design.py`, `poses.json`, `limits.json` and report; package I `report.md` section 3 and `roll_s960.py`; package C `report.md` section 7, `brace_park.py` and `INTERFACES.md` P2-3.3, as found on 24 Dec 2026 | Real holding forces and travel of the parked arm; S960 frame proposal of 4.2 t; walking park, mass and give-way force of the rake arm | project |
| S-D38 | `INTERFACES.md` P2-3.11, params decisions D-48, D-61, D-65, D-66, D-67, `phase2/loads/mass_spiral.py`; package A `report.md` section 6, `calc_roll_joint.py`, `design.py`, `calc_clash.py`, as found on 25 Dec 2026 | Design mass 90 t and foot loads; sign and size of the slew joint force; rear step and pump line positions | A (project files) |
| - | Seat-belt anchorage test level for heavy machines (ISO 6683 or equal) | **Not read.** The 27 kN in the report comes from my own accelerations, not from a standard | TO VERIFY |
| - | Tata Steel, Trelleborg, KAB Seating, GRAMMER, Sy-Klone | Named as likely suppliers from general knowledge; **no page read** | TO VERIFY |

## Hosts that were blocked, refused access or had no document
Needed: `webstore.ansi.org`, `standards.iteh.ai`, `certifico.com` (ISO previews: 12117-2, 3164, 3449, 10262, 23875), `mechanika.ktu.lt` and `lsdyna.ansys.com` (ROPS test comparisons), `stacks.cdc.gov` and `pmc.ncbi.nlm.nih.gov` (cab dust and noise studies), `kemroc.com` (cutter noise and thrown-rock data), `fortress-safety.com` (key-lock ratings), `hse.gov.uk` without `www`. `www.resources.nsw.gov.au` (misfire alert SA23-04) could not be reached. HSE research reports RR400 and RR377 returned "not found". No blocked site was worked around.
