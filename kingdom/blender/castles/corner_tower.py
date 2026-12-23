"""The ivy tower at the south-west corner of the gate -> castles/corner_tower.glb. Placed relative to the hero anchor."""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/castles']
import towers as T, parts as P, kit, numpy as np, math
t0 = time.time(); kit.reset(); D = {t['id']: t for t in P.LAYOUT['heroCastle']['towers']}['ivy']; X, _, Z = D['pos']
p = kit.Part('CAS_TowerIvy', 11); c = kit.Part('CAS_TowerIvy_Cloth', 12); t = T.Tower(D['r'], D['h'], seed=21, detail=2, foot=-14.5)
# south-west: tall window, balcony with its door above
t.window(-40, 12.2, 2.3, 5.6, 'double', gold=True)
B = -38; zb = 24.0; m = t.m(B, zb, -.05, tilt=False); P.balcony(t.p, m, w=4.6, out=2.0, h=1.15, brackets=3); t.cut(B, zb, P.window(t.p, t.m(B, zb + .05, .22, tilt=False), 1.7, 4.2, 'double', sill=False, gold=True))
for s in (-1, 1): P.lantern_bracket(t.p, P.mul(t.m(B + s * 15.5, zb + 2.7, .02, tilt=False)), out=.8, s=.8, name=f'SKT_light_amber_{1 if s < 0 else 2:02d}', radius=7)
t.banner(8, 33.0, 2.6, 9.0, nx=8, nz=18, out=.75)
t.window(8, 14.5, 1.15, 3.6, 'lancet')
t.window(52, 25.5, 1.05, 3.2, 'lancet'); 
# courtyard side: door to the wall-walk, windows with light, a small oriel balcony
t.door(-149, 14.0, 1.35, 2.8); P.lantern_bracket(t.p, t.m(-128, 17.0, .02, tilt=False), out=.8, s=.75, name='SKT_light_amber_03', radius=6)
t.window(150, 19.0, 1.9, 4.6, 'double', gold=True); t.window(118, 8.6, 1.1, 3.4, 'lancet'); t.window(172, 9.0, 1.1, 3.4, 'lancet'); t.window(196, 25.5, 1.1, 3.2, 'lancet')
t.door(140, 0.0, 1.4, 2.9); P.lantern_bracket(t.p, t.m(122, 3.7, .02, tilt=False), out=.8, s=.75, name='SKT_light_amber_04', radius=6)
for az, z in ((-75, 6.5), (-88, 19.5), (-62, 30.5), (28, 20.5), (40, 9.5), (80, 31), (95, 16.5), (-115, 27), (-105, 9.5), (225, 20.5), (165, 30.5)): t.window(az, z, .46, 2.1, 'slot', detail=2 if az in (28, 40, 165) else 1)
P.relief(t.p, t.m(149, 13.3, .02, tilt=False), s=.92); t.p.socket('SKT_light_window_90', P.pt(t.m(149, 15.1, .02, tilt=False), (0, -1.3, 0)), (0, 0, 149), radius=3.0, intensity=.55); t.p.socket('SKT_ivy_stop_09', P.pt(t.m(149, 15.2), (0, 0, 0)), radius=2.6)
t.big = 60; t.zones = ((6.6, 22.5, (.85, .805, .885)),); t.shaft(bands=((5.95, 'broad'), (22.4, 'carved'), (29.4, 'gold')), calm=((30, 50, -14, 13), (90, 40, -14, 18)))
t.crown(broken=(4,), missing=(11,)); P.gargoyle(t.p, t.m(-12, t.h - 2.2, .0, tilt=False) @ kit.mat4((0, -(t.Rc - float(t.R(36))) - .2, 0)), .9); P.gargoyle(t.p, t.m(-95, t.h - 2.2, 0, tilt=False) @ kit.mat4((0, -(t.Rc - float(t.R(36))) - .2, 0)), .9)
t.roof('witch', D['roof'], bend=3.4, toward=(-1, -.2), dormers=((-28, .09, 1.9), (62, .10, 1.7), (160, .09, 1.8), (-112, .22, 1.4)), finial=1.15)
for i, (az, z, r) in enumerate(((-40, 15, 2.6), (B, 25.5, 4.2), (8, 28, 3.2), (8, 16, 1.8), (52, 27, 1.7), (140, 1.6, 2.0), (118, 10, 1.8), (150, 21, 2.3))): t.p.socket(f'SKT_ivy_stop_{i + 1:02d}', P.pt(t.m(az, z), (0, 0, 0)), radius=r)
for i, az in enumerate((24, 78)): t.p.socket(f'SKT_ivy_root_{i + 1:02d}', P.pt(t.m(az, -.3, .1), (0, 0, 0)))
t.collider('TowerIvy'); t.place(p, c, (X, -Z, 0), D['lean']); print('tris', p.tris if isinstance(p.tris, int) else p.tris(), time.time() - t0)
P.sunside(p, **P.NEAR); p.build(); c.build(); kit.finish(dist=5.0, ground=None); kit.save('blender/castles/corner_tower.blend'); kit.export('castles/corner_tower.glb'); print('total', round(time.time() - t0, 1))
