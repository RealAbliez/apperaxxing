# Phase 2 brief: detailed engineering packages
Machine: a crewed, eight-legged, diesel-hydraulic quarry machine of about 76 t with a KEMROC EK 160 chain cutter. One operator. It walks over rough quarry ground (25 deg slopes, 0.5 m steps, loose rubble) and cuts 50-100 MPa limestone faces up to 6 m high from benches of 10 deg or less. UK open-air quarry, -10 to 35 deg C, 8 h shift. GBP 50 M covers development, testing and one prototype. Anything serving neither walking nor cutting is left out.

## Rules (binding)
1. Use real numbers in SI units. Show the calculation or source for each key figure, and label every assumption.
2. Specify real parts by manufacturer and model where they exist. **Never invent part numbers, prices or specs.** Mark anything you cannot confirm "TO VERIFY".
3. Only report calculations and simulations you actually ran. If you lack a tool, say so and give the files and settings to run it.
4. `00_master/params.yaml` is the only source of geometry, mass and limits. Read it with `phase2/common/machine.py`. Only the lead edits `00_master/`. To change something there, send a change request (CR) in your return.
5. If a requirement fails, change the design and rerun. Never loosen a requirement.

## Read first
`00_master/params.yaml`, `00_master/INTERFACES.md`, `phase1/REQUIREMENTS.md`, `sources/SOURCES.md`, `phase1/concepts/C4_octopod_highforce/report.md` and `C4b_octopod_ek160/report.md`, `phase1/reviews/D_recheck.md`, `phase2/loads/loads.py` and `loads.json`.

## Sources
Prefer maker datasheets read at source. Grade A read at source, B search excerpt, C trade press. If a site refuses automated access, do not work around it. Send no project, client or personal details to any site. List your sources in your own `sources.md`; the lead merges them.

## Files
Work only in your own folder. Deliver:
- `report.md`, at most 6 pages: decision summary first, then calculations, a table of requirement results (value, limit, margin, status), +/-20 % effects, failure cases, assumptions, TO VERIFY, what fails.
- `calc.py` (or a few scripts), each under about 60 s, reading params; prints every key figure in the report.
- `bom.yaml`: list of items `{id, name, assembly, qty, make_or_buy, maker, model, unit_mass_kg, unit_cost_gbp: {value, basis}, lead_time_weeks: {value, basis}, supplier, source, status}`. Unknown prices and lead times: give an engineering estimate and label it "estimate", or null; never present an estimate as a quotation.
- `sources.md`.
Do not run git. Do not mention any AI model in files. Python: `. /tmp/claude-0/s/358939643665/scratchpad/venv/bin/activate`; scratch files go in `/tmp/claude-0/s/358939643665/scratchpad/<your folder name>`. The machine has 4 cores shared by five packages: set OMP_NUM_THREADS=1.

## Return
Files, key numbers, assumptions, TO VERIFY items, anything that failed, CRs, and what another package needs to know. Under 700 words. If an input is missing, say so instead of guessing.
