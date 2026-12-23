"""What a review camera sees at picture positions (0..1920, 0..1080), in the raw models.   python tools/flora/eye.py s_hero "1500,810;1700,800" [pattern ..]"""
import math, sys
import numpy as np
from cards import LAYOUT
from world import World

def rays(cam, px):
    """Origin (hero space for the upper cameras is up to the caller) and directions through picture positions."""
    c = LAYOUT['cameras'][cam]; p = np.array(c['pos'], float); z = np.array(c['look'], float) - p; z /= np.linalg.norm(z); x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(x, z); t = math.tan(math.radians(c['fov'] / 2)); q = np.asarray(px, float)
    d = z + x * ((q[:, :1] / 960 - 1) * t * 16 / 9) + y * ((1 - q[:, 1:] / 540) * t); return p, d / np.linalg.norm(d, axis=1, keepdims=True)

if __name__ == '__main__':
    cam, px = sys.argv[1], np.array([[float(v) for v in q.split(',')] for q in sys.argv[2].split(';')]); low = cam in ('s_up', 's_alley'); W = World(sys.argv[3:] or (['undercity/alley*.glb'] if low else ['islands/h*.glb', 'islands/roots.glb', 'castles/*.glb'])); p, d = rays(cam, px); o = p - (0 if low else np.array(LAYOUT['anchors']['hero'], float)); t, f = W.cast(np.broadcast_to(o, d.shape), d)
    for q, a, b, i in zip(px, d, t, f): print(q.astype(int), 'nothing' if i < 0 else f'{b:6.1f} m  at {(o + a * b).round(2)}  normal {W.N[i].round(2)}  {W.mat[i]}  {W.obj[i]}')
