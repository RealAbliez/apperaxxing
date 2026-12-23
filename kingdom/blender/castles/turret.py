"""East gate turret, thin, leaning the other way -> castles/turret.glb"""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/castles']
import towers as T, parts as P, kit, numpy as np, math
t0 = time.time(); kit.reset(); D = {t['id']: t for t in P.LAYOUT['heroCastle']['towers']}['gateE']; X, _, Z = D['pos']
p = kit.Part('CAS_TurretGate', 41); c = kit.Part('CAS_TurretGate_Cloth', 42); t = T.Tower(D['r'], D['h'], seed=44, detail=2, foot=-3.5, zc=19.0, over=1.30)
t.window(-14, 8.4, 1.05, 3.8, 'lancet', gold=True); t.banner(-8, 18.6, 1.35, 5.0, nx=6, nz=14, out=.6); t.window(38, 14.6, .95, 2.9, 'lancet')
t.door(99, 14.0, 1.15, 2.6); P.lantern_bracket(t.p, t.m(128, 16.8, .02, tilt=False), out=.7, s=.7, name='SKT_light_amber_01', radius=7)
t.window(186, 7.6, 1.05, 3.6, 'lancet', gold=True); t.window(158, 15.6, 1.0, 3.0, 'lancet'); t.door(196, 0, 1.2, 2.6); P.lantern_bracket(t.p, t.m(168, 3.6, .02, tilt=False), out=.8, s=.8, name='SKT_light_amber_02', radius=6)
for az, z in ((22, 5.0), (62, 9.6), (120, 7.4), (212, 13.4), (-20, 14.4), (-50, 16)): t.window(az, z, .40, 1.8, 'slot', detail=2 if az in (22, 212) else 1)
t.big = 80; t.zones = ((5.4, 12.8, (.83, .785, .87)),); t.shaft(bands=((4.7, 'broad'), (12.9, 'gold'))); t.crown(n=11, missing=(3,), merl=1.5); t.roof('witch', D['roof'], bend=5, toward=(1, .3), dormers=((-22, .10, 1.35), (170, .10, 1.35)), finial=.95)
for i, (az, z, r) in enumerate(((-14, 10, 1.9), (-8, 16, 2.4), (99, 15.3, 1.8), (186, 9.4, 1.9), (196, 1.4, 1.8), (158, 17, 1.6))): t.p.socket(f'SKT_ivy_stop_{i + 1:02d}', P.pt(t.m(az, z), (0, 0, 0)), radius=r)
t.p.socket('SKT_ivy_root_01', P.pt(t.m(60, -.2, .1), (0, 0, 0))); t.collider('Turret'); t.place(p, c, (X, -Z, 0), -D['lean'], toward=(-1, .3)); P.sunside(p, **P.NEAR); p.build(); c.build(); kit.finish(); kit.save('blender/castles/turret.blend'); kit.export('castles/turret.glb'); print('total', round(time.time() - t0, 1))
