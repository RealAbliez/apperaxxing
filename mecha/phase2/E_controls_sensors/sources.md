# Package E sources
Grade A read at source, B search excerpt, C trade press or distributor. Three documents were opened at source: the HY-TTC 580 sheet, the DST P92S safety guide and IFA Report 2/2017e. Everything else from makers is an excerpt: read the sheets before any order. "Memory" marks general engineering knowledge with no page read.

| ID | Source | Used for | Grade |
|---|---|---|---|
| S-E1 | TTControl TTC 580 sheet D-TTC5F-S-20-001, ttcontrol.com `TTControl-HY-TTC_580-Datasheet.pdf`; HYDAC part 927890, catalog.hydac.com | SIL 2 / PL d; 24 analogue inputs that read 0-25 mA (12 bit), 12 timer inputs and 24 output pins usable as 0-32 V analogue; 36 PWM outputs with current reading, 4 A each, 60 A in total, three shut-off groups; 7 CAN; CANopen Safety; 1.2 kg; 200 mA at 24 V without load; IP67 and IP6K9K; -40 to 85 C; ISO 16750-2/-3/-4. The TUV certificate is a web page claim (B). **Not in the sheet, it points to the system manual: task time, PFHd, which inputs carry the safety rating** | **A** |
| S-E2 | HY-TTC 48XS and 30XS-H sheets, ttcontrol.com, hydac.com | Rejected: 10-bit analogue inputs, about 3 bar steps; 30XS-H is PL c only | B |
| S-E3 | Danfoss PVG32 and Rexroth 4WRE excerpts | Valve response before package B chose the CMA200; no longer used | B, C |
| S-E4 | Danfoss DST P92S safety guide IC.PS.P21.2A.02 (2020.01), assets.danfoss.com `BC220386441594en-000201.pdf`; store.danfoss.com part 078G1006 (B) | SIL 2, PL d, Category 2. Current output: MTTFd 981 y, PFH 6.1e-9, coverage 94.7 % with outside monitoring; voltage output 2 090 y, 4.9e-9. Nominal ranges from 0-10 to 0-1200 bar. **Error 1 to 2.5 % of full scale over temperature.** Response 2 ms at most, own fault shown within 80 ms, both outputs fail together. No software requirement. Proof test every 7.5 years, no recalibration. IP67, 500 g and 20 g are excerpts (B); 0-600 bar listed as 078G1006 (B) | **A**, as marked |
| S-E5 | SIKO WV58MR, siko-global.com `PDB_WV58MR_ENG.PDF`; oemoffhighway.com | Redundant magnetic encoder, CANopen Safety, PL d, +/-0.1 deg at 20 C, +/-0.8 over temperature, diagnostic coverage 77 %, IP65/IP67, 500 m/s2, 0.35 kg. MTTFd not found. The site now answers with a bot check, so the sheet stays unread | B; SIL 2 C |
| S-E6 | SIKO IMS365R, siko-global.com `PDB_IMS365R_ENG.PDF`; agritechnica.com news | Six axes, CANopen Safety, SIL 2 / PL d, +/-0.3 deg static at 25 C, +/-0.8 over temperature, MTTF 203 y, IP67, 490 m/s2. The sheet calls the certificate "in preparation"; later news says certified. Same bot check: certificate TO VERIFY | B |
| S-E7 | Ouster OS0/OS1 Rev 7, autonomoustuff.com, docs.clearpathrobotics.com, stereolabs.com | IP68/IP69K, 14-20 W, 28 W peak, 0.38-0.45 kg, -40 to 60 C, 100 g shock | B |
| S-E8 | dSPACE MicroAutoBox III, dspace.com | 10-32 V, 80 W maximum, CAN FD, EtherCAT and CANopen, ISO 16750-3; -40 to 80 C. IP rating and mass not found | B; temperature C |
| S-E9 | DGUV, IFA Report 2/2017e "Functional safety of machine controls", publikationen.dguv.de article 4150, 324 pages, to EN ISO 13849-1:2015 | PL and PFHd bands (table 6.1), MTTFd and coverage classes (6.3, 6.4), caps of 100 y and 2 500 y, common-cause points (15/20/15/5/5/5/25/10, 65 needed, 2 %), hydraulic MTTFd 150/300/600/1 200 y by operations a year (table D.2), coverage by test type (annex E), PL e not possible with standard electronic parts in both channels (table 6.6), worked examples 27, 32, 33 for PL e valves. A 2025 German edition and the 2023 standard exist and were not read | **A** |
| S-E10 | BROSA 0201 force measuring pin, brosa.net, plantautomation-technology.com | Redundant 4-20 mA option, IP67 with IP69 option, PL c, made to order | B, C |
| S-E11 | Cattron Safe-E-Stop, cattron.com, automate.org | SIL 3, 100 m, five devices; receiver IP30 | B, C |
| S-E12 | Advantech REX-52N sheet, advdownload.advantech.com | IP67, 6.8 and 3 g rms, -40 to 75 C, six CAN FD, ISO 7637-2. Supply voltage not seen | B |
| S-E13 | Blaxtair AI camera, blaxtair.com; SICK outdoorScan3, sick.com | Camera IP69K/IP67, -20 to 70 C, under 300 ms, ISO 16001; range not published. SICK: PL d but only a 4 m field, no IP rating found | B |
| S-E14 | Gessmann V28/V24, elobau J4F pages | PL d joysticks, CANopen Safety, IP67 | B |
| S-E15 | Rockwell 440T Prosafe pages | Stainless trapped-key switch, two positive-break contacts, -40 C | B |
| S-E16 | igus chainflex CF77.UL.D and CF9 sheets, rs-online.com, digikey.com, igus.eu | -35 to 80 C and -35 to 100 C moving; bend 6.8 d and 4 d; CF9 UV and oil resistant. Pages disagree on the CF77 cold limit (-25 or -35 C) | B |
| S-E17 | Rexroth RE 22058 (M-3SEW 6), copy on scribd.com | On 25-40 ms, off 10-15 ms on DC supply | B |
| S-E18 | Danfoss/Eaton CMA200, appliedfluidpower.com (package B S-B2) | 17.5 Hz, 24 ms step, CANopen, J1939, pressure and position modes, 9-32 V. No CMA200 document found on assets.danfoss.com and danfoss.com refuses automated access: **protection rating and message rate TO VERIFY** | B |
| S-E19 | dold.com SAFEMASTER W (Cat 4 / PL e radio stop, up to 800 m); schneider-electric (se.com) B10 note | Alternative radio stop; emergency-stop reliability method | B |
| S-E20 | HIMA HIMatrix F35 manual and catalogue excerpts, scribd.com (HI 800 477 E), usinenouvelle.com, directindustry | Compact controller, Category 4 / PL e and SIL 3; 24 digital inputs, 8 outputs, 8 analogue inputs; 3 ms basic cycle. Not found: mass, PFHd, output current, temperature, vibration and protection rating of the variant to buy | B, C |
| S-E21 | Pilz PSSuniversal PSSu H PLC1 FS SN SD-R (315070), PNOZ m B1, PNOZ m EF 4AI (772160), pilz.com and farnell.com | Alternatives. PSSu -R: PL e, -40 to 70 C, EN 50155. PNOZ m B1: PL e, Category 4, PFHd 4.19e-10, but 0-60 C and 1 g vibration | B |
| - | ISO 13849-1, own two-channel PFHd formula | Checked in `calc_safety.py` against eleven worked examples of S-E9: 1 to 16 % high, one at low coverage 40 % high. It errs on the safe side | checked |
| - | ISO 13766 (machine electromagnetic compatibility), ISO 7637-2, ISO 16750-2, EN 61000-6-2 | Named as test targets | memory, TO VERIFY |
| project | Params P2-0.4, INTERFACES P2-1.3, `loads.json`; packages A and B reports; C `limiter.py`, `arm.py`, `arm_data.json` (24 December, 07:52); D `report.md`, `stability_d.py` and `safety_functions.csv` | Geometry, loads, circuit, arm response, required levels, lean limit | project |

## Hosts that refused access
- **Refused after being allowed:** `siko-global.com` (bot check) and `www.danfoss.com` (403). Neither was worked around.
- **Refused earlier, not tried again:** `tttech-auto.com`, `automation.yodify.com` (Temposonics), `autonomoustuff.com`, `docs.clearpathrobotics.com`, `turck.de`, `pilz.com`.

Also useful to allow: `hima.com`, `sick.com`, `boschrexroth.com`, `cattron.com`, `dold.com`, `elobau.com`, `gessmann.com`, `dspace.com`, `ouster.com`, `blaxtair.com`, `brosa.net`, `advantech.com`, `igus.eu`, `rockwellautomation.com`.
