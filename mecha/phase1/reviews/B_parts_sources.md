# Review B: parts, specifications and sources

**Verdict.** I found no invented part. Every maker and model I searched for exists, and most figures match. The evidence for cutting 100 MPa rock is weaker than the reports say, and the data behind the rate model contains errors. C4's lead over C1 depends on one unproven assumption (A-CUT-7). C3 and C2 stay behind in every case I ran except one: if no cutter works above 80 MPa, C3 passes C4.

Evidence labels: **[R]** I read the source; **[X]** search excerpt only.

## Findings
| ID | Severity | What is wrong | Evidence | Fix |
|----|--------|----------------------|------------------------------------------------|--------------------------|
| B1 | CRITICAL | R10 is shown as a pass for C1, C2 and C4 on the maker's UCS rating. The maker contradicts it for mining. | KEMROC tables: EK 160 120 MPa, EK 220 140, KR 165 110 [R]. KEMROC's quarrying page: EK **and KR** are "purpose-built for mining materials up to 80 MPa UCS" [R]. S2 records the conflict for EK only. No EK field result above 60 MPa found. | Mark R10 "not assessable" for C1, C2 and C4, as C3 already does. Get a written KEMROC statement for a 100 MPa face, then run a trial. |
| B2 | CRITICAL | The C4/C1 ranking rests on A-CUT-7 (rate falls to 0.4 at a tool's rated limit). The floor comes from one job (dolomite, 0.39). A contrary limestone job in the same brochure was left out. | S3, Qatar: ER 1200, 100 MPa limestone, up to 7 m³/h [R]. That is 0.9-1.4 x the unpenalised model if the tool is 80-120 kW (its power is not published in S3). Lead's own script without A-CUT-7: **C1 60.4, C4 58.0**. I find the order flips at a floor between 0.70 and 0.80. | Add the Qatar case. State the flip at the gate. Do not call C4 the clear winner until a trial settles it. |
| B3 | MAJOR | One of the six field checks does not exist as described. | "ER 1500, limestone, 60 MPa, 30 m³/h, drilling holes, S3" merges two entries: 30 m³/h was **sandstone, no UCS given**; 60 MPa limestone is the auger-drive page, **no rate given** [R]. | Delete the row in `cutting_model_check.py`. |
| B4 | MAJOR | A second row uses the wrong power. | ER 1500 X entered at 75 kW. S3 gives 120 kW; 75 kW is the ERC 1500X in S3b [R]. Ratio 1.02 becomes 0.64. With B3, mean field/model falls from 1.40 to 1.15. | Correct it and rerun. |
| B5 | MAJOR | The only chain-cutter rates I found were not used, and all are below the model. | EK 140 (140 kW): 12-15 m³/h in 60 MPa limestone; 7-10 in 50 MPa and 15-20 in 30-50 MPa sandstone [X, older KEMROC brochures]. Field/model 0.90, 0.47, 0.78; mean 0.69. Applied to C1 and C4: 10.8 and 18.8 t/h at 100 MPa, not 15.6 and 27.2. Order holds (C4 53.2, C1 48.4). | Add the rows. Quote C4 as about 14-27 t/h, not 27. |
| B6 | MAJOR | A-CUT-1 (75 deg pick tip) has no source. | The S2 pick key says the second number is **head length in mm**; EK 220 uses ER 25/80/80/38 [R]. 80 deg cuts the modelled rate by 12 %, 90 deg by 31 %. | Remove the S2 citation; mark the angle TO VERIFY. |
| B7 | MAJOR | The Goktan pick-force equation, the core of the rate model, is not in SOURCES.md. S5's k is meant for specific energy from full-scale cutting tests, not from a formula. | S5 pp. 91-92 [R]. | Add the source and state the limitation. |
| B8 | MAJOR | EK 220 maximum force is not settled. | Tables: 147-147.5 kN. The same product page's text: 59 500 Nm at 400 bar and **120 kN** [R]. C4's own relief table gives about 20.6-24.0 t/h at 124 kN. The lower force would help stability. | Confirm the motor option with KEMROC. |
| B9 | MAJOR | S2 is out of date. | A 2026-09 catalogue exists [R]: EK 220 now 45 rpm (was 40), widths 920 or 1 300 mm; EK 160 65 rpm (was 60); new EK 240, 158 kN. At 45 rpm, C4's 205 kW gives about 88 kN, not 98.9, so its thin LC1 sliding margin (1.31) should improve. | Update S2 and rerun C1 and C4. |
| B10 | MINOR | Aksoy breaker equation details. | Exponents match. One paper gives 289.28 with P in **hp**, crediting Aksoy 2011; another gives 282.29 [X]. C3 uses 282.29 with kW: effect under 4 %. GSI 85 is an extrapolation: Aksoy's 2009 model is limited to GSI below 35 [X]. | Get the 2011 paper; state its GSI range. |
| B11 | MINOR | S9 conflicts with S3. | S3: ER 2000 98.5 kN; ER 3000 98.5 kN (torque implies about 114, so perhaps a misprint), 3 500 kg. S9's 87.5 and 116.3 kN are the **ERC** models in S3b [R]. | Correct or delete S9. |
| B12 | MINOR | Masses differ between concepts or editions. | TAD884VE 667 (C2), 703 (C3) kg; TAD1182VE 1 036 (C1), newer sheet 1 057 [X]; A11VLO190 110 (C2), 125 (C3), distributor 104 [X]. | Use one current figure each. |
| B13 | MINOR | C2 battery duty exceeds the listing. | 179 kW needed from two packs; Webasto lists up to 150 kW per string [X]. | Resize the power-loss case. |
| B14 | MINOR | Part data to correct [X]. | Liebherr KUD01600: only variant found is 274 kg, not 323 (C1). The 100-220 mm bore range belongs to Liebherr's **380 bar** series, not 350 (C4). Bonfiglioli lists 711T at 35 000 (units not shown), not 20 kNm (C2). | Give full part numbers; mark TO VERIFY. |

## Can chain or drum cutters cut 80-140 MPa rock?
**Yes for drum-type tools; not shown for the EK range.**

- **Independent, limestone:** Küçüksu tunnel, Istanbul. A 90 kW roadheader averaged about 5 m³/h in limestone of 98-145 MPa, RQD 75-90 %, with tool consumption called a major drawback [X]. The unpenalised model gives 4.8 m³/h at 120 MPa. This supports the base rate but not the A-CUT-7 penalty.
- **Maker claims:** Antraquip AQ-6, mixed shale and limestone up to 180 MPa, no rate [R]. Wirtgen 280 SM(i) surface miner, 110 MPa limestone, about 400 t/h [X], a far larger machine. Erkat, 2 and 7 m³/h at 100 MPa [R].
- **Published roadheader equations** (Keleş 2005 thesis [R]) at 100 MPa for C4's 205 kW: Bilgin 1996 gives 13.8 t/h in unjointed rock and about 22 at RQD 75; Gehring 1989 (milling type) gives 21. The Bilgin unjointed case cuts C4's lead to 1.2 points (48.8 against 47.6) and equals C3's 13.8 t/h.
- **For A-CUT-7:** Erkat's unscaled curve does fall faster than 1/UCS near each tool's limit. Read by eye, the extra factor is about 0.8 for C4 and 0.6 for C1, close to the model's 0.83 and 0.65. So the shape is reasonable, but not proven.

Roadheaders have their own weight and thrust behind the head. A legged carrier may not match these rates.

## Should be marked TO VERIFY
- EK and KR use on a 100 MPa face.
- Goktan inputs (tip angle, friction, spacing).
- Hammer size (3.0 t, 81 kW) and RQD 50 in C3's Tallinn scaling. The Krupp release names an HM 2300 and gives 240-300 t per 8 h at 80-120 MPa, which C3 quotes correctly [X].
- C3's "GSI above 60 means blasting" and its link: I could not confirm either.

## Checked and correct
- **S1:** both crawler rows match ISO 3471 Table 1; all four R17 load sets recompute. The 2008 edition was confirmed in 2023 [X].
- **S2** (EK, EKT, KR 165), **S4, S5** (k), **S6** (HB 4100), **S7, S12:** match [R]. **S8:** 70-90 t/h [X].
- **Read at source:** Rammer 4099E 3 380 kg, 93 kW; Rexroth M7-22; Rexroth CDH1 "blocked"; Volvo Penta power ratings.
- **Excerpts agree:** Rexroth A4VG masses, MHRB 22, GFB 36 T3 torque, CytroForce; Danfoss EM-PMI masses; Liebherr KUD01800-050VJ15 and DAT 350; Webasto mass; Bucher ESV; SKF GE 100 (one seller lists 4 210 kN, not 3 050).
- **Bilgin breaker equation:** exponent, RMCI and horsepower match; coefficient 4.24 or 4.26, as C3 says [X].

## Could not check
Original Aksoy, Bilgin and Küçüksu papers, and the MDPI page (hosts not reachable); the older EK 140 brochures in full; A11VLO260 mass; GFB 36 mass from the maker; A4VG speeds; ASV, COMET-IV, Mantis and Tradinno masses (S10, S11); ISO 3449 and ISO 12117-2 text; all prices.
