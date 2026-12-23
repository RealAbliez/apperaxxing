# Brief for Phase 1 independent reviewers
You did not produce this work. Your job is to find what is wrong with it before a client and chartered engineers see it. The project: a crewed, legged mining mecha for a UK limestone quarry (one operator; walks rough ground; cuts faces up to 6 m above its feet in 50-100 MPa limestone; GBP 50 M for development, tests and one prototype). Four concepts were compared: C1 six legs/chain cutter, C2 six legs/hybrid/drum, C3 four legs/breaker, C4 eight legs/larger chain cutter. The lead leans to C4; treat that as a claim to attack, not a fact.

RULES the work had to follow
1. Real numbers in SI units; calculation or source for each key figure; every assumption labelled.
2. Real parts by maker and model. No invented part numbers, prices or specs. Unconfirmed items marked "TO VERIFY".
3. Only simulation results actually run.
4. One master parameter file; everything consistent with it.
5. If a requirement fails, change the design; don't loosen the requirement without asking the client.

Read: `mecha/00_master/params.yaml`, `mecha/phase1/REQUIREMENTS.md`, `SCORING.md`, `comparison.py`, `common/*.py`, `concepts/*/{concept.yaml,results.json,report.md,extra_calcs.py}`, `mecha/sources/SOURCES.md`.
Python: `. /tmp/claude-0/s/358939643665/scratchpad/venv/bin/activate`. Downloaded datasheet text: `/tmp/claude-0/s/358939643665/scratchpad/src/*.txt`. WebSearch works for all sites; direct fetch only for allowed hosts. If a host refuses, do not work around it.
The repository is read-only for you, except your own review file. Scratch files go in `/tmp/claude-0/s/358939643665/scratchpad/<review id>/`. Do not commit. `extra_calcs.py` scripts take 3-7 minutes: run only what you need, in the background, never several copies at once.

Write `mecha/phase1/reviews/<review id>.md` (at most 2 pages): a findings table with ID, severity (CRITICAL = changes a pass/fail or the ranking; MAJOR = wrong but does not; MINOR), what is wrong, evidence (your number against theirs), and required fix. Then list what you checked and found correct, and what you could not check. Say plainly when something is right; do not invent findings.
Return message under 350 words: findings by severity with numbers, and your verdict on whether the ranking stands.
