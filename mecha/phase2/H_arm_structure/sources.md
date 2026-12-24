# Package H sources
No new outside source was opened for this package. Standards and handbooks were **not read**; their values are quoted from general knowledge and must be confirmed.

| ID | Source | Used for | Grade |
|---|---|---|---|
| H-1 | Package C folder (arm.py, report.md, S2b, S-C1) | Cutter mass, length, mounting face, tool forces, poses, swing and pick-scatter spectrum, hose sizes, cylinder mass rule | project |
| H-2 | Package A folder (design.py, calc_torso_fe.py, fe.py) | Shoulder and lift base positions, torso shape, shell-model method | project |
| H-3 | Package D and E reports, 00_master/params.yaml, INTERFACES.md | Cab box, masses for the vibration model, relief settings, 200 kN once, load-pin class | project |
| H-4 | Review D (REVIEW.md, own_dyn.py) | Faults to remove; amplification figures used as a cross-check of dyn.py | project |
| H-5 | EN 1993-1-9 (curve shape, classes 80, 100, 112, 125, thickness factor (25/t)^0.2, partial factor 1.35) and IIW hot-spot method | Fatigue. Not read: TO VERIFY | - |
| H-6 | EN 10025-6 (S690QL: yield 690 up to 50 mm, 650 over 50 to 100 mm, 630 over 100 to 150 mm) | Accidental case. Not read: TO VERIFY | - |
| H-7 | 42CrMo4 QT pin steel, allowed 350 bending, 150 shear, bearing 100 at M2 | Pins. General knowledge: TO VERIFY | - |
| H-8 | Hose bend radii: DN38 four-spiral about 560 mm standard, compact types about half; DN51 about 630 | Hose loops. General knowledge, no data sheet read: TO VERIFY | - |
| H-9 | CalculiX 2.21, gmsh, CadQuery/OpenCascade, python-fcl | Tools | - |
| H-10 | Package D folder (roll3d.py, frame_study.py, roll_frame_fe.json, report.md), read and run only | Roll-over forces on the arm | project |
| H-11 | Package C report section 3 and CR-C16, C-19; package B report CR-B29 | 260 kN case, tilt relief 75 bar, cab gap, LB40 pattern | project |
