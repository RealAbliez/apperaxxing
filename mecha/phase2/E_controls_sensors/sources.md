# Package E sources
Grade A read at source, B search excerpt, C trade press or distributor. **No maker datasheet could be opened: every host tried returned a refusal, and none was worked around. Nothing below is grade A except project files.** Read the sheets before any order. "Memory" marks general engineering knowledge with no page read.

| ID | Source | Used for | Grade |
|---|---|---|---|
| S-E1 | TTControl / HYDAC HY-TTC 580 sheet, ttcontrol.com `TTControl-HY-TTC_580-Datasheet.pdf`; catalog.hydac.com | SIL 2 / PL d, 96 configurable inputs and outputs, 36 PWM outputs with current reading, 7 CAN, Ethernet, IP67 and IP6K9K, -40 to 85 C, ISO 16750-2/-3/-4. Not found: analogue input count, mass, supply current, PFHd | B |
| S-E2 | HY-TTC 48XS and 30XS-H sheets, ttcontrol.com, hydac.com | Rejected: 10-bit analogue inputs, about 3 bar steps; 30XS-H is PL c only | B |
| S-E3 | Danfoss PVG32 and Rexroth 4WRE excerpts | Valve response before package B chose the CMA200; no longer used | B, C |
| S-E4 | Danfoss DST P92S, danfoss.com and assets.danfoss.com | SIL 2 / PL d, MTTFd over 100 y, PFH 6.1e-9 or 4.9e-9, dual output, better than 0.5 % of span, IP67, 500 g shock, 20 g vibration, 1 ms. Pages disagree on ranges: the safety page says 40-500 bar | B |
| S-E5 | SIKO WV58MR, siko-global.com `PDB_WV58MR_ENG.PDF`; oemoffhighway.com | Redundant magnetic encoder, CANopen Safety, PL d, +/-0.1 deg at 20 C, +/-0.8 over temperature, diagnostic coverage 77 %, IP65/IP67, 500 m/s2, 0.35 kg. MTTFd not found | B; SIL 2 C |
| S-E6 | SIKO IMS365R, siko-global.com `PDB_IMS365R_ENG.PDF`; agritechnica.com news | Six axes, CANopen Safety, SIL 2 / PL d, +/-0.3 deg static at 25 C, +/-0.8 over temperature, MTTF 203 y, IP67, 490 m/s2. The sheet calls the certificate "in preparation"; later news says certified | B |
| S-E7 | Ouster OS0/OS1 Rev 7, autonomoustuff.com, docs.clearpathrobotics.com, stereolabs.com | IP68/IP69K, 14-20 W, 28 W peak, 0.38-0.45 kg, -40 to 60 C, 100 g shock | B |
| S-E8 | dSPACE MicroAutoBox III, dspace.com | 10-32 V, 80 W maximum, CAN FD, EtherCAT and CANopen, ISO 16750-3; -40 to 80 C. IP rating and mass not found | B; temperature C |
| S-E9 | Rexroth, Bucher and HydraForce reliability pages quoting ISO 13849-1 | 150 y MTTFd for hydraulic parts at over a million operations a year; bands for MTTFd and coverage; 65 points for common cause | B |
| S-E10 | BROSA 0201 force measuring pin, brosa.net, plantautomation-technology.com | Redundant 4-20 mA option, IP67 with IP69 option, PL c, made to order | B, C |
| S-E11 | Cattron Safe-E-Stop, cattron.com, automate.org | SIL 3, 100 m, five devices; receiver IP30 | B, C |
| S-E12 | Advantech REX-52N sheet, advdownload.advantech.com | IP67, 6.8 and 3 g rms, -40 to 75 C, six CAN FD, ISO 7637-2. Supply voltage not seen | B |
| S-E13 | Blaxtair AI camera, blaxtair.com; SICK outdoorScan3, sick.com | Camera IP69K/IP67, -20 to 70 C, under 300 ms, ISO 16001; range not published. SICK: PL d but only a 4 m field, no IP rating found | B |
| S-E14 | Gessmann V28/V24, elobau J4F pages | PL d joysticks, CANopen Safety, IP67 | B |
| S-E15 | Rockwell 440T Prosafe pages | Stainless trapped-key switch, two positive-break contacts, -40 C | B |
| S-E16 | igus chainflex CF77.UL.D and CF9 sheets, rs-online.com, digikey.com, igus.eu | -35 to 80 C and -35 to 100 C moving; bend 6.8 d and 4 d; CF9 UV and oil resistant. Pages disagree on the CF77 cold limit (-25 or -35 C) | B |
| S-E17 | Rexroth RE 22058 (M-3SEW 6), copy on scribd.com | On 25-40 ms, off 10-15 ms on DC supply | B |
| S-E18 | Danfoss/Eaton CMA200, appliedfluidpower.com (package B S-B2) | 17.5 Hz, 24 ms step, CANopen, J1939, pressure and position modes, 9-32 V. IP rating and message rates not found | B |
| S-E19 | dold.com SAFEMASTER W (Cat 4 / PL e radio stop, up to 800 m); schneider-electric (se.com) B10 note | Alternative radio stop; emergency-stop reliability method | B |
| - | ISO 13849-1 PL table and common-cause points | Simplified table in `calc_safety.py` | memory, **TO VERIFY** against a purchased copy |
| - | ISO 13766 (machine electromagnetic compatibility), ISO 7637-2, ISO 16750-2, EN 61000-6-2 | Named as test targets | memory, TO VERIFY |
| project | Params P2-0.3, INTERFACES P2-1.1, packages A and B reports, D `safety_functions.csv` and `calc.py` | Geometry, loads, circuit, required levels, lean limit | project |

## Hosts that refused access
`ttcontrol.com`, `tttech-auto.com`, `hydac.com` and `catalog.hydac.com`, `siko-global.com`, `assets.danfoss.com`, `automation.yodify.com` (Temposonics), `autonomoustuff.com`, `docs.clearpathrobotics.com`, `turck.de`, `dguv.de` and `publikationen.dguv.de` (IFA Report 2/2017e), `pilz.com`.

Also useful to allow: `sick.com`, `boschrexroth.com`, `cattron.com`, `dold.com`, `elobau.com`, `gessmann.com`, `dspace.com`, `ouster.com`, `blaxtair.com`, `brosa.net`, `advantech.com`, `igus.eu`, `rockwellautomation.com`.
