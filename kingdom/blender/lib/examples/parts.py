"""Working example: planks and beams along the grain, a bent pipe, a stone wall with relief, coping and merlons."""
import sys
sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/lib')
import numpy as np, kit
kit.reset(); p = kit.Part('LEE_ExampleParts', seed=5)
p.field(lambda u, v, d: np.stack([u + 2.8, 0.2 - d, v], 1), (0, 8), (0, 6), 'stone_ivory', relief=0.12)
for i in range(6): p.block((0.85, 0.9, 0.95), at=(3.4 + i * 1.35, 0.45, 6.25), mat='stone_ivory', bevel=0.07, jitter=0.03)
p.sweep([(-0.5, 0.0), (-0.5, 0.22), (-0.18, 0.30), (-0.12, 0.42)], [(2.6, 0.42, 5.75), (10.8, 0.42, 5.75)], 'stone_trim', bevel=0.03)
for i in range(7): p.plank((-6.5, -1 + i * 0.27, 0.0), (-6.3 + 0.04 * i, -1 + i * 0.27, 2.6), 0.24, 0.05, up=(1, 0, 0))
for y in (-1.2, 0.9): p.plank((-6.6, y, 0), (-6.4, y, 2.8), 0.24, 0.24, 'wood_beam', up=(1, 0, 0), bevel=0.025)
p.plank((-6.45, -1.5, 2.8), (-6.45, 1.2, 2.75), 0.26, 0.24, 'wood_beam', bevel=0.025, bow=-0.05)
p.tube(kit.smooth_path([(-5, -1.5, 0), (-5, -1.5, 1.6), (-4.4, -1.5, 2.2), (-3.6, -1.2, 2.2)], 6), 0.14, 'metal_dark', seg=12)
p.wobble(0.03, 4.0); p.build(); kit.finish(ground=0.0); kit.export('test/example_parts.glb')
