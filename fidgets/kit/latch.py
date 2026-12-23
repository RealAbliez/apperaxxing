"""Press-to-lock button: eight fins on a turning ring, pushed up by a spring against saw-tooth edges on the housing and the button. All angles in degrees, all edges share one slope."""
import math
N, STEP, HALF = 8, 22.5, 11.25


def sizes(V):
    k = math.radians(1) * 17 * math.tan(math.radians(V["slope"])); rise = k * STEP; D = V["lift"]; g = dict(k=k, rise=rise, D=D); g["press"] = D + rise + .4; g["post"] = V["spring_t"] + .4 + 2 + g["press"] + V["preload"]              # top of the middle post
    g["ring_top"] = g["post"] + V["spring_t"] - V["preload"] + 0.0; g["cam_top"] = g["ring_top"] + 2.4; g["fin"] = D + rise + .5; g["top"] = g["cam_top"] + g["fin"]; g["z0"] = g["top"] - D - rise; g["roof"] = g["top"] + .8 ; g["high"] = g["roof"] + 2; g["B"] = g["top"] - k * HALF; g["cap"] = g["high"] + g["press"] + .4
    return g


def state(B, turned, g):
    """Fin's leading corner (angle, height) for a button edge at height B, given how many half steps the ring has already turned."""
    k, z0 = g["k"], g["z0"]; q = turned * HALF; slot = turned % 4 == 0
    if turned % 2 == 0: return q, min(g["top"] if slot else z0 + g["rise"], B + k * HALF)
    return q, min(z0 + k * HALF, B + g["rise"])
