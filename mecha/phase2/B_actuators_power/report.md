# Package B: actuators and power
Repair 1 after independent review C. Params P2-0.8, INTERFACES P2-1.9, current `loads.json`. Run `python calc.py` (about 70 s, each part under 60) and `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **Results are quasi-static with leg inertia, except the lost-leg, slide and jammed-spool time models. Nothing has been built or tested, and no assessor has seen the safety figures.**

## 1. Decisions

- **Both critical faults are fixed in the circuit.** Hip rod 2 has no valve any more: it is always open to its corner of the prefill rail and that corner's relief. A new prefill pump P3 supplies the make-up oil.
- **R07 is met with at least 5 % in hand: 0.265 m/s level, 0.114 up and 0.115 down 25 deg.** Leakage, make-up oil and peak flows are now all in the check. Fixes: P3, a larger swing pump, two swing accumulators.
- **Two more faults of the same kind were found and fixed.** The knee rod had no restrictor, so one computer fault could drop a leg at up to 3.6 m/s. The yaw restrictors would have cost 70 kW on the level.
- **A moving stance leg is protected by a trip, not by two shut valves.** One gait computer fault can sink the machine 20 mm, or let it slide on 25 deg, before the valves shut (section 4).
- **The lost-leg case holds** at every pose the 280 bar rule allows, in all 24 lean directions.
- **Oil is limited to 65 deg C in the tank,** which needs a cooler 1.46 times larger per degree.
- **The knee cylinder needs 0.64 m stroke and a moved base pin** (CR-B17). Until then software must bar the corners in section 5.
- **Mass: 1 222 kg a leg, 1 239 with the longer knee (limit 1 240). Power 6 947 kg (limit 7 000).** Both are nearly used up.

## 2. Leg circuit
![Circuit](circuit.png)

Main parts: Danfoss CMA200 metering valves, Danfoss 4CK300 and 4CK120 pilot-to-open checks (17 and 8 per leg), Rexroth ZSF 40 prefill valves, M-3SEW 6 pilots.

### Every chamber in every state
Way out / way in. "Held" means shut on purpose; the relief is then the only way out. 10 chambers x 6 states were checked: **none is without a way out, a way in and a relief.**

| Chamber (relief) | Moving stance | Swing | Landing test | Locked or power off | Recovery pack |
|---|---|---|---|---|---|
| Hip bores 1, 2; knee bore (RV5) | Spool with restrictor / spool, prefill | Prefill, spool / same | Held / spool, prefill | Held / prefill | As swing |
| Yaw bores 1, 2 (RV5) | Spool / spool, prefill | Prefill, spool / same | Held / spool, prefill | Held / prefill | As swing |
| Hip rod 1 (RV5) | Spool / spool | Spool / spool | Held / spool | Held / check from rail | Spool / spool |
| **Hip rod 2 (RV6)** | **Rail / rail** | **Rail / rail** | **Rail / rail** | **Rail / rail** | **Rail / rail** |
| Knee rod (RV5) | Spool with restrictor / spool | Spool, wide checks / spool | Held / spool | Held / check from rail | As swing |
| Yaw rods 1, 2 (RV8) | Spool / spool | Spool / spool | Held / spool | Held / check from rail | Spool / spool |

- **Hip rod 2 (C1):** the hip lengthens 11.9 mm in a level stance and 30.8 mm uphill, 0.46 l. That oil now goes to the rail at 12-15 bar. Hip rod 1 and the bores do the metering, because both cylinders move one femur. Cost: 3.6 bar more in each hip bore.
- **Filling (minor 1):** a shortening cylinder fills its rod side from its own bore, which always gives more oil. A 3 bar check in the return main (RC1) keeps that path full. Bores that open against their load fill from the prefill rail. So P1 does not have to supply 635 l/min.
- **Heat:** oil that warms 30 K in a shut chamber grows 2.1 %; RV5 or RV8 lets it out.

### Flow and power
![Flows](gait_flows.png)

| | Level 0.25 | Up 25 deg, 0.10 | Down 25 deg, 0.10 |
|---|---|---|---|
| Swing / transfer / cycle, s | 0.75 / 0.44 / 4.75 | 0.90 / 0.46 / 10.9 | 0.90 / 0.46 / 10.9 |
| Swing rail, mean / peak l/min | 394 / 1 325 | 193 / 686 | 147 / 456 |
| P2 incl. leakage and make-up, of 452 l/min | 413 | 203 | 260 |
| Swing pressure: needed / held, bar | 149 / 186 | 143 / 193 | 100 / 196 |
| Prefill oil needed, mean / peak l/min | 79 / 2 338 | -90 / 819 | 300 / 1 421 |
| Prefill rail at the corners, bar | 12.6-14.5 | 12.9-14.7 | 10.7-13.1 |
| Stance rail, l/min incl. preload | 254 at 159 bar | 327 at 216 | 204 at 230 |
| **Engine, incl. 35 kW auxiliaries** | **279 kW** | **260 kW** | **236 kW** |
| **Speed limit, m/s (margin)** | **0.265 (6 %)** | **0.114 (14 %)** | **0.115 (15 %)** |

- **Prefill oil (C2):** P3 is a Rexroth PVV4-1X/122 vane pump, 195 l/min of cooled tank oil, about 7 kW. The four corner accumulators cover the peaks. Going downhill P2 adds 105 l/min through PR1. A back-pressure valve in the stance return was rejected: it feeds hot oil to the prefill valves and needs a return valve on each leg.
- **M9:** the highest pressure at a prefill valve is 14.9 bar against 16. Each swing accumulator gives 505 l/min at 0.2625 m/s, against 908 in the US catalogue.
- **M2:** at 0.2625 m/s P2 gives 437 of 452 l/min and the engine 292 kW. **Engine load sets the limit** (299 kW, 95 %).
- **If a part fails:** without P3 0.231 level, 0.085 downhill. With one swing accumulator 0.236. With the old 260 cm3 pump 0.252.
- **CMA200 rating:** if 200 l/min is per section, 0.265 / 0.114 / 0.104. At 170 l/min per spool, 0.259 / 0.110 / 0.113.
- **0.65 m lift (0.5 m steps):** 0.136 m/s level, 0.083 up. That is lower than before, because P2 is now fully counted. **Sidestep on 25 deg:** 0.047 m/s.
- The leg yaw swings at 3.7 Hz on its oil. It needs pressure-feedback damping with 15 ms delay or less.

## 3. Pressures and the port reliefs
| Case, bar | Hip | Knee | Yaw |
|---|---|---|---|
| 25 deg, every gait pose, 1.3 factor | 200 | 188 | 266 |
| W1 (`loads.json`) | 248 | 299 | 278 |
| 25 deg, one more leg lost | 232 | 163 | 265 |
| W4 at the 21 deg trip (`loads.json`) | 269 | 246 | - |

W1 and W4 hip include 3.6 bar from hip rod 2; the gait rows do not. **RV5 is 341 bar, proved to open between 332 and 350.** That is 24 % above W4 and never above the 350 bar part rating. An ordinary 333 bar +/-5 % would also pass now (18 %). I keep the narrow band because the lost-leg case needs it. It is a Rexroth DBDS 4 K1X, bench-set and sealed; the maker prints no tolerance. Yaw rods use DBDS 20 K1X at 320 bar.

**A stance leg lost at once on 25 deg (M4, `calc_loss.py`).** The lead's case: 463 kN peak, 356 settled. 576 combinations of lifted leg, lost leg and lean direction were run. My own model gives less, 386 and 308 kN, so I scaled it up. Its peak is 1.25 times the settled load, not 1.30.

| Relief at its lowest, 332 bar; shuts at 315 | Peak, bar | Foot sinks | Settles at | Result |
|---|---|---|---|---|
| **Hip, steepest pose the 280 bar rule allows** | 334 | 0.3 mm | 267 bar | **Holds, 18 % below shutting** |
| Same, relief shuts only at 88 % (292 bar) | 333 | 0.7 mm | 265 | Holds, 10 % |
| **Knee, any reach** | 358 | 0.9 mm | 285 | **Holds, 11 %** |
| Same, relief shuts only at 88 % | 357 | 2.3 mm | 281 | Holds, 4 % |
| Sensitivity 485 kN: hip / knee | 347 / 374 | 0.7 / 2.0 mm | 278 / 295 | Holds, 13 / 7 % |
| Hip at the worst reach, barred by the rule | 379 | 4.5 mm | 294 | Holds, 7 % |

- **Rule 1 (package E):** no foothold where 387 kN would pass 280 bar, 0.724 bar per kN.
- **Rule 2 (bench):** every relief must shut again at 90 % of its opening pressure or higher. The maker prints nothing.
- The orifice passes only 4-9 l/min, so reliefs cannot clip the peak. Parts rated 350 bar see up to 374 bar for a moment. Makers must accept that.
- Yaw: 281 bar static x 1.3 gives a 353 bar peak and holds, with 2 mm of slip.

## 4. Load holding
### What holds a leg, and when (M3)
| State | Protection against one fault |
|---|---|
| Locked, landing test, power off | Two shut seat valves in every loaded port, piloted by two different controllers. **No single valve, pilot, controller or drain fault releases neighbouring legs** (87 faults, 3 741 pairs) |
| **Moving stance** | **Both stages are open by command.** One gait computer fault can open the spools of all legs. Restrictors limit the speed and the pair controllers shut stage A |
| Any state | A prefill valve broken after landing loses that one leg. Its seat is proved at each landing |

**The trip signal, for package E.** All legs sinking together hardly changes any leg load, so a pressure trip alone may never see it. The gait computer must not supply the reference.

1. **Motion trip.** Each pair controller works out foot height, foot position and their speeds from its own wired joint angles. It compares them with its **own** reference. The gait computer may only ask for a body height or speed. The safety controllers check that request and limit height change to 30 mm/s. Trip at 3 mm or 60 mm/s down, or 40 mm/s along the ground.
2. **Pressure trip.** 10 bar against the controller's own stored value from the seat test, never against a commanded pressure.

| Gait computer opens every spool on moving legs | Result |
|---|---|
| Sink speed, hip and knee together, worst of 5 470 poses | 208 mm/s (3 650 before the knee rod restrictor) |
| **Sink until the valves shut, about 100 ms** | **20 mm at most, 17 in 95 % of poses** |
| Catching the machine | About 78 kN more per leg; 0.17 deg lean if one side sinks |
| **Slide on 25 deg, all yaw spools open** | **18 mm until shut, then up to 125 mm of sway on the oil.** Yaw 224 bar. The force needs 2.1 m of support downhill or the feet slip |
| Same on 10 deg | 10 mm, then 55 mm |

**The slide is a real weakness.** Restrictors do not help, because the machine is still speeding up when the valves shut. A faster valve or a check of spool position by the pair controller would. Both sink and slide must be shown on the rig.

### One valve fault on a stopped leg
Chain: 16 ms detection, 3 sensor, 10 controller, 1 output, 15 pilot, 40 seat = **85 ms**, up to 112 on the lightest legs (package E). The seat time is assumed.

Load kept when a spool sticks open or a hose bursts, after 85 / 100 / 200 ms: heavy leg (197 kN) 81 / 78 / 56 %, on bare rock 64 / 57 / 14 %. Light leg (124 kN) 76 / 72 / 44 %, on bare rock 54 / 46 / 0 %. The leg drops 4-5 mm. If RV5 sticks open, its orifice limits the loss to 19 l/min.

### Performance level (SF02, M8)
| Case, method of package E | Failures per hour | PL by numbers |
|---|---|---|
| **One leg: 8 loaded valves a stage, 600-year class, 99 % coverage** | **6.6e-8** | **e** |
| **Eight legs together** | **5.3e-7** | **d** |
| One leg: valve class 300 years / coverage 95 % / common cause 5 % | 1.0-1.4e-7 | d |

**PL e is a figure for one leg.** Whether the function counts per leg or per machine is for the assessor. Package E prints 2.9e-7 for eight legs with other output data. Danfoss has not confirmed the valve life.

### Yaw, valve life, timing
- **Yaw is PL d (D-20). The claim that no shared part frees one whole side holds only for locked legs;** there it takes five faults. In a moving stance one gait computer fault frees both sides until the trip acts.
- If one leg holds nothing sideways, the others rise to 265 bar; their reliefs open at 304 or more.
- **Vent each stage every fourth step:** 338 000 movements a year, 32 % under the class limit. Replace holding, pilot and prefill valves at 800 000 movements or 5 years.
- **Swing start (minor 2):** 0.39 s level and 0.44 s on slopes. The gait allows 0.44 and 0.46.
- A leg stopped by power loss runs on 150 mm. The support margin is then 2.54 m on the level, 0.90 with a third leg lost.

## 5. Cylinders
| | Hip (2) | Knee (1) | Yaw (2) | Slew (2 per machine) |
|---|---|---|---|---|
| Bore/rod x stroke, mm | 190/130 x 590 | 220/160 x 580 | 160/110 x 420 | 140/90 x 870 |
| Peak service push, kN | 691 | 747 | 559 | 237 |
| Dead length available / reviewer's build-up / Liebherr series, m | 0.55 / 0.54 / 0.72 | 0.69 / 0.62 / 0.80 | 0.47 / - / 0.62 | - |
| Travel in 5 000 h, km | 105 | 132 | 213 | - |

**Stroke (M1).** I took 5 470 stance poses from package E's 21 released manoeuvres and added 0.15 m of rough ground, 0.05 m of placing error and 0.25 m of lift.

| Pin length, m | Needed | Cylinder now | Spare, short / long end |
|---|---|---|---|
| Hip | 1.153-1.721 | 1.143-1.729 | 10 / 8 mm |
| **Knee** | 1.247-1.865 | 1.275-1.855 | **-28 / -10 mm: fails** |
| Knee with CR-B17 | 1.305-1.923 | 1.294-1.934 | 11 / 11 mm |

- **CR-B17: move the knee base pin from 1.60 to 1.66 m from the knee, and lengthen the stroke from 0.58 to 0.64 m.** Dead length is then 0.654 m, W1 knee pressure changes by -0.5 %, speeds do not change, and each leg gains 17 kg. A longer stroke on the old pins leaves only 0.60 m: too short.
- **Until then, software must refuse any foothold whose knee length, with the foot 0.15 m higher or lower, leaves 1.280-1.850 m.** This shuts reach below 1.40 / 1.31 / 1.23 / 1.14 m at ankle depths of 0.77 / 0.92 / 1.02 / 1.12 m, and above 2.00 / 1.86 m at 2.52 / 2.63 m. No planned pose is inside a shut corner today.
- Series cylinders are 0.1-0.2 m too long. No maker has confirmed the short builds; prototypes come first.
- **Seals (minor 3):** no maker gives a life in km. Plan, assumed: yaw seals every 2 500 h, hip and knee every 5 000 h. The endurance test must show twice that.

## 6. Slew, cutter and arm

- **Slew relief 140 bar +/-10 %:** holds 147 kNm against 100 needed (118 at M2); opens by 245 kNm.
- **Cutter relief 324 bar at the pump and at the hitch, cut-off 306 (M7, D-24).** Highest pressure 342 bar = 72 kN. 150 kW at 65 rpm needs 273 bar, so full power stays. 65 / 55 / 45 rpm need 405 / 343 / 280 l/min and give 150 / 127 / 104 kW.
- **Arm valve S7:** CMA200 with 8 sections. AV1 and AV2 shut it off in 39 ms (calculated).

**Cutting feed (FV): two independent shut-offs (CR-E17).** SV1 and SV2, and now SV3 and SV4 in series, each pair with its own coil supply and output. **AV1 and AV2 are not a channel here:** while cutting they are already shut and the feed runs past them. Either pair stops the feed in 46 ms by calculation; 60 ms is guaranteed.

| Peak at the drum, limit 141 kN | Fast trip 80 kN, stop in 60 ms |
|---|---|
| Normal feed, 20 mm/s | 121 kN |
| One spool jammed, 25 mm/s (six line caps) | 126 kN |
| Jam, spool check acts in 46 ms | 107 kN |
| Jam, old 90 kN trip and 100 ms, force limiter alone | **143 kN: fails.** The filed 134 kN was out of date |

- Output with the caps at 50 / 75 / 100 MPa: 30.3 / 21.3 / 10.8 t/h against 30 / 20 / 10. Package C must confirm the tool pitch path.
- Two or three open spools (49-67 mm/s) need a controller fault; the PL e trip must catch that. The feed block weighs 77 kg.

**Arm reliefs (RV9)** 130/58/130 push, 122/99/51 pull: at most 222 kN into rock and 510 pulling back.

- Holding M1 (92 kN): cutting down 91, straight down 101, crest sump 82. Upwards or into the face only 14-26, so those cuts are barred.
- **Raising arm and cutter (minor 5):** at standstill the factors are 1.6 / 2.0 / 1.42 for lift / stick / tilt. **While moving, 8.5 bar of return pressure stops the tilt cylinder** in the worst pose. Package C finds this in 3 of 68 poses. There the arm rises only slowly, with little return flow, or not at all.

**Valve cover (CR-D10):** aluminium, 2.10 x 0.60 m, 45 kg, 168 MPa against 240 at 2 kN. The torso clears it by 0.07 m; A must check.

## 7. Engine, fuel, cooling, oil

- **Engine: Volvo Penta TAD1183VE, 315 kW at 1 700 rpm.** Level walking 279 kW (89 %), cutting 276. Uneven load sharing 309, over the 95 % line: the machine then walks slower. Doubled ground resistance would need 344.
- **Fuel:** 357 l diesel or 376 l HVO a shift; the 550 l tank lasts 1.38 shifts.
- **Oil temperature (M5):** 244 kW enters the oil on the level. The oil cooler is 280 kW at 65 deg C in the tank and 35 deg C air. The prefill valves and P3 are rated to 70. In normal level walking the tank runs at 61. All cores 485 kW, 3.6 m2, fans 28 kW, 983 kg. Warn at 65, stop walking at 68.
- **Cold (M6):** V1, AV and the pilots accept 500 mm2/s, which is -2.6 deg C; prefill and relief valves 800, -8.6 deg C; P3 860. Danfoss prints no limit. **No leg moves until the tank is at 10 deg C and every leg block and its lines are at 0 deg C or more.** Oil in the leg lines does not warm with the tank. So each leg gets a 300 W heater mat with insulation, a small bleed and a temperature sensor: at least 35 min from -10 deg C, 86 A for eight legs.
- **Engine start at -10 deg C** on two 180 Ah batteries of the 1 400 A type: 7.7 kW against 4.1 with block heater and oil at 10 deg C. **Without heat it fails (8.6 kW needed),** because P3 always turns with the engine. Starter data are assumed.
- **Oil:** 1 125 l; the tank turns over in 43 s, so it needs an air-separating return. Remote shut-offs limit a spill to about 34 l.

## 8. Mass
| | Now, kg | Filed before | Why |
|---|---|---|---|
| **Leg / with CR-B17** | **1 222 / 1 239** | 1 215 | 2 knee checks, larger prefill hoses, heater; less PF3. Limit 1 240 |
| Engine / fuel / oil and tank | 1 427 / 651 / 1 349 | 1 427 / 651 / 1 342 | |
| Cooling | 1 058 | 844 | 65 deg C tank |
| Pumps | 607 | 556 | P3, larger P1 and P2 |
| Central valves, rails, accumulators | 1 855 | 1 687 | Second AC2, corner reliefs, second feed stop, prefill ring |
| **Power total** | **6 947** | 6 507 | **53 kg left of 7 000** |

Cylinder mass is the project's rule. Cooler, manifolds and pipes are my estimates: 1 % growth takes the total over. Hardware is about GBP 1.20 M plus 0.74 M of tests, all estimates. Ballast keep-out zones are as filed before: suction lines, main rails, valve banks, rear accumulators, drains and the cooler inlet.

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R07 level / up / down | 0.265 / 0.114 / 0.115 m/s | 0.25 / 0.10 / 0.10 | 6 / 14 / 15 % | Pass by calculation |
| R07 if CMA200 is rated per section | 0.265 / 0.114 / 0.104 | same | 6 / 14 / 4 % | Pass; **under 5 % downhill** |
| Leg lost, 463 kN | Settles 18 / 11 % below relief shutting | Leg holds | - | Pass with rule 1 |
| R08, locked legs | Two shut seats per loaded port | - | - | Pass by design; rig test needed |
| R08, moving legs, one computer fault | 20 mm sink, 125 mm sway on 25 deg | No limit set | - | **Not proven;** D to set a limit |
| SF02 hip and knee | PL e per leg, PL d for eight | PL e | - | **Not proven** |
| Feed stop, one jam | 126 kN | 141 | 11 % | Pass on C's model |
| R11 at 50 / 75 / 100 MPa | 30.3 / 21.3 / 10.8 t/h | 30 / 20 / 10 | 1 / 6 / 8 % | Pass, thin |
| Knee stroke | 28 mm short with all margins | 0 | - | **Fails until CR-B17;** corners barred |
| R15 | 1.38 shifts (HVO) | 1 | 38 % | Pass |
| R16 heat / cold | 61-65 deg C / rule above | 70 / 500 mm2/s | 5 K | Pass; engine heat data unread |

**+/-20 %** (base 279 / 260 kW level / up, 149 bar needed of 186): mass +20 % 294 / 268 kW, 169 bar. Foot lift +20 % 296 / 268. Ground resistance +20 % 292 / 260. Pump efficiency 0.85: 293 / 273. Line and valve losses +20 % leave 2 bar for lowering downhill; a poor prefill installation leaves 0. **Transfer 20 % longer needs 201 bar and 305 kW: fails.** The longest allowed is 0.50 s.

## 10. Assumptions, TO VERIFY and requests
**Assumed:** pump efficiency 0.90, gearbox 0.97, oil stiffness 1.2 GPa, level resistance 0.15, leakage 5 %, return main 5 bar, engine heat 45 % to coolant and 20 % to charge air, 2 000 h a year.

**TO VERIFY first:** closing time and life of the Danfoss checks and prefill valves. Short-built cylinders. CMA200 flow per spool. A15VLO280 speed at full stroke and the drive for P3. SB330 flow (European sheet). DBDS 4 opening window and closing pressure. Models for RC1, PR1, V2 and the heater mats; none is chosen yet. TAD1183VE starter, heat rejection and derating.

**Change requests**

- **CR-B17 (lead, A):** knee base pin 1.66 m, stroke 0.64 m, leg budget 1 240 kg. Until then package E bars the corners in section 5.
- **CR-B18 (E):** motion trip with its own reference, pressure trip against a stored value, spool positions to the pair controllers. Subtract 0.53 x corner pressure when hip bore 2 is a load signal. Eight leg block temperatures, 86 A of heating, SV3 and SV4.
- **CR-B19 (D):** set a limit for sink and slide of a moving machine after one computer fault, and say whether SF02 counts per leg or per machine.
- **CR-B20 (lead):** power budget 7 000 kg. INTERFACES lines 52 and 63: 276 kW cutting, 279 level, 62 kg per bank, not 243, 231 and 55.
- **CR-B21 (A):** space for a 3.6 m2 cooler, 76 mm prefill ring and a second 32 l accumulator. CR-B14 (C, tool pitch) and CR-B16 (A, D, valve cover) stay open.

**Next step:** build one leg with this circuit. Prove the chamber table, 100 ms motion trip, vent test, prefill opening and relief window before ordering eight.
