# Package G sources
Grade A = read at the maker's or standard body's own page. B = seen only in a search excerpt or a distributor copy. "Knowledge" = general engineering knowledge, clause not opened. No standard text was bought or opened for this package.

| ID | Source | Used for | Grade |
|---|---|---|---|
| S-G1 | macsteel datasheet S690QL (shop.macsteel.co.za/SpecSheets/P_S690QL_0100.pdf) and ArcelorMittal Amstrong Ultra 690 datasheet (industeel.arcelormittal.com) | Yield 690 MPa to 50 mm, 650 over 50 to 100 mm, 630 over 100 to 150 mm. I use 650 everywhere | B, search excerpts; confirm on the mill certificate |
| S-G2 | SSAB Strenx 700 E/F page, read by package A (S-A3) | Same grade, 4-160 mm | A, by package A |
| S-G3 | IIW hot-spot method: 1.67 x stress at 0.4 t minus 0.67 x stress at 1.0 t; search excerpts of a Chalmers thesis (odr.chalmers.se) and of papers on link.springer.com | Hot-spot stress at weld toes | B |
| S-G4 | IIW and EN 1993-1-9 Annex B: hot-spot class 100 for full-penetration welds and non-load-carrying fillets, 90 for load-carrying fillets | Class 100 here means full penetration, toes ground. The excerpts confirm 100 and 90 for fillets, **not** the full-penetration case | **TO VERIFY** |
| S-G5 | EN 1993-1-9 curve shape (slope 3 then 5, cut-off at 1e8), safe-life factor 1.35, thickness factor, class 125 and 160 for machined parent metal | Fatigue damage; same rules as package A `spectrum.py` | Knowledge, TO VERIFY. A 2025 edition exists; the 2005 one is withdrawn in March 2028 (search excerpt) |
| S-G6 | EN 13001-3-1: yield / 1.1 material factor, load factor 1.1 in combination C | Only for the information case (section 6 of the report) and the 1.21 of W4D | Knowledge, TO VERIFY. A 2025 edition exists (standards.iteh.ai); clause 5.2.2 not read |
| S-G7 | EN 1993-1-5 plate slenderness and reduction | `buckling.py` | Knowledge, TO VERIFY |
| S-G8 | Stress at pin eyes: K = 1.9 + 0.6 x hole / width on the net section | `eyes.py` | Knowledge (Peterson type curve), TO VERIFY |
| S-G9 | gmsh and CalculiX 2.21 (S8R, S6, C3D10, B32 elements) | All finite element runs | Checked here against hand formulas, `fe_verify.py` |
| S-G11 | Package H report (load-step fault in CalculiX) and package I report section 3 (half-shell tibia) | `fe_steps.py`, `lighten.py` | Internal |
| S-G10 | Packages A, B, E: design.py, legforce.py, spectrum.py, poses.py, results_frame_fe.json; report, components and BOM; pose_envelope.csv, pose_envelope_poses.csv, envelope.py | Loads, poses, masses, interfaces | Internal |

Nothing about the project was sent to any site. No site refused access that I then tried to pass.
