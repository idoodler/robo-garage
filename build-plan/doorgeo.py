"""3D shapes of the four PARKERA doors and their printed parts, from the repo's side outlines (simulator/door2d.json).

Repo frame: X = depth behind the cheek front edge, Y = height above the floor, W = distance from a cheek's inner face
towards the robot bay. Build frame: x = -251 + W (left) / 251 - W (right), y = Y, z = -X.
"""
import json, math, os, re
from shapely.geometry import Polygon
from shapely.ops import unary_union

import variant as VR

HERE = os.path.dirname(os.path.abspath(__file__))
D2_PATH = next(p for p in (os.path.join(HERE, '..', 'simulator', 'door2d.json'), os.path.join(HERE, 'door2d.json'))
               if os.path.isfile(p))
D2 = json.load(open(D2_PATH))
UO, FL, LD = D2['uo'], D2['flap'], D2['lift']


def outline(key, dx=0.0, dy=0.0, tol=0.6):
    """solid side silhouettes (holes dropped) of one part: list of [(X, Y), ...] exteriors, mm"""
    rings = []
    for sub in re.findall(r'M([^MZ]*)Z', D2[key]):
        pts = [tuple(map(float, p.split(','))) for p in sub.strip().split(' L')]
        rings.append(Polygon([(10 * x + dx, -10 * y + dy) for x, y in pts]).buffer(0))
    rings.sort(key=lambda p: -p.area)
    keep = []
    for p in rings:
        if any(q.contains(p.representative_point()) for q in keep):
            continue                                   # a hole
        keep.append(p)
    g = unary_union(keep).simplify(tol)
    return [list(p.exterior.coords)[:-1] for p in getattr(g, 'geoms', [g])]


def hull_pts(circles, n=20):
    """convex hull of circles [(X, Y, r)]"""
    from shapely.geometry import Point
    g = unary_union([Point(x, y).buffer(r, n // 4) for x, y, r in circles]).convex_hull
    return [list(g.exterior.coords)[:-1]]


def side_prism(sc, pts, w0, w1, side, st, d=0.0, sharp=30):
    """extrude a side outline (X, Y) between W w0..w1 on the left (-1) or right (+1) cheek; smooth runs share one face id"""
    if side < 0:
        t0, t1 = -251 + w0, -251 + w1
    else:
        t0, t1 = 251 - w1, 251 - w0
    prof = [(-X, Y) for X, Y in pts]
    if Polygon(prof).exterior.is_ccw is False:
        prof = prof[::-1]
    to3d = lambda u, v, t: (t, v, u + d)
    a = [to3d(u, v, t0) for u, v in prof]
    b = [to3d(u, v, t1) for u, v in prof]
    sc.poly(a[::-1], st); sc.poly(b, st)
    n = len(prof)

    def turn(i):
        p0, p1, p2 = prof[i - 1], prof[i], prof[(i + 1) % n]
        a1 = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); a2 = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        return abs((math.degrees(a2 - a1) + 180) % 360 - 180)
    fid = sc.new_fid()
    for i in range(n):
        j = (i + 1) % n
        if turn(i) > sharp:
            fid = sc.new_fid()
        sc.poly([a[i], a[j], b[j], b[i]], st, fid=fid)


def parts(b, key, w0, w1, side, st, d=0.0, dx=0.0, dy=0.0):
    for pts in outline(key, dx, dy):
        side_prism(b.sc, pts, w0, w1, side, st, d)


def cyl(b, a, c, r, st):
    from geometry import cyl_between
    cyl_between(b.sc, a, c, r, st)


# ---------------------------------------------------------------- doors, closed
def panel(b, d=0.0, st='old'):
    k = VR.KEY
    if k == 'LYFTA':
        b.door(d, st)
    elif k == 'VIPPA':
        b.sc.box(-246, 246, 17, 219, 0 + d, 18 + d, st)
    elif k == 'FÄLLA':
        b.sc.box(-246, 246, 17, 224, 0 + d, 18 + d, st)
        hinge(b, d)
    elif k == 'HISSA':
        b.sc.box(-248, 248, 15, 235, -10 + d, -4 + d, st)


def hinge(b, d=0.0, st='mid'):
    """piano hinge on the front: one leaf on VEDDINGE, one on the flap, knuckle in the gap"""
    b.sc.box(-245, 245, 210, 239, 18 + d, 19 + d, st)
    b.sc.cylinder((0, 224.5, 20 + d), 'x', 2.2, -245, 245, n=12, style=st)


# ---------------------------------------------------------------- printed parts (+ rod), closed, without the actuator
def door_parts(b, d=0.0, st='old', sides=(-1, 1)):
    k = VR.KEY
    if k == 'LYFTA':
        b.modules(d, st); b.rod(d, st)
    elif k == 'VIPPA':
        for s in sides:
            parts(b, 'uo_plate', 0, 6, s, st, d)
            parts(b, 'uo_track', 0, 4.5, s, st, d)
            parts(b, 'uo_bracket', 5, 20, s, st, d, *UO['Q'])
            if s < 0:
                parts(b, 'uo_arm', 6, 17, s, st, d)
            else:
                for pts in hull_pts([(UO['F'][0], UO['F'][1], 10), (UO['D'][0], UO['D'][1], 9)]):
                    side_prism(b.sc, pts, 6, 17, s, st, d)
    elif k == 'FÄLLA':
        if -1 in sides:
            parts(b, 'fl_lever', 8, 20, -1, st, d)
    elif k == 'HISSA':
        for s in sides:
            channels(b, s, d, st)
        if -1 in sides:
            parts(b, 'ld_saddle', 21, 51, -1, st, d)
            parts(b, 'ld_foot', 26, 46, -1, st, d)
            parts(b, 'ld_clamp', 0, 50, -1, st, d)


def channels(b, s, d=0.0, st='old', upper=True):
    """lift door: 2 U-channels per side (X 2..12, W 0..10) + flange (X 12..22, W 0..3)"""
    for (y0, y1) in ([(15, 205), (205, 395)] if upper else [(15, 205)]):
        x0, x1 = (-251, -241) if s < 0 else (241, 251)
        b.sc.box(x0, x1, y0, y1, -12 + d, -2 + d, st)
        f0, f1 = (-251, -248) if s < 0 else (248, 251)
        b.sc.box(f0, f1, y0, y1, -22 + d, -12 + d, st)


def mount(b, d=0.0, st='old'):
    k = VR.KEY
    if k == 'LYFTA':
        b.mount(d, st)
    elif k == 'VIPPA':
        parts(b, 'uo_mount', 0, 14, -1, st, d)
    elif k == 'FÄLLA':
        parts(b, 'fl_mount', 0, 14, -1, st, d)


def actuator(b, d=0.0, st='old'):
    k = VR.KEY
    if k == 'LYFTA':
        b.actuator(d, st)
    elif k == 'VIPPA':
        x = -251 + 33
        cyl(b, (x, UO['FA'][1], -UO['FA'][0] + d), (x, UO['C0'][1], -UO['C0'][0] + d), 13, st)
    elif k == 'FÄLLA':
        x = -251 + FL['eye_w']
        cyl(b, (x, FL['F'][1], -FL['F'][0] + d), (x, FL['PIN'][1], -FL['PIN'][0] + d), 13, st)
    elif k == 'HISSA':
        cyl(b, (-215, 30, -32 + d), (-215, 255, -32 + d), 14, st)
        cyl(b, (-215, 255, -32 + d), (-215, LD['tip_y'], -32 + d), 6, st)


MOUNT_BOLT = {'LYFTA': (58.9, 469.8), 'VIPPA': tuple(UO['FA']), 'FÄLLA': tuple(FL['F'])}   # (behind front edge, above floor)
MOUNT_BOX = {'LYFTA': 'pl_mount', 'VIPPA': 'uo_mount', 'FÄLLA': 'fl_mount'}


def drawer_door(b, d=0.0, st='old', door=True, door_st=None, modules=True):
    if modules:
        door_parts(b, d, st)
    if door:
        panel(b, d, door_st or st)
