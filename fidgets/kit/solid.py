"""Small solid modeller for shapes the CAD can't draw directly (long twists, helical teeth): exact outlines, joined with manifold3d, saved as STL for import()."""
import math, numpy as np
from manifold3d import Manifold, CrossSection


def flat(pts): return CrossSection([np.asarray(pts, float).tolist()])
def revolve(pts, n=128): return Manifold.revolve(flat(pts), n)
def twist(section, high, deg, steps): return Manifold.extrude(section, high, steps, deg)
def cyl(r, z0, z1, r2=None): return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, 96).translate([0, 0, z0])


def stl(m, name="part"):
    g = m.to_mesh(); v, f = np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts); out = ["solid " + name]
    for a, b, c in f:
        p, q, r = v[a], v[b], v[c]; n = np.cross(q - p, r - p); l = np.linalg.norm(n)
        if l < 1e-9: continue
        out.append("facet normal %.3g %.3g %.3g\nouter loop\nvertex %.3f %.3f %.3f\nvertex %.3f %.3f %.3f\nvertex %.3f %.3f %.3f\nendloop\nendfacet" % (*(n / l), *p, *q, *r))
    return ("\n".join(out + ["endsolid " + name]) + "\n").encode()
