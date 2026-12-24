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
| T2 rate | Each rock set: depth of advance 0.2, 0.3, 0.4 m; cut down and cut up; drum at 45, 55 and 65 rpm; 3 repeats of at least 20 min | 6 days |
| T3 endurance | 10 h of cutting in the 70-85 MPa set and 10 h in the 95-110 MPa set | 5 days |
| T4 loads | Sump, side cutting, stall on purpose (10 times), floor cut; break into a sawn slot and meet a hard insert at 10 and 20 mm/s feed (checks `limiter.py`) | 1 day |
| T5 dust and noise | Water off, 3.2, 8 and 12 l/min; 3 repeats each | 2 days |

About 16 working days on site plus 4 spare. Total with preparation, laboratory work and report: about 14 weeks (estimate).

## Measure
| Quantity | Method | Rate |
|---|---|---|
| Hydraulic power | Pressure at both motor ports, flow, drum speed | 500 Hz |
| Chain force | From motor pressure difference and gear ratio | 500 Hz |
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
| Output, net | At least 30 / 20 / 10 t/h at 50 / 75 / 100 MPa | Lower the output promised, or change tool |
| Mean arm load at rated power | At most 73 kN (M1 without its 1.25 factor) | Raise M1, rerun `calc.py` and stability |
| Highest arm load, stall included | At most 113 kN at 80 kN chain force (M2 without its 1.25 factor) | Raise M2, rerun |
| Load scatter, 1-20 Hz | Standard deviation at most 20 % of the mean | Rerun fatigue with the measured spectrum |
| Slow force swing, 0.5-5 Hz | At most +/-25 % of the mean at every drum speed | Rerun `cr_d6.py` and package D's `vibration.py`; cut at the calmest speed |
| Side force share | At most 0.2 on average; above 0.5 the arm needs thicker plate | Rerun fatigue |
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
