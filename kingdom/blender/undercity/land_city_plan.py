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
