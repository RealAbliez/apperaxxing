"""One slow turn, a beat, then four easy ones: five stations, so the dimpled petal comes home. The star follows the exact Geneva law
and each click leaf bends just as far as the lobe passing over its pad pushes it (the same sums as optimize.py)."""
import sys
from pathlib import Path
from fidgetkit import *
sys.path.insert(0, str(Path(__file__).parent))
from geneva import sizes, star_angle, star_outline, radial
from optimize import lifts, OUT, SPAN

SECONDS = 8
N, C, LEAF_T, DEPTH, HALF = 5, 29.0, 1.2, 1.0, 7.0      # base.part
S = sizes(N, C); PITCH = 360 / N; LEVER, DISH_Z = S["lock"] + 6.2 - 1.6 - 7.5, 3.12 + 14.0 - 2.2
PSI, LIFT, LEAF_L, _, _ = lifts(radial(star_outline(N, C), OUT), N, C, LEAF_T, DEPTH, HALF, steps=721)
TIP_DEG = PITCH - 90 - math.degrees(HALF / S["b"])       # where the right leaf ends


def glide(t, t0, t1, turns, ramp):
    """Turns made by time t at a steady speed, with a soft start and stop."""
    u = min(max(t - t0, 0), t1 - t0); T = t1 - t0; v = turns / (T - ramp); s = lambda x: x ** 3 * (1 - x / 2)       # smoothstep, integrated
    return v * ramp * s(min(u / ramp, 1)) + v * max(0, min(u, T - ramp) - ramp) + v * ramp * (0.5 - s(1 - max(0, u - (T - ramp)) / ramp) if u > T - ramp else 0)


def turns(t): return glide(t, 0.1, 2.1, 1, 0.45) + glide(t, 2.45, 7.85, 4, 0.45)


def star_deg(k):
    """Star angle after k crank turns that began with the pin pointing away from it."""
    i = math.floor(k); return -PITCH * i - math.degrees(star_angle(math.radians(360 * (k - i) - 180), N, C)[0]) - PITCH / 2


def joints(t):
    k = turns(t); return {"crank_turn": 180 + 360 * k, "star_turn": star_deg(k)}


def fingers(t):
    a = math.radians(180 + 360 * turns(t)); return [{"name": "thumb", "tip": [LEVER * math.sin(a), -C - LEVER * math.cos(a), DISH_Z], "dir": [-0.22, 0.72, -0.72], "r": 7.5}]


def deform(body, v, t):
    if body != "base": return None
    psi = math.radians(star_deg(turns(t)) % PITCH); r = np.hypot(v[:, 0], v[:, 1]); ang = np.degrees(np.arctan2(v[:, 1], np.abs(v[:, 0])))
    s = np.clip(1 - (ang - TIP_DEG) / math.degrees(SPAN), 0, 1) * LEAF_L; bend = s * s * (3 * LEAF_L - s) / (2 * LEAF_L ** 3)
    on = (r > S["b"] - DEPTH * 1.45) & (r < S["b"] + 0.35 + LEAF_T + 0.05) & (ang > TIP_DEG - 1) & (ang < TIP_DEG + math.degrees(SPAN)) & (np.abs(ang - PITCH + 90) < 60)
    on &= (r > S["b"] + 0.3) | (ang < PITCH - 90 + math.degrees(HALF / S["b"]) + 0.5)
    if not on.any(): return None
    push = np.where(v[:, 0] > 0, np.interp(psi, PSI, LIFT[1]), np.interp(psi, PSI, LIFT[0])) * bend * on
    out = v.copy(); out[:, :2] *= (1 + push / np.maximum(r, 1))[:, None]; return out
