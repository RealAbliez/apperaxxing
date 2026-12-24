"""Package F: merges the five package bom.yaml files into BOM.csv, BOM.xlsx and bom_results.json.
Reads the package files at run time; nothing from them is typed in here. Package values are kept beside the adopted ones.
Rules that remove a duplicate or change a price carry a test on the package row. If a package edits that row so the test
no longer holds, the rule is skipped and listed under WARNINGS. Run: python build_bom.py   (add --accept to store the reviewed row list)
GBP, excluding VAT, price base December 2026."""
import csv, json, pathlib, re, sys, yaml
H = pathlib.Path(__file__).resolve().parent; P2 = H.parent; ROOT = P2.parent
PKG = {'A': 'A_legs_structure', 'B': 'B_actuators_power', 'C': 'C_mining_tool', 'D': 'D_cockpit_safety', 'E': 'E_controls_sensors'}
I = yaml.safe_load(open(H/'cost_inputs.yaml')); PAR = yaml.safe_load(open(ROOT/'00_master/params.yaml')); FX = I['fx']
warn, rows = [], []
num = lambda v: v if isinstance(v, (int, float)) else None
def field(d, k):
    v = d.get(k); return (num(v.get('value')), str(v.get('basis') or '')) if isinstance(v, dict) else (num(v), '')
for p, folder in PKG.items():
    d = yaml.safe_load(open(P2/folder/'bom.yaml')); d = d['items'] if isinstance(d, dict) else d
    for i in d:
        c, cb = field(i, 'unit_cost_gbp'); w, wb = field(i, 'lead_time_weeks')
        rows.append(dict(id=str(i['id']), package=p, assembly=i['assembly'], description=str(i['name']), maker=str(i.get('maker') or ''), model=str(i.get('model') or ''),
            make_or_buy=i['make_or_buy'], pkg_qty=i['qty'], qty=i['qty'], pkg_unit_mass=num(i['unit_mass_kg']), unit_mass_kg=num(i['unit_mass_kg']), pkg_unit_cost=c, unit_cost_gbp=c,
            basis_text=cb, lead=w, lead_basis=wb, supplier=str(i.get('supplier') or ''), status=str(i.get('status') or ''), note=''))
R = {r['id']: r for r in rows}
if len(R) != len(rows): warn.append('duplicate IDs in package files')
snap = H/'reviewed_rows.json'; now = {r['id']: [r['description'], r['pkg_qty'], r['pkg_unit_mass'], r['pkg_unit_cost']] for r in rows}
if '--accept' in sys.argv or not snap.exists(): json.dump(now, open(snap, 'w'), indent=0)
old = json.load(open(snap)); changed = [k for k in now if k not in old or old[k] != now[k]] + [k+' (gone)' for k in old if k not in now]

# ---------------------------------------------------------------- 1. duplicates between packages
FIXED = {'D-22': 'Left walkway'}      # wording that shows the package has removed the duplicate itself
fixed = []
def rule(i, test, act, note):
    r = R.get(i)
    if r is None: warn.append(f'{i}: row gone, rule skipped ({note})'); return
    if i in FIXED and re.search(FIXED[i], r['description'], re.I): fixed.append(f'{i}: duplicate already removed by the package'); return
    if not test(r): warn.append(f'{i}: package has changed the row, rule skipped ({note})'); return
    act(r); r['note'] = (r['note']+' ' if r['note'] else '')+note
has = lambda *w: (lambda r: all(re.search(x, r['description']+' '+r['status'], re.I) for x in w)); zero = lambda r: r.update(qty=0)
dup = []
def drop(i, test, note): n = len(warn); rule(i, test, zero, note); dup.append((i, note)) if len(warn) == n else None
if 'A-HF-03' in R:
    def half(r): r.update(qty=0.5); dup.append(('D-22', 'right-hand half removed, counted in A-HF-03'))
    rule('D-22', has('left and right'), half, 'Right-hand half removed: counted in A-HF-03.')
if 'B-TK-03' in R: drop('D-24', has('shut-off'), 'Duplicate of B-TK-03 (tank shut-off valves).')
if 'E-23' in R: drop('C-HI-02', has('load pin'), 'Duplicate of E-23 (hitch load pin).')
if 'B-LV-13' in R: drop('C-HV-03', has('port relief'), 'Duplicate of B-LV-13 (fixed arm reliefs).')
if 'B-SN-01' in R and re.search('pilot', R['B-SN-01']['description']):
    def less8(r): r.update(qty=r['pkg_qty']-8); dup.append(('E-06', '8 leg pilot-line transmitters removed, counted in B-SN-01'))
    rule('E-06', has('pilot lines'), less8, 'Eight leg pilot-line units removed: counted in B-SN-01.')

if 'E-26' in R and 'B-LV-16' in R: drop('B-LV-16', has('pressure switch'), 'Duplicate of E-26 (pilot-line pressure switches).')
if 'B-TS-01' in R: drop('B-TS-01', has('prototype cylinders'), 'Test item, not on the machine: cost carried by the project line cylinder_rig in cost_inputs.yaml.')
if 'B-TS-02' in R: drop('B-TS-02', has('life and switching'), 'Test item, not on the machine: cost carried by the project line cylinder_rig in cost_inputs.yaml.')
if 'B-TS-03' in R: drop('B-TS-03', has('one-leg rig'), 'Test item, not on the machine: cost carried by the project lines leg_rig and rig_leg in cost_inputs.yaml.')
unreviewed = [k for k in now if k not in old]
if unreviewed and '--accept' not in sys.argv: warn.append('rows F has not reviewed, may be duplicates or not machine parts: '+', '.join(unreviewed))

# ---------------------------------------------------------------- 2. one fabrication cost method for every S690 weldment (packages used GBP 12 to 20 per kg)
F, RT = I['fabrication'], I['workshop_rates_gbp_per_h']; fab = []
def fabcost(kg, c):
    k = F['classes'][c]; t = kg/1000; o = dict(material=kg*F['plate_gbp_per_kg']*F['buy_to_finished'], fabrication_h=t*k['fab_h_t'], machining_h=t*k['mach_h_t'], ndt_h=t*k['ndt_h_t'])
    o['consumables'] = kg*F['consumables_gbp_per_kg']; s = o['material']+o['consumables']+o['fabrication_h']*RT['coded_fabrication']+o['machining_h']*RT['large_machining']+o['ndt_h']*RT['weld_testing']
    o['margin'] = s*F['supplier_margin']; o['total'] = s+o['margin']; return o
for i, c in F['items'].items():
    r = R.get(i)
    if r is None or not r['unit_mass_kg']: warn.append(f'{i}: weldment row gone or has no mass'); continue
    o = fabcost(r['unit_mass_kg'], c); fab.append(dict(id=i, cls=c, qty=r['qty'], unit_mass_kg=r['unit_mass_kg'], pkg_unit_cost=r['pkg_unit_cost'], **{k: round(v, 1) for k, v in o.items()}))
    r.update(unit_cost_gbp=round(o['total'], -1), basis_text=f"estimate by hours: {o['fabrication_h']:.0f} h fabrication, {o['machining_h']:.0f} h machining, {o['ndt_h']:.0f} h weld testing, plus plate", kind='estimate by hours and weight')

# ---------------------------------------------------------------- 3. prices F fills in or replaces
for i, v in I['price_overrides'].items():
    r = R.get(i)
    if r is None: warn.append(f'{i}: price override has no row'); continue
    c = v['gbp'] if 'gbp' in v else v['amount']/FX[v['currency']]
    if r['pkg_unit_cost'] is None or v.get('replace'): r.update(unit_cost_gbp=round(c, -1), basis_text=v['basis'], kind=v['kind'])
    if v.get('lead') and r['lead'] is None: r.update(lead=v['lead'], lead_basis='F estimate')
# ---------------------------------------------------------------- 4. gaps F adds
for g in I['gaps']:
    if 'copy' in g:
        q = R.get(g['copy'])
        if q is None: warn.append(f"{g['id']}: spare of {g['copy']} skipped, row gone"); continue
        rows.append(dict(q, id=g['id'], package='F', assembly='spares', description=f"{g['name']} ({g['copy']})", qty=g['qty'], pkg_qty=None, pkg_unit_cost=None, note='Second long-lead part or spare.', scope='spares', line=None)); continue
    if g.get('unless') and re.search(g['unless'], ' '.join(r['description'] for r in rows), re.I): warn.append(f"{g['id']}: a package now seems to list this item ({g['name'][:40]}); check for a duplicate")
    rows.append(dict(id=g['id'], package='F', assembly=g['assembly'], description=g['name'], maker=g.get('maker', 'to be selected'), model=g.get('model', 'to be selected'), make_or_buy=g.get('mob', 'buy'),
        pkg_qty=None, qty=g['qty'], pkg_unit_mass=None, unit_mass_kg=g['kg'], pkg_unit_cost=None, unit_cost_gbp=g['gbp'], basis_text='estimate: '+g['basis'], kind='estimate by class', lead=g['lead'], lead_basis='F estimate',
        supplier=g.get('supplier', 'UK supplier, to be tendered'), status=g.get('status', 'gap found by F; owner to confirm'), note='Gap found by F.', scope=g['scope'], line=g.get('line')))

# ---------------------------------------------------------------- 5. scope and mass-budget line of every row
OFF = {'service': 'service kit', 'Trial zone': 'trial zone'}
def line(r):
    i, a = r['id'], r['assembly']
    if a == 'LG': return 'eight legs'
    if i.startswith('A-HF'): return 'hip frame'
    if i == 'A-TS-01': return 'torso frame'
    if a == 'TS': return 'slew set'
    if a == 'AB': return 'rake arm'
    if a == 'AC': return 'cutter' if i.startswith('C-CU') else 'hitch' if i.startswith('C-HI') else 'boom and stick'
    if a == 'PW': return 'power and fluid'
    if a == 'CS': return 'electrics and controls'
    if i in ('D-22', 'D-23', 'D-24', 'D-25'): return 'access, guards, water'
    return 'cab'
for r in rows:
    r.setdefault('scope', OFF.get(r['assembly'], 'machine'))
    if r['id'] == 'C-CU-02': r['scope'] = 'spares'; r['note'] = 'Fitted picks come with the cutter; this row is the first spare set.'
    r['line'] = r.get('line') or (line(r) if r['scope'] == 'machine' else '-')
    if r['qty'] == 0: r.update(kind='counted in another row', basis_text=r['note'], unit_cost_gbp=r['unit_cost_gbp'] or 0)
    r['supplier'] = r['supplier'] if r['supplier'] not in ('', 'None', 'unknown', '-') else 'not selected, TO VERIFY'
    b = r['basis_text']; r.setdefault('kind', 'estimate by weight' if '/kg' in b else 'estimate by class' if r['unit_cost_gbp'] is not None else 'MISSING')
    r['total_mass_kg'] = round((r['unit_mass_kg'] or 0)*r['qty'], 1); r['total_cost_gbp'] = round((r['unit_cost_gbp'] or 0)*r['qty'], 0)
    r['make_or_model'] = 'custom: '+(r['model'] or r['maker']) if r['make_or_buy'] != 'buy' else f"{r['maker']} {r['model']}".strip()
    r['custom_or_bought'] = 'bought' if r['make_or_buy'] == 'buy' else 'custom'
    unclear = re.search('TO VERIFY|to be selected|to be tendered|to be chosen|not selected|not found|unknown|open|various|None', ' '.join([r['maker'], r['model'], r['status'], r['supplier']]))
    r['to_verify'] = 'price' + (', specification or maker' if unclear else '') + (', mass' if r['unit_mass_kg'] is None and r['scope'] == 'machine' and r['qty'] else '')
    if r['kind'] == 'published price' and not unclear: r['to_verify'] = 'order code'

# ---------------------------------------------------------------- 6. mass against the budget in params.yaml
KEY = [('leg ', 'eight legs'), ('cutting tool', 'cutter'), ('tool adapter', 'hitch'), ('stick ', 'boom and stick'), ('boom ', 'boom and stick'), ('brace', 'rake arm'), ('torso', 'torso frame'), ('cab', 'cab'), ('slew', 'slew set'),
       ('hip frame', 'hip frame'), ('electrics', 'electrics and controls'), ('access', 'access, guards, water')]
bud = {}
for m in PAR['machine']['masses']:
    k = next((l for s, l in KEY if m['name'].startswith(s)), 'power and fluid'); bud[k] = bud.get(k, 0)+m['kg']
act = {k: sum(r['total_mass_kg'] for r in rows if r['scope'] == 'machine' and r['line'] == k) for k in bud}
stray = {r['line'] for r in rows if r['scope'] == 'machine'}-set(bud); assert not stray, stray
# ---------------------------------------------------------------- 7. output
COL = ['id', 'package', 'scope', 'assembly', 'line', 'description', 'make_or_model', 'custom_or_bought', 'qty', 'unit_mass_kg', 'total_mass_kg', 'unit_cost_gbp', 'total_cost_gbp', 'kind', 'basis_text', 'supplier', 'lead', 'lead_basis', 'to_verify', 'status', 'note', 'pkg_qty', 'pkg_unit_cost']
HEAD = ['ID', 'Package', 'Scope', 'Assembly', 'Mass-budget line', 'Description', 'Manufacturer and model, or custom', 'Custom or bought', 'Quantity', 'Unit mass kg', 'Total mass kg', 'Unit cost GBP', 'Total cost GBP', 'Price basis', 'Basis detail', 'Supplier', 'Lead time weeks', 'Lead-time basis', 'TO VERIFY', 'Status', 'F note', 'Package quantity', 'Package unit cost GBP']
with open(H/'BOM.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(HEAD); [w.writerow([r.get(c) for c in COL]) for r in rows]
S = lambda k, v, f='total_cost_gbp', c='scope': sum(r[f] for r in rows if r[c] == v)
cost = {s: S(None, s) for s in dict.fromkeys(r['scope'] for r in rows)}
leg = {r['id']: r for r in rows if r['line'] == 'eight legs'}
oneleg = sum(r['total_cost_gbp'] for r in leg.values())/8 + sum(r['unit_cost_gbp'] for r in rows if r['id'] in ('B-LV-01', 'B-LV-11', 'B-CV-02', 'E-16'))
leads = {k: max((r['lead'] or 0 for r in rows if re.match(p, r['id'])), default=0) for k, p in dict(cylinders='B-CY', leg_weldments='A-LG-0', frame='A-HF-01', torso='A-TS-01', valves='B-(LV|CV)', engine='B-EN', slew_ring='A-TS-02', cutter='C-CU-01', cab_frame='D-0[1-5]', control='E-').items()}
def group(p, f=lambda r: True): return sum(r['total_cost_gbp'] for r in rows if r['package'] == p and r['scope'] == 'machine' and f(r))
fabt = {k: sum(x[k]*x['qty'] for x in fab) for k in ('material', 'fabrication_h', 'machining_h', 'ndt_h', 'consumables', 'margin', 'total')}; fabt['mass'] = sum(x['unit_mass_kg']*x['qty'] for x in fab); fabt['pkg'] = sum((x['pkg_unit_cost'] or 0)*x['qty'] for x in fab)
out = dict(cost_by_scope=cost, machine_by_package={p: group(p) for p in 'ABCDEF'}, mass_budget=bud, mass_bom=act, base_mass=sum(bud.values()), bom_mass=sum(act.values()), one_leg_cost=oneleg, lead_weeks=leads, fabrication=fabt,
    cylinders=sum(r['total_cost_gbp'] for r in rows if re.match(r'(B|C)-CY', r['id'])), valves=sum(r['total_cost_gbp'] for r in rows if re.match(r'B-(LV|CV)', r['id'])), cutter=R['C-CU-01']['total_cost_gbp'], controls=group('E'), rows=len(rows), changed=changed, warnings=warn, duplicates=dup, fixed_by_package=fixed, open_makers=[r['id'] for r in rows if r['scope'] == 'machine' and r['qty'] and r['make_or_buy'] == 'buy' and re.search('to be selected|various|not selected|TO VERIFY|unknown|supplier|stockist|^-|^$', r['maker']) and r['id'] not in ('F-03', 'F-05')],
    package_raw={p: sum((r['pkg_unit_cost'] or 0)*r['pkg_qty'] for r in rows if r['package'] == p) for p in PKG}, kinds={k: [sum(1 for r in rows if r['kind'] == k), sum(r['total_cost_gbp'] for r in rows if r['kind'] == k)] for k in dict.fromkeys(r['kind'] for r in rows)}, no_mass=[r['id'] for r in rows if r['unit_mass_kg'] is None and r['scope'] == 'machine' and r['qty']], quotations=sum(r['kind'] == 'quotation' for r in rows))
# checks: second total from the written csv; every row has a basis, a cost, a supplier and a lead time
C = list(csv.DictReader(open(H/'BOM.csv'))); t2 = sum(float(x['Quantity'])*float(x['Unit cost GBP'] or 0) for x in C); t1 = sum(cost.values()); bad = [x['ID'] for x in C if x['Price basis'] in ('', 'MISSING') or x['Unit cost GBP'] == '' or not x['Basis detail']]
nolead = [x['ID'] for x in C if x['Lead time weeks'] == '']; nosup = [x['ID'] for x in C if not x['Supplier']]
out['checks'] = dict(total_rows=t1, total_from_csv=t2, equal=abs(t1-t2) < 5*len(C)**.5+1, rows_without_price_basis=bad, rows_without_lead=nolead, rows_without_supplier=nosup)
json.dump(out, open(H/'bom_results.json', 'w'), indent=1)

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L
wb = Workbook(); ws = wb.active; ws.title = 'BOM'; ws.append(HEAD); n = len(rows)+1
ci = {c: L(COL.index(c)+1) for c in COL}
for k, r in enumerate(rows, 2):
    v = [r.get(c) for c in COL]; v[COL.index('total_mass_kg')] = f"={ci['qty']}{k}*N({ci['unit_mass_kg']}{k})"; v[COL.index('total_cost_gbp')] = f"={ci['qty']}{k}*{ci['unit_cost_gbp']}{k}"; ws.append(v)
def style(s, widths):
    for c in s[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F3A5F'); c.alignment = Alignment(wrap_text=True, vertical='top')
    for i, wd in enumerate(widths, 1): s.column_dimensions[L(i)].width = wd
    s.freeze_panes = 'A2'
style(ws, [11, 8, 12, 10, 20, 52, 40, 10, 9, 10, 11, 11, 12, 18, 40, 28, 9, 22, 22, 40, 36, 9, 12]); ws.auto_filter.ref = f'A1:{L(len(COL))}{n}'
for row in ws.iter_rows(min_row=2):
    for c in row: c.alignment = Alignment(wrap_text=True, vertical='top')
    for q in ('unit_cost_gbp', 'total_cost_gbp', 'pkg_unit_cost'): row[COL.index(q)].number_format = '#,##0'
    for q in ('unit_mass_kg', 'total_mass_kg'): row[COL.index(q)].number_format = '#,##0.0'
s = wb.create_sheet('Mass check'); s.append(['Budget line', 'params.yaml base kg', 'BOM kg', 'Difference kg'])
for k, b in bud.items(): i = s.max_row+1; s.append([k, b, f"=SUMIFS(BOM!{ci['total_mass_kg']}:{ci['total_mass_kg']},BOM!{ci['scope']}:{ci['scope']},\"machine\",BOM!{ci['line']}:{ci['line']},A{i})", f'=C{i}-B{i}'])
i = s.max_row; s.append(['Total', f'=SUM(B2:B{i})', f'=SUM(C2:C{i})', f'=C{i+1}-B{i+1}']); style(s, [28, 20, 14, 16])
for row in s.iter_rows(min_row=2, min_col=2): 
    for c in row: c.number_format = '#,##0'
s = wb.create_sheet('Cost summary'); s.append(['Scope', 'Cost GBP excl. VAT, Dec 2026'])
for k in cost: i = s.max_row+1; s.append([k, f"=SUMIFS(BOM!{ci['total_cost_gbp']}:{ci['total_cost_gbp']},BOM!{ci['scope']}:{ci['scope']},A{i})"])
s.append(['Total', f'=SUM(B2:B{s.max_row})']); style(s, [28, 30])
for row in s.iter_rows(min_row=2, min_col=2): row[0].number_format = '#,##0'
s = wb.create_sheet('Fabrication'); K = list(fab[0]); s.append([k.replace('_', ' ') for k in K]); [s.append([x[k] for k in K]) for x in fab]; style(s, [12]*len(K))
s = wb.create_sheet('Duplicates and warnings'); s.append(['Type', 'Item', 'Note']); [s.append(['duplicate removed', a, b]) for a, b in dup]; [s.append(['warning', '', x]) for x in warn]; [s.append(['changed since F review', x, '']) for x in changed]; style(s, [24, 14, 100])
wb.save(H/'BOM.xlsx')
if __name__ == '__main__':
    print('rows', len(rows), '| by scope', {k: round(v) for k, v in cost.items()}); print('machine by package', {k: round(v) for k, v in out['machine_by_package'].items()}); print('package raw totals', out['package_raw'])
    print('fabrication', {k: round(v) for k, v in fabt.items()}, 'GBP/kg', round(fabt['total']/fabt['mass'], 1)); print('one leg', round(oneleg), 'leads', leads); print('kinds', out['kinds'])
    for k in bud: print(f'  {k:24s} budget {bud[k]:7.0f}  BOM {act[k]:8.0f}  diff {act[k]-bud[k]:+7.0f}')
    print('mass', out['base_mass'], round(out['bom_mass'])); print('checks', out['checks']); print('no mass', out['no_mass']); print('duplicates', dup, 'fixed by packages', fixed); print('WARNINGS', *warn, sep='\n  '); print('changed since review', changed)
