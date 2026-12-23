# 42 Stillwave (rocker_flex): notes
Second designer picked this up 23 Dec. Inherited: optimize.py (exact beam solve), optimum.json, project/{rocker,pad,leaves}.part.txt + main.asm (draft, unverified). No film, toy.json or checks yet.
Origin = crossing of the leaves; x across, z up, front -Y; prints on its back (+Y).
- 23 Dec: optimize.py now uses the CAD's real sizes (leg 2.6, rim 2.4) and a thumb push 9.5 mm off centre. Winner L31 t0.8 lean42.5 waist5: strain 0.645 %, 2.9 N at 18 deg; plain square-crossed strips 0.96 %, 9.4 N.
- CAD: rocker.part = base + imports pad.part + leaf.part twice (front 0/1). Old versions in out/old. Builds with no errors. Notes about rounds at line 65 are from the imports joining.
- motion.py uses the beam solver for leaf shapes; regions() sorts vertices into base/pad/leaf. Draft film looks right.
- NEXT: out/verify.py (self-clearance through the rock, since one body hides it from fk check), kernel stress test, toy.json, camera, final fk anim/shot/print/check.
