"""Robo-Garage cabinet: one spec (mm) for every drawing and table.

Axes: x right (seen from the front), y up from the floor, z towards the room; z = 0 is the front edge of the
METOD sides = the cheeks' front edges = the back face of the closed door. Drawer parts move by +d along z.
"""
import math
from render3d import Scene

# ---------------------------------------------------------------- the numbers
W = 600; DEPTH = 590; H = 800; T = 18          # METOD 60x60x80 frame (depth without suspension rail 59 cm)
IN_W = W - 2 * T                               # 564 inside
TOP = dict(w=600, d=635, t=28, front=34)       # JÄRSTORP cut to 600; front edge 34 mm in front of the sides
FASCIA = dict(w=596, h=172, y0=625, t=18, btn_x=220, btn_d=19, rec_d=30, rec_t=8,
              groove_w=13, groove_t=3, groove_l=520)
TRAY = dict(w=538, d=565, t=12, y0=3)           # 3 mm above the floor, top at 15
NOTCH = dict(w=400, d=60)                       # inside ramp: tray notch = wedge size
WEDGE = dict(w=400, d=60, back=12, toe=1)       # 12 mm at the tray, 1 mm at the door
CHEEK = [(0, 0), (250, 0), (250, 32), (100, 232), (100, 607), (0, 607)]   # (depth behind front, height above tray)
CHEEK_X = (251, 269)                           # both sides, mirrored
RAIL = dict(l=315, h=32)                        # side rails behind the cheek foot (z -250 .. -565)
TOPRAIL = dict(l=502, h=40)                     # between the cheek tops, y 582..622
VEDD = dict(w=597, h=397, t=16, y0=225, shim=2) # VEDDINGE 60x40 is 597 x 397 x 16
HANDLE = dict(hole=64, y=575, d=5)              # HACKÅS 100 mm: 64 mm hole spacing, y above the floor
LEG = dict(w=49, h=208, y0=17, x_in=249)        # MDF 18, x 249..298
DOOR = dict(w=492, h=204, y0=17, cham=17)       # MDF 18, 45 deg chamfer on the top back edge, 1 mm flat
SLIDE = dict(l=550, h=45, t=12.7, y0=4, setback=11)
WHEEL = dict(r=15, w=10, x=(240, 250), z=-70)   # PU wheel D30 x 10 with 608 bearing on an M8 bolt
WBLOCK = dict(x=(213.9, 231.9), y=(3, 31), z=(-87, -53), hole_y=12)    # plywood 18, glued into the tray cut-out
WCUT = dict(x=(213.9, 250), z=(-87, -53))       # tray cut-out per side
SENS_BLOCK = dict(x=(203, 225), y=(15, 75), z=(-33.5, -15.5))           # right, sensor on its front face
SENSOR = dict(x=(204, 224), y=(29.5, 60.5), z=(-15.5, -4.5))            # E3Z body 20 x 31 x 11, beam y 45
REFL_BLOCK = dict(x=(-220, -202), y=(15, 75), z=(-48, -3))              # left, reflector on its inner face
REFL = dict(x=(-202, -195), y=(25, 65), z=(-43, -3))   # flush with K's front edge; the beam (z -10) hits 7 mm in
BEAM = dict(y=45, z=-10)
ANGLES_V = [245, 330]                           # VEDDINGE steel angles, y of their lower edge (17 mm wide)
ANGLES_F = [640, 760]                           # fascia steel angles
SHIMS_Y = [(235, 275), (570, 610)]
DOWELS_LEG = [60, 180]                          # y of the leg dowels (D6), on the cheek front edge
ROD = dict(l=486, P1=(54.3, 163.3))             # 8 x 8 steel rod at the front-arm pivot (depth, height)
MOUNT_F = (58.9, 469.8)                         # actuator top pivot (depth, height) on the left cheek
LEVER_C0 = (101.8, 248.9)                       # actuator bottom pivot when closed
FAN = dict(x=-120, y=700, hole=115, pitch=105)
CABLE_HOLE = dict(x=200, y=740, d=45)
STATION = dict(w=457, d=340, h=590)
DOCK_MAX = 540


def mx(x0, x1, side):
    """mirror an x range to the left (-1) or right (+1) side."""
    return (x0, x1) if side > 0 else (-x1, -x0)


# ---------------------------------------------------------------- builders
class Build:
    def __init__(self, sc=None):
        self.sc = sc or Scene()

    # --- carcass
    def metod(self, st='old', back=True, rails=True, bottom=False, back_holes=True, sides=(-1, 1)):
        sc = self.sc
        for s in sides:
            x0, x1 = mx(282, 300, s)
            sc.box(x0, x1, 0, H, -DEPTH, 0, st)
        if rails:
            sc.box(-282, 282, H - 18, H, -90, 0, st)
            sc.box(-282, 282, H - 18, H, -DEPTH, -DEPTH + 90, st)
        if back:
            sc.box(-282, 282, 0, H - 18, -DEPTH, -DEPTH + 3, st)
            if back_holes:
                sc.disc((FAN['x'], FAN['y'], -DEPTH + 3), (0, 0, 1), FAN['hole'] / 2, style='hole', lift=0.3)
                sc.disc((CABLE_HOLE['x'], CABLE_HOLE['y'], -DEPTH + 3), (0, 0, 1), CABLE_HOLE['d'] / 2, style='hole', lift=0.3)
        if bottom:
            sc.box(-282, 282, 0, 18, -DEPTH + 3, 0, bottom if isinstance(bottom, str) else st)

    def slides_fixed(self, st='old'):
        for s in (-1, 1):
            x0, x1 = mx(282 - SLIDE['t'], 282, s)
            self.sc.box(x0, x1, SLIDE['y0'], SLIDE['y0'] + SLIDE['h'], -SLIDE['setback'] - SLIDE['l'], -SLIDE['setback'], st)

    def worktop(self, st='old'):
        self.sc.box(-300, 300, H, H + TOP['t'], TOP['front'] - TOP['d'], TOP['front'], st)

    def fascia(self, st='old', angles=False, groove=True):
        sc = self.sc
        y0, y1 = FASCIA['y0'], FASCIA['y0'] + FASCIA['h']
        sc.box(-298, 298, y0, y1, 0, 18, st)
        sc.disc((FASCIA['btn_x'], y0 + FASCIA['h'] / 2, 18), (0, 0, 1), FASCIA['btn_d'] / 2, style='hole')
        if angles:
            for s in (-1, 1):
                for ya in ANGLES_F:
                    xa0, xa1 = mx(252, 282, s)
                    sc.box(xa0, xa1, ya, ya + 17, -2, 0, angles if isinstance(angles, str) else st)
                    xb0, xb1 = mx(280, 282, s)
                    sc.box(xb0, xb1, ya, ya + 17, -30, 0, angles if isinstance(angles, str) else st)

    # --- drawer (d = pulled out)
    def tray(self, d=0, st='old', notch=True, cutouts=True):
        sc = self.sc
        y0, y1 = TRAY['y0'], TRAY['y0'] + TRAY['t']
        w2 = TRAY['w'] / 2; nw = NOTCH['w'] / 2; nd = NOTCH['d']
        # top/bottom split into strips that share one face id each (no lines on the flat top)
        top_id, bot_id = sc.new_fid(), sc.new_fid()
        rects = []
        if notch:
            rects += [(-w2, -nw, -nd, 0), (nw, w2, -nd, 0), (-w2, w2, -TRAY['d'], -nd)]
        else:
            rects += [(-w2, w2, -TRAY['d'], 0)]
        cut = [(mx(*WCUT['x'], s), WCUT['z']) for s in (-1, 1)] if cutouts else []

        def minus_cuts(r):
            xa, xb, za, zb = r
            out = [r]
            for (cx0, cx1), (cz0, cz1) in cut:
                nxt = []
                for (a, b, c, e) in out:
                    if cx1 <= a or cx0 >= b or cz1 <= c or cz0 >= e:
                        nxt.append((a, b, c, e)); continue
                    if c < cz0: nxt.append((a, b, c, cz0))
                    if e > cz1: nxt.append((a, b, cz1, e))
                    if a < cx0: nxt.append((a, cx0, max(c, cz0), min(e, cz1)))
                    if b > cx1: nxt.append((cx1, b, max(c, cz0), min(e, cz1)))
                out = nxt
            return out
        pieces = []
        for r in rects:
            pieces += minus_cuts(r)
        for (a, b, c, e) in pieces:
            sc.poly([(a, y1, e + d), (b, y1, e + d), (b, y1, c + d), (a, y1, c + d)], st, fid=top_id)
            sc.poly([(a, y0, c + d), (b, y0, c + d), (b, y0, e + d), (a, y0, e + d)], st, fid=bot_id)
        # edges: walk the outline faces (vertical) - outer + notch + cut-outs
        def wall(p, q):
            (xa, za), (xb, zb) = p, q
            sc.poly([(xa, y0, za + d), (xb, y0, zb + d), (xb, y1, zb + d), (xa, y1, za + d)], st)
        if notch:
            outline = [(-w2, 0), (-nw, 0), (-nw, -nd), (nw, -nd), (nw, 0), (w2, 0), (w2, -TRAY['d']), (-w2, -TRAY['d'])]
        else:
            outline = [(-w2, 0), (w2, 0), (w2, -TRAY['d']), (-w2, -TRAY['d'])]
        for i in range(len(outline)):
            wall(outline[i], outline[(i + 1) % len(outline)])
        for (cx0, cx1), (cz0, cz1) in cut:
            box = [(cx0, cz1), (cx1, cz1), (cx1, cz0), (cx0, cz0)]
            for i in range(4):
                wall(box[i], box[(i + 1) % 4])

    def wedge(self, d=0, st='old'):
        prof = [(0, TRAY['y0']), (0, TRAY['y0'] + WEDGE['toe']), (-WEDGE['d'], TRAY['y0'] + WEDGE['back']), (-WEDGE['d'], TRAY['y0'])]
        self.sc.prism(prof, lambda u, v, t: (t, v, u + d), -WEDGE['w'] / 2, WEDGE['w'] / 2, st)

    def cheeks(self, d=0, st='old', sides=(-1, 1)):
        prof = [(-z, y + 15) for z, y in CHEEK]
        for s in sides:
            x0, x1 = mx(*CHEEK_X, s)
            self.sc.prism(prof, lambda u, v, t: (t, v, u + d), x0, x1, st)

    def rails(self, d=0, st='old'):
        for s in (-1, 1):
            x0, x1 = mx(*CHEEK_X, s)
            self.sc.box(x0, x1, 15, 15 + RAIL['h'], -565 + d, -250 + d, st)

    def toprail(self, d=0, st='old'):
        self.sc.box(-251, 251, 622 - TOPRAIL['h'], 622, -18 + d, 0 + d, st)

    def shims(self, d=0, st='old'):
        for s in (-1, 1):
            x0, x1 = mx(*CHEEK_X, s)
            for (a, b) in SHIMS_Y:
                self.sc.box(x0, x1, a, b, 0 + d, 2 + d, st)
        self.sc.box(-30, 30, 582, 622, 0 + d, 2 + d, st)

    def slides_moving(self, d=0, st='old'):
        for s in (-1, 1):
            x0, x1 = mx(269, 274, s)
            self.sc.box(x0, x1, 9, 44, -561 + d, -11 + d, st)

    def vedd(self, d=0, st='old', handle=True, hst=None):
        sc = self.sc
        sc.box(-VEDD['w'] / 2, VEDD['w'] / 2, VEDD['y0'], VEDD['y0'] + VEDD['h'], 2 + d, 18 + d, st)
        if handle:
            h = hst or st
            sc.box(-50, 50, HANDLE['y'] - 12, HANDLE['y'] + 12, 30 + d, 36 + d, h)
            for xh in (-HANDLE['hole'] / 2, HANDLE['hole'] / 2):
                sc.box(xh - 5, xh + 5, HANDLE['y'] - 6, HANDLE['y'] + 6, 18 + d, 30 + d, h)

    def vedd_angles(self, d=0, st='old'):
        for s in (-1, 1):
            for ya in ANGLES_V:
                xa0, xa1 = mx(221, 251, s)
                self.sc.box(xa0, xa1, ya, ya + 17, 0 + d, 2 + d, st)
                xb0, xb1 = mx(249, 251, s)
                self.sc.box(xb0, xb1, ya, ya + 17, -30 + d, 0 + d, st)

    def legs(self, d=0, st='old'):
        for s in (-1, 1):
            x0, x1 = mx(LEG['x_in'], LEG['x_in'] + LEG['w'], s)
            self.sc.box(x0, x1, LEG['y0'], LEG['y0'] + LEG['h'], 0 + d, 18 + d, st)

    def door(self, d=0, st='old', lift=0.0, out=0.0):
        y0 = DOOR['y0'] + lift
        prof = [(0 + out, y0), (18 + out, y0), (18 + out, y0 + DOOR['h']), (18 - 1 + out, y0 + DOOR['h']),
                (out, y0 + DOOR['h'] - DOOR['cham'])]
        self.sc.prism(prof, lambda u, v, t: (t, v, u + d), -DOOR['w'] / 2, DOOR['w'] / 2, st)

    def modules(self, d=0, st='old'):
        # simplified wall plates of the printed parallel-lift modules (real shape: doors/parallel_print.png)
        prof = [(0, 17), (-48, 17), (-48, 33), (-92, 33), (-92, 17), (-160, 17), (-160, 120), (-110, 230), (0, 230)]
        for s in (-1, 1):
            x0, x1 = mx(229, 251, s)
            self.sc.prism(prof, lambda u, v, t: (t, v, u + d), x0, x1, st)

    def rod(self, d=0, st='old'):
        zc, yc = -ROD['P1'][0], ROD['P1'][1]
        self.sc.box(-ROD['l'] / 2, ROD['l'] / 2, yc - 4, yc + 4, zc - 4 + d, zc + 4 + d, st)

    def mount(self, d=0, st='old'):
        self.sc.box(-251, -237, 456, 524, -68 + d, -11 + d, st)

    def actuator(self, d=0, st='old'):
        a = (-222.0, MOUNT_F[1], -MOUNT_F[0] + d)
        b = (-222.0, LEVER_C0[1], -LEVER_C0[0] + d)
        cyl_between(self.sc, a, b, 13, st)

    def wheels(self, d=0, st='old', blocks=True, bst=None):
        sc = self.sc
        for s in (-1, 1):
            x0, x1 = mx(*WHEEL['x'], s)
            sc.cylinder((0, 15, WHEEL['z'] + d), 'x', WHEEL['r'], x0, x1, n=40, style=st)
            if blocks:
                bx0, bx1 = mx(*WBLOCK['x'], s)
                sc.box(bx0, bx1, *WBLOCK['y'], WBLOCK['z'][0] + d, WBLOCK['z'][1] + d, bst or st)
                hx0, hx1 = mx(208.6, 213.9, s)
                sc.cylinder((0, 15, WHEEL['z'] + d), 'x', 6.5, hx0, hx1, n=6, style='dark')
                nx0, nx1 = mx(231.9, 238.4, s)
                sc.cylinder((0, 15, WHEEL['z'] + d), 'x', 7.2, nx0, nx1, n=6, style='dark')

    def wheel_blocks(self, d=0, st='old'):
        for s in (-1, 1):
            bx0, bx1 = mx(*WBLOCK['x'], s)
            self.sc.box(bx0, bx1, *WBLOCK['y'], WBLOCK['z'][0] + d, WBLOCK['z'][1] + d, st)

    def beam_blocks(self, d=0, st='old', parts=True):
        sc = self.sc
        sc.box(*SENS_BLOCK['x'], *SENS_BLOCK['y'], SENS_BLOCK['z'][0] + d, SENS_BLOCK['z'][1] + d, st)
        sc.box(*REFL_BLOCK['x'], *REFL_BLOCK['y'], REFL_BLOCK['z'][0] + d, REFL_BLOCK['z'][1] + d, st)
        if parts:
            sc.box(*SENSOR['x'], *SENSOR['y'], SENSOR['z'][0] + d, SENSOR['z'][1] + d, 'dark')
            sc.box(*REFL['x'], *REFL['y'], REFL['z'][0] + d, REFL['z'][1] + d, 'red')

    def station(self, d=0, st='ghost'):
        self.sc.box(-STATION['w'] / 2, STATION['w'] / 2, 15, 15 + STATION['h'], -565 + d, -565 + STATION['d'] + d, st)

    def drawer(self, d=0, st='old', door=True, door_st=None, modules=True):
        self.tray(d, st); self.wedge(d, st); self.cheeks(d, st); self.rails(d, st); self.toprail(d, st)
        self.slides_moving(d, st); self.vedd(d, st); self.legs(d, st); self.wheels(d, st)
        import variant as VR, doorgeo as DG
        if VR.v()['beam']:
            self.beam_blocks(d, st)
        DG.drawer_door(self, d, st, door, door_st, modules)


def cyl_between(sc, a, b, r, st, n=24):
    import numpy as np
    a = np.asarray(a, float); b = np.asarray(b, float)
    ax = b - a; L = np.linalg.norm(ax); ax /= L
    t = np.array([1.0, 0, 0]) if abs(ax[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(ax, t); u /= np.linalg.norm(u); v = np.cross(ax, u)
    ring = lambda c: [c + r * (math.cos(2 * math.pi * i / n) * u + math.sin(2 * math.pi * i / n) * v) for i in range(n)]
    A, B = ring(a), ring(b)
    sc.poly(A[::-1], st); sc.poly(B, st)
    side = sc.new_fid()
    for i in range(n):
        j = (i + 1) % n
        sc.poly([A[i], A[j], B[j], B[i]], st, fid=side)
