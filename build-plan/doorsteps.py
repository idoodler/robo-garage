"""Door steps for VIPPA (up & over), FÄLLA (flap out) and HISSA (lift door). LYFTA keeps steps.p_s12..p_s14."""
import math
from reportlab.lib.units import mm
import geometry as G
from pdfkit import *
from sheet2d import Sheet
from plan import put
from steps import panel, dashed_arrow, tag_at, let_at, note
import variant as VR
import doorgeo as DG

hn = VR.hn
W2 = PW - 2 * M


def base(b, st='old', sides=(-1, 1), vedd=True, beam=True):
    b.tray(0, st); b.wedge(0, st); b.cheeks(0, st, sides=sides); b.toprail(0, st); b.wheels(0, st)
    if sides == (-1, 1):
        b.rails(0, st)
    else:
        b.sc.box(-269, -251, 15, 47, -565, -250, st)
    b.legs(0, st)
    if vedd:
        b.vedd(0, st)
    if beam and VR.v()['beam']:
        b.beam_blocks(0, st)


def label_at(c, p, s, dx, dy, bold=True, color=BLACK, size=8):
    q = (p[0] + dx, p[1] + dy)
    leader(c, (q[0] + (-1 * mm if dx > 0 else 1 * mm), q[1] + 1 * mm), p)
    text(c, q[0], q[1], s, size, bold=bold, color=color, anchor='l' if dx > 0 else 'r')


def actuator_panel(c, pg, y1, h1, n, bolt, lines, warn=None):
    """step 15 (VIPPA, FÄLLA): top mount + actuator on the left cheek"""
    panel(c, n, M, y1, W2, h1, 'Actuator (left cheek)', sep=False)

    def sc(b):
        b.tray(0, 'old'); b.cheeks(0, 'old', sides=(-1,))
        b.sc.box(-269, -251, 15, 47, -565, -250, 'old')
        DG.door_parts(b, 0, 'old', sides=(-1,))
        if VR.KEY == 'FÄLLA':
            b.sc.box(-246, -100, 17, 224, 0, 18, 'old')
        DG.mount(b, 0, 'new'); DG.actuator(b, 0, 'new')
    tp = put(c, sc, M + 4 * mm, y1 + 4 * mm, 92 * mm, h1 - 16 * mm, az=-62, el=12, px=0.7)
    u0, yb = DG.MOUNT_BOLT[VR.KEY]
    p = tp((-237, yb + 30, -u0 - 10))
    label_at(c, p, 'top mount', 22 * mm, 6 * mm)
    p = tp((-226, yb - 120, -u0 - 25))
    label_at(c, p, 'actuator', 22 * mm, -2 * mm)
    a = tp((-237, yb, 0)); b_ = tp((-237, yb, -u0))
    dim(c, a, b_, '%.0f' % u0, off=-6 * mm, size=7.5, bold=True, inside=u0 > 20)
    bx = M + 108 * mm
    y = y1 + h1 - 20 * mm
    hwtag(c, bx, y, hn('s4x25'), 3); hwtag(c, bx + 22 * mm, y, hn('m6'), 2)
    yy = note(c, bx, y - 9 * mm, lines, size=8)
    if warn:
        callout_box(c, bx - 2 * mm, y1 + 4 * mm, PW - M - bx + 2 * mm, 17 * mm, None, warn=True)
        for i, ln in enumerate(warn):
            text(c, bx + 1 * mm, y1 + 15.5 * mm - i * 4.3 * mm, ln, 8, bold=i == 0, color=RED)


# ====================================================================== VIPPA (up & over)
def p_v13(c, pg):
    y0 = 18 * mm; h = PH - M - y0
    panel(c, 13, M, y0, W2, h, 'Door modules + tracks (from the robot side)', sep=False)

    for i, s_ in enumerate((-1, 1)):
        def sc(b, s_=s_):
            x0, x1 = (-269, -140) if s_ < 0 else (140, 269)
            b.sc.box(x0, x1, 3, 15, -330, 0, 'old')
            b.cheeks(0, 'old', sides=(s_,))
            b.sc.box(298 * s_, 249 * s_, 17, 225, 0, 18, 'old')
            DG.door_parts(b, 0, 'new', sides=(s_,))
        x = M + i * W2 / 2
        tp = put(c, sc, x + 4 * mm, y0 + 72 * mm, W2 / 2 - 10 * mm, h - 92 * mm, az=-122 if s_ < 0 else 122, el=20, px=1.2)
        text(c, x + W2 / 4, y0 + h - 18 * mm, 'LEFT cheek: module with lever' if s_ < 0 else 'RIGHT cheek: module', 9, bold=True, anchor='c')
        label_at(c, tp((251 * s_ - 3 * s_, 140, -92)), 'track', 12 * mm if s_ < 0 else -12 * mm, 18 * mm)
        label_at(c, tp((251 * s_ - 3 * s_, 70, -130)), 'plate', 16 * mm if s_ < 0 else -16 * mm, -14 * mm)
    # printed template sketch (left cheek, front edge on the left)
    bx, by = M, y0 + 8 * mm
    frame(c, bx, by, 42 * mm, 56 * mm, lw=0.8, color=BLACK, radius=1 * mm, fill=(1, 1, 1))
    text(c, bx + 21 * mm, by + 50 * mm, 'upover_template.stl', 7.5, bold=True, anchor='c')
    s = Sheet(c, bx + 2 * mm, by + 4 * mm, 38 * mm, 42 * mm, (-195, -10, 25, 175), pad=2 * mm)
    holes = [(-p[0], p[1]) for p in DG.UO['SCREWS']] + [(-p[0], p[1]) for p in DG.UO['TRK_SCREWS']]
    from shapely.geometry import MultiPoint
    g = MultiPoint([(x, y - 15) for x, y in holes]).buffer(12).convex_hull
    s.poly(list(g.exterior.coords)[:-1], fill=(0.96, 0.96, 0.96), lw=0.8)
    for x, y in holes:
        s.line(x - 6, y - 15, x + 6, y - 15, lw=0.8); s.line(x, y - 21, x, y - 9, lw=0.8)
    s.line(0, -8, 0, 170, lw=1.2, color=BLUE, dash=(3, 2)); s.line(-190, 0, 20, 0, lw=1.0)
    s.label(-4, 158, 'front edge', 6, color=BLUE, anchor='r')
    s.label(-190, -12, 'tray', 6, color=GREY, anchor='l')
    note(c, bx + 48 * mm, by + 54 * mm, [('1  Print upover_template.stl (right cheek shown).', True),
                                         ('2  Hold it on the cheek inside face:', True), '    front edge against the back of leg E,',
                                         '    bottom edge on the tray.', '    Left cheek: turn it over like a page.',
                                         ('3  Pre-drill the 4 plate + 3 track holes Ø3.', True),
                                         ('4  Modules on: 4 screws %d (4 × 20) each,' % hn('s4x20'), True), '    from the robot side.',
                                         ('5  Tracks over the pegs, slot to the robot:', True),
                                         '    3 screws %d (3 × 16) each. A little grease' % hn('s3x16'), '    in the slot.'], size=8.2)
    hwtag(c, PW - M - 48 * mm, y0 + 10 * mm, hn('s4x20'), 8); hwtag(c, PW - M - 24 * mm, y0 + 10 * mm, hn('s3x16'), 6)
    footer(c, pg)


def p_v14(c, pg):
    y0 = PH / 2 + 2 * mm; h = PH - M - y0
    panel(c, 14, M, y0, W2, h, 'Door D on the brackets')

    def sc(b):
        base(b)
        DG.door_parts(b, 0, 'old'); DG.panel(b, 0, 'new')
    tp = put(c, sc, M, y0 + 6 * mm, 106 * mm, h - 18 * mm, az=-24, el=12, px=0.62)
    let_at(c, tp((-120, 120, 18)), 'D', dx=-14 * mm, dy=-8 * mm)
    bx = M + 112 * mm
    hwtag(c, bx, y0 + h - 20 * mm, hn('s35x16'), 6)
    icon(c, 'glue', bx + 26 * mm, y0 + h - 27 * mm, 11 * mm)
    text(c, bx + 39 * mm, y0 + h - 21 * mm, 'PU glue', 7.5, bold=True)
    note(c, bx, y0 + h - 34 * mm, [('Hold the door closed and flush.', True), 'Brackets: bottom edge 23 mm', 'above the door\'s bottom edge,',
                                    'outer face = door side edge.', '', 'Sand the PETG flange, PU glue', 'or epoxy on the flange face.', '',
                                    '3 screws %d per bracket at 45°' % hn('s35x16'), 'from the robot side (pre-drill', 'Ø2.5).'], size=8)
    y1 = 18 * mm; h1 = y0 - y1 - 4 * mm
    u0, yb = DG.MOUNT_BOLT['VIPPA']
    actuator_panel(c, pg, y1, h1, 15, (u0, yb), [
        ('Mount bolt: %.0f behind the cheek' % u0, True), ('front edge, %.0f above the tray' % (yb - 15), True),
        '(mark on page 6). 3 screws %d' % hn('s4x25'), 'in its slots, not tight yet.', '',
        'Rod eye with the printed spacer', 'on the lever (nyloc nut in the', 'hex pocket), top eye on the', 'mount boss (M6).', '',
        ('Retract fully, slide the mount', True), ('until the door is just shut, tighten.', True)],
        warn=['Never push or pull the closed', 'door by hand: move it with the', 'actuator only.'])
    footer(c, pg)


# ====================================================================== FÄLLA (flap out)
def p_f13(c, pg):
    y0 = 18 * mm; h = PH - M - y0
    panel(c, 13, M, y0, W2, h, 'Flap D on the piano hinge', sep=False)

    def sc(b):
        base(b, beam=False)
        b.sc.box(-246, 246, 17, 224, 0, 18, 'new')
        DG.hinge(b, 0, 'new')
    tp = put(c, sc, M, y0 + 92 * mm, W2, h - 108 * mm, az=-24, el=10, px=0.95)
    let_at(c, tp((-120, 110, 18)), 'D', dx=-14 * mm, dy=-10 * mm)
    label_at(c, tp((150, 232, 19)), 'piano hinge (front)', 20 * mm, 14 * mm)
    # side section: closed + open
    sx, sy = M, y0 + 6 * mm
    text(c, sx, sy + 76 * mm, 'Side section (front on the right)', 8.5, bold=True)
    s = Sheet(c, sx, sy, 104 * mm, 72 * mm, (-60, -10, 260, 330), pad=3 * mm)
    s.line(-60, 0, 260, 0, lw=1.0)
    s.rect(-60, 3, 0, 15, fill=(0.92, 0.92, 0.92), lw=0.6)                                     # tray
    s.rect(2, 225, 18, 330, fill=(1, 1, 1), lw=1.0); s.label(10, 300, 'V', 7, bold=True)        # VEDDINGE
    s.rect(0, 17, 18, 224, fill=(1, 1, 1), lw=1.3); s.label(9, 120, 'D', 8, bold=True)
    s.rect(20.5, 204.5, 227.5, 222.5, fill=None, lw=0.8, dash=(3, 2))                           # open
    s.circle(20, 224.5, 2.4, fill=(0.5, 0.5, 0.5), cross=False)
    s.rect(18, 210, 19.2, 239, fill=(0.5, 0.5, 0.5), lw=0.3)
    s.label(80, 236, 'open: level, 207 out', 6.5, color=GREY, anchor='l')   # right of the 1 mm dimension
    arc = [(20 + 207 * math.sin(math.radians(a)), 224.5 - 207 * math.cos(math.radians(a))) for a in range(5, 86, 10)]
    for p0, p1 in zip(arc, arc[1:]):
        s.line(p0[0], p0[1], p1[0], p1[1], lw=0.5, color=GREY, dash=(2, 2))
    s.dim((18, 224), (18, 225), '1', off=-10 * mm, size=6.5, inside=False)
    s.line(22, 227, 40, 262, lw=0.4, color=GREY); s.label(42, 264, 'hinge axis', 6.5, color=GREY, anchor='l')
    tx = M + 112 * mm
    note(c, tx, y0 + 84 * mm, [('Piano hinge 490 (page 10) on', True), ('the FRONT:', True), 'upper leaf on VEDDINGE\'s', 'bottom edge, lower leaf on the',
                               'flap\'s top edge, knuckle in the', '1 mm gap.', '',
                               ('Flap between the legs:', True), '3 mm each side, bottom flush', 'with the legs (17 above the floor).', '',
                               'Pre-drill Ø2 for the hinge screws', '(they come with the hinge).', '',
                               ('Check: it swings up and out', True), ('to level, touching nothing.', True)], size=8.2)
    footer(c, pg)


def p_f14(c, pg):
    y0 = PH / 2 + 2 * mm; h = PH - M - y0
    panel(c, 14, M, y0, W2, h, 'Lever on the flap (from the robot side)')

    def sc(b):
        base(b, sides=(-1,), vedd=True, beam=False)
        b.sc.box(-246, 246, 17, 224, 0, 18, 'old')
        DG.door_parts(b, 0, 'new', sides=(-1,))
    tp = put(c, sc, M, y0 + 6 * mm, 108 * mm, h - 18 * mm, az=-140, el=20, px=0.62)
    label_at(c, tp((-237, 280, -14)), 'lever', 18 * mm, 8 * mm)
    bx = M + 112 * mm
    hwtag(c, bx, y0 + h - 20 * mm, hn('s35x25'), 3)
    note(c, bx, y0 + h - 30 * mm, [('Lever on the flap\'s back:', True), 'outer face 3 mm from the flap\'s', 'LEFT edge (seen from the front),',
                                    'lower end 80 mm below the', 'flap\'s top edge (page 9).', '',
                                    '3 screws %d (3.5 × 25).' % hn('s35x25'), 'Pre-drill Ø2.5, 12 deep:', ('not through the flap!', True)], size=8)
    y1 = 18 * mm; h1 = y0 - y1 - 4 * mm
    u0, yb = DG.MOUNT_BOLT['FÄLLA']
    actuator_panel(c, pg, y1, h1, 15, (u0, yb), [
        ('Mount bolt: %.0f behind the cheek' % u0, True), ('front edge, %.0f above the tray' % (yb - 15), True),
        '(mark on page 6). 3 screws %d' % hn('s4x25'), 'in its slots, not tight yet.', '',
        'Top eye on the mount boss (M6),', 'rod eye on the robot side of', 'the lever pin (M6, washer', 'between).', '',
        ('Retract fully, slide the mount', True), ('until the flap just closes, tighten.', True)])
    footer(c, pg)


# ====================================================================== HISSA (lift door)
def p_h12(c, pg):
    y0 = PH / 2 + 2 * mm; h = PH - M - y0
    panel(c, 12, M, y0, W2, h, 'Saddle on the lift panel D (on the bench)')

    def sc(b):
        b.sc.box(-248, 248, 15, 235, -10, -4, 'old')
        DG.parts(b, 'ld_saddle', 21, 51, -1, 'new')
    tp = put(c, sc, M, y0 + 6 * mm, 106 * mm, h - 18 * mm, az=-150, el=22, px=0.55)
    label_at(c, tp((-215, 270, -30)), 'saddle', -22 * mm, 4 * mm)
    let_at(c, tp((60, 120, -10)), 'D', dx=12 * mm, dy=-10 * mm)
    text(c, M + 2 * mm, y0 + 8 * mm, 'seen from the back', 7, color=GREY)
    bx = M + 112 * mm
    hwtag(c, bx, y0 + h - 20 * mm, hn('m3'), 1)
    note(c, bx, y0 + h - 30 * mm, [('Saddle over the panel\'s top', True), ('LEFT corner (seen from the front):', True),
                                    'thin lip on the front, plate +', 'cup on the back.', '',
                                    'Centre 33 mm from the left', 'edge (hole: page 9).', '',
                                    'Drill Ø3.4 through the panel,', 'M3 × 16 bolt %d + nut.' % hn('m3')], size=8.2)
    y1 = 18 * mm; h1 = y0 - y1 - 4 * mm
    panel(c, 13, M, y1, W2, h1, 'Channels + panel (from the robot side)', sep=False)

    def sc13(b):
        base(b, vedd=False, beam=False)
        for s_ in (-1, 1):
            DG.channels(b, s_, 0, 'new')
        b.sc.box(-248, 248, 15, 235, -10, -4, 'new')
        DG.parts(b, 'ld_saddle', 21, 51, -1, 'new')
    tp = put(c, sc13, M, y1 + 4 * mm, 106 * mm, h1 - 16 * mm, az=145, el=24, px=0.62)
    label_at(c, tp((246, 300, -7)), 'channels', -12 * mm, 10 * mm)
    let_at(c, tp((0, 120, -10)), 'D', dx=10 * mm, dy=-12 * mm)
    bx = M + 112 * mm
    hwtag(c, bx, y1 + h1 - 20 * mm, hn('s35x16'), 12)
    note(c, bx, y1 + h1 - 30 * mm, [('1  Lower channels on the tray,', True), '    against the cheek inside face,', '    front edge 2 mm behind the',
                                     '    cheek front edge. 3 screws %d.' % hn('s35x16'),
                                     ('2  Panel into the lower channels', True), '    (saddle at the back, top left).',
                                     ('3  Upper channels: slide them', True), '    down over the panel edges onto', '    the lower ones, filament in the',
                                     '    end holes, 3 screws each.', '', ('Check: the panel slides up and', True), ('drops back by itself.', True)], size=8)
    footer(c, pg)


def p_h14(c, pg):
    y0 = PH / 2 + 2 * mm; h = PH - M - y0
    panel(c, 14, M, y0, W2, h, 'Actuator: foot + clamp (left)')

    def sc(b):
        b.tray(0, 'old'); b.wedge(0, 'old'); b.cheeks(0, 'old', sides=(-1,)); b.wheels(0, 'old')
        DG.channels(b, -1, 0, 'old')
        b.sc.box(-248, 248, 15, 235, -10, -4, 'old')
        DG.parts(b, 'ld_saddle', 21, 51, -1, 'old')
        DG.parts(b, 'ld_foot', 26, 46, -1, 'new'); DG.parts(b, 'ld_clamp', 0, 50, -1, 'new')
        DG.actuator(b, 0, 'new')
    tp = put(c, sc, M, y0 + 6 * mm, 106 * mm, h - 18 * mm, az=-128, el=18, px=0.7)
    label_at(c, tp((-215, 26, -32)), 'foot', -16 * mm, -4 * mm)
    label_at(c, tp((-230, 171, -40)), 'clamp', -18 * mm, 6 * mm)
    label_at(c, tp((-215, 100, -32)), 'actuator', 18 * mm, 2 * mm)
    bx = M + 112 * mm
    hwtag(c, bx, y0 + h - 20 * mm, hn('s4x16'), 4); hwtag(c, bx + 22 * mm, y0 + h - 20 * mm, hn('m6'), 1)
    note(c, bx, y0 + h - 30 * mm, [('Foot on the tray: centre 32', True), ('behind the cheek front edge,', True), ('36 from the left cheek.', True),
                                    '2 screws %d (page 7).' % hn('s4x16'), '',
                                    'Bottom eye into the foot:', 'M6 bolt %d + nut.' % hn('m6'), '',
                                    ('Clamp 145 above the tray,', True), 'notch over the channel:', '2 screws %d, zip tie round' % hn('s4x16'), 'the actuator.'], size=8)
    y1 = 18 * mm; h1 = y0 - y1 - 4 * mm
    panel(c, 15, M, y1, W2, h1, 'Check the lift', sep=False)
    s = Sheet(c, M, y1 + 4 * mm, 104 * mm, h1 - 16 * mm, (-140, -20, 60, 460), pad=3 * mm)
    s.line(-140, 0, 60, 0, lw=1.0)
    s.rect(-140, 3, 0, 15, fill=(0.92, 0.92, 0.92), lw=0.6); s.label(-136, 9, 'tray', 6, color=GREY, anchor='l')
    s.rect(0, 17, 18, 225, fill=(1, 1, 1), lw=0.8); s.label(9, 120, 'E', 7, bold=True)
    s.rect(2, 225, 18, 460, fill=(1, 1, 1), lw=0.8); s.label(10, 440, 'V', 7, bold=True)
    s.rect(-12, 15, -2, 395, fill=(0.88, 0.93, 1.0), lw=0.5, color=BLUE, dash=(2, 1.5))
    s.rect(-46, 30, -18, 255, fill=(0.85, 0.85, 0.85), lw=0.8); s.rect(-35, 255, -29, 264, fill=(0.6, 0.6, 0.6), lw=0.5)
    s.rect(-35, 264, -29, 411, fill=None, lw=0.5, dash=(2, 1.5))
    for dy, kw in ((0, dict(lw=1.2)), (147, dict(lw=0.8, dash=(3, 2)))):
        s.rect(-10, 15 + dy, -4, 235 + dy, fill=(1, 1, 1) if dy == 0 else None, **kw)
        for pts in DG.outline('ld_saddle'):
            s.poly([(-x, y + dy) for x, y in pts], fill=None, **kw)
    for key in ('ld_foot', 'ld_clamp'):
        for pts in DG.outline(key):
            s.poly([(-x, y) for x, y in pts], fill=(0.75, 0.85, 1.0), lw=0.6)
    s.dim((-7, 15), (-7, 162), '147', off=-9 * mm, size=7.5, bold=True)
    s.label(-80, 300, 'open', 6.5, color=GREY); s.label(-80, 120, 'closed', 6.5, color=GREY)
    s.label(40, 40, 'FRONT →', 6.5, bold=True)
    bx = M + 112 * mm
    note(c, bx, y1 + h1 - 20 * mm, [('Closed: the panel rests on the', True), ('tray, the rod tip 3 mm under', True), ('the saddle\'s cup.', True), '',
                                     'Actuator out: the panel rises', '147 mm. In: it drops back by its', 'own weight. It never pushes', 'down, so it cannot pinch.', '',
                                     ('No light barrier with HISSA:', True), 'Home Assistant "Beam type"', '= None (step 18).'], size=8)
    footer(c, pg)
