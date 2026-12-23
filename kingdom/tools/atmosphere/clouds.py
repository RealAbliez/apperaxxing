"""
Cumulus built the way a painter thinks of them: a few big round masses, each carrying smaller ones, crowded towards the crown.
A bank is a list of balls (x, y, radius, depth towards the viewer) in degrees. `render` turns it into smooth relief:
height, normals of the big form and of the small form, coverage and crevices. Lighting and colour come later.
"""
import numpy as np
import numba as nb
import cv2

# ball columns: x, y, r, z, level


def _kids(parents, rng, n, ratio, spread, up, sink, level, front=0.9):
    """Smaller balls sitting on the upper and outer side of each parent."""
    out = []
    for x, y, r, z, _ in parents:
        k = max(1, int(rng.poisson(n)))
        for _i in range(k):
            a = np.deg2rad(rng.normal(90, spread))
            d = r * rng.uniform(0.62, 0.98)
            q = r * ratio * rng.uniform(0.65, 1.35)
            lift = rng.uniform(-0.25, front) * r
            out.append((x + np.cos(a) * d, y + np.sin(a) * d * up, q, z + lift - q * sink, level))
    return out


def turret(rng, x, y0, height, width, lean=0.0, crown=1.0, detail=1.0):
    """One rising cumulus tower. crown > 1: a big bulging head, < 1: it tapers off."""
    big = []
    n = max(2, int(round(height / width * 2.2)))
    for i in range(n):
        f = (i + 0.35) / n
        w = width * (0.62 - 0.30 * f + 0.34 * (crown - 0.6) * np.exp(-((f - 0.8) / 0.25) ** 2))
        for _j in range(2 if f < 0.75 else 1):
            r = w * rng.uniform(0.72, 1.05)
            big.append((x + lean * f * height + rng.normal(0, width * 0.20 * (1 - 0.5 * f)), y0 + f * (height - r * 0.9), r, rng.uniform(-0.35, 0.35) * width, 1))
    mid = _kids(big, rng, 5.5 * detail, 0.46, 62, 0.95, 0.35, 2)
    small = _kids(mid, rng, 4.0 * detail, 0.46, 60, 0.95, 0.30, 3)
    return big + mid + small


def bank(rng, crest, y0, width=(3.0, 6.0), detail=1.0, step=0.62, crown=1.0, fill=True):
    """A long bank whose top follows crest = [(x, top height)...]. Neighbouring turrets overlap and differ."""
    xs = np.array([c[0] for c in crest], float); hs = np.array([c[1] for c in crest], float)
    out = []; x = xs[0]
    while x < xs[-1]:
        h = np.interp(x, xs, hs)
        w = np.clip(rng.uniform(*width) * (0.6 + 0.5 * h / hs.max()), 0.6, None)
        if h > 0.3:
            out += turret(rng, x, y0, max(0.4, h * rng.uniform(0.78, 1.10) - 0.0), min(w, h * 1.1 + 0.5), rng.normal(0, 0.10), crown * rng.uniform(0.8, 1.3), detail)
        x += w * step * rng.uniform(0.75, 1.25)
    if fill:  # a solid lower body, so no sky shows through between the towers
        x = xs[0]
        while x < xs[-1]:
            h = np.interp(x, xs, hs); r = max(0.5, h * 0.42)
            out.append((x + rng.normal(0, r * 0.2), y0 + r * 0.55, r, rng.uniform(-0.6, 0.1) * r, 1)); x += r * 0.7
    return out


@nb.njit(cache=True, parallel=True, fastmath=True)
def _raster(balls, H, W, ppd, x0, y_top, k, cosc, maxlevel, wx, wy):
    """Two passes: highest surface, then a soft blend of everything close to it. wx, wy bend the balls out of round."""
    top = np.full((H, W), -1e9, np.float32)
    acc = np.zeros((H, W, 5), np.float32)
    slabs = 24
    for p in range(2):
        for b in nb.prange(slabs):
            by0 = b * H // slabs; by1 = (b + 1) * H // slabs
            for i in range(balls.shape[0]):
                if balls[i, 4] > maxlevel: continue
                x, y, r, z = balls[i, 0], balls[i, 1], balls[i, 2], balls[i, 3]
                cx = (x - x0) * ppd; cy = (y_top - y) * ppd; rp = r * ppd
                ro = rp * 1.5 + 2; amt = min(1.0, r / 1.2) * ppd
                ya = max(by0, int(cy - ro)); yb = min(by1 - 1, int(cy + ro) + 1)
                if yb < ya: continue
                for q in range(ya, yb + 1):
                    cs = cosc[q]; rx = rp / cs
                    for wrap in (0, -1, 1):
                        cxw = cx + wrap * 360.0 * ppd
                        xa = max(0, int(cxw - ro / cs)); xb = min(W - 1, int(cxw + ro / cs) + 1)
                        for s in range(xa, xb + 1):
                            dx = ((s + 0.5) + wx[q, s] * amt - cxw) / rx; dy = (cy - (q + 0.5) + wy[q, s] * amt) / rp
                            d2 = dx * dx + dy * dy
                            if d2 >= 1.0: continue
                            c = np.sqrt(1.0 - d2); h = z + r * c
                            if p == 0:
                                if h > top[q, s]: top[q, s] = h
                            else:
                                w = np.exp((h - top[q, s]) * k / r) * min(1.0, c * 3.0)
                                acc[q, s, 0] += w; acc[q, s, 1] += w * dx; acc[q, s, 2] += w * dy; acc[q, s, 3] += w * c; acc[q, s, 4] += w * h
    out = np.zeros((H, W, 5), np.float32)
    for q in nb.prange(H):
        for s in range(W):
            w = acc[q, s, 0]
            if w <= 1e-6: out[q, s, 4] = 0.0; continue
            nx, ny, nz = acc[q, s, 1] / w, acc[q, s, 2] / w, acc[q, s, 3] / w
            l = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
            out[q, s, 0] = nx / l; out[q, s, 1] = ny / l; out[q, s, 2] = nz / l; out[q, s, 3] = acc[q, s, 4] / w; out[q, s, 4] = 1.0
    return out


@nb.njit(cache=True, parallel=True, fastmath=True)
def _shade_march(h, cov, Lx, Ly, Lz, ppd, reach, steps):
    """How much sun reaches each point of the relief: walk towards the light across the picture."""
    H, W = h.shape; out = np.ones((H, W), np.float32)
    for y in nb.prange(H):
        for x in range(W):
            if cov[y, x] < 0.5: continue
            lx, ly, lz = Lx[x], Ly, Lz[x]
            ln = np.sqrt(lx * lx + ly * ly) + 1e-5; ux, uy, sl = lx / ln, ly / ln, lz / ln
            occ = 0.0
            for i in range(1, steps + 1):
                t = reach * (i / steps) ** 1.5
                px = int(x + ux * t * ppd); py = int(y - uy * t * ppd)
                if py < 0 or py >= H: break
                px %= W
                if cov[py, px] < 0.5: continue
                over = (h[py, px] - (h[y, x] + 0.12 + sl * t)) / (0.25 + t * 0.5)
                if over > occ: occ = over
            out[y, x] = 1.0 - min(1.0, occ * 1.5)
    return out


def field(rng, H, W, cell, octaves=2, gain=0.5, wrap=True):
    """Smooth random field -1..1, wrapping in x. cell = size of the largest wobble in pixels."""
    out = np.zeros((H, W), np.float32); amp = 1.0; tot = 0
    for _ in range(octaves):
        gw, gh = max(2, int(round(W / cell))), max(2, int(np.ceil(H / cell))) + 3
        g = rng.uniform(-1, 1, (gh, gw)).astype(np.float32)
        g = np.concatenate([g[:, -2:], g, g[:, :3]], 1) if wrap else np.pad(g, ((0, 0), (2, 3)), mode='edge')
        yy = (np.arange(H) + 0.5) / cell + 1.0; xx = (np.arange(W) + 0.5) / (W / gw) + 1.5
        out += amp * cv2.remap(g, np.broadcast_to(xx[None], (H, W)).astype(np.float32), np.broadcast_to(yy[:, None], (H, W)).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        tot += amp; amp *= gain; cell *= 0.45
    return out / tot


@nb.njit(cache=True, parallel=True, fastmath=True)
def _puffs(px, py, pr, gw, gh, H, W, cell, wx, wy):
    """Relief of closely packed round puffs, one per cell. Smooth creases where they meet."""
    out = np.zeros((H, W), np.float32)
    for y in nb.prange(H):
        for x in range(W):
            u = (x + 0.5 + wx[y, x]) / cell; v = (y + 0.5 + wy[y, x]) / cell
            i0 = int(np.floor(u)); j0 = int(np.floor(v)); acc = 0.0
            for j in range(j0 - 1, j0 + 2):
                for i in range(i0 - 1, i0 + 2):
                    a = i % gw; b = j % gh
                    dx = u - (i + px[b, a]); dy = v - (j + py[b, a]); r = pr[b, a]; d2 = (dx * dx + dy * dy) / (r * r)
                    if d2 < 1.0: acc += np.exp(9.0 * r * np.sqrt(1.0 - d2))
            out[y, x] = np.log(acc + 1.0) / 9.0
    return out


def puffs(rng, H, W, cell, bend=0.25):
    """cell in pixels. Wraps in x when W is a whole number of cells (it is rounded to one)."""
    gw = max(2, int(round(W / cell))); cell = W / gw; gh = int(np.ceil(H / cell)) + 3
    f = lambda a, b: rng.uniform(a, b, (gh, gw)).astype(np.float32)
    wx = field(rng, H, W, cell * 2.2, 2) * cell * bend; wy = field(rng, H, W, cell * 2.2, 2) * cell * bend
    return _puffs(f(0.1, 0.9), f(0.1, 0.9), f(0.6, 1.05), gw, gh, H, W, cell, wx, wy)


class Relief:
    """Everything the painter needs to know about one bank, sampled on a panorama of ppd pixels per degree."""

    def __init__(self, balls, ppd, y_top, y_bot, x0=0.0, width=360.0, k=3.5, warp=0.5, seed=1, bumps=((2.6, 0.55), (1.15, 0.30))):
        b = np.array(balls, np.float32); self.ppd = ppd; self.y_top = y_top; self.x0 = x0
        H, W = int(round((y_top - y_bot) * ppd)), int(round(width * ppd))
        el = np.deg2rad(y_top - (np.arange(H) + 0.5) / ppd); cosc = np.cos(np.clip(el, -1.4, 1.4)).astype(np.float32)
        rng = np.random.default_rng(seed); wx = field(rng, H, W, 3.2 * ppd, 3, 0.45) * warp; wy = field(rng, H, W, 3.2 * ppd, 3, 0.45) * warp
        full = _raster(b, H, W, ppd, x0, y_top, k, cosc, 9, wx, wy); form = _raster(b, H, W, ppd, x0, y_top, 1.6, cosc, 1, wx, wy)
        self.n = full[..., :3]; self.h = full[..., 3]; self.cov = full[..., 4]
        # smaller puffs all over, strongest near the outline and the crown, fading out in the calm lower body
        if bumps:
            inside = cv2.GaussianBlur(self.cov, (0, 0), 1.6 * ppd); near = 0.45 + 0.75 * np.clip((0.98 - inside) * 2.4, 0, 1)
            hh = np.zeros_like(self.h)
            for cell, amp in bumps: hh += puffs(rng, H, W, cell * ppd) * amp * cell
            hh *= near * self.cov
            gx = cv2.Sobel(hh, cv2.CV_32F, 1, 0, ksize=3) / 8 * ppd; gy = -cv2.Sobel(hh, cv2.CV_32F, 0, 1, ksize=3) / 8 * ppd
            e = cv2.erode(self.cov, np.ones((3, 3), np.uint8)); n = self.n; nz = np.maximum(n[..., 2], 0.18)
            sx = n[..., 0] / nz - gx * e; sy = n[..., 1] / nz - gy * e; l = np.sqrt(sx * sx + sy * sy + 1)
            self.n = np.stack([sx / l, sy / l, 1 / l], -1) * self.cov[..., None]; self.h = self.h + hh
        # where only small balls stick out there is no big form: borrow the full normal
        has = form[..., 4:5]; self.big = form[..., :3] * has + self.n * (1 - has)
        g = cv2.GaussianBlur(np.where(self.cov > 0, self.h, 0), (0, 0), 0.9 * ppd); m = cv2.GaussianBlur(self.cov, (0, 0), 0.9 * ppd)
        self.dip = np.clip((g / np.maximum(m, 1e-3) - self.h), 0, 3) * self.cov

    def sun(self, sun_az, sun_el, reach=6.0, steps=22, big=0.5, wrap=0.12):
        """Direct light 0..1 for a sun at (azimuth, elevation) in degrees."""
        W = self.n.shape[1]; az = self.x0 + (np.arange(W) + 0.5) / self.ppd; d = np.deg2rad(sun_az - az); ce, se = np.cos(np.deg2rad(sun_el)), np.sin(np.deg2rad(sun_el))
        Lx, Ly, Lz = (np.sin(d) * ce).astype(np.float32), np.float32(se), (-np.cos(d) * ce).astype(np.float32)
        dot = lambda n: n[..., 0] * Lx[None] + n[..., 1] * Ly + n[..., 2] * Lz[None]
        nl = dot(self.big) * big + dot(self.n) * (1 - big)
        sh = _shade_march(self.h, self.cov, Lx, Ly, Lz, self.ppd, reach, steps)
        sh = cv2.GaussianBlur(sh, (0, 0), 0.10 * self.ppd)
        self.shadow = sh
        return np.clip((nl + wrap) / (1 + wrap), 0, 1) * sh, nl
