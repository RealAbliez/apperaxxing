#!/usr/bin/env python3
"""Look at a painted panorama without the engine: look.py <layer> out.jpg [strip] [az,el,fov ...] (vertical fov, 16:9)."""
import os
import sys
import cv2
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
E_TOP, E_BOT, CAP = 56.0, -8.0, 44.0


def view(band, cap, az, el, fov, w=960, h=540):
    f = np.tan(np.deg2rad(fov / 2)); x = (np.arange(w) + .5) / w * 2 - 1; y = 1 - (np.arange(h) + .5) / h * 2
    X, Y = np.meshgrid(x * f * w / h, y * f); a, e = np.deg2rad(az), np.deg2rad(el)
    fwd = np.array([np.cos(e) * np.sin(a), np.sin(e), -np.cos(e) * np.cos(a)]); r = np.array([np.cos(a), 0, np.sin(a)]); u = np.cross(r, fwd)
    d = fwd + X[..., None] * r + Y[..., None] * u; d /= np.linalg.norm(d, axis=-1, keepdims=True)
    A = np.degrees(np.arctan2(d[..., 0], -d[..., 2])) % 360; E = np.degrees(np.arcsin(d[..., 1])); H, W = band.shape[:2]
    pad = np.concatenate([band[:, -2:], band, band[:, :2]], 1)
    out = cv2.remap(pad, (A / 360 * W + 1.5).astype('f4'), ((E_TOP - E) / (E_TOP - E_BOT) * H - .5).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if cap is not None:
        N = cap.shape[0]; z = 90 - E; hi = cv2.remap(cap, ((np.sin(np.deg2rad(A)) * z / CAP * .5 + .5) * N - .5).astype('f4'), ((-np.cos(np.deg2rad(A)) * z / CAP * .5 + .5) * N - .5).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        t = np.clip((E - 47) / 7, 0, 1)[..., None]; out = (out * (1 - t) + hi * t).astype(np.uint8)
    return out


if __name__ == '__main__':
    name, out, *views = sys.argv[1:]
    band = cv2.imread(f'{ROOT}/.build/atmosphere/{name}_band.png'); p = f'{ROOT}/.build/atmosphere/{name}_cap.png'; cap = cv2.imread(p) if os.path.exists(p) else None
    pics = []
    for v in views:
        if v == 'strip':
            s = np.roll(band, band.shape[1] // 2, 1); cv2.imwrite(out.replace('.jpg', '_strip.jpg'), cv2.resize(s, (1920, int(1920 * s.shape[0] / s.shape[1])), interpolation=cv2.INTER_AREA)); continue
        if v == 'cap': pics.append(cv2.resize(cap, (540, 540), interpolation=cv2.INTER_AREA)); continue
        az, el, fov = map(float, v.split(',')); pics.append(view(band, cap, az, el, fov))
    if pics:
        cols = 2 if len(pics) > 1 else 1; w = max(p.shape[1] for p in pics); rows = []
        pics = [np.pad(p, ((0, 0), (0, w - p.shape[1]), (0, 0))) for p in pics]
        if len(pics) % cols: pics.append(np.zeros_like(pics[0]))
        for i in range(0, len(pics), cols): rows.append(np.concatenate(pics[i:i + cols], 1))
        cv2.imwrite(out, np.concatenate(rows, 0), [cv2.IMWRITE_JPEG_QUALITY, 92])
