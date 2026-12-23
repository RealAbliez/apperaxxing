"""Wood of the smaller trees, standing where tools/flora/trees.py put their crowns.   /opt/kingdom/venv/bin/python blender/flora/small_trees.py"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gate_tree as gt
from gate_tree import ROOT, kit, np, skeleton

if __name__ == '__main__':
    t0 = time.time(); kit.reset(); near, far = [], kit.Part('FLO_FarTrunks', seed=3)
    for i, p in enumerate(json.load(open(f'{ROOT}/.build/flora/places.json'))):
        k = skeleton.tree(p['seed'], p['h'], p['style'])
        if p['far']:
            q = gt.bl(k['axis'][::4] + p['at']); far.tube(q, np.linspace(.055, .025, len(q)) * p['h'], 'bark', seg=6)
            for P, R in k['limbs'][-4:]: far.tube(gt.bl(np.asarray(P) + p['at']), np.asarray(R) * 1.1, 'bark', seg=5)
            continue
        skeleton.woodwork(k, strands=k['strands'], turns=.7, seed=p['seed'], wide=k['wide'], thick=k['thick'], roots=k['roots'], reach=(p['h'] * .10, p['h'] * .24), r0=.028 * p['h'] + .04); k.update(voxel=max(.035, p['h'] / 180), tris=int(2600 + 220 * p['h']), ground=0, collide=[((0, 0, 0), -.3, .05 * p['h'] + .1, 3.0)])
        gt.build(k, f'FLO_Tree_{p["style"].capitalize()}_{i}', np.array(p['at']), k['voxel'], k['tris'], seed=i, hollow=False, fresh=False)
    kit.finish(dist=4, smooth=62); kit.save('blender/flora/small_trees.blend'); kit.export('flora/trees_small.glb'); kit.reset(); far.build(); kit.finish(dist=4, smooth=62); kit.export('flora/trees_far.glb'); print(f'[tree] all in {time.time() - t0:.1f}s')
