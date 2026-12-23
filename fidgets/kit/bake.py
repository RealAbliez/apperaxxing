"""Bakes a toy's motion into a standard .glb: node transforms for rigid bodies, morph targets for flexing ones."""
import json, struct, math
from pathlib import Path
import numpy as np
from fidgetkit import *

CREASE = math.cos(math.radians(32))


def weld(tris, max_tris=None):
    """Triangle soup to indexed mesh with smooth normals that break at creases."""
    v, inv = np.unique(np.round(tris.reshape(-1, 3), 4), axis=0, return_inverse=True); f = inv.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    if max_tris and len(f) > max_tris:
        import fast_simplification
        v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=max_tris); v = v.astype(float)
    return v, f


def split_normals(v, f):
    """Per-corner normals, merged into unique (position, normal) vertices. Returns positions' source index too."""
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); area = np.linalg.norm(n, axis=1, keepdims=True); u = n / np.maximum(area, 1e-20)
    corner_v = f.reshape(-1); corner_f = np.repeat(np.arange(len(f)), 3)
    order = np.argsort(corner_v, kind="stable"); starts = np.searchsorted(corner_v[order], np.arange(len(v) + 1))
    cn = np.zeros((len(corner_v), 3))
    # angle weights
    ang = np.zeros((len(f), 3))
    for k in range(3):
        a, b = v[f[:, (k + 1) % 3]] - v[f[:, k]], v[f[:, (k + 2) % 3]] - v[f[:, k]]
        ang[:, k] = np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-20), -1, 1))
    w = ang.reshape(-1)
    for i in range(len(v)):
        c = order[starts[i]:starts[i + 1]]
        if len(c) == 0: continue
        fn = u[corner_f[c]]; near = (fn @ fn.T) > CREASE
        cn[c] = near @ (fn * w[c][:, None])
    cn /= np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-20)
    key = np.concatenate([corner_v[:, None], np.round(cn * 200)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return v[corner_v[first]], cn[first], inv.reshape(-1, 3), corner_v[first]


def quat(M):
    m = M[:3, :3]; t = np.trace(m)
    if t > 0: s = math.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(m[i, i] - m[j, j] - m[k, k] + 1, 0)) * 2; q = [0] * 4
        q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s
    q = np.array(q); return q / np.linalg.norm(q)


class Glb:
    def __init__(self): self.bin = bytearray(); self.views = []; self.acc = []; self.j = dict(asset=dict(version="2.0", generator="fidgetkit"), scene=0)
    def add(self, a, kind, target=None, minmax=False):
        a = np.ascontiguousarray(a); comp = {np.dtype("<f4"): 5126, np.dtype("<u4"): 5125, np.dtype("<u2"): 5123, np.dtype("i1"): 5120, np.dtype("<i2"): 5122}[a.dtype]
        while len(self.bin) % 4: self.bin.append(0)
        v = dict(buffer=0, byteOffset=len(self.bin), byteLength=a.nbytes)
        if target: v["target"] = target
        if a.dtype == np.dtype("i1"): v["byteStride"] = 4
        if a.dtype == np.dtype("<i2"): v["byteStride"] = 8
        self.views.append(v); self.bin += a.tobytes()
        x = dict(bufferView=len(self.views) - 1, componentType=comp, count=len(a), type=kind)
        if a.dtype in (np.dtype("i1"), np.dtype("<i2")): x["normalized"] = True
        if minmax and a.dtype == np.dtype("<i2"): x["min"] = a[:, :3].min(0).astype(int).tolist(); x["max"] = a[:, :3].max(0).astype(int).tolist()
        elif minmax: x["min"] = np.atleast_1d(a.min(0)).astype(float).tolist(); x["max"] = np.atleast_1d(a.max(0)).astype(float).tolist()
        self.acc.append(x); return len(self.acc) - 1
    def save(self, path):
        while len(self.bin) % 4: self.bin.append(0)
        self.j.update(buffers=[dict(byteLength=len(self.bin))], bufferViews=self.views, accessors=self.acc)
        s = json.dumps(self.j, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4)
        Path(path).write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(s) + 8 + len(self.bin)) + struct.pack("<I4s", len(s), b"JSON") + s + struct.pack("<I4s", len(self.bin), b"BIN\0") + bytes(self.bin))


def n8(n): return np.concatenate([np.round(np.clip(n, -1, 1) * 127), np.zeros((len(n), 1))], 1).astype("i1")
def srgb(h): c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).tolist() + [1.0]


def finger_mesh(r=8.0, length=34.0, seg=28, rings=22):
    """A smooth, faceless fingertip pointing down -Z with its pad at the origin. Neutral on purpose."""
    prof = []
    for i in range(rings + 1):
        u = i / rings; z = length * u ** 1.5
        rr = r * math.sqrt(max(0, 1 - max(0, 1 - z / r) ** 2)) if z < r else r * (1 + 0.10 * (z - r) / (length - r))
        prof.append((rr, z))
    v = [[0, 0, 0]] + [[p[0] * math.cos(2 * math.pi * k / seg), 0.86 * p[0] * math.sin(2 * math.pi * k / seg), p[1]] for p in prof[1:] for k in range(seg)] + [[0, 0, length + r * .35]]
    f = [[0, 1 + (k + 1) % seg, 1 + k] for k in range(seg)]
    for i in range(rings - 1):
        for k in range(seg):
            a, b = 1 + i * seg + k, 1 + i * seg + (k + 1) % seg; f += [[a, b, b + seg], [a, b + seg, a + seg]]
    top = 1 + (rings - 1) * seg; f += [[top + k, top + (k + 1) % seg, len(v) - 1] for k in range(seg)]
    return np.array(v, float), np.array(f)


def finger_frame(tip, direction):
    """direction: the way the fingertip presses."""
    z = -np.array(direction, float); z /= np.linalg.norm(z); x = np.cross([0, 0, 1.0], z)
    if np.linalg.norm(x) < 1e-3: x = np.array([1.0, 0, 0])
    x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, tip; return M


def bake(toy, fps=24, max_tris=70000):
    B = toy.bodies(); m, frames = toy.frames(fps); ts = np.array([f[0] for f in frames], np.float32); T = len(ts)
    g = Glb(); nodes = [dict(name=toy.name, rotation=[-math.sqrt(.5), 0, 0, math.sqrt(.5)], scale=[.001] * 3, children=[])]; meshes, mats, ch, sa = [], [], [], []
    tacc = g.add(ts, "SCALAR", minmax=True); total = sum(b["n"] for b in B.values()); info = dict(bodies={}, seconds=float(m.SECONDS), fps=fps)
    matidx, meshidx = {}, {}
    def track(node, path, arr, interp="LINEAR"):
        sa.append(dict(input=tacc, output=g.add(arr.astype("<f4"), {"translation": "VEC3", "rotation": "VEC4", "weights": "SCALAR"}[path]), interpolation=interp)); ch.append(dict(sampler=len(sa) - 1, target=dict(node=node, path=path)))
    def pose(node, Ms):
        q = np.array([quat(M) for M in Ms]); 
        for i in range(1, len(q)):
            if q[i] @ q[i - 1] < 0: q[i] = -q[i]
        p = np.array([M[:3, 3] for M in Ms]); nodes[node].update(translation=p[0].tolist(), rotation=q[0].tolist())
        if np.ptp(p, axis=0).max() > 1e-3: track(node, "translation", p)
        if np.abs(q - q[0]).max() > 1e-5: track(node, "rotation", q)
        steps = [math.degrees(2 * math.acos(min(1, abs(float(a @ b))))) for a, b in zip(q, q[1:])]
        return max(steps), float(np.linalg.norm(np.diff(p, axis=0), axis=1).max()), float(np.linalg.norm(p[0] - p[-1])), math.degrees(2 * math.acos(min(1, abs(float(q[0] @ q[-1])))))
    soft = toy.meta.get("soft", [])
    for name, b in B.items():
        cap = int(max(1500, max_tris * b["n"] / total)) if total > max_tris else None
        same = next((o for o in B if o != name and o in meshidx and B[o]["file"] == b["file"] and B[o]["n"] == b["n"] and np.allclose(B[o]["tris"], b["tris"], atol=1e-3)), None)
        disp = None
        if hasattr(m, "deform"):
            v0, f0 = weld(b["tris"], cap); D = []
            for t in ts:
                d = m.deform(name, v0.copy(), float(t)); D.append(np.zeros_like(v0) if d is None else np.asarray(d, float) - v0)
            D = np.array(D); disp = D if np.abs(D).max() > 0.02 else None
        mk = (b["color"], b["material"])
        if mk not in matidx:
            tpu = "TPU" in b["material"].upper(); matidx[mk] = len(mats)
            mats.append(dict(name=(b["material"] or "plastic") + " " + b["color"], pbrMetallicRoughness=dict(baseColorFactor=srgb(b["color"]), metallicFactor=0.0, roughnessFactor=0.72 if tpu else 0.48)))
        node = len(nodes); nodes.append(dict(name=name)); nodes[0]["children"].append(node)
        if same and disp is None and "morph" not in info["bodies"].get(same, {}): nodes[node]["mesh"] = meshidx[same]
        else:
            v, f = weld(b["tris"], cap); base = v + (disp[0] if disp is not None else 0)
            pv, pn, pf, src = split_normals(base, f); idx = pf.reshape(-1).astype("<u4" if len(pv) > 65535 else "<u2")
            prim = dict(attributes=dict(POSITION=g.add(pv.astype("<f4"), "VEC3", 34962, True), NORMAL=g.add(n8(pn), "VEC3", 34962)), indices=g.add(idx, "SCALAR", 34963), material=matidx[mk]); me = dict(name=name, primitives=[prim])
            if disp is not None:
                A = (disp - disp[0]).reshape(T, -1); U, S, Vt = np.linalg.svd(A, full_matrices=False)
                for k in range(1, min(24, len(S)) + 1):
                    err = np.abs(A - (U[:, :k] * S[:k]) @ Vt[:k]).max()
                    if err < toy.meta.get("morph_tol", 0.08): break
                W = U[:, :k] * S[:k]; s = np.maximum(np.abs(Vt[:k]).max(1), 1e-9); W = W * s; H = (Vt[:k] / s[:, None]).reshape(k, -1, 3); big = np.maximum(np.abs(W).max(0), 1e-6)      # shapes scaled to fill 16 bits; the weights carry the millimetres
                def fnorm(vv):
                    n = np.cross(vv[f[:, 1]] - vv[f[:, 0]], vv[f[:, 2]] - vv[f[:, 0]]); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
                prim["targets"] = []
                for h, amp in zip(H, big):
                    q = (split_normals_like(base + h * amp, base, f, src, pf, pn) - pn) / amp
                    prim["targets"].append(dict(POSITION=g.add(np.concatenate([np.round(h[src] * 32767), np.zeros((len(src), 1))], 1).astype("<i2"), "VEC3", 34962, True), NORMAL=g.add(n8(q), "VEC3", 34962)))
                me["weights"] = [0.0] * k; me["extras"] = dict(targetNames=["flex%d" % i for i in range(k)]); info["bodies"][name] = dict(morph=k, morph_error_mm=round(float(err), 3))
            meshes.append(me); nodes[node]["mesh"] = meshidx[name] = len(meshes) - 1
            if disp is not None: track(node, "weights", W.reshape(-1))
        j = pose(node, [fr[1][name] for fr in frames])
        info["bodies"].setdefault(name, {}).update(max_step_deg=round(j[0], 1), max_step_mm=round(j[1], 2), loop_gap_mm=round(j[2], 3), loop_gap_deg=round(j[3], 2), tris=b["n"], file=b["file"], color=b["color"], material=b["material"])
    if hasattr(m, "fingers"):
        F = [m.fingers(float(t)) for t in ts]; fv, ff = finger_mesh(); v, n, i, _ = split_normals(fv, ff); mats.append(dict(name="finger", alphaMode="BLEND", pbrMetallicRoughness=dict(baseColorFactor=[.62, .60, .72, .55], metallicFactor=0, roughnessFactor=.6)))
        meshes.append(dict(name="finger", primitives=[dict(attributes=dict(POSITION=g.add(v.astype("<f4"), "VEC3", 34962, True), NORMAL=g.add(n8(n), "VEC3", 34962)), indices=g.add(i.reshape(-1).astype("<u2"), "SCALAR", 34963), material=len(mats) - 1)]))
        for k in range(len(F[0])):
            node = len(nodes); nodes.append(dict(name="finger:" + F[0][k].get("name", str(k)), mesh=len(meshes) - 1)); nodes[0]["children"].append(node); s = F[0][k].get("r", 8) / 8; nodes[node]["scale"] = [s, s, s]
            pose(node, [finger_frame(fr[k]["tip"], fr[k]["dir"]) for fr in F])
        info["fingers"] = len(F[0])
    g.j.update(scenes=[dict(nodes=[0])], nodes=nodes, meshes=meshes, materials=mats)
    if ch: g.j["animations"] = [dict(name="working", samplers=sa, channels=ch)]
    g.save(toy.out / "model.glb"); info["glb_kb"] = round((toy.out / "model.glb").stat().st_size / 1024); info["source"] = toy.source_hash()
    (toy.out / "anim.json").write_text(json.dumps(info, indent=1)); return info, frames, m


def split_normals_like(v, base, f, src, pf, pn):
    """Normals of the moved mesh on the same split vertices."""
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); out = np.zeros((len(src), 3)); 
    for k in range(3): np.add.at(out, pf[:, k], n)
    l = np.linalg.norm(out, axis=1, keepdims=True); return np.where(l > 1e-12, out / np.maximum(l, 1e-20), pn)
