# Questions for four makers
Application: mobile off-road machine, 24 V DC, oil HVLP 46 at 20 to 65 deg C, cleanliness and life class to be agreed. Please answer in writing with the data sheet or drawing number, or say which figures cannot be given. Typical values with a range are welcome.

## Cummins: X12 Stage V, 373 kW at 1 800 rpm
1. May the engine give 1 979 Nm without a time limit at 1 750 rpm, on diesel and on HVO (EN 15940), at 35 deg C and 400 m? What is the torque curve from 1 200 to 1 800 rpm, and how much power is lost with HVO and heat?
2. At that point, what heat goes into the coolant, the charge air and the surroundings, and what are the air and exhaust flows?
3. Three hydraulic pumps in line, 425 kg and 1.45 m long, hang on the flywheel housing: about 2.7 kNm of static bending without a rear support. What is allowed with 4 g shocks? Is a rear support required?
4. Will you do or check the torsional vibration calculation? Which coupling data do you need?
5. The pumps can ask for 3 155 Nm for a moment. How fast can the engine take load, and what speed drop is allowed?
6. Dry mass (862 and 930 kg are both published), and mass and size of the complete aftertreatment?

## Bosch Rexroth
1. **A15VLO280, two in line, 1 750 rpm:** full stroke with 0 bar gauge at the inlet and charge pump fitted? 1 596 Nm through the first pump and 3 156 Nm at its shaft, and 40 Nm for a vane pump PVV5-1X/154 on the second? Type codes, hubs, masses?
2. **Its power limiter:** time from a pressure step of 100 to 300 bar until the torque is back under the limit; the overshoot; the same for an electric stroke command from full to zero.
3. **ZSF 40:** closing time from pilot off to seat shut, and life in cycles? May the pilot nozzle be 1.2 mm, not 0.8?
4. **LC 16 and LC 25 (RE 21004):** cover codes for (a) a check that a pilot can shut and (b) a two-way stop with a closed-position switch; closing times with an M-3SEW 6 pilot?
5. **M-3SEW 6:** we use 10 to 15 ms off without rectifier. Does it hold at 135 bar and 25 l/min, from 0 to 65 deg C? May the flow pass 25 l/min for 50 ms? Same data for size 10?
6. **2FRM 6 B, 16Q, set to 12 l/min:** real tolerance from 14 to 190 bar, lowest pressure drop, flow with the pressure compensator stuck wide open?
7. **ZDR 6 pressure reducer, 201.7 bar out, 320 bar in, 0 to 13 l/min:** does the outlet stay within +/-4 % over flow, temperature and life?

## Danfoss Power Solutions
1. **2CFRC60 set to 14, 19, 26.5, 34, 44 and 56 l/min:** tolerance from 14 to 300 bar; lowest pressure drop at which it controls; flow at 216 bar with the compensator spool stuck wide open, new and worn.
2. **2CFRC60 set to 12.9 l/min:** can it be set and sealed so that it stays between 12.5 and 13.4 l/min from 14 to 190 bar and 20 to 65 deg C?
3. **FAR1-16 set to 88 l/min:** the sheet says +/-10 %. Can you supply matched parts within +/-5 %? Start of control (we read 18 to 20 bar); stuck-open flow at 100 and 200 bar?
4. **4CK120 and 4CK300:** pilot oil volume for one full stroke; time from pilot pressure off to seat shut, with 100 to 300 l/min flowing backwards at 20 to 300 bar; life in cycles; B10d or MTTFd; allowed dirt and water. One pilot valve would empty twelve of them: we need all shut within 40 ms.
5. **CMA200 without 24 V:** do both main spools of a section return to centre by spring and block pump, tank and cylinder port? From every stroke? In how many ms, warm and cold? Leakage when centred? Does it still work if the pilot supply is lost, or if a pilot spool sticks?
6. **CMA200 supply:** can one section, or one bank, be cut off by two external safety switches in series while the others run? Which connector carries spool power, which the electronics and sensors? How long until it is ready again? Any MTTFd and diagnostic data?
7. **CMA200 flow:** is 200 l/min for each spool or for each section? Accuracy of spool opening at 5 to 40 % of stroke, and of the port pressure sensors?

## Sun Hydraulics
1. **CKEB-XCN and CKIB-XCN:** pilot oil volume for one stroke; time from pilot off to seat shut, with 120 and 300 l/min flowing backwards at 20 to 300 bar?
2. Pressure drop at 120 and 300 l/min in both directions; rated flow of CKIB (460 and 480 l/min are both listed); mass; opening pressure of CKEB (2 or 5 bar)?
3. Life in cycles, B10d or MTTFd, allowed dirt and water in the pilot oil?
4. **FCDB set to 12.9, 14, 26.5 and 44 l/min:** tolerance, lowest pressure drop, flow at 216 bar with the compensator stuck wide open, mass?
