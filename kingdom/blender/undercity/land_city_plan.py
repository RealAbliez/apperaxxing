"""The house variants of the town: what they are, before anything is built."""
import land_kit as lk
W, P_, R_, B_ = 'wood_plank', 'plaster_grime', 'metal_rust', 'brick_soot'; SH, MR = 'shingle_scrap', 'metal_rust'
VAR = [dict(seed=11, w=4.8, d=4.6, floors=1, roof='gable', axis='x', roofmat=(SH, '#6A5650'), wall=(W, '#6A5142'), extras=('leanto',)),
       dict(seed=12, w=6.4, d=5.0, floors=1, roof='shed', roofmat=(MR, '#9A5A36'), wall=(P_, '#A08F78'), extras=('pipe',)),
       dict(seed=13, w=4.6, d=4.8, floors=2, roof='gable', axis='y', roofmat=(SH, '#4F5A60'), wall=(P_, '#8A7A72')),
       dict(seed=14, w=5.8, d=5.0, floors=2, roof='gable', axis='x', roofmat=(MR, '#7A6458'), wall=(W, '#7A5C44'), extras=('stairs',)),
       dict(seed=15, w=5.0, d=5.0, floors=2, roof='barrel', roofmat=(MR, '#5F7A72'), wall=(R_, '#8C5434'), extras=('pipe',)),
       dict(seed=16, w=5.2, d=4.8, floors=3, roof='gable', axis='y', roofmat=(SH, '#7C6048'), wall=(W, '#5B4B48'), extras=('stairs',)),
       dict(seed=17, w=4.4, d=4.6, floors=3, roof='shed', roofmat=(SH, '#5C4A5C'), wall=(P_, '#7F8478'), stone=True, extras=('pipe',)),
       dict(seed=18, w=6.2, d=5.2, floors=3, roof='gable', axis='x', roofmat=(SH, '#4F5A60'), wall=(B_, '#7A5A50'), rise=3.4),
       dict(seed=19, w=4.6, d=4.6, floors=3, roof='cone', roofmat=(SH, '#6A5650'), wall=(P_, '#A08F78'), stone=True, rise=2.6),
       dict(seed=20, w=4.8, d=4.8, floors=4, roof='gable', axis='y', roofmat=(MR, '#9A5A36'), wall=(W, '#6A5142'), out=0.5, extras=('pipe',)),
       dict(seed=21, w=5.2, d=5.0, floors=4, roof='flat', wall=(R_, '#6E5048'), extras=('stairs',)),
       dict(seed=22, w=5.0, d=5.0, floors=5, roof='gable', axis='x', roofmat=(SH, '#5C4A5C'), wall=(P_, '#8A7A72'), stone=True, rise=3.2, out=0.45),
       dict(seed=23, w=5.6, d=4.6, floors=1, roof='barrel', roofmat=(MR, '#7A6458'), wall=(W, '#5B4B48')),
       dict(seed=24, w=5.0, d=5.0, floors=2, roof='flat', wall=(P_, '#A08F78'), extras=('leanto',))]
PLAN = [lk.plan_house(**v) for v in VAR]

# ---- second set: what makes a town of houses instead of a field of boxes. The first 14 stay as they are (main street and alley use them).
FIRST = len(VAR)
SL, VS, RU, MO = (SH, '#5F6B70'), (SH, '#5C4A5C'), (MR, '#9A5A36'), (MR, '#5F7A72')
def one(tag, **v): VAR.append(dict(v, tag=tag)); PLAN.append(lk.plan_house(**v))
def many(tag, w, d, floors, wings, **more):
    """wings = [(plan arguments, x, y, yaw)]. w x d = the ground they cover together, centred."""
    W_ = [(lk.plan_house(**a), x, y, yaw) for a, x, y, yaw in wings]; H = W_[0][0]; VAR.append(dict(w=w, d=d, floors=floors, tag=tag)); PLAN.append(dict(H, wings=W_, **more)); PLAN[-1]['main'] = W_[0][1:]

# rows: straight party walls, no eaves to the sides, every roof line different
for k, (w, d, fl, ax, roof, rm, wl, rise) in enumerate((
        (4.4, 6.0, 2, 'x', 'gable', SL, (P_, '#8A7A72'), 2.5), (3.8, 6.4, 3, 'x', 'gable', VS, (W, '#5B4B48'), 2.9), (5.0, 5.8, 2, 'x', 'gable', SL, (B_, '#7A5A50'), 2.2), (4.2, 6.6, 3, 'y', 'gable', SL, (P_, '#A08F78'), 2.6),
        (5.6, 6.2, 1, 'x', 'gable', RU, (W, '#6A5142'), 2.4), (4.0, 6.0, 4, 'x', 'gable', SL, (P_, '#7F8478'), 2.4), (4.8, 6.4, 2, 'y', 'gable', VS, (W, '#7A5C44'), 2.7), (4.4, 5.6, 2, 'x', 'shed', MO, (R_, '#6E5048'), 1.8))):
    one('row', seed=40 + k, w=w, d=d, floors=fl, roof=roof, axis=ax, roofmat=rm, wall=wl, rise=rise, lean=0.25, out=0.22, blind='lr', row=True, stone=k in (2, 5))

# medium: a third bigger than the first set
many('mid', 8.6, 8.2, 2, [(dict(seed=60, w=6.6, d=5.6, floors=2, roof='gable', axis='x', roofmat=SL, wall=(P_, '#8A7A72'), rise=2.9, lean=1), -0.9, 1.2, 0), (dict(seed=61, w=3.8, d=4.6, floors=1, roof='gable', axis='y', roofmat=RU, wall=(W, '#6A5142'), rise=1.7, lean=0.6), 2.2, -1.9, 0)])
one('mid', seed=62, w=6.8, d=6.4, floors=2, roof='gable', axis='x', roofmat=VS, wall=(W, '#5B4B48'), rise=3.3, lean=1.4, extras=('leanto',))
one('mid', seed=63, w=6.2, d=6.8, floors=3, roof='gable', axis='y', roofmat=SL, wall=(P_, '#A08F78'), rise=3.4, lean=1.6, stone=True)
many('mid', 7.0, 8.4, 3, [(dict(seed=64, w=5.4, d=5.6, floors=3, roof='gable', axis='y', roofmat=SL, wall=(B_, '#7A5A50'), rise=2.8, lean=1), -0.6, -1.2, 0), (dict(seed=65, w=6.6, d=3.4, floors=1, roof='shed', roofmat=RU, wall=(W, '#7A5C44'), rise=1.5, lean=0.4), 0.1, 2.4, 0)])

# big: inn, guild house, bath, tenement around a yard, tannery
def turret(p, H, lod):
    """A bell turret on the ridge of the guild house."""
    G = H['wings'][0][0]; z = G['z'] + G['rise']; q = lk.quadbox; q(p, lk.corners(0.85, 0.85, z - 1.2, z + 1.9, 0.78, 0.78, (1.6, H['wings'][0][2])), W, lk.tn(W, '#7A5C44'), 'bt'); o = (1.6, H['wings'][0][2], z + 1.8)
    p.lathe([(1.45, -0.12), (0.8, 1.1), (0.4, 2.4), (0.04, 4.2)], o, SH, seg=6 if lod else 8, bevel=0, tint=lk.tn(*VS))
    if not lod: [q(p, lk.corners(0.12, 0.12, z - 0.4, z + 1.85, o=(1.6 + i * 0.8, o[1] + j * 0.8)), 'wood_beam', lk.WOOD, 'bt') for i in (-1, 1) for j in (-1, 1)]
many('big', 12.4, 12.0, 3, [(dict(seed=70, w=11.6, d=5.8, floors=2, roof='gable', axis='x', roofmat=SL, wall=(P_, '#A08F78'), rise=3.4, lean=0.5, stone=True, lit=0.5), 0, 2.6, 0), (dict(seed=71, w=5.6, d=6.2, floors=2, roof='gable', axis='y', roofmat=SL, wall=(W, '#7A5C44'), rise=2.9, lean=0.5, lit=0.5), -2.8, -2.7, 0), (dict(seed=72, w=4.2, d=2.6, floors=1, roof='shed', roofmat=RU, wall=(W, '#6A5142'), rise=1.2, lean=0.2), 2.6, -1.4, 0)], dormers=((0, -2.0, 1), (0, 1.4, 1), (0, 3.6, -1)))
many('big', 13.4, 9.6, 3, [(dict(seed=73, w=12.6, d=7.4, floors=2, roof='gable', axis='x', roofmat=VS, wall=(B_, '#7A5A50'), rise=5.2, lean=0.4, stone=True, lit=0.5), 0, 0.7, 0), (dict(seed=74, w=4.4, d=4.0, floors=2, roof='gable', axis='y', roofmat=SL, wall=(P_, '#A08F78'), rise=2.6, lean=0.4, lit=0.6), 0, -2.8, 0)], dormers=((0, -4.2, -1), (0, 4.2, -1), (0, -3.0, 1), (0, 0.5, 1), (0, 4.0, 1)), extra=turret)
B = lk.plan_house(seed=75, w=8.0, d=8.0, floors=1, roof='flat', lean=0); [f.update(win=[]) for f in B['F']]; B['R'] = 5.2; B['make'] = lk.bath; B['annex'] = [(lk.plan_house(seed=76, w=4.8, d=3.6, floors=1, roof='gable', axis='y', roofmat=SL, wall=('stone_ruin', '#6A757A'), rise=2.2, lean=0.2, lit=0.9), 0, -5.6, 0), (lk.plan_house(seed=77, w=4.6, d=4.4, floors=1, roof='gable', axis='x', roofmat=RU, wall=(W, '#6A5142'), rise=1.9, lean=0.2), 4.6, 3.4, -36)]
VAR.append(dict(w=12.4, d=13.0, floors=2, tag='big')); PLAN.append(B)
many('big', 13.0, 12.6, 3, [(dict(seed=78, w=12.4, d=4.8, floors=3, roof='gable', axis='x', roofmat=SL, wall=(P_, '#8A7A72'), rise=2.5, lean=0.4), 0, 3.7, 0), (dict(seed=79, w=4.4, d=7.2, floors=3, roof='gable', axis='y', roofmat=VS, wall=(W, '#5B4B48'), rise=2.5, lean=0.4), -4.0, -2.4, 0), (dict(seed=80, w=4.4, d=6.0, floors=2, roof='gable', axis='y', roofmat=RU, wall=(P_, '#7F8478'), rise=2.2, lean=0.4), 4.0, -1.8, 0)], dormers=((0, -1.0, 1), (0, 3.0, 1)))
many('big', 14.0, 9.4, 2, [(dict(seed=81, w=13.2, d=7.0, floors=1, h0=4.2, roof='gable', axis='x', roofmat=(MR, '#7A6458'), wall=(W, '#6A5142'), rise=2.8, lean=0.3, lit=0.6), 0, 1.0, 0), (dict(seed=82, w=4.6, d=4.6, floors=2, roof='flat', wall=(R_, '#6E5048'), lean=0.3), -3.8, -1.9, 0), (dict(seed=83, w=5.6, d=2.6, floors=1, roof='shed', roofmat=RU, wall=(W, '#7A5C44'), rise=1.1, lean=0.2), 2.6, -2.8, 0)], dormers=((0, -4.4, 1), (0, -1.4, 1), (0, 1.6, 1), (0, 4.6, 1)))

# sheds that lean against the backs of houses
one('shed', seed=90, w=3.4, d=2.4, floors=1, h0=2.2, roof='shed', roofmat=RU, wall=(W, '#6A5142'), rise=1.0, lean=0.3)
one('shed', seed=91, w=2.6, d=3.0, floors=1, h0=2.1, roof='gable', axis='y', roofmat=SL, wall=(W, '#5B4B48'), rise=1.2, lean=0.8)
one('shed', seed=92, w=4.4, d=2.2, floors=1, h0=2.3, roof='shed', roofmat=(SH, '#6A5650'), wall=(R_, '#6E5048'), rise=1.1, lean=0.3)
TAGS = {t: [i for i, v in enumerate(VAR) if v.get('tag', 'old') == t] for t in ('old', 'row', 'mid', 'big', 'shed')}
