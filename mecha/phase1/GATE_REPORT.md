# Phase 1 gate report: concept choice
**Recommendation: C4b, an eight-legged, diesel-hydraulic machine of about 73-76 t with a KEMROC EK 160 chain cutter.** It is the only concept that does both of these on paper: it stays standing after losing a leg without step-by-step balance control, and it stays stable while cutting with force in any direction. Two things are not established: that any chain cutter on sale will mine massive 100 MPa limestone, and that GBP 50 M is enough.

All results are static or hand-calculation level. No motion simulation, stress analysis or physical test has been run.

![Massing of C4b](massing_C4b.png)

## 1. The machine
| | |
|---|---|
| Mass; feet | 72.8 t with 15 % growth allowance; eight feet over 9.5 x 6.8 m |
| Power | One 405 kW diesel (Volvo Penta TAD1385VE), HVO possible (TO VERIFY); 344 L per shift |
| Speed | 0.25 m/s level, 0.10 m/s on 25 deg |
| Cutter | 150 kW, 80 kN, table rating 120 MPa; cuts 0.5-6.0 m high |
| Net cutting rate, 50 / 75 / 100 MPa | 33-48 / 21-31 / 11-18 t/h |
| Per 8 h shift (60 % cutting) | 160-230 / 100-150 / 50-85 t |
| Estimated cost to prototype | GBP 48 M at 150 person-years; GBP 56 M or more at 200 |

**Output is small for the money.** At 100 MPa it is 50-85 t a shift. This is a technology demonstrator, not a competitor to drill-and-blast. The shareholder material should say so.

## 2. Scores
Weights were fixed before concept work. Judged scores for C1 and C4b are the last reviewer's, which are lower than mine.

| | C1 six legs, EK 160 | C2 six legs, hybrid | C3 four legs, breaker | C4 eight legs, EK 220 | **C4b eight legs, EK 160** |
|---|---|---|---|---|---|
| Mass, t | 73.3 | 62.8* | 55.1* | 76.9 | **72.8** |
| Cutting, any force direction: tipping / sliding (1.5 / 1.3) | 2.13 / 1.35 | - | - | 1.74 / **0.92 fail** | **2.90 / 1.49** |
| Stall, any force direction (1.1 / 1.0) | 1.38 / **0.91 fail** | - | - | 1.17 / **0.62 fail** | **1.88 / 1.04** |
| Stall, only directions the cutter can produce | 1.40 / 1.32 | 1.24 / 1.07* | 1.75 / 1.07* | 1.35 / 1.03 | **1.98 / 1.49** |
| Margin after losing a leg, 25 deg | 0.03 m, with active sway | tips, then caught | falls onto pads | 0.24 m | **0.25 m** |
| Net t/h at 100 MPa | 11-18 | 13* | 14* | 0-24 | **11-18** |
| Common-basis cost, GBP M | 46.3 | 55.0 | 46.5 | 48.0 | **48.0** |
| Score / 100 | 47.5 | not carried forward | not carried forward | 39.4 | **50.9** |

*First-round figures; C2 and C3 were not redesigned to the stricter common limits. C2 needs leg drives that are not on sale as finished units and tilts too far on a 0.2 m ground drop. C3's fall-arrest pads press at 2 140 kPa against a 500 kPa limit.

**How firm is it?** C4b leads whichever weight is doubled, by 1.3 to 8.7 points. C1 fails two requirements: stall sliding, and dependable survival of a lost leg. If both were fixed at no cost in mass or money, **C1 would lead, 52.5 to 50.9**. The reviewer could not find a leg-loss fix at the required level speed. So the choice rests on those two safety requirements, not on the points.

**Why eight legs.** On an equal 8 x 5 m footprint with the best body sway for each: with a leg lost on 25 deg, four legs fall, six keep 0.20 m and eight keep 1.17 m. Six legs also saved no weight once the legs were strong enough. Two legs tip at a 14 deg lean.

## 3. Key decisions
| Decision | Why |
|---|---|
| Diesel-hydraulic, not hybrid | Hybrid added about 6.5 t and GBP 2.6 M and used more fuel |
| EK 160, not the larger EK 220 | The EK 220 needs its force capped to about two-thirds to keep the machine from sliding, which may leave it unable to cut 100 MPa rock |
| Rear spades deleted | All cutting checks pass without them; 1.5 t saved. They can return if measured friction is low |
| Original "any force direction" wording restored | I had narrowed it earlier; C4b passes the stricter version, so no concession is needed |

## 4. What the reviewers found
Four review reports in `reviews/`. Main faults found and what happened:
- **Tool direction was typed in, not calculated.** Fixed; it exposed a sliding failure in C4, since redesigned.
- **One field output figure was wrong.** I told you a cutter managed 30 m3/h in 60 MPa limestone. That was in sandstone of unstated strength. Corrected.
- **Output was overstated.** Now a range, using the few chain-cutter field rates found.
- **C1 legs were undersized and it was 11 t light.** Redesigned.
- **C1's leg-loss margin nearly vanishes between checked instants.** Not fixed; C1 not selected.
- **Requirements were missing** (rockfall, turning, recovery, fire, ice, leg loss while cutting). Added.
- No invented parts were found.

The same reviewer then checked the final C4b with separate code. It passed, but my "any direction" test had missed upward-and-sideways force. I fixed that: stall sliding fell from 1.24 to 1.04, and the reviewer gets 1.05. The tip, slide and leg-loss results agree within about 6 %.

## 5. Open risks, worst first
| Risk | Evidence | Next step |
|---|---|---|
| Cutter cannot mine massive 100 MPa limestone | KEMROC tables say 120 MPa; its mining page says up to 80 | Written answer from KEMROC, then a trial on a hired excavator |
| Budget | 150 person-years assumed, no quotations; the 50 M limit is reached at about 35 % overrun on the base estimate | Quotations and staffing plan in Phase 2 |
| Stepping on a 25 deg slope **fails as sized** | Hip pressure 354 bar with a foot 0.15 m off plane, 596 bar at a 0.5 m step; limit 320 | First Phase 2 job: larger hip cylinders and a new gait |
| Friction lower than assumed | At -20 %: sliding in any direction 1.19 cutting (needs 1.3) and 0.83 at stall (needs 1.0); slope slip 1.20 (needs 1.3) | Foot test rig before detailed leg design |
| Leg-swing hydraulics unproven | Speed depends on it | Bench test one leg |
| Sudden leg loss | Static check only, needs 5 deg levelling to hold | Phase 4 simulation, then rig |
| Leg cylinders overload if mass grows 20 % | About 363 bar against 350 relief | Mass control; next bore up |
| No standard covers cabs on legged machines | ISO 3471 does not list them | Agree the approach with a chartered engineer early |

## 6. What I need from you
1. **Approve C4b**, or tell me to take another concept forward.
2. **Accept the output target (R11):** at least 10 t/h net at 100 MPa, 20 at 75 and 30 at 50. The low estimates meet each of these only narrowly.
3. **Confirm mining is done from benches of 10 deg or less.** The 25 deg slope then applies to walking only.
4. **Approve the requirements marked (D)** in `REQUIREMENTS.md`, which I derived.
5. **Decide on early spending:** I recommend a cutting trial (about GBP 1 M, my estimate) and a foot test rig before committing the main budget. If the cutter fails, the project changes or stops cheaply.

## 7. Files
`00_master/` parameters and interfaces | `phase1/REQUIREMENTS.md`, `SCORING.md` | `phase1/concepts/` one folder each | `phase1/comparison.py` and results | `phase1/sensitivity_results.txt` | `phase1/common/` calculator, 13 tests, leg-count and cutting-rate studies | `phase1/reviews/` A to D | `sources/SOURCES.md`
