# Package A: legs and structure
Params P2-0.3. Run `calc_leg.py`, `calc_frame.py`, `calc_slew_clash.py` (each under 15 s; add 1.2 or 0.8 for load sensitivity), then `make_bom.py`, `make_figure.py`. All sizes are in `design.py`. **This is hand calculation plus a 3D beam model of the frame. No solid or shell finite elements, dynamics or test has been run.** Sources (S-A#) are in `sources.md`; no maker datasheet could be opened, so catalogue figures are search excerpts.

## 1. Decision summary
- **The structure works, but each leg is 203 kg over budget** (2 113 kg against 1 910). Stress is within 180 MPa in every case and fatigue life is at least 9 300 h. Frame and torso come in 401 kg under, so package A is 1 220 kg over in total (CR-A1).
- **The hip cylinder does not fit its linkage.** It has 0.44 m for end fittings and needs about 0.48. Moving its femur lug from 1.40 to 1.50 m from the hip pin gives 0.54 m and also brings lost-leg pressure under 350 bar (CR-A2). The knee cylinder needs a shorter stroke (CR-A3).
- **Neighbouring legs collide if both yaw fully toward each other.** They never do this in either gait. An interlock is needed (CR-A4).
- **Hip pin layout is feasible.** The true worst resultant is 1 472 kN in W1 and 1 767 kN in W4. The interface figure of 1 816 kN adds two forces that do not act in the same direction.
- **Leg loads have almost no growth left:** 20 % more load breaks the femur, tibia, coxa and foot-pressure limits.

![Layout](leg_layout.png)

## 2. Layout
| Part | Design |
|---|---|
| Femur | Closed box, 400 wide, 340-520 deep, S690QL 18 mm (s < 0.40 m) then 16 mm. Hub tube at each end carries the bushes |
| Hip cylinders | One each side of the femur, 330 mm from its centre line. Rod eyes sit on the ends of one 160 mm pin that passes right through the box, the usual excavator boom arrangement |
| Knee cylinder | Below the femur. The fixed -10 deg offset is split: base pin 14 deg below the femur line, lug 4 deg outboard of the tibia line |
| Tibia | Two 23 mm cheeks straddle the femur; box below, 430 tapering to 220 deep, webs 10 and flanges 14 mm. Open on the inner side for the first 0.75 m, where the cylinder enters |
| Coxa | Box 500 wide, 620 high, 22 mm decks, 18 mm cheeks. The two cheeks are the hip clevis. Arms carry the cylinder bases |
| Yaw axis | Two separate hollow kingpins, 180/90 x 240, at z = 2.06 and 1.34 m, 0.72 m apart. Hoses pass through the bore |
| Yaw cylinders | Inside the frame, pointing inboard from arms at +/-0.32 m to anchors at y = +/-0.35 m. Pin length 1.10 m at zero yaw |
| Foot | 0.6 m2 round, 20 mm 450 HB sole, 8 ribs, bolt-on cleats, 180 mm ball |
| Hip frame | One closed box 2.10 x 0.86 x 10.6 m, 8 mm plate, 12 mm strips at the leg stations, 10 bulkheads, 16 boxed yaw brackets |
| Torso | 22 mm base plate, two 25 x 900 mm plates at y = +/-0.30 in line with C's shoulder bosses. A 500 mm tube through the ring carries the slew cylinder arms |

A forked femur was tried first and failed at 210 MPa, so the fork was moved to the coxa.

## 3. Strength
Von Mises, including pitch and sideways bending, torsion, axial and shear, over the full reach, height and horizontal-direction range. MPa.

| Section (limit 180) | W1 | W4 | W5 | M1 | M2 |
|---|---|---|---|---|---|
| Femur box | 165 | 177 | 170 | 80 | 98 |
| Tibia | 144 | 171 | 164 | 76 | 96 |
| Coxa body | 134 | 161 | 154 | 74 | 92 |
| Coxa cylinder arms | 146 | 169 | - | - | - |
| Yaw bracket root on the frame | 131 | 160 | - | - | - |
| Deck strip at a leg station | 118 | 144 | - | - | - |
| Frame box, both gaits | 100 | 116 | 116 | 66 | 81 |

- **Cylinder end loads** recomputed from the linkage match `loads.json` for W1: hip +763/+68 kN each, knee +787/-553. For W4 they are 894 and 937 kN.
- **Finding for the lead:** W4 hip pressure is **351 bar** against 350, at reach 1.74 m with the foot 0.68 m low. `loads.json` says 343 because its height grid does not sample that end point.
- **Ground force to one side** puts 390 kNm across the hip bushes and 222-239 kNm of torsion into the femur. This, not vertical load, sizes the bushes.
- **Plate buckling:** 1.5 x stress is at most 48 % of critical stress.
- **Box corner welds** must be full penetration: 90 MPa shear against 104. A 12 mm part-penetration weld failed at 120.

### Pins and bushes
34CrNiMo6 +QT, induction hardened. Pin limits: yield/2 in W1, yield/1.5 in W4 and at cylinder relief. Bush limits: GGB GAR-MAX 140 MPa dynamic, 210 static (S-A5).

| Joint | Pin, mm | Pin stress W1 / W4, MPa | Limits | Bush pressure W1 / W4, MPa |
|---|---|---|---|---|
| Hip | 160/70 x 570 | 327 / 358 | 350 / 467 | 103 / 110 |
| Knee | 130/50 x 560 | 301 / 351 | 350 / 467 | 75 / 85 |
| Kingpins | 180/90 x 240 | 255 / 314 | 300 / 400 | 71 / 87 |
| Hip cylinder lug, through femur | 160/90 x 810 | 310 / 364 | 350 / 467 | cylinder eye, B |
| Hip cylinder base | 110/30 x 240 | 146 / 171 | 350 / 467 | cylinder eye, B |
| Knee cylinder base; lug | 140/60; 150/60 | 238; 250 / 284; 297 | 350 / 467 | 422 MPa in the lug pin at 1 330 kN relief load |

- **Clevis:** hip bushes are 290 mm apart in the femur hub, cheeks 480 mm apart, so the pin is in double shear.
- **Sliding duty:** kingpin 0.24 MPa.m/s against 1.05 allowed. Loaded travel is 28 km in 5 000 h, so expect bush changes; wear rate in grit is TO VERIFY.
- **Service:** two lip seals per bush, automatic grease (the liner tolerates it), pins held by bolted keeper plates.

### Foot and ankle
- **Pressure:** 438 kPa worst (500), 154 standing (200), 369 in M2. W4 gives 609 kPa for a static accident case.
- **Uneven support:** 101 MPa on two rock ridges and 117 on three points, both in W4.
- **Articulation:** the tibia leans 16 deg inboard to 1 deg outboard. Adding 20 deg of body lean against a level tread needs 29 deg; the ball gives +/-41 deg about a stud set at 8 deg, so 12 deg is left for local ground.
- **Neck and stud:** 232 MPa (limit 393) and 146 MPa (180). Springs keep the foot level in the air.

## 4. Fatigue
**Method:** EN 1993-1-9 curves, safe-life factor 1.35 (high consequence), thickness reduction above 25 mm. No credit is taken for S690 or for peening. Damage sums must stay below 1.0 at 5 000 h.

**Load spectrum, 843 750 steps per leg (assumed):** 75 % level with the pair gait, 20 % on 10 deg, 5 % on 25 deg. Foot loads come from the gait solver (static peaks 139, 166 and 195 kN), multiplied by a touchdown factor of 1.05-1.30, a load-sharing factor of 0.8-1.25, and 1.75 on one step in 1 000. Mining adds 1.08 million load swings and 1e8 cycles of chain ripple.

| Governing details | Category | Damage | Life, h | Lowest category that still gives 5 000 h |
|---|---|---|---|---|
| Hip-lug pin shaft (machined) | 125 | 0.54 | 9 400 | about 112 |
| **Femur web at the hip-lug boss** | 71 | 0.44 | 11 300 | 56 |
| Frame: yaw bracket to side web | 71 | 0.40 | 12 400 | - |
| Foot rib to hub, every step on three rocks | 71 | 0.39 | 12 800 | 56 |
| Tibia web at the knee-cylinder boss | 71 | 0.21 | 23 700 | 50 |
| Femur knee-cylinder bracket (ground, radius 150 mm or more) | 90 | 0.16 | 31 900 | 56 |

- **Harsher ground** (50/30/20 % of steps at 0/10/25 deg) lowers the worst life to 8 400 h. **20 % more load** gives 5 300 h. Both are set by the hip-lug pin.
- **Not allowed on any main member:** category 36-50 details, meaning load-carrying fillet welds, one-sided butt welds without back-gouging, or brackets added later. Hose clips go on bolted pads.

## 5. Frame, lifting and transport
- **Uneven ground:** with only four diagonal feet bearing, torsion is 1 296 kNm, stress 104 MPa and twist 0.41 deg, or 25 mm at the feet. Stiffness is 2 055 kNm/deg between end stations, after a 20 % reduction for the yaw-cylinder slots.
- **The frame will not follow the ground.** Matching 0.15 m of unevenness would take 2 600 kNm, so the legs must do it through pressure sharing (B, E).
- **Leg steel** bends only 0.8 mm at the foot in W1.
- **Beam model:** 12 beam elements, loads at nodes, balance error below 1e-9 of weight. Beam theory is exact at nodes, so mesh refinement does not apply. It misses local stress; 10 % is added for warping and only 75 % of deck width is counted.
- **Lifting:** four 60 mm eyes on the frame, 642 kN each at factor 1.5 on two carrying slings: 67 MPa. One eye on each leg, torso and arm module.
- **Recovery:** the two tow eyes at each end take 784 kN on one eye at 82 MPa.
- **Modules:** hip frame with power pack 23.7 t and 3.32 m wide with legs off; torso with cab 8.5 t; legs about 3.8 t each at the new mass (growth included).

## 6. Slew ring and lock
Liebherr KUD01800-050VJ15 (762 kg, S-A1). **Its limiting-load curve could not be reached.** I used the static rating and the ball-load formula instead.

| Case | Axial kN, moment kNm, radial kN | Static factor (needs 1.45) | Bolt load / preload |
|---|---|---|---|
| M2 + dead load | 370, 1 245, 141 | 3.8 | 0.18 |
| M2 with the lock left in | 370, 1 245, 1 140 | 2.4 | 0.18 |
| ROPS 756 kN sideways | 229, 2 385, 756 | 1.85 (needs 1.0) | 0.38 |

- **Bolts:** 36 M30-10.9 in each ring, 393 kN preload, on a machined 45 mm seat ring; flatness to Liebherr's limits.
- **Travel lock:** one 90 mm pin at 0.75 m radius, sprung in and hydraulically released. It must hold 142 kNm while walking and survives the full 749 kNm at 235 MPa (limit 533).
- **Set mass:** ring, bolts and lock 915 kg, leaving 535 kg for slew cylinders and hose loop.

## 7. Clearance, access and maintenance
- **Leg to leg:** neighbours may close by 55 deg with 0.26 m left; at 60 deg the gap is 0.08 m and at 65 deg the knees touch. The gaits use at most 21 deg and leave 1.47 m.
- **Leg to frame, yaw +/-35 deg:** 0.09 m at the coxa. Femur -25 to +31 deg clears the coxa by 0.04 m. The knee cylinder clears the femur by 17 mm and the hip cylinders by 22 mm, so B must keep to the assumed barrel diameters (264 and 216 mm).
- **Torso:** parts below z = 2.45 m must stay within 1.39 m of the slew axis beside legs L2 and R2. The base plate corners are cut back for this.
- **Leg locks:** bolt-on collars 190/130 x 270 mm (32 kg) on both hip rods stop a leg folding; they hold the 891 kN relief force at 59 MPa. A tie bar holds a raised leg.
- **Stands:** four jacking pads under the frame, 205 kN each, for 30 t stands. Nobody works under the machine on cylinders alone.
- **Dead machine (R26):** connect B's hand pump from outside, support the leg with a telehandler, release it, fold and tie it, then fit the collars. The load path exists; the procedure has not been tried.
- **Access:** fold-up ladder on the left between L2 and L3, 1.5 m clear of both legs, first step at 0.4 m, deck at 2.13 m. Use only with legs locked. Second exit is D's.

## 8. Materials and making
| Item | Specification |
|---|---|
| Plate | S690QL (EN 10025-6), such as SSAB Strenx 700 E: 69 J at -40 deg C (S-A3). S690QL1 for 40 mm and thicker. -10 deg C service is comfortable; thickness limit TO VERIFY |
| Plate loaded through its thickness | Z35 quality at yaw brackets, coxa decks and hubs |
| Welding | EN 1090-2 EXC3 with ISO 5817 level B, B90 at the fatigue details above. Low-hydrogen wire. Preheat from the plate maker's table (an SSAB excerpt gives 140 deg C at 10-20 mm and 175 at 20-40 mm with consumables above 700 MPa; TO VERIFY), interpass 210 maximum |
| Tests after 48 h | 100 % visual and magnetic particle; 100 % ultrasonic on full-penetration butt, T and corner welds; phased array at the two governing details |
| After welding | No furnace stress relief as standard. Grind the marked toes, then machine bores. HFMI peening is held as reserve |
| Corrosion | Blast Sa 2.5, epoxy zinc plus epoxy plus polyurethane, about 280 microns (C4). Boxes sealed and pressure tested. Kingpin bores drained |
| In service | Magnetic particle check of the hip-lug boss and yaw bracket every 1 000 h |

**Mounting faces for others:** valve banks on the side web between legs, 0.65-1.0 m from each yaw axis, y = 1.05-1.30, z = 1.5-2.0; accumulators inside the frame ends; slew cylinder brackets at x = -0.75, y = +/-0.65, z = 1.95, passing through windows in the ring drum; C's shoulder and lift bosses at y = +/-0.31 and +/-0.44; brace post box takes 312 kNm at 76 MPa; cab platform on the left takes 756 kN ROPS lateral load at 130 MPa; sensor pads on both pin ends of each joint.

## 9. Results against tests
| Test | Value | Limit | Margin | Status |
|---|---|---|---|---|
| Stress, all cases | 177 MPa (femur, W4) | 180 | 2 % | Pass |
| Fatigue life, category 71 weld | 11 300 h | 5 000 | 126 % | Pass |
| Bush pressure, W1 | 103 MPa | 140 | 27 % | Pass (B-grade data) |
| **Leg mass** | **2 113 kg** | **1 910** | **-11 %** | **Fail, CR-A1** |
| Hip frame / torso mass | 10 050 / 4 754 kg | 10 200 / 5 000 | 1 / 5 % | Pass |
| Modules (R23) | 23.7 t, 3.32 m | 40, 3.5 | 41 / 5 % | Pass |
| R06 foot pressure | 438 / 154 kPa | 500 / 200 | 12 / 23 % | Pass |
| Slew ring static factor, M2 | 3.8 | 1.45 | 2.6 x | Pass by formula; curve open |
| Gap at +/-35 deg on both neighbours | 0 | 0.10 m | - | **Fail, CR-A4** |
| W4 hip pressure | 351 bar | 350 | -0.4 % | **Fail, CR-A2** |
| Cylinder dead length, hip / knee | 0.44 / 0.51 m | 0.48 / 0.56 (estimate) | -7 / -10 % | **Fail, CR-A2, A3** |
| R26 recovery | Load paths only | - | - | Not demonstrated |

**+/-20 % load.** At +20 % these fail: femur 212, tibia 205, coxa 203 and yaw bracket 192 MPa; hip, knee, hip-lug and king pins in W1 (up to 392 against 350); femur corner weld (108 against 104); foot pressure 526 kPa; W4 hip pressure 422 bar. At -20 % only the mass, clash and cylinder-fit items remain. The slew ring passes both.

## 10. Change requests
- **CR-A1:** raise the leg budget to 2 115 kg (A share); lower the hip frame to 10 050 and the torso to 4 760. Net +1 250 kg. B reports 814 kg under budget on power. C's data files show about 970 kg under on the arms, but C has not reported yet. If both hold, total mass and leg loads need not rise. W4 stress leaves room for only 1.8 % more leg load.
- **CR-A2:** hip cylinder lug at 1.50 m, stroke 0.54. W4 pressure 349 bar, W1 297, pin length 1.09-1.60 m. The femur was rerun and passes at 173 MPa.
- **CR-A3:** knee stroke 0.59 to 0.48 m. Dead length becomes about 0.61 m. The tightly folded transport pose (1.0 m reach) is then lost.
- **CR-A4:** yaw interlock so that neighbours never close by more than 50 deg (E). Stops at +/-27 deg would also work but would leave no spare over the 27 deg the gait uses.

## 11. Assumptions, TO VERIFY, open
**Assumed:** the spectrum in section 4; equal sharing between the two hip cylinders (common pressure); cylinder eye widths 110 and 150 mm; category 125 for pin shafts; 160 mm rod-eye bore with a plain composite bush, because a spherical bearing would make the eye longer.

**TO VERIFY, in order:** ring limiting-load curve; cylinder dead lengths from a maker; bush sizes and wear in grit; EN 1993-1-9 categories against the purchased 2025 edition; S690QL thickness limits; pin seals; supplier for the 180 mm ball liner.

**Next:** shell and solid finite elements of the femur hip-lug zone, coxa and yaw bracket, where hand formulas are weakest; strain gauges on the first leg at W1 load.
