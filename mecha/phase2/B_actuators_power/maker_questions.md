# Questions for the makers, issue 2
**Changed since issue 1: Cummins 1; Rexroth 3; Danfoss 1, 3, 7; Sun 4. New: Rexroth 8; Danfoss 8; cylinder and hose makers.** All others are as before.

Application: mobile off-road machine, 24 V DC, oil HVLP 46 at 20 to 65 deg C. Please answer in writing with the data sheet or drawing number, or say which figures cannot be given. Typical values with a range are welcome. **"Rare peak":** once in 0.02 to 0.1 s, then under 332 bar, at most 5 times in 5 000 h (estimate).

## Cummins: X12 Stage V, 373 kW at 1 800 rpm
1. *(changed)* We need 320 kW (1 750 Nm) for hours at 1 750 rpm. May the engine also give 1 979 Nm there without a time limit, on diesel and on HVO (EN 15940), at 35 deg C and 400 m? Torque curve from 1 200 to 1 800 rpm? Power lost with HVO and heat?
2. At that point, what heat goes into the coolant, the charge air and the surroundings, and what are the air and exhaust flows?
3. Three hydraulic pumps in line, 425 kg and 1.45 m long, hang on the flywheel housing: about 2.7 kNm of static bending without a rear support. What is allowed with 4 g shocks? Is a rear support required?
4. Will you do or check the torsional vibration calculation? Which coupling data do you need?
5. The pumps can ask for 3 155 Nm for a moment. How fast can the engine take load, and what speed drop is allowed?
6. Dry mass (862 and 930 kg are both published), and mass and size of the complete aftertreatment?

## Bosch Rexroth
1. **A15VLO280, two in line, 1 750 rpm:** full stroke with 0 bar gauge at the inlet and charge pump fitted? 1 596 Nm through the first pump and 3 156 Nm at its shaft, and 40 Nm for a vane pump PVV5-1X/154 on the second? Type codes, hubs, masses?
2. **Its power limiter:** time from a pressure step of 100 to 300 bar until the torque is back under the limit; the overshoot; the same for an electric stroke command from full to zero.
3. **ZSF 40** *(changed)*: closing time from pilot off to seat shut, and life in cycles? May the pilot nozzle be 1.2 mm, not 0.8? **Is a rare peak of 409 bar at port B allowed (rated 350)? If not, which prefill valve of this size is rated 420?**
4. **LC 16 and LC 25 (RE 21004):** cover codes for (a) a check that a pilot can shut and (b) a two-way stop with a closed-position switch; closing times with an M-3SEW 6 pilot?
5. **M-3SEW 6:** we use 10 to 15 ms off without rectifier. Does it hold at 135 bar and 25 l/min, from 0 to 65 deg C? May the flow pass 25 l/min for 50 ms? Same data for size 10?
6. **2FRM 6 B, 16Q, set to 12 l/min:** real tolerance from 14 to 190 bar, lowest pressure drop, flow with the pressure compensator stuck wide open?
7. **ZDR 6 pressure reducer, 201.7 bar out, 320 bar in, 0 to 13 l/min:** does the outlet stay within +/-4 % over flow, temperature and life?
8. **DBDS 20 K1X, 400 bar spring, set to 320 bar** *(new)*: pressure at 150, 184 and 234 l/min; time to open after a pressure rise in 10 ms; may 273 l/min pass for 50 ms?

## Danfoss Power Solutions
1. **2CFRC60 set to 15, 16, 19, 30, 37, 48, 50 and 60 l/min** *(changed)*: tolerance from 14 to 300 bar; lowest pressure drop at which it controls; flow at 216 bar with the compensator spool stuck wide open, new and worn. Can 60, the top of the range, be set and sealed?
2. **2CFRC60 set to 12.9 l/min:** can it be set and sealed so that it stays between 12.5 and 13.4 l/min from 14 to 190 bar and 20 to 65 deg C?
3. **FAR1-16 set to 97 l/min** *(changed)*: the sheet says +/-10 %. Can you supply matched parts within +/-5 %? Start of control (we read 18 to 20 bar); stuck-open flow at 100 and 200 bar?
4. **4CK120 and 4CK300:** pilot oil volume for one full stroke; time from pilot pressure off to seat shut, with 100 to 300 l/min flowing backwards at 20 to 300 bar; life in cycles; B10d or MTTFd; allowed dirt and water. One pilot valve would empty twelve of them: we need all shut within 40 ms.
5. **CMA200 without 24 V:** do both main spools of a section return to centre by spring and block pump, tank and cylinder port? From every stroke? In how many ms, warm and cold? Leakage when centred? Does it still work if the pilot supply is lost, or if a pilot spool sticks?
6. **CMA200 supply:** can one section, or one bank, be cut off by two external safety switches in series while the others run? Which connector carries spool power, which the electronics and sensors? How long until it is ready again? Any MTTFd and diagnostic data?
7. **CMA200 flow** *(changed)*: is 200 l/min for each spool or for each section? May a spool pass 300 l/min for 0.2 s? Accuracy of spool opening at 5 to 45 % of stroke, and of the port pressure sensors?
8. **Rare peaks above the rating** *(new)*: 4CK120: 380 bar; 4CK300 and 2CFRC60: 409 bar (all rated 350), 4CK300 also 355 bar about 200 times; CMA200 cylinder port: 409 bar (listed 380). Allowed? Proof and burst pressure? If not, which part of the same flow is rated 420?

## Sun Hydraulics
1. **CKEB-XCN and CKIB-XCN:** pilot oil volume for one stroke; time from pilot off to seat shut, with 120 and 300 l/min flowing backwards at 20 to 300 bar?
2. Pressure drop at 120 and 300 l/min both ways; rated flow of CKIB (460 and 480 l/min are both listed); mass; opening pressure of CKEB (2 or 5 bar)?
3. Life in cycles, B10d or MTTFd, allowed dirt and water in the pilot oil?
4. **FCDB set to 12.9, 15, 16, 19, 30 and 37 l/min** *(changed)*: tolerance, lowest pressure drop, flow at 216 bar with the compensator stuck wide open, mass, rare peak of 409 bar?

## Cylinder makers and Parker *(new)*
1. **Bore/rod x stroke, pin to pin closed less stroke, rare peak** (350 bar working): 16 of 200/140 x 590 mm, 0.55 m, 380 bar; 8 of 230/175 x 640 mm, 0.654 m, 410 bar; 16 of 170/115 x 420 mm, 0.47 m, 375 bar. Can you build them, cushioned at both ends, with spherical eyes? If not, what is the shortest? Mass and price?
2. Seals and guides for 230/175 and 170/115: in stock? If not, which nearest pair is? Seal life at 0.37 m/s over 210 km?
3. Rod and eye in one 34CrNiMo6+QT forging, drilled from the piston end (105, 140, 85 mm), plug on a step, no weld: can you make and test it?
4. **Parker 787TC hose, 350 bar, sizes 16 to 24:** is a rare peak of 409 bar allowed? If not, which hose of these sizes is rated 420 bar?
