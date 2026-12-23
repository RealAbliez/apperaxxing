# Brief for Phase 1 concept agents
**Project.** A crewed, legged mining mecha for an open-air UK limestone quarry. One operator in a cab inside the torso. Two jobs only: walk over rough quarry ground and mine cliff faces up to 6 m above its feet. It must read as a mecha: legs, torso, two arms (one cuts; the other braces the machine and rakes debris from its feet; separate plant hauls the rock). GBP 50 M covers development, testing and one prototype. Diesel or hybrid power is allowed.

## RULES (binding)
1. Use real numbers in SI units. Show the calculation or source for each key figure, and label every assumption.
2. Specify real parts by manufacturer and model where they exist. Never invent part numbers, prices or specs. Mark anything you can't confirm "TO VERIFY".
3. Only report simulation results you actually ran. If you lack a tool, say so, use the best one you have, and give the files and settings to run the rest.
4. There is one master parameter file, `mecha/00_master/params.yaml`. Everything must come from it.
5. If a requirement fails, change the design and rerun. Don't loosen the requirement; report it.

## Read first
`mecha/00_master/params.yaml`, `mecha/00_master/INTERFACES.md`, `mecha/phase1/REQUIREMENTS.md`, `mecha/phase1/SCORING.md`, `mecha/sources/SOURCES.md`, `mecha/phase1/common/SCHEMA.md`, `firstpass.py`, `test_firstpass.py`. These are read-only for you. If you think one is wrong, say so in your report as a change request; do not edit it or copy a modified version.

## Tools
Python: `. /tmp/claude-0/s/358939643665/scratchpad/venv/bin/activate`. Text of downloaded datasheets: `/tmp/claude-0/s/358939643665/scratchpad/src/*.txt` (kemroc, antra, hb, erc1500x, baeg, iso3471). WebSearch works for all sites; direct fetch works only for allowed hosts (including www.boschrexroth.com, www.parker.com, www.volvopenta.com, www.cummins.com, www.moog.com, www.danfoss.com, www.kemroc.com, www.rammer.com, antraquip.net, www.hse.gov.uk, en.wikipedia.org). If a host is blocked or refuses you, do not work around it; use a search excerpt and grade it B. Put scratch files under `/tmp/claude-0/s/358939643665/scratchpad/<concept id>/`. Do not commit or push to git.

## Deliverables (only inside your own folder `mecha/phase1/concepts/<concept id>/`)
1. `concept.yaml`: valid for `firstpass.py`. Mass list of at least 15 items, bottom-up, each with a basis (catalogue mass, geometry x density, or scaling from a named machine). Do not add growth allowance; the calculator does.
2. `results.json`: unedited output of `python mecha/phase1/common/firstpass.py concept.yaml`.
3. `extra_calcs.py`: runnable sums the common tool lacks: actuator sizing (bore, rod, stroke, pressure, moment arm, or motor and gearbox) for the worst hip pitch, knee and yaw torques, with real catalogue candidates; hydraulic flow or electrical power while walking; engine choice; cooling load; what happens on power loss mid-step and on loss of one stance leg; +/-20 % sensitivity on friction, rock strength, machine mass and CoG height.
4. `report.md`, at most 4 pages: description and leg-layout reasoning, key-figure table with basis, main parts table (maker, model, mass, source grade), R01-R23 table (requirement, value, pass/fail/not assessable yet), cost to prototype (rough breakdown, every rate labelled), top 8 risks, assumptions list, TO VERIFY list, everything that failed or stays marginal.

Iterate the geometry and mass until every M requirement the calculator can check passes, or show plainly why the concept cannot pass. Be honest about weaknesses: your job is to find this concept's best honest version, not to sell it. Do not score it; the lead does that.

## Return message (under 400 words)
Files written; mass, worst leg load, joint torques, LC1/LC2 tipping and sliding factors, slope margin, output at 50/75/100 MPa, engine power, fuel per shift, cost; assumptions; TO VERIFY items; anything that failed; change requests.
