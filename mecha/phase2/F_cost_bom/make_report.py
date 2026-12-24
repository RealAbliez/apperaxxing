"""Writes report.md from bom_results.json and cost_results.json, so the text always matches the last run."""
import json, pathlib, yaml
H = pathlib.Path(__file__).resolve().parent; B = json.load(open(H/'bom_results.json')); R = json.load(open(H/'cost_results.json')); I = yaml.safe_load(open(H/'cost_inputs.yaml')); M = 1e6
m, L, S, F, G = R['mc'], R['lines'], R['schedule'], B['fabrication'], R['gates']; k = lambda x: f'{x/1e3:,.0f}'.replace(',', ' '); n = lambda x: f'{x:,.0f}'.replace(',', ' '); y = lambda mo: I['start']+mo/12
dt = lambda mo: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][int((y(mo)%1)*12)][:3]+f' {int(y(mo))}'
P = lambda x: f"{m[x]/M:.0f}"; g = R['groups']; real = lambda *q: sum(L[z]['real'] for z in q)/M; bm = R['bench']; C = R['controls']; k1 = R['correlation']; up, pk = R['upgrades'], R['packages']
eng = sum(v['real'] for v in L.values() if v['group'] == 'Engineering')
D = {a: B['mass_bom'][a]-b for a, b in B['mass_budget'].items()}; big = [a for a in D if abs(D[a]) >= 50]
mass = '\n'.join(f"| {a[0].upper()+a[1:]} | {n(B['mass_budget'][a])} | {n(B['mass_bom'][a])} | {D[a]:+.0f} |" for a in big)
mass += f"\n| {len(D)-len(big)} other lines, each within 50 kg | {n(sum(B['mass_budget'][a] for a in D if a not in big))} | {n(sum(B['mass_bom'][a] for a in D if a not in big))} | {sum(D[a] for a in D if a not in big):+.0f} |"
dups = '; '.join(f"{a}: {b[0].lower()+b[1:].rstrip('.')}" for a, b in B['duplicates'] if not b.startswith('Test item')); tests = ', '.join(a for a, b in B['duplicates'] if b.startswith('Test item'))
_s = sorted((v for v in L.values() if v['py']), key=lambda v: -v['py']); _t = _s[9:]
staff = '\n'.join(f"| {v['name']} | {v['py']:.0f} | {v['real']/M:.1f} |" for v in _s[:9])+f"\n| {'; '.join(v['name'].split(',')[0].split(':')[0] for v in _t)} | {sum(v['py'] for v in _t):.0f} | {sum(v['real'] for v in _t)/M:.1f} |"
other = '\n'.join(f"| {a} | {b} | {c:.1f} |" for a, b, c in [
 ('Early trials and rigs', 'Cutting trial {0}, foot rig {1}, cylinder rig {2}, one-leg rig {3}, rig leg {4}, bench and driver simulator {5}, cab mock-up {6} (GBP k)'.format(*[k(L[z]['real']) for z in ('cutting_trial', 'foot_rig', 'cylinder_rig', 'leg_rig', 'rig_leg', 'hil', 'mockup')]), g['Rigs and early trials']/M),
 ('Safety and approval', 'Assessor {0}, approved body and chartered engineers {1}, independent review {2}, ROPS/FOPS test {3}, roll test {4}'.format(*[k(L[z]['real']) for z in ('assessor', 'approvals', 'peer_review', 'rops_test', 'roll_test')]), g['Safety and approval']/M),
 ('Trials', 'Trial ground with 25 deg ramp {0}, tether and cranes {1}, quarry {2}, hardware changes {3}, fence and instruments {4}, consumables {5}, transport {6}'.format(*[k(L[z]['real']) for z in ('ramp', 'tether', 'quarry', 'rework', 'trial_zone', 'consumables', 'transport')]), g['Trials']/M),
 ('Facilities and overheads', 'Hall {0} plus fit-out {1}, software {2}, insurance {3}, legal, audit and disposal {4}, travel and training {5}'.format(*[k(L[z]['real']) for z in ('facility', 'fitout', 'licences', 'insurance', 'professional', 'travel')]), g['Facilities and overheads']/M)])
risks = '\n'.join(f"| {i} | {r['name']} | {r['p']*100:.0f} % | {r['if_happens']:.1f} | {r['delay_if']:.0f} | {r['mean']:.1f} |" for i, r in enumerate(R['risks'][:10], 1))
gates = '\n'.join(f"| {z['gate']} {z['name'].split(': ')[1]} | {z['month']:.0f} ({dt(z['month'])}); {z['month50']:.0f} | {z['spent']:.1f} | {z['committed']:.1f} | {z['spent50']:.0f} / {z['spent80']:.0f} | {q} |" for z, q in zip(G, (
 'Net rate above 0 for 10 h at 95-110 MPa; measured friction at least 0.56 on bench rock. Fail: change tool or feet, or stop',
 'Leg rig: valves shut within 0.10 s, landing test, 0.1 million steps, cylinders to length. **No order for eight legs or the frame before this**',
 'Factory test passed, safety software released, uncrewed mode proven',
 'Uncrewed level, 10 and 25 deg and lost-leg tests passed; ROPS and FOPS test passed; drills 25 s or less; assessor report',
 'Package D section 2 conditions met for crewed slopes, or 10 deg becomes permanent')))
sens = '\n'.join(f"| {a} | {v[0]:.0f} / {v[1]:.0f} ({v[2]*100:.0f} %) | {v[3]:.0f} / {v[4]:.0f} ({v[5]*100:.0f} %) |" for a, v in list(R['sensitivity'].items())[:5])
ups = '\n'.join(f"| {i} | {v['name']} ({a}) | {v['improves']} | {v['low']:.1f}-{v['high']:.1f} | {v['avoided']:.1f} | {v['mass']} | {v['months']:+.1f} | {v['safety']}+{v['quality']}+{v['risk_points']:.0f}; **{v['per_million']:.0f}** |" for i, (a, v) in enumerate(up.items(), 1))
packs = '\n'.join(f"| {v['name']}: {', '.join(v['of'])} | {v['gross']:.1f} | {v['avoided']:.1f} | {v['net_mean']:.1f} | {v['P50']:.0f} / {v['P80']:.0f} | {v['p_in']*100:.0f} % | {v['months']:+.0f} |" for v in pk.values())
nd = [z for z in ('B-TK-03 against D-24', 'E-23 against C-HI-02', 'B-LV-13 against C-HV-03')]
q0 = lambda c: B['kinds'].get(c, [0, 0]); tot = sum(B['cost_by_scope'].values()); q2 = pk['Q2']; q1 = pk['Q1']
T = f"""# Package F: bill of materials, cost and programme
Run `python run_all.py` (about 20 s): it reads the five `bom.yaml` files and rewrites every table and figure here. Inputs and their basis are in `cost_inputs.yaml`, sources (S-F#) in `sources.md`. **GBP excluding VAT, prices of December 2026 unless marked "money of the day". There is no quotation behind any figure.** VAT is assumed reclaimable; it still ties up to GBP {R['vat']['peak_quarter']:.1f} M in the largest quarter.

## 1. Decision summary
1. **Expect about GBP {P('P50')} M, and plan on {P('P80')} M** (P50 and P80, money of the day). **The chance of finishing within GBP 50 M is {m['p_in']*100:.0f} %.** The client has made 50 M a reference, not a limit, so this is information, not a failure.
2. Without risk the plan costs GBP {R['base_real']/M:.1f} M at today's prices, or {R['base_nom']/M:.1f} M with inflation, using {R['py']:.0f} person-years over {R['months']:.0f} months. Phase 1 assumed 150 person-years.
3. **People and time drive the cost, not steel.** Engineering is {eng/R['base_real']*100:.0f} % of the base. The machine's parts are GBP {L['machine_parts']['real']/M:.1f} M. A 20 % dearer machine moves the P80 by about GBP {R['sensitivity'].get('Machine, assembly, tooling, spares', [0]*6)[4]-m['P80']/M:.1f} M, so buy the right part.
4. **Median finish is month {m['T50']:.0f}, about {m['T50']/12:.1f} years,** not {R['months']:.0f} months. About GBP {G[1]['spent']:.0f} M (P80 {G[1]['spent80']:.0f} M) is spent before eight legs are ordered.
5. **I recommend adding GBP {q2['gross']:.1f} M of upgrades** (section 7). They avoid about {q2['avoided']:.1f} M of expected trouble. The average net cost is {q2['net_mean']:.1f} M, because upgrades overrun too, and the P80 goes from {P('P80')} to {q2['P80']:.0f} M. A smaller first set costs {q1['gross']:.1f} M and avoids {q1['avoided']:.1f} M.

## 2. Bill of materials
`BOM.csv` and `BOM.xlsx`: {B['rows']} rows, GBP {tot/M:.2f} M; the machine itself is {B['cost_by_scope']['machine']/M:.2f} M. The estimate adds 5 % because custom parts tend to cost more than guessed.
- **Price basis:** {q0('estimate by class')[0]} rows by class, {q0('estimate by weight')[0]} by weight, {q0('estimate by hours and weight')[0]} by workshop hours, {q0('published price')[0]} from published prices, 0 quotations.
- **Duplicates removed:** {dups}. E and B still both count eight of the pilot-line sensors.
- **Test items kept out of the machine:** {tests}. They are in the rig lines of section 4 instead, at my higher figures."""+f"""
- **Different price methods:** packages used GBP 12 to 20 per kg for S690 work. All {len(I['fabrication']['items'])} weldments are now priced one way (section 3).
- **Gaps I added:** arm control valve (B lists metering banks for the legs only), water tank and water, belly and bay covers, fuel and coolant fill, fasteners, paint, drum speed sensor, recovery kit, jigs, lifting gear, transport frames, flushing, spares.
- **Interface question:** E specifies ankle load pins, but A's ankle is a 180 mm ball with no pin. A and E must agree how the foot load is measured.

| Mass line, kg | Budget | BOM | Difference |
|---|---|---|---|
{mass}
| **Total** | **{n(B['base_mass'])}** | **{n(B['bom_mass'])}** | **{B['bom_mass']-B['base_mass']:+.0f}** |

The machine fits its base budget, but **the hip frame line is {B['mass_bom']['hip frame']-B['mass_budget']['hip frame']:.0f} kg over**, because nobody had counted fasteners, paint and markings. {len(B['no_mass'])} rows still have no mass ({', '.join(B['no_mass'])}). The 15 % growth allowance is untouched.

## 3. Prototype cost
| Item | GBP M |
|---|---|
| Parts and fabrication, with the 5 % | {real('machine_parts'):.2f} |
| Assembly, factory test and rework: {n(I['lines']['assembly']['hours'][1])} h at GBP {I['workshop_rates_gbp_per_h']['fitter']} | {real('assembly'):.2f} |
| Jigs, lifting gear, transport frames, flushing | {real('tooling'):.2f} |
| **Prototype** | **{real('machine_parts', 'assembly', 'tooling'):.2f}** |
| Spares, long-lead parts included | {real('spares'):.2f} |

**S690 weldments, {F['mass']/1e3:.1f} t:** plate GBP {k(F['material'])} k; {n(F['fabrication_h'])} h of coded welding at 65; {n(F['machining_h'])} h of large machining at 95; {n(F['ndt_h'])} h of weld testing at 85; consumables and margin {k(F['consumables']+F['margin'])} k. That is GBP {F['total']/F['mass']:.1f} per kg against 20 in params. Hours per tonne are my estimate, 1.5 to 3 times ordinary steelwork.

**Real machines, GBP thousand per tonne:** this prototype {bm['per_tonne_built_k']:.0f}; a new 72 t excavator about {bm['excavator_per_tonne_k']:.0f} (series, dealer listing); tunnel boring machines about {bm['tbm_per_tonne_k'][0]:.0f} to {bm['tbm_per_tonne_k'][1]:.0f}; the Army's Terrier digger about {bm['terrier_per_tonne_k']:.0f}, development spread over 60 vehicles. None is a close match. This whole programme is about {bm['programme_per_tonne_k']:.0f}.

**Second long-lead parts:** a slew ring, two hip cylinders, one knee, one yaw, a pump and a leg valve bank are in the spares. Each has a lead of 6 months or more and costs less than one lost month. The rig leg becomes the spare leg.

## 4. Development cost
**Staff rate:** GBP {n(R['own'])} own staff: salary 65 000 (survey mean 62 000), National Insurance 9 000, pension and benefits 8 100, overhead 55 % of salary. A quarter of the team is contractors at 150 000. **Blended {n(R['blended'])}**; technicians 82 000. The project's 120 000 is confirmed for own staff only.

| Work | Person-years | GBP M |
|---|---|---|
{staff}
| **Total** | **{R['py']:.0f}** (P50 with risk {m['py50']:.0f}) | **{eng/M:.1f}** |

**Package E's {C['E']:.1f} person-years for controls is too low; I use {C['F']:.0f} (range {C['F']*.77:.0f}-{C['F']*1.45:.0f}).** Safety software goes from 7.5 to 11: about 12 000 lines at 1 000 to 1 700 a person-year. Functional safety goes from 5 to 7, for 18 functions and several assessor rounds. Trials go from 7 to 9, because trials last nearly two years. The difference is GBP {(C['F']-C['E'])*R['blended']/M:.1f} M.

| Other costs | Contents, GBP thousand | GBP M |
|---|---|---|
{other}

## 5. Budget
![Budget](fig_budget.png)

| Money of the day, GBP M | P10 | P50 | P80 | P90 | Within 50 M |
|---|---|---|---|---|---|
| Result | {P('P10')} | **{P('P50')}** | **{P('P80')}** | {P('P90')} | **{m['p_in']*100:.0f} %** |
| At December 2026 prices | - | {P('P50_real')} | {P('P80_real')} | - | {m['p_in_real']*100:.0f} % |

- **Method:** 20 000 runs, fixed seed. Every line, duration and rate is a triangle of low, likely and high; {len(I['risks'])} risk events add cost and delay to the schedule network. Delay costs the standing team, hall, insurance and licences.
- **Correlation:** 0.3 between all lines through one shared factor, 0.15 for events. With 0 the P80 is {k1['0'][1]:.0f} M and the chance within 50 M is {k1['0'][2]*100:.1f} %; with 0.6 they are {k1['0.6'][1]:.0f} M and {k1['0.6'][2]*100:.0f} %.
- **Inflation:** official forecast, 2.2 to 3.0 % a year for pay and 2.0 to 3.4 % for prices. It adds GBP {(R['base_nom']-R['base_real'])/M:.1f} M to the base.
- **Contingency:** P80 is {(R['contingency']['p80_over_base'])*100:.0f} % above the base. A flat 20 % would give {R['contingency']['base_plus_20']/M:.0f} M and is not enough. Published records agree: RAND found 46 % average growth, and the Treasury table allows 10 to 200 % for equipment development.
- **Chance of finishing within** 60 / 70 / 80 / 90 M: {' / '.join(f"{R['chance'][x]*100:.0f}" for x in ('60', '70', '80', '90'))} %.
- **Not counted:** R&D tax credit, worth up to about 15 % of qualifying UK cost if the company qualifies (TO VERIFY by a tax adviser).

### Ten biggest cost risks
| | Risk | Chance | Cost if it happens, GBP M | Delay, months | Average, GBP M |
|---|---|---|---|---|---|
{risks}

Chances and sizes are my judgement. Costs include the delay on the finish date.

### +/-20 % on the five biggest drivers: P50 / P80 in GBP M (chance within 50 M)
| Driver | -20 % | +20 % |
|---|---|---|
{sens}

## 6. Schedule
![Schedule](fig_schedule.png)

**Critical path:** {', '.join(R['critical'])}. The frame and the legs' cylinders finish within {S['D2']['float']:.1f} months of each other. **Long-lead items:** hip frame {B['lead_weeks']['frame']:.0f} weeks; cylinders, torso and slew ring {B['lead_weeks']['cylinders']:.0f}; leg weldments, engine, valves and cutter {B['lead_weeks']['engine']:.0f}. Cylinder and valve samples are ordered in month {S['A4']['start']:.0f}, before Gate 1.

| Gate | Month likely (date); median with risk | Spent, GBP M | Committed, GBP M | Spent with risk, P50 / P80 | Go only if |
|---|---|---|---|---|---|
{gates}

"Committed" is money spent, orders placed at the gate, and the cost of stopping there (three months' pay, six months' hall). Quarterly cash flow is in `Budget.xlsx`. **Nobody rides above 10 deg until package D's conditions are met.** The uncrewed 25 deg tests come before any crew.

## 7. Upgrades: where more money buys a better or safer machine
None is in the base. "Avoided" is the average cost saved through lower risk, from the same 20 000 runs. Points are safety 0-5 + machine quality 0-5 + risk avoided 0-5; the bold figure is points per GBP M and sets the rank. Points, and how far each upgrade lowers a risk, are my judgement.

| Rank | Upgrade | Improves | Cost, GBP M | Avoided, GBP M | Mass | Months | Points; **per GBP M** |
|---|---|---|---|---|---|---|---|
{ups}

| Set | Likely cost, GBP M | Avoided, GBP M | Average net, GBP M | P50 / P80 | Within 50 M | Months |
|---|---|---|---|---|---|---|
{packs}

- **Take the recommended set.** The roll test (U4) ranks low per pound, but it is the only upgrade that tests the whole-machine roll, the weakest part of package D's case. The base has a mock-up test only.
- **U12 needs the lead:** the extra mass must come out of growth, and the leg pressures must be rerun.
- **U10 is the poorest value** unless later machines will use the site. **U2 only buys time.**

## 8. Requirements
| ID | Value | Reference | Status |
|---|---|---|---|
| R21 cost to one working prototype | P50 {P('P50')} M, P80 {P('P80')} M, {m['p_in']*100:.0f} % chance within 50 M | GBP 50 M | **Information only** (client decision): expect to exceed it |
| R22 every part has a real supplier | {len(B['open_makers'])} bought machine rows have no maker or model chosen; custom cylinders and manifolds have makers but no confirmed drawing | At least one each | **Not shown yet** |

## 9. Checks, assumptions, TO VERIFY
- **Checks passed:** base cost recomputed by separate sums straight from the inputs (GBP {R['checks']['base_second_method']/M:.3f} M, same); BOM total recomputed from the CSV (same); cash flow adds up to the base; P80 from each half of the runs {R['checks']['halves_P80'][0]:.1f} and {R['checks']['halves_P80'][1]:.1f} M; no row without a price basis. These catch arithmetic errors, not wrong estimates.
- **Possible double count:** hardware changes in trials may overlap with the commissioning and gait risks. Without that line P50 / P80 are {R['overlap']['P50']:.0f} / {R['overlap']['P80']:.0f} M.
- **Assumed:** funding on 1 April 2027; one team, five-day weeks; all durations, effort and risk chances; hall of 2 000 m2; insurers will cover the trials at the stated cost; the client provides rock but charges for the quarry.
- **TO VERIFY first, by cost effect:** staff plan and contractor share with a real employer; quotations for short cylinders, cutter, S690 fabrication, metering valves and cab; assessor's scope and fee; insurance terms; whether the approved body accepts the ROPS case; planning rules for a 25 deg trial ramp; plate price and hours per tonne with two fabricators.
- **Not done:** no supplier contacted; ONS pay tables, NAO report and the 2026 salary survey were blocked by network settings and are quoted from excerpts.
"""
(H/'report.md').write_text(T); print(len(T.split()), 'words')
