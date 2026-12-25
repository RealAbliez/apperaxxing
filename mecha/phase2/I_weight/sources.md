# Package I sources
A = read at the maker's own page. B = search excerpt only. "Knowledge" = clause or data sheet not opened.

| ID | Source | Used for | Grade |
|---|---|---|---|
| S-I1 | SSAB Strenx Tube 960QLH, ssab.com/en-us/brands-and-products/strenx/product-offer/tube/960-qlh | Round tube 76-133 mm, wall 3-6 mm, yield 960, tensile 980-1150 MPa, elongation 10 % | A |
| S-I2 | SSAB Strenx Tube 960MH, same site, /tube/960-mh | Square tube 100-200 mm, wall 4-6 mm only | B |
| S-I3 | SSAB Strenx 960 E/F, same site, /960/e-f | Plate 4-120 mm (E), yield 960 to 53 mm; one SSAB page gives a lower top thickness | B |
| S-I4 | SSAB Strenx 700 E/F, same site, /700/e-f | S690QL plate to 160 mm, enough for machined half shells | B |
| S-I5 | Liebherr brochure on carbon-fibre hybrid cylinders, www-assets.liebherr.com (liebherr-hydraulic-cylinders-cfk-brochure.pdf); site not reachable from here | Tube 30-60 % lighter, whole cylinder 10-25 %; steel tube carries axial load, seals unchanged. Other Liebherr and press pages claim 50-70 %; I use the brochure | B |
| S-I6 | Haenchen H-CFRP, hannovermesse.de news article | Second maker; claims 70 % lighter; not used in numbers | B |
| S-I7 | Parker Lightraulics, hydraulicspneumatics.com and parker.com | Third maker; tie-rod type rated 380 bar; bores not confirmed | B |
| S-I8 | Tenaris hydraulic cylinder tube brochure, tenaris.com | Seamless cylinder tube to 700 MPa yield, a steel fallback to wound barrels | B |
| S-I9 | Hollow chromed bar: several sellers, sizes for 110, 130 and 160 mm not confirmed. A cylinder maker can bore solid bar | Bored rods | B, TO VERIFY |
| S-I10 | G18NiMoCr3-6 cast steel, totalmateria.com | Yield at least 630 MPa; good weldability claimed | B |
| S-I11 | Hammer peening (HFMI): IIW recommendations and EN 1993-1-9 draft Annex, excerpts at springer.com and chalmers.se | Improvement depends on steel strength, falls as mean stress rises, none claimed above R 0.4 | B |
| S-I12 | steelconstruction.info GN 2-12 | Ground flush transverse butt weld class 112 | B |
| S-I13 | Costa et al. 2009, WC-CoCr on Ti-6Al-4V, repositorio.unesp.br | Coating lowers fatigue strength; shot peening first helps | B |
| S-I14 | EN 1993-1-9 class 125 (machined steel), EN 1993-1-5 buckling | `tibia_fe.py`, `tibia_check.py` | Knowledge, TO VERIFY |
| S-I15 | Ti-6Al-4V: density 4 430 kg/m3, stiffness 114 GPa, yield about 830 MPa | Pins | Knowledge, TO VERIFY |
| S-I16 | Packages A, B, C, D, G, H and phase2/loads | Masses, loads, finite element and roll models | Internal, read only |
| S-I17 | Second study: packages A (`fe.py`, results), B, C (`arm.py`), D (`roll_frame_fe.py`, `roll3d.py`, `frame_study.py`, `visibility.py`, `stability_d.py`), E (`lower_body_results.json`), G (`design.py`, `results_mass.json`, report), H (`design.py`, poses) | Loads, geometry, masses, methods; all `ft_*.py` | Internal, read only |
| S-I18 | Third study: packages A (`frame_mesh.py`, `fe.py`), B, C (trial_fixed_torso), D (roll loads), H (copy of its folder of 25 December: loads, vibration model, corrected scatter; its boom has changed slightly since) | Loads, plates, spectrum, gaps | Internal, read only |
| S-I19 | Fatigue classes 100 cast and ground, 125 machined bore, 160 pin, weld class with (25/t)^0.2; spherical plain bearing 180 x 260 x 105, ISO 12240 type | `yk_check.py`, `yk_torso.py`, `yk_solid.py` | Knowledge, TO VERIFY |

Liebherr and Ovako sites could not be reached from this network and I did not try to pass that. Nothing about the project or client was sent to any site.
