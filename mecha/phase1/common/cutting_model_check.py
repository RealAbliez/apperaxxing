"""Check the common cutting-rate model against published field rates (see sources/SOURCES.md S2-S5).
Model: ICR = k*P/SE_opt (Rostami 1994, k 0.45-0.55 for roadheaders, S5).
SE_opt = Fc/(s*d) with Goktan (1997) conical-pick force Fc = 4*pi*sig_t*d^2*sin^2(a)/cos(a), a = tip/2+friction,
and s/d = 3 (assumption A-CUT-3)."""
import math, yaml, pathlib
P = yaml.safe_load(open(pathlib.Path(__file__).resolve().parents[2]/'00_master/params.yaml'))
c = P['cutting_model']
def se_opt_kwh(ucs):
    a = math.radians(c['pick_tip_angle_deg']/2 + c['pick_friction_angle_deg'])
    st = ucs/c['ucs_to_tensile_ratio']
    return 4*math.pi*st*math.sin(a)**2/math.cos(a)/c['spacing_to_depth']/3.6
def limit_factor(ucs, ucs_tool_max):
    lo, fl = c['ucs_ratio_full'], c['ucs_ratio_floor_factor']; x = ucs/ucs_tool_max
    if x > 1: return 0.0          # outside maker's rating: no claim made
    return 1.0 if x <= lo else 1-(1-fl)*(x-lo)/(1-lo)
def icr(p_kw, ucs, ucs_tool_max=None):
    q = c['k_transfer']*p_kw/se_opt_kwh(ucs)
    return q if ucs_tool_max is None else q*limit_factor(ucs, ucs_tool_max)
FIELD = [ # tool, rated kW, UCS midpoint MPa, reported m3/h, note
 ('ER 1500 (class 120 kW), limestone', 120, 60, 30, 'drilling holes, S3'),
 ('ER 1500 X, Riyadh limestone trench', 75, 70, 7, '6-8 m3/h at 60-80 MPa, S3'),
 ('ER 1500 XL, Pyongtaek gneiss tunnel', 120, 65, 20, '50-80 MPa, local 120, S3'),
 ('ER 650, India', 80, 50, 15, 'S3'),
 ('ER 650, Bad Reichenhall dolomite', 80, 100, 2, 'S3'),
 ('AQ-4, Colorado limestone quarry', 120, 70, 100*0.907/P['rock']['density_t_m3']['value'], 'up to 100 US ton/h net, S4'),
]
if __name__ == '__main__':
    r=[]
    print(f"{'case':40}{'UCS':>5}{'model':>8}{'field':>8}{'field/model':>12}")
    for n,p,u,q,note in FIELD:
        m=icr(p,u); r.append(q/m); print(f'{n:40}{u:5}{m:8.1f}{q:8.1f}{q/m:12.2f}  {note}')
    g=math.exp(sum(map(math.log,r))/len(r)); print(f'geometric mean field/model {g:.2f}, range {min(r):.2f}-{max(r):.2f}')
    d=P["rock"]["density_t_m3"]["value"]
    for n,p,lim in (('KR 165 160 kW, 110 MPa',160,110),('EKT 220 220 kW, 140 MPa',220,140)):
        print(n, {u: f'{icr(p,u,lim)*d:.0f} t/h net' for u in (50,75,100)})
