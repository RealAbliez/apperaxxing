# Package H sources
Standards and handbooks were **not read**; their values are quoted from general knowledge or from the search excerpts named below and must be confirmed. Grade B: search excerpt only, page not opened.

| ID | Source | Used for | Grade |
|---|---|---|---|
| H-1 | Package C folder (arm.py, report.md, S2b, S-C1) | Cutter mass, length, mounting face, tool forces, poses, swing and pick-scatter spectrum, hose sizes, cylinder mass rule | project |
| H-2 | Package A folder (design.py, calc_torso_fe.py) | Shoulder and lift base positions, torso shape | project |
| H-3 | Package D and E reports, 00_master/params.yaml, INTERFACES.md | Cab box, masses for the vibration model, relief settings, 200 kN once, load-pin class | project |
| H-4 | Review D (REVIEW.md with Recheck 1, rc_*.py, own_dyn.py) | Faults to remove; amplification figures used as a cross-check of dyn.py | project |
| H-5 | EN 1993-1-9 (curve shape, thickness factor (25/t)^0.2, partial factor 1.35) and IIW hot-spot method (0.4 t and 1.0 t, class 100). Classes: machined parent metal 160, box plate 125, butt weld ground flush on both faces 112, T-joint ground to a radius 100 | Fatigue. Not read: TO VERIFY | - |
| H-6 | EN 10025-6 (S690QL: yield 690 up to 50 mm, 650 over 50 to 100 mm, 630 over 100 to 150 mm) | Accidental case. Not read: TO VERIFY | - |
| H-7 | Pin steel 34CrNiMo6 (1.6582) +QT: yield 700 MPa or more, strength 900 to 1 100, for 100 to 160 mm. Swiss Steel Group data sheet https://swisssteel-group.com/content-media/documents/Data-Sheets/Engineering-Steel/1.6582_en.pdf (names EN 10083-3); Abrams Industries https://eu.abrams-industries.com/?p=3486. 42CrMo4 at that size only about 500 to 550 MPa (supplier table) | Pins. EN 10083-3 not read: TO VERIFY | B |
| H-7a | ISO 286 limits H8, f7, H7, g6 for 120 to 180 mm | Pin fits. General knowledge: TO VERIFY | - |
| H-8 | Hose bend radii: DN38 four-spiral about 560 mm standard, compact types about half; DN51 about 630 | Hose loops. General knowledge, no data sheet read: TO VERIFY | - |
| H-9 | gmsh, PARDISO (pypardiso), CadQuery/OpenCascade, python-fcl, CalculiX 2.21 (cross-check and pushed fork only) | Tools | - |
| H-10 | Package D folder (roll3d.py, frame_study.py, roll_frame_fe.json, report.md), read and run only | Roll-over forces on the arm | project |
| H-11 | Package C report section 3 and CR-C16, C-19; package B report CR-B29 | 260 kN case, tilt relief 75 bar, cab gap, LB40 pattern | project |
| H-12 | Package B report (D-64) and lead's message | Cylinder masses lift 374, stick 609, tilt 293 kg each; only the stick rod is bored; holding relief 380 bar | project |
| H-13 | INTERFACES.md P2-3.8 (D-53) | Where the 180 MPa is read; pin fits | project |
