"""Colour and moss for rock, shared by every rock model of the islands."""
import numpy as np
from kit import noise
from mesh import smooth

def tint(depth, dip=(0.13, 0.0), scale=1.0, soil=True, dark=1.0, seed=5):
    """Layer colours that follow the beds, darker and cooler towards the tips, a band of soil under the grass. depth = height of the island in metres."""
    def f(P, N):
        z = P[:, 2]; d = np.clip(-z / depth, 0, 1)[:, None]; q = P / scale; bed = noise(np.c_[q[:, 0] * 0.012, q[:, 1] * 0.012, (q[:, 2] + dip[0] * q[:, 0] + dip[1] * q[:, 1]) * 0.16], seed)[:, None]; t = np.ones((len(P), 3))
        t *= 1 - 0.09 * smooth(0, 0.7, bed) * [0.2, 0.7, 1.5] - 0.09 * smooth(0, 0.7, -bed) * [1.2, 0.8, 0.2]; t *= 1 - d * np.array([0.20, 0.22, 0.10]) * dark
        if soil: k = (smooth(-3.2, -1.2, z) * (N[:, 2] < 0.75))[:, None]; t = t * (1 - k) + k * np.array([0.60, 0.50, 0.42])
        return t
    return f

def moss(low=-60, high=-8, amount=0.75, near=2.0):
    def f(P, N): z = P[:, 2]; return smooth(0.45, 0.85, N[:, 2]) * smooth(low, high, z) * amount * (0.6 + 0.5 * noise(P * 0.11, 9)) + 0.35 * smooth(-3.5 * near, -near, z) * (N[:, 2] > -0.3) * smooth(0, 0.6, noise(P * 0.13, 4))
    return f
