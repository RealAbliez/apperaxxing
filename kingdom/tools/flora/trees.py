"""Bakes the leaves of all trees.   /opt/kingdom/venv/bin/python tools/flora/trees.py"""
import time
import numpy as np
from cards import Group, LAYOUT, write
from canopy import crown
import skeleton

if __name__ == '__main__':
    t = time.time(); g = skeleton.gate(); C = crown(g['masses'], g['leaf'], g['density'], seed=4, warm_at=(skeleton.sdy(-5.6, .8, 8.4), 1.7, .5), tints=[(1.05, 1.02, .92), (1.03, 1, .95), (.95, 1.0, 1.02), (1.0, 1.0, .98), (1.04, .98, .92)])
    from cards import Cards
    W = Cards().extend(C, move=LAYOUT['tree']['pos']); write('flora/trees.bin', [Group('canopy', 'card', W, 0)]); print(f'{time.time() - t:.1f}s')
