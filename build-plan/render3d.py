"""Tiny IKEA-style line-art renderer: orthographic z-buffer, flat grey fills, outlines from face-id edges.

Units: mm. World axes: x right, y up, z towards the viewer (front of the cabinet).
"""
import math
import numpy as np
from PIL import Image, ImageFilter

# ------------------------------------------------------------------ geometry helpers

def newell(pts):
    n = np.zeros(3)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n += [(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])]
    l = np.linalg.norm(n)
    return n / l if l > 0 else n


def _area2(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))


def ear_clip(p2):
    """Triangulate a simple 2D polygon, returns index triples."""
    n = len(p2)
    if n < 3:
        return []
    idx = list(range(n))
    if _area2(p2) < 0:
        idx.reverse()
    tris = []

    def inside(pt, a, b, c):
        def s(p, q, r):
            return (p[0] - r[0]) * (q[1] - r[1]) - (q[0] - r[0]) * (p[1] - r[1])
        d1, d2, d3 = s(pt, a, b), s(pt, b, c), s(pt, c, a)
        neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
        pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
        return not (neg and pos)

    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        found = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = p2[i0], p2[i1], p2[i2]
            cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cross <= 1e-12:
                continue
            if any(inside(p2[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            idx.pop(k)
            found = True
            break
        if not found:   # degenerate: fan the rest
            break
    for k in range(1, len(idx) - 1):
        tris.append((idx[0], idx[k], idx[k + 1]))
    return tris


def triangulate3d(pts):
    pts = np.asarray(pts, float)
    n = newell(pts)
    ax = int(np.argmax(np.abs(n)))
    keep = [i for i in range(3) if i != ax]
    p2 = [(p[keep[0]], p[keep[1]]) for p in pts]
    return ear_clip(p2)


# ------------------------------------------------------------------ scene

class Scene:
    def __init__(self):
        self.polys = []      # (pts Nx3, fid, style)
        self._fid = 0

    def new_fid(self):
        self._fid += 1
        return self._fid

    def poly(self, pts, style='new', fid=None):
        pts = np.asarray(pts, float)
        if fid is None:
            fid = self.new_fid()
        self.polys.append((pts, fid, style))
        return fid

    def box(self, x0, x1, y0, y1, z0, z1, style='new'):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        P = lambda x, y, z: (x, y, z)
        self.poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], style)   # front
        self.poly([P(x1, y0, z0), P(x0, y0, z0), P(x0, y1, z0), P(x1, y1, z0)], style)   # back
        self.poly([P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0)], style)   # top
        self.poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], style)   # bottom
        self.poly([P(x1, y0, z1), P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1)], style)   # right
        self.poly([P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), P(x0, y1, z0)], style)   # left

    def prism(self, prof, to3d, t0, t1, style='new', cap_fids=None):
        """prof: list of (u, v); to3d(u, v, t) -> (x, y, z). Extruded from t0 to t1."""
        a = [to3d(u, v, t0) for u, v in prof]
        b = [to3d(u, v, t1) for u, v in prof]
        f0 = self.poly(a[::-1], style, None if not cap_fids else cap_fids[0])
        f1 = self.poly(b, style, None if not cap_fids else cap_fids[1])
        n = len(prof)
        for i in range(n):
            j = (i + 1) % n
            self.poly([a[i], a[j], b[j], b[i]], style)
        return f0, f1

    def cylinder(self, c, axis, r, h0, h1, n=36, style='new'):
        """axis 'x', 'y' or 'z'; centre c (3d) on the axis line; from h0 to h1 along the axis."""
        ang = [2 * math.pi * i / n for i in range(n)]
        if axis == 'x':
            to3d = lambda u, v, t: (t, c[1] + v, c[2] + u)
        elif axis == 'y':
            to3d = lambda u, v, t: (c[0] + u, t, c[2] + v)
        else:
            to3d = lambda u, v, t: (c[0] + u, c[1] + v, t)
        prof = [(r * math.cos(a), r * math.sin(a)) for a in ang]
        a3 = [to3d(u, v, h0) for u, v in prof]
        b3 = [to3d(u, v, h1) for u, v in prof]
        self.poly(a3[::-1], style)
        self.poly(b3, style)
        side = self.new_fid()                 # one id for the whole mantle: no facet lines
        for i in range(n):
            j = (i + 1) % n
            self.poly([a3[i], a3[j], b3[j], b3[i]], style, fid=side)

    def disc(self, c, normal, r, n=40, style='hole', lift=0.4):
        c = np.asarray(c, float)
        nv = np.asarray(normal, float); nv = nv / np.linalg.norm(nv)
        t = np.array([1.0, 0, 0]) if abs(nv[0]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(nv, t); u /= np.linalg.norm(u)
        v = np.cross(nv, u)
        pts = [c + nv * lift + r * (math.cos(2 * math.pi * i / n) * u + math.sin(2 * math.pi * i / n) * v) for i in range(n)]
        self.poly(pts, style)

    def rect_decal(self, c, normal, w_vec, h_vec, style='hole', lift=0.4):
        c = np.asarray(c, float); nv = np.asarray(normal, float); nv = nv / np.linalg.norm(nv)
        w = np.asarray(w_vec, float) / 2; h = np.asarray(h_vec, float) / 2
        self.poly([c + nv * lift - w - h, c + nv * lift + w - h, c + nv * lift + w + h, c + nv * lift - w + h], style)


# ------------------------------------------------------------------ view + render

STYLE = {                       # fill grey (top, front, side), line grey
    'new': ((1.00, 0.97, 0.90), 0.0),
    'old': ((0.93, 0.90, 0.85), 0.55),
    'ghost': ((0.97, 0.97, 0.97), 0.78),
    'dark': ((0.45, 0.42, 0.38), 0.0),
    'mid': ((0.80, 0.77, 0.72), 0.0),
    'hole': ((0.30, 0.30, 0.30), 0.0),
    'accent': ((0.99, 0.84, 0.30), 0.0),      # highlight (yellow)
    'accentold': ((0.98, 0.92, 0.70), 0.55),
    'red': ((0.90, 0.25, 0.20), 0.0),
    'glass': ((0.86, 0.92, 0.98), 0.35),
}


class View:
    def __init__(self, az=30.0, el=25.0):
        a, e = math.radians(az), math.radians(el)
        Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        Rx = np.array([[1, 0, 0], [0, math.cos(e), -math.sin(e)], [0, math.sin(e), math.cos(e)]])
        self.R = Rx @ Ry

    def xf(self, P):
        return np.asarray(P, float) @ self.R.T      # (X, Y, depth)


def render(scene, view, px_per_mm, pad_mm=6, ss=2, line_px=1.6, bounds=None):
    """Returns (PIL image RGB, mapping) ; mapping(p3) -> (u, v) in final image pixels (origin top-left)."""
    polys = [(view.xf(p), fid, st, newell(p)) for p, fid, st in scene.polys]
    allp = np.vstack([q[0] for q in polys])
    if bounds is None:
        xmin, ymin = allp[:, 0].min(), allp[:, 1].min()
        xmax, ymax = allp[:, 0].max(), allp[:, 1].max()
    else:
        xmin, xmax, ymin, ymax = bounds
    s = px_per_mm * ss
    pad = pad_mm * s
    W = int(math.ceil((xmax - xmin) * s + 2 * pad))
    H = int(math.ceil((ymax - ymin) * s + 2 * pad))
    depth = np.full((H, W), -1e18)
    fidb = np.full((H, W), -1, np.int32)
    col = np.ones((H, W), np.float32)
    lcol_of = {}
    light = np.array([0.0, 1.0, 0.0])
    camz = view.R.T @ np.array([0, 0, 1.0])          # world direction towards the viewer
    for P, fid, st, n in polys:
        fills, lc = STYLE.get(st, STYLE['new'])
        lcol_of[fid] = lc
        # pick the fill by the face orientation in world space
        an = np.abs(n)
        if an[1] >= an[0] and an[1] >= an[2]:
            g = fills[0]
        elif an[2] >= an[0]:
            g = fills[1]
        else:
            g = fills[2]
        X = (P[:, 0] - xmin) * s + pad
        Y = (ymax - P[:, 1]) * s + pad
        D = P[:, 2]
        tris = triangulate3d(scene_pts_cache(P))
        for (i0, i1, i2) in tris:
            x0, y0, x1, y1, x2, y2 = X[i0], Y[i0], X[i1], Y[i1], X[i2], Y[i2]
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-9:
                continue
            bx0 = max(int(math.floor(min(x0, x1, x2))), 0); bx1 = min(int(math.ceil(max(x0, x1, x2))), W - 1)
            by0 = max(int(math.floor(min(y0, y1, y2))), 0); by1 = min(int(math.ceil(max(y0, y1, y2))), H - 1)
            if bx1 < bx0 or by1 < by0:
                continue
            gx, gy = np.meshgrid(np.arange(bx0, bx1 + 1) + 0.5, np.arange(by0, by1 + 1) + 0.5)
            w0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / den
            w1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / den
            w2 = 1 - w0 - w1
            eps = -1e-4
            m = (w0 >= eps) & (w1 >= eps) & (w2 >= eps)
            if not m.any():
                continue
            d = w0 * D[i0] + w1 * D[i1] + w2 * D[i2]
            sub_d = depth[by0:by1 + 1, bx0:bx1 + 1]
            upd = m & (d > sub_d + 1e-6)
            sub_d[upd] = d[upd]
            fidb[by0:by1 + 1, bx0:bx1 + 1][upd] = fid
            col[by0:by1 + 1, bx0:bx1 + 1][upd] = g
    # edges from face-id changes
    e = np.zeros((H, W), bool)
    dx = fidb[:, 1:] != fidb[:, :-1]
    dy = fidb[1:, :] != fidb[:-1, :]
    e[:, 1:] |= dx; e[:, :-1] |= dx
    e[1:, :] |= dy; e[:-1, :] |= dy
    # line grey per pixel = darkest of the two faces involved
    lg = np.ones((H, W), np.float32)
    lut_ids = np.array(sorted(lcol_of.keys()) + [-1])
    lut_val = np.array([lcol_of[k] for k in sorted(lcol_of.keys())] + [1.0], np.float32)
    order = np.argsort(lut_ids)
    def lineval(ids):
        pos = np.searchsorted(lut_ids[order], ids)
        pos = np.clip(pos, 0, len(order) - 1)
        return lut_val[order][pos]
    own = lineval(fidb)
    nb = own.copy()
    nb[:, :-1] = np.minimum(nb[:, :-1], own[:, 1:]); nb[:, 1:] = np.minimum(nb[:, 1:], own[:, :-1])
    nb[:-1, :] = np.minimum(nb[:-1, :], own[1:, :]); nb[1:, :] = np.minimum(nb[1:, :], own[:-1, :])
    lg[e] = nb[e]
    # thicken: grow the edge mask (and its grey, darkest wins) by r pixels
    r = max(0, int(round(line_px * ss / 2.0)) - 1)
    for _ in range(r):
        e2 = e.copy(); lg2 = lg.copy()
        for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            se = np.roll(e, sh, axis=(0, 1)); sl = np.roll(lg, sh, axis=(0, 1))
            e2 |= se
            lg2 = np.where(se, np.minimum(lg2, sl), lg2)
        e, lg = e2, lg2
    img = np.where(e, lg, col)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'L')
    im = im.resize((W // ss, H // ss), Image.LANCZOS)
    def mapping(p3):
        q = view.xf(p3)
        return ((q[0] - xmin) * s + pad) / ss, ((ymax - q[1]) * s + pad) / ss
    return im.convert('RGB'), mapping


_cache = {}
def scene_pts_cache(P):
    return P
