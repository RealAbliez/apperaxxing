"""Where the stalks stand, and how tall."""
import math, numpy as np
def field(pitch, high):                                # sunflower spiral on an oval pod: place and height of every stalk
    out = []; k = 0
    while True:
        r = .56 * pitch * math.sqrt(k + .5) * 1.0; a = k * 2.39996; k += 1
        if r > 24.5: break
        x, y = r * math.cos(a) * 1.16, r * math.sin(a) * .9; out.append((x, y, high * (1 - .26 * (r / 24.5) ** 2)))
    return out
