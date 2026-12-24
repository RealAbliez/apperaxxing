# Cutting trial specification (R10)
Purpose: find out whether an EK 160 cuts limestone at 50-100 MPa, at what rate, and with what loads on the arm. The maker states 120 MPa on the product page and 80 MPa on the quarry page. Neither figure is accepted until this trial is done.

## Set-up
- **Host:** 45-50 t hydraulic excavator (the maker gives 35-50 t). Auxiliary circuit at least 350 l/min, relief set to 345 bar at first, then 380 bar, with separate return and case drain. The feed circuit must be able to limit push force and hold feed speed to 20 mm/s.
- **Tool:** EK 160, 800 mm wide, new picks, hired or on loan from KEMROC. Hitch with three-axis load pins or strain gauges, calibrated against a load cell before use.
- **Rock:** the client's own quarry if possible. Three benches or sets of blocks: 45-60, 70-85 and 95-110 MPa. Blocks at least 3 x 2 x 2 m, bedded in and wedged. Prefer an in-place face, because loose blocks move and jointing raises the rate.
- **Laboratory tests, per rock set:** at least 10 UCS tests (ISRM or ASTM D7012), 5 Brazilian tensile, 5 Cerchar (ASTM D7625), density, quartz content, joint spacing on the face. Report mean, lowest and highest. Class the cut by the UCS of cores taken beside it.

## Tests
| Test | Content | Time |
|---|---|---|
| T1 commissioning | Free running, calibration, 50 MPa rock | 2 days |
| T2 rate and force swing | Each rock set: depth of advance (web) 0.30, 0.40, 0.45 m, with 0.40 m the machine's pattern; cut down only; drum at 45, 50, 55, 60 and 65 rpm; 3 repeats of at least 20 min | 8 days |
| T2b lowest drum speed | Each rock set: lower the drum speed in steps of 5 rpm at rated chain force until the chain jerks, stalls or the speed is no longer steady; hold each step 5 min | 1 day |
| T3 endurance | 10 h of cutting in the 70-85 MPa set and 10 h in the 95-110 MPa set | 5 days |
| T4 loads | Sump, side cutting, stall on purpose (10 times), floor cut; break into a sawn slot and meet a hard insert at 10 and 20 mm/s feed (checks `limiter.py`) | 1 day |
| T5 dust and noise | Water off, 3.2, 8 and 12 l/min; 3 repeats each | 2 days |

About 19 working days on site plus 4 spare. Total with preparation, laboratory work and report: about 14 weeks (estimate).

## Measure
| Quantity | Method | Rate |
|---|---|---|
| Hydraulic power | Pressure at both motor ports, flow, drum speed | 500 Hz |
| Chain force | From motor pressure difference and gear ratio | 500 Hz |
| **Force swing at the picks** | From chain force and hitch load at 1, 2 and 3 times drum speed: swing = 1.41 x r.m.s. of the 0.5-5 Hz part over the mean, per drum speed, with the host arm's own amplification removed | from above |
| Natural frequency and damping of the host arm, later of the machine | Let the arm ring after a sudden release, at five reaches | 500 Hz |
| **Lowest steady drum speed** | Drum speed sensor: speed ripple at most 10 % at rated chain force for 5 min | 500 Hz |
| Limiter trips | Times an hour the hitch push would pass 90 kN, or 75 kN as a 1.0 s mean | from above |
| Drum rotation | Direction in which the underside of the drum moves | once |
| Arm load, three axes | Load pins at the hitch | 500 Hz |
| Side force share | Out-of-plane force over the in-plane resultant | from above |
| Net rate | Laser scan before and after, density, check on a weighbridge | per run |
| Pick wear | Pick mass and length, count of changes, by position | every 2 h |
| Dust | Respirable dust and crystalline silica samplers at the cab position and 10 m downwind | per run |
| Noise, vibration | Cab ear position and 10 m; accelerometers at hitch and cab seat | per run |

## Pass and fail
| Item | Pass | If it fails |
|---|---|---|
| R10 | Net rate above 0 for the full 10 h at 95-110 MPa, no gearbox or chain damage | Tool rejected for 100 MPa: tell the client, compare EK 220 class |
| Output, net rate while cutting (R11) | At least 30 / 20 / 10 t/h at 50 / 75 / 100 MPa, at a drum speed that passes both force swing lines | Lower the output promised, or change tool |
| Mean arm load at rated power | At most 73 kN (M1 without its 1.25 factor) | Raise M1, rerun `calc.py` and stability |
| Highest arm load, stall included | At most 113 kN at 80 kN chain force (M2 without its 1.25 factor) | Raise M2, rerun |
| Load scatter, 1-20 Hz | Standard deviation at most 20 % of the mean | Rerun fatigue with the measured spectrum |
| Force swing, output (R11) and no limiter trips | At most +/-30 % at any speed used, and 15 % with picks worn to a push/chain ratio of 1.2 (trip at 90 kN push, or 75 kN as a 1.0 s mean) | Lower the mean push or the drum speed, and restate the output |
| **Force swing, arm life 3 000 h** | At most **+/-62 % at 65 and 60 rpm, 76 % at 55, 85 % at 50 and 45** (arm damping 5 % or more; `full_model_life.py`) | That drum speed is barred. If no speed passes at the output needed, change the pick layout or damp the arm actively |
| **Lowest steady drum speed** | 45 rpm or lower, in every rock set | Raise the lowest drum speed allowed on the machine; D reruns the vibration limit |
| Arm damping (on the machine, before first cutting) | At least 5 % | Rerun `full_model_life.py` with the measured value |
| Side force share | At most 0.2 on average; above 0.5 the arm needs thicker plate | Rerun fatigue |
| Web 0.40 m | Same t/h as 0.30 m at the same power, within 5 % | Go back to 0.30 m: R11 at 50 MPa is then 29.5 t/h with the feed caps |
| Push/chain ratio | Record it against pick wear; change at 1.2, stop at 1.3 | Correct the ratio with KEMROC |
| Picks | At most 6 per 100 m3 at 100 MPa | Revise cost per tonne |
| Dust | Silica at the cab position reported against the UK limit of 0.1 mg/m3 (8 h) | More water or enclosure |

Stop at once for: gearbox oil above the maker's limit, chain jump, block movement, anyone inside the exclusion zone (radius set by the site risk assessment).

## Cost, engineering estimate only, no quotations
| Item | GBP |
|---|---|
| Excavator with operator, 5 weeks | 25 000-40 000 |
| EK 160 hire or loan, picks, KEMROC engineer | 30 000-60 000 |
| Load-measuring hitch and data logging | 30 000-50 000 |
| Laboratory tests, scans, dust and noise specialist | 20 000-35 000 |
| Site, supervision, transport, report | 25 000-45 000 |
| **Total** | **130 000-230 000** |

## Longer version, if money allows (recommended)
Three quarries with different limestone, 30 h of cutting in each, one of them above 95 MPa, and two pick layouts on the drum. About 26 weeks and GBP 0.5-0.8 M (estimate). It shows whether rate, force swing and pick use hold outside one bench, and gives the load record for a fatigue rig test of the wrist.
