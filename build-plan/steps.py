"""Assembly steps 1-19 (IKEA style)."""
import math
from reportlab.lib.units import mm
import geometry as G
from geometry import Build, mx
from render3d import View, render
from pdfkit import *
from sheet2d import Sheet
from plan import put, scene_img, title
import variant as VR
import doorgeo as DG
hn = VR.hn


def panel(c, n, x, y, w, h, caption=None, sep=True):
    step_no(c, x, y + h - 11 * mm, n)
    if caption:
        text(c, x + (26 if n >= 10 else 17) * mm, y + h - 7.5 * mm, caption, 10.5, bold=True)
    xr = x + w
    for name in reversed(VR.door_steps().get(n, [])):
        xr -= modpill(c, xr, y + h - 7.5 * mm, name, 8.5, anchor='r') + 1.5 * mm
    if sep:
        c.setLineWidth(0.4); setstroke(c, LIGHT); c.line(x, y, x + w, y)


def dashed_arrow(c, a, b, color=BLACK):
    c.setLineWidth(0.7); setstroke(c, color); c.setDash(2.5, 1.8)
    c.line(a[0], a[1], b[0], b[1]); c.setDash()
    arrow_head(c, b[0], b[1], math.atan2(b[1] - a[1], b[0] - a[0]), 2.4 * mm, color)


def tag_at(c, p, num, qty, dx=8 * mm, dy=6 * mm):
    """hardware tag near page point p with a leader"""
    q = (p[0] + dx, p[1] + dy)
    leader(c, (q[0] - (1 * mm if dx > 0 else -1 * mm), q[1]), p)
    w = hwtag(c, q[0] if dx > 0 else q[0] - 9 * mm, q[1], num, qty)


def let_at(c, p, L, dx=-9 * mm, dy=6 * mm):
    q = (p[0] + dx, p[1] + dy)
    leader(c, q, p)
    letter(c, q[0], q[1], L)


def note(c, x, y, lines, size=8.5, lead=4.6 * mm, bold_first=False):
    for i, ln in enumerate(lines):
        b = bold_first and i == 0
        if isinstance(ln, tuple):
            ln, b = ln
        text(c, x, y - i * lead, ln, size, bold=b)
    return y - len(lines) * lead


# ---------------------------------------------------------------- page: steps 1 + 2
def p_s1(c, pg):
    W2 = PW - 2 * M
    # step 1
    y0 = PH / 2 + 4 * mm; h = PH - M - y0
    panel(c, 1, M, y0, W2, h, 'METOD frame – without bottom panel and legs')
    tp = put(c, lambda b: b.metod('new'), M, y0 + 8 * mm, 100 * mm, h - 24 * mm, az=-30, el=18, px=0.9)
    # bottom panel crossed out
    im, m = scene_img(lambda b: b.sc.box(-282, 282, 0, 18, -587, 0, 'new'), az=-30, el=30, px=0.5)
    tb = place_image(c, im, M + 108 * mm, y0 + h - 58 * mm, 44 * mm, 28 * mm, m)
    bigX(c, M + 112 * mm, y0 + h - 56 * mm, 36 * mm, 24 * mm)
    text(c, M + 130 * mm, y0 + h - 62 * mm, 'bottom panel', 7.5, color=GREY, anchor='c')
    im, m = scene_img(lambda b: (b.sc.cylinder((0, 0, 0), 'y', 18, 0, 70, 24, 'new'), b.sc.cylinder((0, 0, 0), 'y', 26, 0, 6, 24, 'new')), az=-30, el=20, px=0.6)
    place_image(c, im, M + 158 * mm, y0 + h - 58 * mm, 22 * mm, 28 * mm, m)
    bigX(c, M + 160 * mm, y0 + h - 56 * mm, 18 * mm, 24 * mm)
    text(c, M + 169 * mm, y0 + h - 62 * mm, 'legs', 7.5, color=GREY, anchor='c')
    # felt pads
    for xs in (-291, 291):
        for zs in (-560, -30):
            p = tp((xs, 0, zs))
            setfill(c, (0.3, 0.3, 0.3)); c.circle(p[0], p[1], 1.1 * mm, stroke=0, fill=1)
    tag_at(c, tp((291, 0, -30)), hn('felt'), 4, dx=10 * mm, dy=-4 * mm)
    note(c, M + 108 * mm, y0 + 52 * mm, ['Build the frame with the IKEA leaflet,', 'but leave out the bottom panel', 'and the legs.', '',
                                         'First cut the 2 holes in the', 'back panel (page 10).', '',
                                         'Check: both diagonals equal.', 'Felt pads under the sides.'], size=8.5)
    p = tp((-120, 700, -590))
    q = (p[0] - 20 * mm, p[1] + 17 * mm)
    leader(c, (q[0] + 1 * mm, q[1] + 1 * mm), p)
    text(c, q[0], q[1], 'back panel', 8, bold=True, anchor='r')
    text(c, q[0], q[1] - 3.6 * mm, 'holes first (page 10)', 7.5, color=GREY, anchor='r')
    # step 2
    y1 = 18 * mm; h1 = y0 - y1 - 4 * mm
    panel(c, 2, M, y1, W2, h1, 'Slides in the cabinet', sep=False)

    def sc2(b):
        b.metod('old', back_holes=False); b.slides_fixed('new')
    tp = put(c, sc2, M, y1 + 6 * mm, 92 * mm, h1 - 20 * mm, az=24, el=16, px=0.9)
    p = tp((282 - 6, 26, -300))
    leader(c, (p[0] + 14 * mm, p[1] + 16 * mm), p)
    text(c, p[0] + 15 * mm, p[1] + 16.5 * mm, 'slide 550', 8, bold=True)
    text(c, p[0] + 15 * mm, p[1] + 12.5 * mm, 'both sides ×2', 7.5, color=GREY)
    # detail: side view
    bx, by = M + 98 * mm, y1 + 34 * mm
    text(c, bx, by + 62 * mm, 'detail: front end, seen from inside', 7.5, color=GREY)
    s = Sheet(c, bx, by, 82 * mm, 58 * mm, (-30, -14, 120, 80), pad=3 * mm)
    s.line(-30, 0, 120, 0, lw=1.4)
    s.rect(0, 0, 120, 75, fill=(0.96, 0.96, 0.96), lw=0.6)
    s.line(0, 0, 0, 75, lw=1.2)
    s.rect(11, 4, 120, 49, fill=(1, 1, 1), lw=1.4)
    s.circle(40, 26.5, 2.5, fill=(0, 0, 0), cross=False)
    s.rect(30, 0, 60, 4, fill=(0.3, 0.3, 0.3), lw=0.4)
    s.dim((80, 0), (80, 4), '', off=-4 * mm, size=7.5, inside=False)
    s.label(96, 1, '4', 8, bold=True, anchor='l')
    s.dim((0, 62), (11, 62), '11', off=4 * mm, size=7.5, inside=False, bold=True)
    s.label(-4, 66, 'front edge', 6.5, color=GREY, anchor='r')
    s.label(85, 26, 'slide', 7, bold=True)
    s.label(45, -10, '4 mm spacer', 6.5, color=GREY)
    note(c, bx, by - 4 * mm, ['4 mm spacer on the floor under', 'the slide, 11 mm back from the', 'front edge. Same height both sides.',
                              'Screws: the ones with the slides.'], size=8)
    footer(c, pg)


# ---------------------------------------------------------------- page: steps 3 + 4
def p_s3(c, pg):
    W2 = PW - 2 * M
    y0 = PH / 2 + 4 * mm; h = PH - M - y0
    panel(c, 3, M, y0, W2, h, 'Fascia F with 4 steel angles')

    def sc3(b):
        b.metod('old', back_holes=False); b.slides_fixed('old'); b.fascia('new', angles='new')
    tp = put(c, sc3, M, y0 + 6 * mm, 98 * mm, h - 20 * mm, az=-28, el=16, px=0.9)
    let_at(c, tp((-150, 711, 18)), 'F', dx=-12 * mm, dy=8 * mm)
    a = tp((-300, 625, 18)); b_ = tp((-300, 0, 18))
    dim(c, b_, a, '625', off=7 * mm, size=8, bold=True)
    # detail top view of a corner
    bx, by = M + 104 * mm, y0 + h - 70 * mm
    s = Sheet(c, bx, by, 76 * mm, 52 * mm, (180, -70, 320, 40), pad=3 * mm)
    s.rect(282, -70, 300, 0, fill=(0.92, 0.92, 0.92), lw=0.8)           # METOD side (top view)
    s.rect(200, 0, 298, 18, fill=(1, 1, 1), lw=1.3)                    # fascia
    s.poly([(252, -2), (282, -2), (282, -30), (280, -30), (280, 0), (252, 0)], fill=(0.6, 0.6, 0.6), lw=0.6)
    s.label(240, 26, 'F', 8, bold=True); s.label(291, -60, 'METOD side', 6.5, color=GREY)
    s.dim((298, 18), (300, 18), '2', off=4 * mm, size=6.5, inside=False)
    s.label(225, -40, 'angle %d, seen from above' % hn('angle'), 6.5, color=GREY)
    tags_y = by - 2 * mm
    hwtag(c, bx, tags_y, hn('angle'), 4); hwtag(c, bx + 20 * mm, tags_y, hn('s35x16'), 8); hwtag(c, bx + 42 * mm, tags_y, hn('s35x12'), 8)
    note(c, bx, tags_y - 8 * mm, ['Bottom edge 625 above the floor,', '2 mm in from both sides, flush', 'with the METOD front edges.',
                                   '%d into the sides, %d into F (≤ 12!).' % (hn('s35x16'), hn('s35x12'))], size=8)
    # step 4
    y1 = 18 * mm; h1 = y0 - y1 - 4 * mm
    panel(c, 4, M, y1, W2, h1, 'Worktop W', sep=False)

    def sc4(b):
        b.metod('old', back_holes=False); b.slides_fixed('old'); b.fascia('old'); b.worktop('new')
    tp = put(c, sc4, M, y1 + 4 * mm, 98 * mm, h1 - 18 * mm, az=-28, el=22, px=0.9)
    let_at(c, tp((0, 828, -250)), 'W', dx=-14 * mm, dy=10 * mm)
    a = tp((300, 814, 0)); b_ = tp((300, 814, 34))
    dim(c, a, b_, '34', off=-6 * mm, size=8, bold=True)
    person(c, M + 112 * mm, y1 + h1 - 30 * mm); person(c, M + 119 * mm, y1 + h1 - 30 * mm)
    bx = M + 104 * mm
    hwtag(c, bx, y1 + h1 - 40 * mm, hn('s4x30'), 6)
    note(c, bx, y1 + h1 - 48 * mm, ['Front edge 34 mm in front of the', 'METOD sides (16 mm past the', 'fascia). Flush left and right.', '',
                                     'From below through the METOD', 'rails. Pre-drill Ø3, max 12 deep', '(tape on the drill bit).'], size=8)
    footer(c, pg)


# ---------------------------------------------------------------- page: step 5
def p_s5(c, pg):
    W2 = PW - 2 * M
    y0 = 18 * mm; h = PH - M - y0
    panel(c, 5, M, y0, W2, h, 'Tray T: wheel blocks H + ramp wedge G', sep=False)

    def sc5(b):
        b.tray(0, 'old')
        for s in (-1, 1):
            bx0, bx1 = mx(*G.WBLOCK['x'], s)
            b.sc.box(bx0, bx1, G.WBLOCK['y'][0] + 70, G.WBLOCK['y'][1] + 70, G.WBLOCK['z'][0], G.WBLOCK['z'][1], 'new')
        b.wedge(110, 'new')
        for xd in (-150, 0, 150):
            b.sc.cylinder((xd, 9, 0), 'z', 3, -60 + 110 + 0, -60 + 110 - 15, 16, 'new')
    tp = put(c, sc5, M, y0 + 70 * mm, W2, h - 90 * mm, az=-32, el=38, px=1.1)
    for s in (-1, 1):
        x0 = (G.WBLOCK['x'][0] + G.WBLOCK['x'][1]) / 2 * s
        dashed_arrow(c, tp((x0, 70, -70)), tp((x0, 34, -70)))
    dashed_arrow(c, tp((0, 9, 40)), tp((0, 9, 5)))
    let_at(c, tp((0, 12, 70)), 'G', dx=-26 * mm, dy=4 * mm)
    let_at(c, tp((222, 101, -70)), 'H', dx=12 * mm, dy=6 * mm)
    let_at(c, tp((-150, 15, -300)), 'T', dx=-14 * mm, dy=10 * mm)
    tag_at(c, tp((150, 9, 50)), hn('dowel'), 3, dx=14 * mm, dy=-8 * mm)
    icon(c, 'glue', PW - M - 30 * mm, y0 + h - 34 * mm, 13 * mm)
    icon(c, 'clamp', PW - M - 14 * mm, y0 + h - 34 * mm, 13 * mm)
    # section detail
    bx, by = M, y0 + 8 * mm
    s = Sheet(c, bx, by, 80 * mm, 56 * mm, (180, -12, 270, 45), pad=3 * mm)
    s.line(180, 0, 270, 0, lw=1.2)
    s.rect(180, 3, 213.9, 15, fill=(0.93, 0.93, 0.93), lw=0.8)
    s.rect(250, 3, 270, 15, fill=(0.93, 0.93, 0.93), lw=0.8)
    s.rect(213.9, 3, 231.9, 31, fill=(1, 1, 1), lw=1.3)
    s.circle(222.9, 15, 4, fill=(1, 1, 1))
    s.rect(251, 15, 269, 45, fill=(0.97, 0.97, 0.97), lw=0.5, dash=(2, 1.5))
    s.label(260, 30, 'A later', 6, color=GREY)
    s.label(195, 9, 'T', 7, bold=True); s.label(222.9, 24, 'H', 7, bold=True)
    s.dim((231.9, 3), (231.9, 15), '12', off=-3 * mm, size=6.5)
    s.dim((213.9, 31), (231.9, 31), '18', off=3 * mm, size=6.5)
    s.label(225, -9, 'section, right side (front view)', 6.5, color=GREY)
    note(c, bx + 84 * mm, by + 50 * mm, [('H: glue into the cut-outs, INNER side', True), ('of the hole (the wheel goes outside).', False),
                                         ('Bottom of H flush with the bottom of T.', False), ('Hole Ø8 across, towards the cheek.', False), ('', False),
                                         ('G: 3 dowels %d + glue into the notch.' % hn('dowel'), True), ('Thin edge at the front. Thick back', False),
                                         ('edge: top + bottom flush with T.', False), ('', False),
                                         ('Let the glue dry. Sand the joints flat:', False), ('the robot drives over them.', False)], size=8.2)
    footer(c, pg)


# ---------------------------------------------------------------- page: steps 6 + 7
def p_s6(c, pg):
    W2 = PW - 2 * M
    y0 = PH / 2 + 2 * mm; h = PH - M - y0
    panel(c, 6, M, y0, W2, h, 'Cheeks A + side rails B')

    def sc6(b):
        b.tray(0, 'old'); b.wedge(0, 'old'); b.wheel_blocks(0, 'old')
        b.cheeks(0, 'new'); b.rails(0, 'new')
    tp = put(c, sc6, M, y0 + 6 * mm, 112 * mm, h - 18 * mm, az=-34, el=24, px=0.75)
    let_at(c, tp((260, 400, -60)), 'A', dx=12 * mm, dy=6 * mm)
    let_at(c, tp((-260, 400, -60)), 'A', dx=-12 * mm, dy=6 * mm)
    let_at(c, tp((260, 40, -420)), 'B', dx=12 * mm, dy=8 * mm)
    bx = M + 116 * mm
    hwtag(c, bx, y0 + h - 22 * mm, hn('s4x25'), 20)
    icon(c, 'glue', bx + 32 * mm, y0 + h - 29 * mm, 11 * mm)
    note(c, bx, y0 + h - 34 * mm, [('Glue + screws %d from BELOW' % hn('s4x25'), True), 'through the tray (page 7):', '5 per cheek foot, 5 per rail.', '',
                                    ('Outer faces flush with', True), ('the tray edge!', True), 'Total width stays 538 mm', '(the slides need it).', '',
                                    'Countersink the heads flush.'], size=8.2)
    # flush detail
    s = Sheet(c, bx, y0 + 6 * mm, 60 * mm, 30 * mm, (230, -5, 300, 40), pad=2 * mm)
    s.rect(230, 3, 269, 15, fill=(0.93, 0.93, 0.93), lw=0.8); s.rect(251, 15, 269, 40, fill=(1, 1, 1), lw=1.2)
    s.line(269, -5, 269, 40, lw=0.6, color=GREEN, dash=(2, 1.5))
    s.label(240, 8, 'T', 6.5, bold=True); s.label(260, 26, 'A', 6.5, bold=True)
    check(c, s.P(276, 20)[0], s.P(276, 20)[1])
    # step 7
    y1 = 18 * mm; h1 = y0 - y1 - 4 * mm
    panel(c, 7, M, y1, W2, h1, 'Top rail C', sep=False)

    def sc7(b):
        b.tray(0, 'old'); b.wedge(0, 'old'); b.wheel_blocks(0, 'old'); b.cheeks(0, 'old'); b.rails(0, 'old')
        b.toprail(0, 'new')
    tp = put(c, sc7, M, y1 + 4 * mm, 112 * mm, h1 - 16 * mm, az=-34, el=24, px=0.75)
    let_at(c, tp((0, 622, -9)), 'C', dx=-14 * mm, dy=8 * mm)
    for s in (-1, 1):
        for v in (612, 592):
            p = tp((269 * s, v, -9))
            setfill(c, BLACK); c.circle(p[0], p[1], 0.9, stroke=0, fill=1)
    tag_at(c, tp((269, 602, -9)), hn('s4x40'), 4, dx=12 * mm, dy=4 * mm)
    a = tp((-251, 560, 0)); b_ = tp((251, 560, 0))
    dim(c, a, b_, '502', off=-5 * mm, size=8, bold=True)
    a = tp((-251, 60, 0)); b_ = tp((251, 60, 0))
    dim(c, a, b_, '502', off=-5 * mm, size=8, bold=True)
    bx = M + 116 * mm
    note(c, bx, y1 + h1 - 22 * mm, [('Flush with the cheek tops', True), ('and the front edges.', True), '',
                                     'Glue + 2 screws per side through', 'the cheeks (pre-drilled, page 6).', '',
                                     ('Check: 502 at the top =', True), ('502 at the bottom.', True), 'Measure the diagonals.'], size=8.2)
    footer(c, pg)


# ---------------------------------------------------------------- page: steps 8 + 9
def p_s8(c, pg):
    W2 = PW - 2 * M
    y0 = PH / 2 + 2 * mm; h = PH - M - y0
    panel(c, 8, M, y0, W2, h, 'Slides on the drawer')

    def sc8(b):
        b.tray(0, 'old'); b.wedge(0, 'old'); b.wheel_blocks(0, 'old'); b.cheeks(0, 'old'); b.rails(0, 'old'); b.toprail(0, 'old')
        b.slides_moving(0, 'new')
    tp = put(c, sc8, M, y0 + 6 * mm, 108 * mm, h - 18 * mm, az=-40, el=14, px=0.75)
    p = tp((274, 26, -300))
    leader(c, (p[0] - 22 * mm, p[1] - 12 * mm), p)
    text(c, p[0] - 23 * mm, p[1] - 13 * mm, 'drawer part of the slide, both sides', 8, bold=True, anchor='r')
    bx = M + 112 * mm
    text(c, bx, y0 + h - 18 * mm, 'detail: front end, outside', 7.5, color=GREY)
    s = Sheet(c, bx, y0 + h - 82 * mm, 68 * mm, 62 * mm, (-36, -14, 110, 80), pad=2 * mm)
    s.line(-36, 0, 110, 0, lw=1.3)
    s.rect(0, 3, 110, 15, fill=(0.93, 0.93, 0.93), lw=0.7)
    s.rect(0, 15, 110, 75, fill=(1, 1, 1), lw=0.7)
    s.rect(11, 9, 110, 44, fill=(0.85, 0.85, 0.85), lw=1.4)
    s.line(5, 26.5, 110, 26.5, lw=0.5, dash=(3, 1.5, 1, 1.5))
    s.circle(40, 26.5, 2.5, fill=(0, 0, 0), cross=False)
    s.dim((-14, 15), (-14, 26.5), '11.5', off=0, size=7, inside=False, bold=True)
    s.dim((0, 62), (11, 62), '11', off=4 * mm, size=7, inside=False, bold=True)
    s.label(70, 60, 'cheek A', 7, bold=True)
    s.label(70, 4.6, 'tray T', 6, bold=True)                    # in the strip below the slide
    note(c, bx, y0 + h - 86 * mm, ['Centre line 11.5 above the tray', 'top (= 26.5 above the floor,', 'same as the cabinet part).', 'Front end 11 mm back.'], size=8)
    # step 9 wheels
    y1 = 18 * mm; h1 = y0 - y1 - 4 * mm
    panel(c, 9, M, y1, W2, h1, 'Wheels (both front corners)', sep=False)
    s = Sheet(c, M, y1 + 34 * mm, 110 * mm, h1 - 54 * mm, (180, -16, 262, 52), pad=3 * mm)
    s.line(180, 0, 262, 0, lw=1.2)
    s.rect(180, 3, 213.9, 15, fill=(0.93, 0.93, 0.93), lw=0.7)
    s.rect(250, 3, 262, 15, fill=(0.93, 0.93, 0.93), lw=0.7)
    s.rect(251, 15, 262, 50, fill=(0.97, 0.97, 0.97), lw=0.8)
    s.rect(213.9, 3, 231.9, 31, fill=(1, 1, 1), lw=1.2)
    s.rect(208.6, 8.5, 213.9, 21.5, fill=(0.4, 0.4, 0.4), lw=0.8)        # head
    s.rect(213.9, 11, 248.9, 19, fill=(0.75, 0.75, 0.75), lw=0.8)        # bolt
    s.rect(231.9, 7.8, 238.4, 22.2, fill=(0.4, 0.4, 0.4), lw=0.8)        # nut
    s.rect(238.4, 7, 240, 23, fill=(0.6, 0.6, 0.6), lw=0.6)              # washer
    s.rect(240, 0, 250, 30, fill=(1, 1, 1), lw=1.4)                       # wheel
    s.rect(241.5, 4, 248.5, 26, fill=None, lw=0.5, dash=(1.5, 1))
    s.label(222.9, 40, 'H', 7, bold=True); s.label(245, 37, 'wheel', 6, color=GREY); s.label(256, 40, 'A', 7, bold=True)
    s.label(196, 9, 'T', 7, bold=True)
    s.dim((250, 45), (251, 45), '1', off=3 * mm, size=6.5, inside=False)
    s.label(220, -12, 'front view, right side (left = mirror)', 6.5, color=GREY)
    hwtag(c, M, y1 + 24 * mm, hn('m8'), 2)
    note(c, M + 18 * mm, y1 + 25.5 * mm, ['Bolt from the inside: head, block H, nut (tight),', 'washer, wheel. The wheel turns freely, 1 mm from A.'], size=8)
    bx = M + 116 * mm
    note(c, bx, y1 + h1 - 22 * mm, [('Test now:', True), 'Stand the drawer on 3 mm', 'spacers on a flat floor.', '',
                                     ('Both wheels touch the floor', True), ('and turn.', True), '',
                                     'Too high? The Ø8 hole is too', 'high: drill a new block.'], size=8.2)
    footer(c, pg)


# ---------------------------------------------------------------- page: steps 10 + 11
def p_s10(c, pg):
    W2 = PW - 2 * M
    y0 = PH / 2 + 26 * mm; h = PH - M - y0
    panel(c, 10, M, y0, W2, h, 'Front legs E')

    def sc10(b):
        b.tray(0, 'old'); b.wedge(0, 'old'); b.cheeks(0, 'old'); b.rails(0, 'old'); b.toprail(0, 'old'); b.slides_moving(0, 'old')
        b.wheels(0, 'old')
        b.legs(90, 'new')
        for s in (-1, 1):
            for yd in G.DOWELS_LEG:
                b.sc.cylinder((260 * s, yd, 0), 'z', 3, 0 + 45, 30 + 45, 12, 'new')
    tp = put(c, sc10, M, y0 + 4 * mm, 106 * mm, h - 16 * mm, az=-30, el=14, px=0.62)
    for s in (-1, 1):
        dashed_arrow(c, tp((273 * s, 120, 80)), tp((273 * s, 120, 24)))
    let_at(c, tp((273, 160, 108)), 'E', dx=12 * mm, dy=4 * mm)
    tag_at(c, tp((260, 180, 60)), hn('dowel'), 4, dx=14 * mm, dy=12 * mm)
    bx = M + 112 * mm
    note(c, bx, y0 + h - 22 * mm, [('Glue + 2 dowels each.', True), 'Back face on the cheek front', 'edge, inner edge 2 mm inside', 'the cheek face.', '',
                                    ('Bottom 2 mm above the tray', True), '(2 mm spacer), top 225 mm', 'above the floor.'], size=8.2)
    # step 11
    y1 = 18 * mm; h1 = y0 - y1 - 4 * mm
    panel(c, 11, M, y1, W2, h1, 'VEDDINGE + handle', sep=False)

    def sc11(b):
        b.tray(0, 'old'); b.wedge(0, 'old'); b.cheeks(0, 'old'); b.rails(0, 'old'); b.toprail(0, 'old'); b.slides_moving(0, 'old')
        b.wheels(0, 'old'); b.legs(0, 'old')
        b.shims(0, 'accent'); b.vedd_angles(0, 'new')
        b.vedd(110, 'new', hst='new')
    tp = put(c, sc11, M, y1 + 4 * mm, 106 * mm, h1 - 16 * mm, az=-30, el=14, px=0.62)
    for s in (-1, 1):
        dashed_arrow(c, tp((240 * s, 420, 125)), tp((240 * s, 420, 30)))
    let_at(c, tp((-200, 300, 128)), 'V', dx=-7 * mm, dy=4 * mm)
    tag_at(c, tp((260, 255, 1)), hn('shim'), 5, dx=16 * mm, dy=-6 * mm)
    tag_at(c, tp((236, G.ANGLES_V[1] + 8, 1)), hn('angle'), 4, dx=18 * mm, dy=8 * mm)
    bx = M + 112 * mm
    y = y1 + h1 - 20 * mm
    for i, (n, q) in enumerate([(hn('shim'), 5), (hn('s35x30'), 3), (hn('angle'), 4), (hn('s35x12'), 8), (hn('s35x16'), 8)]):
        hwtag(c, bx + i * 14 * mm, y, n, q, size=7)
    note(c, bx, y - 9 * mm, ['Shims %d (2 mm): 2 per cheek front,' % hn('shim'), '1 on the top rail centre.', '',
                             ('VEDDINGE: bottom on the legs,', True), ('top flush with the top rail.', True), '',
                             '3 screws %d from behind through C.' % hn('s35x30'),
                             'Angles %d (heights: page 6): %d into' % (hn('angle'), hn('s35x16')), 'the cheeks, %d into VEDDINGE.' % hn('s35x12'), '',
                             'Handle (page 10): its own screws.', 'Front faces flush with the legs.'], size=8.2)
    footer(c, pg)


# ---------------------------------------------------------------- page: step 12
def p_s12(c, pg):
    W2 = PW - 2 * M
    y0 = 18 * mm; h = PH - M - y0
    panel(c, 12, M, y0, W2, h, 'Light barrier inside the door', sep=False)

    def sc12(b):
        b.tray(0, 'old'); b.wedge(0, 'old'); b.cheeks(0, 'old'); b.rails(0, 'old'); b.toprail(0, 'old')
        b.wheels(0, 'old'); b.legs(0, 'old'); b.vedd(0, 'old')
        b.beam_blocks(0, 'new')
    tp = put(c, sc12, M, y0 + 96 * mm, W2, h - 112 * mm, az=-16, el=28, px=1.0)
    a = tp((204, G.BEAM['y'], G.BEAM['z'])); b_ = tp((-195, G.BEAM['y'], G.BEAM['z']))
    c.setLineWidth(1.4); setstroke(c, RED); c.setDash(3, 2); c.line(a[0], a[1], b_[0], b_[1]); c.setDash()
    let_at(c, tp((214, 70, -25)), 'J', dx=14 * mm, dy=10 * mm)
    let_at(c, tp((-211, 70, -25)), 'K', dx=-14 * mm, dy=10 * mm)
    p = tp((214, 45, -5))
    leader(c, (p[0] + 22 * mm, p[1] - 4 * mm), p)
    text(c, p[0] + 23 * mm, p[1] - 5 * mm, 'sensor', 8, bold=True)
    p = tp((-198, 45, -25))
    leader(c, (p[0] - 22 * mm, p[1] - 6 * mm), p)
    text(c, p[0] - 23 * mm, p[1] - 7 * mm, 'reflector', 8, bold=True, anchor='r')
    text(c, (a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2 + 3 * mm, 'beam', 8, bold=True, color=RED, anchor='c')
    # top-view details (zoomed corners)
    def corner(x, y, w, h, side):
        if side > 0:
            s = Sheet(c, x, y, w, h, (170, -80, 310, 30), pad=3 * mm)
            s.rect(251, -80, 269, 0, fill=(0.95, 0.95, 0.95), lw=0.8); s.label(260, -70, 'A', 7, bold=True)
            s.rect(249, 0, 298, 18, fill=(1, 1, 1), lw=0.8); s.label(273, 9, 'E', 7, bold=True)
            s.rect(170, 0, 246, 18, fill=(0.97, 0.97, 0.97), lw=0.6, dash=(2, 1.5)); s.label(205, 9, '%s (later)' % VR.v()['what'], 6, color=GREY)
            s.rect(170, -60, 200, 0, fill=(0.90, 0.90, 0.90), lw=0.6); s.label(185, -45, 'G', 6.5, bold=True)
            s.rect(203, -33.5, 225, -15.5, fill=(1, 1, 1), lw=1.3); s.label(214, -25, 'J', 7, bold=True)
            s.rect(204, -15.5, 224, -4.5, fill=(0.35, 0.35, 0.35), lw=0.6)
            s.line(170, -10, 204, -10, lw=1.2, color=RED, dash=(3, 2))
            s.line(170, 0, 251, 0, lw=0.6, color=BLUE, dash=(4, 2))
            s.dim((225, -33.5), (251, -33.5), '26', off=-4 * mm, size=7, bold=True)
            s.line(225, -33.5, 241, -33.5, lw=0.4)
            s.dim((238, 0), (238, -33.5), '33.5', off=0, size=6.5, bold=True)
        else:
            s = Sheet(c, x, y, w, h, (-310, -80, -170, 30), pad=3 * mm)
            s.rect(-269, -80, -251, 0, fill=(0.95, 0.95, 0.95), lw=0.8); s.label(-260, -70, 'A', 7, bold=True)
            s.rect(-298, 0, -249, 18, fill=(1, 1, 1), lw=0.8); s.label(-273, 9, 'E', 7, bold=True)
            s.rect(-246, 0, -170, 18, fill=(0.97, 0.97, 0.97), lw=0.6, dash=(2, 1.5))
            s.rect(-200, -60, -170, 0, fill=(0.90, 0.90, 0.90), lw=0.6); s.label(-185, -45, 'G', 6.5, bold=True)
            s.rect(-220, -48, -202, -3, fill=(1, 1, 1), lw=1.3); s.label(-211, -26, 'K', 7, bold=True)
            s.rect(-202, -43, -195, -3, fill=(0.9, 0.3, 0.25), lw=0.6)
            s.line(-195, -10, -170, -10, lw=1.2, color=RED, dash=(3, 2))
            s.line(-251, 0, -170, 0, lw=0.6, color=BLUE, dash=(4, 2))
            s.dim((-251, -48), (-220, -48), '31', off=-4 * mm, size=7, bold=True)
            s.line(-220, -48, -239, -48, lw=0.4)
            s.dim((-236, 0), (-236, -48), '48', off=0, size=6.5, bold=True)
    text(c, M, y0 + 86 * mm, 'Seen from above (blue = front edge of the cheeks, red = beam):', 8, bold=True)
    corner(M, y0 + 4 * mm, 56 * mm, 78 * mm, -1)
    corner(M + 58 * mm, y0 + 4 * mm, 56 * mm, 78 * mm, 1)
    text(c, M + 28 * mm, y0 + 17 * mm, 'left: K + reflector (red)', 7, color=GREY, anchor='c')
    text(c, M + 86 * mm, y0 + 17 * mm, 'right: J + sensor (dark)', 7, color=GREY, anchor='c')
    tx = M + 118 * mm
    note(c, tx, y0 + 88 * mm, [('J right, K left, on the tray.', True), 'Glue + screws %d from below' % hn('s4x25'), '(J: 1, K: 2 – page 7).', '',
                               ('Sensor on J (screws %d):' % hn('s3x20'), True), 'lens faces K, beam 45 above', 'the floor, 10 behind the', 'front edge.', '',
                               ('Reflector on K: flush with its', True), ('front end, centre 45 above', True), ('the floor, square to the beam.', True), '',
                               'Mode switch on L (Light-ON).', 'Cable along the right side to', 'the back (drag chain, step 17).'], size=8.2)
    footer(c, pg)


# ---------------------------------------------------------------- page: step 13
def p_s13(c, pg):
    W2 = PW - 2 * M
    y0 = 18 * mm; h = PH - M - y0
    panel(c, 13, M, y0, W2, h, 'Door modules + rod R (from the robot side)', sep=False)

    def sc13(b):
        b.tray(0, 'old'); b.wedge(0, 'old'); b.cheeks(0, 'old'); b.rails(0, 'old'); b.toprail(0, 'old')
        b.wheels(0, 'old'); b.legs(0, 'old'); b.vedd(0, 'old'); b.beam_blocks(0, 'old')
        b.modules(0, 'new'); b.rod(0, 'new')
    tp = put(c, sc13, M, y0 + 70 * mm, W2, h - 86 * mm, az=145, el=26, px=1.0)
    let_at(c, tp((0, 167, -54)), 'R', dx=10 * mm, dy=14 * mm)
    p = tp((-240, 150, -80))
    leader(c, (p[0] - 4 * mm, p[1] - 30 * mm), p)
    text(c, p[0] - 5 * mm, p[1] - 31.5 * mm, 'LEFT module (with lever)', 8, bold=True, anchor='r')
    p = tp((240, 150, -80))
    leader(c, (p[0] - 18 * mm, p[1] + 22 * mm), p)
    text(c, p[0] - 19 * mm, p[1] + 22.5 * mm, 'RIGHT module', 8, bold=True, anchor='r')
    # template detail
    bx, by = M, y0 + 8 * mm
    frame(c, bx, by, 40 * mm, 56 * mm, lw=0.8, color=BLACK, radius=1 * mm, fill=(1, 1, 1))
    text(c, bx + 20 * mm, by + 50 * mm, 'A4 · 100 %', 8, bold=True, anchor='c')
    c.setLineWidth(0.8); setstroke(c, BLACK)
    for (u, v) in [(12, 18), (28, 26), (14, 36), (26, 40)]:
        c.line(bx + (u - 2) * mm, by + v * mm, bx + (u + 2) * mm, by + v * mm)
        c.line(bx + u * mm, by + (v - 2) * mm, bx + u * mm, by + (v + 2) * mm)
    c.line(bx + 4 * mm, by + 8 * mm, bx + 30 * mm, by + 8 * mm)
    text(c, bx + 17 * mm, by + 3 * mm, '100 mm', 6.5, anchor='c')
    note(c, bx + 46 * mm, by + 54 * mm, [('1  Print parallel_template.pdf on A4 at 100 %.', True), '    Both bars must measure 100 mm.',
                                         ('2  Cut it, tape it on the cheek inside face:', True), '    front edge against the back of leg E,', '    bottom edge on the tray.',
                                         '    Template p. 1 = RIGHT, p. 2 = LEFT cheek.', ('3  Pre-drill the 4 crosses Ø3.', True),
                                         ('4  Left module on: 4 screws %d (4 × 20).' % hn('s4x20'), True),
                                         ('5  Rod R into the square hole of the left', True), '    front arm, 14 mm deep (tight: file the hole).',
                                         ('6  Right module onto the other rod end,', True), '    then screw it on (4 screws %d).' % hn('s4x20')], size=8.2)
    hwtag(c, PW - M - 26 * mm, y0 + 14 * mm, hn('s4x20'), 8)
    footer(c, pg)


# ---------------------------------------------------------------- page: steps 14 + 15
def p_s14(c, pg):
    W2 = PW - 2 * M
    y0 = PH / 2 + 2 * mm; h = PH - M - y0
    panel(c, 14, M, y0, W2, h, 'Door D on the brackets')

    def sc14(b):
        b.tray(0, 'old'); b.wedge(0, 'old'); b.cheeks(0, 'old'); b.rails(0, 'old'); b.toprail(0, 'old')
        b.wheels(0, 'old'); b.legs(0, 'old'); b.vedd(0, 'old'); b.beam_blocks(0, 'old'); b.modules(0, 'old'); b.rod(0, 'old')
        b.door(0, 'new')
    tp = put(c, sc14, M, y0 + 6 * mm, 106 * mm, h - 18 * mm, az=-24, el=12, px=0.62)
    let_at(c, tp((-120, 120, 18)), 'D', dx=-14 * mm, dy=-8 * mm)
    bx = M + 112 * mm
    hwtag(c, bx, y0 + h - 20 * mm, hn('s35x16'), 6)
    icon(c, 'glue', bx + 26 * mm, y0 + h - 27 * mm, 11 * mm)
    text(c, bx + 39 * mm, y0 + h - 21 * mm, 'PU glue', 7.5, bold=True)
    note(c, bx, y0 + h - 34 * mm, [('Hold the door closed and flush.', True), 'Bracket bottom = door bottom', 'edge, bracket outer face =', 'door side edge.', '',
                                    'Sand the PETG flange, PU glue', 'or epoxy on the whole flange.', 'Do not shim it (it is wedged on', 'purpose).', '',
                                    '3 screws %d per bracket at 45°' % hn('s35x16'), 'from the robot side (pre-drill', 'Ø2.5). Chamfer at the top back.'], size=8)
    # step 15
    y1 = 18 * mm; h1 = y0 - y1 - 4 * mm
    panel(c, 15, M, y1, W2, h1, 'Actuator (left cheek)', sep=False)

    def sc15(b):
        b.tray(0, 'old'); b.cheeks(0, 'old', sides=(-1,))
        b.sc.box(-269, -251, 15, 47, -565, -250, 'old')
        b.sc.prism([(0, 17), (-48, 17), (-48, 33), (-92, 33), (-92, 17), (-160, 17), (-160, 120), (-110, 230), (0, 230)],
                   lambda u, v, t: (t, v, u), -251, -229, 'old')
        b.mount(0, 'new'); b.actuator(0, 'new')
    tp = put(c, sc15, M - 6 * mm, y1 + 4 * mm, 92 * mm, h1 - 16 * mm, az=-62, el=12, px=0.7)
    p = tp((-237, 500, -40))
    leader(c, (p[0] + 22 * mm, p[1] + 6 * mm), p)
    text(c, p[0] + 23 * mm, p[1] + 6.5 * mm, 'top mount', 8, bold=True)
    p = tp((-222, 360, -80))
    leader(c, (p[0] + 22 * mm, p[1] - 2 * mm), p)
    text(c, p[0] + 23 * mm, p[1] - 1.5 * mm, 'actuator', 8, bold=True)
    p = tp((-240, 150, -60))
    leader(c, (p[0] + 24 * mm, p[1] + 4 * mm), p)
    text(c, p[0] + 25 * mm, p[1] + 4.5 * mm, 'left module', 8, color=GREY)
    a = tp((-237, 470, 0)); b_ = tp((-237, 470, -59))
    dim(c, a, b_, '59', off=6 * mm, size=7.5, bold=True)
    bx = M + 108 * mm
    y = y1 + h1 - 20 * mm
    hwtag(c, bx, y, hn('s4x25'), 3); hwtag(c, bx + 22 * mm, y, hn('m6'), 2)
    note(c, bx, y - 9 * mm, [('Mount bolt: 59 behind the cheek', True), ('front edge, 455 above the tray', True), '(mark on page 6). 3 screws %d' % hn('s4x25'), 'in its slots, not tight yet.', '',
                             'Top eye on the mount boss (M6),', 'rod eye with the spacer on the', 'lever (M6). Nyloc nuts snug.', '',
                             ('Retract fully, slide the mount', True), ('until the door is flush, tighten.', True)], size=8)
    footer(c, pg)


# ---------------------------------------------------------------- page: step 16
def p_s16(c, pg):
    W2 = PW - 2 * M
    y0 = 18 * mm; h = PH - M - y0
    panel(c, 16, M, y0, W2, h, 'Drawer into the cabinet', sep=False)

    def sc16(b):
        b.metod('old', back_holes=False); b.slides_fixed('old'); b.fascia('old'); b.worktop('old')
        b.drawer(330, 'new')
        DG.mount(b, 330, 'new'); DG.actuator(b, 330, 'new')
    tp = put(c, sc16, M, y0 + 92 * mm, W2, h - 108 * mm, az=-36, el=16, px=0.95)
    dashed_arrow(c, tp((0, 300, 420)), tp((0, 300, 250)))
    person(c, PW - M - 22 * mm, y0 + h - 34 * mm); person(c, PW - M - 14 * mm, y0 + h - 34 * mm)
    # checks
    bx, by = M, y0 + 84 * mm
    text(c, bx, by, 'Check with the drawer in:', 10, bold=True)
    items = [('3 mm under the tray, all along (no rubbing)', True), ('Both wheels touch the floor', True),
             ('3 mm gap under the fascia, even', True),
             ({'LYFTA': 'Fronts flush: fascia, VEDDINGE, legs, door', 'VIPPA': 'Fronts flush: fascia, VEDDINGE, legs, door',
               'FÄLLA': 'Fronts flush: fascia, VEDDINGE, legs, flap', 'HISSA': 'Fronts flush: fascia, VEDDINGE, legs'}[VR.KEY], True),
             ('Drawer runs smooth, soft-close works', True), (VR.v()['check16'], True)]
    for i, (t, ok) in enumerate(items):
        yy = by - 8 * mm - i * 7 * mm
        checkbox(c, bx, yy - 1 * mm)
        text(c, bx + 6 * mm, yy, t, 9)
    note(c, M + 110 * mm, y0 + 84 * mm, [('Wheels not touching?', True), 'First measure under the tray:', '',
                                          '• more than 3 mm: the slides', '   sit too high – lower both', '   cabinet parts by the extra.',
                                          '• exactly 3 mm: the Ø8 holes in', '   the wheel blocks are too high', '   (page 8): drill new blocks.'], size=8.2)
    footer(c, pg)


# ---------------------------------------------------------------- page: step 17
def p_s17(c, pg):
    W2 = PW - 2 * M
    y0 = 18 * mm; h = PH - M - y0
    panel(c, 17, M, y0, W2, h, 'Electronics: where things go (drawer out)', sep=False)
    top = y0 + h - 18 * mm
    text(c, M, top, 'Side section (seen from the right, front on the right)', 8.5, bold=True)
    s = Sheet(c, M, 70 * mm, 112 * mm, top - 74 * mm, (-640, -40, 80, 860), pad=3 * mm)
    s.line(-640, 0, 80, 0, lw=1.3)
    s.rect(-601, 800, 34, 828, fill=(0.95, 0.95, 0.95), lw=0.8); s.label(-300, 808, 'worktop', 6.5, color=GREY)
    s.rect(-590, 0, -587, 782, fill=(0.85, 0.85, 0.85), lw=0.6)
    s.rect(-90, 782, 0, 800, fill=(0.9, 0.9, 0.9), lw=0.6); s.rect(-590, 782, -500, 800, fill=(0.9, 0.9, 0.9), lw=0.6)
    s.rect(0, 625, 18, 797, fill=(1, 1, 1), lw=1.2); s.label(9, 711, 'F', 7, bold=True)
    s.rect(2.5, 625, 15.5, 628, fill=(1.0, 0.85, 0.2), lw=0.5)
    s.rect(-227, 774, -95, 800, fill=(0.75, 0.85, 1.0), lw=1.0); s.label(-161, 760, 'PCB case', 6.5, bold=True)
    s.rect(-587, 640, -572, 760, fill=(0.75, 0.85, 1.0), lw=1.0); s.label(-540, 700, 'fan', 6.5, bold=True, anchor='l')
    s.rect(-587, 630, -545, 666, fill=(0.75, 0.85, 1.0), lw=1.0); s.label(-540, 640, 'KOPPLA', 6.5, bold=True, anchor='l')
    s.rect(-560, 600, -500, 628, fill=(0.75, 0.85, 1.0), lw=0.8); s.label(-490, 608, '12 V', 6.5, bold=True, anchor='l')
    s.rect(-565, 3, 0, 15, fill=None, lw=0.6, dash=(2, 1.5)); s.rect(-250, 15, 0, 622, fill=None, lw=0.5, dash=(2, 1.5))
    s.label(-370, 300, 'drawer (pulled out)', 6.5, color=GREY)              # clear of the dashed station outline
    for i in range(10):
        s.rect(-560 + i * 25, 49, -538 + i * 25, 63, fill=(0.3, 0.3, 0.3), lw=0.3)
    s.label(-430, 80, 'drag chain', 6.5, bold=True)
    s.dim((-95, 774), (0, 774), '95', off=-4 * mm, size=6.5)
    s.dim((-587, 0), (-587, 700), '700', off=-6 * mm, size=6.5)
    s.label(40, 300, 'FRONT', 7, bold=True)
    fx = M + 118 * mm
    text(c, fx, top, 'Front (drawer out, fascia see-through)', 8.5, bold=True)
    f = Sheet(c, fx, top - 104 * mm, W2 - 118 * mm, 100 * mm, (-310, -30, 310, 850), pad=3 * mm)
    f.line(-310, 0, 310, 0, lw=1.3)
    f.rect(-300, 0, -282, 800, fill=(0.95, 0.95, 0.95), lw=0.8); f.rect(282, 0, 300, 800, fill=(0.95, 0.95, 0.95), lw=0.8)
    f.rect(-300, 800, 300, 828, fill=(0.95, 0.95, 0.95), lw=0.8)
    f.rect(-298, 625, 298, 797, fill=None, lw=1.0, dash=(3, 2))
    f.rect(-260, 625, 260, 628, fill=(1.0, 0.85, 0.2), lw=0.5)
    f.circle(220, 711, 9.5, fill=(0.3, 0.3, 0.3), cross=False)
    f.rect(-260, 774, -125, 800, fill=(0.75, 0.85, 1.0), lw=0.9)
    f.rect(-180, 640, -60, 760, fill=(0.75, 0.85, 1.0), lw=0.9); f.circle(-120, 700, 52, fill=None, cross=False, lw=0.6)
    f.rect(-10, 630, 200, 666, fill=(0.75, 0.85, 1.0), lw=0.9)
    f.rect(200, 600, 255, 628, fill=(0.75, 0.85, 1.0), lw=0.7)
    f.rect(269, 4, 282, 49, fill=(0.85, 0.85, 0.85), lw=0.6); f.rect(-282, 4, -269, 49, fill=(0.85, 0.85, 0.85), lw=0.6)
    f.rect(238, 49, 260, 63, fill=(0.3, 0.3, 0.3), lw=0.4)
    f.label(-192, 812, 'PCB case', 6, bold=True); f.label(-120, 697, 'fan', 6, bold=True); f.label(95, 676, 'KOPPLA', 6, bold=True)
    f.label(220, 735, 'button', 6, bold=True); f.label(0, 600, 'LED strip', 6, bold=True)
    f.label(249, 80, 'chain', 6, bold=True)
    note(c, fx, top - 110 * mm, ['Blue = electronics in the fixed', 'top space (behind the fascia).', 'Everything on the drawer stays', 'below 622 mm.'], size=7.8)
    bx, by = M, y0 + 66 * mm
    text(c, bx, by, 'Wiring (details: repo README + pcb/out/README.md)', 9.5, bold=True)
    rows = [('12 V adapter', '12V IN'), ('Actuator', 'ACT'), ('Fan', 'FAN'), ('LED strip (5 V, data)', 'LED'),
            ('Button + ring', 'BTN')] + ([('Light barrier: brown / black / blue', 'RX+ / SIG / TX−  (BEAM)')] if VR.v()['beam'] else []) + [
            ('Reeds: door closed, door open, drawer', 'REEDS'), ('Leak probe (optional)', 'LEAK')]
    for i, (a, b_) in enumerate(rows):
        yy = by - 7 * mm - i * 4.8 * mm
        text(c, bx, yy, a, 8.2)
        text(c, bx + 62 * mm, yy, b_, 8.2, bold=True)
    note(c, M + 120 * mm, by, [('Drag chain', True), 'Fixed end: right METOD side,', 'back, 55 mm above the floor.',
                               'Moving end: rail B, back end.', 'Inside: station power, actuator,', 'light barrier, reeds.' if VR.v()['beam'] else 'reeds.', '',
                               ('Pull the drawer fully out and in:', True), ('no kinks, no pull on a cable.', True), '',
                               'PCB case: 4 screws %d into the' % hn('s4x16'), 'worktop. Fan: 4 bolts %d.' % hn('m4')], size=7.8)
    reeds = {'LYFTA': ('magnet on the back of a bracket\'s lower end, reed behind it', 'magnet on the lever tip, reed where it stops'),
             'VIPPA': ('magnet on the back of a bracket\'s lower end, reed behind it', 'magnet on the lever tip, reed where it stops'),
             'FÄLLA': ('magnet on the lever\'s lower end, reed behind it', 'magnet on the lever tip, reed where it stops'),
             'HISSA': ('reed on the tray under the panel, magnet in its bottom edge', 'magnet on the saddle, reed where it stops')}[VR.KEY]
    lines = (wrap_lines('Reed "closed": %s.' % reeds[0], 114 * mm, 7.6) +
             wrap_lines('Reed "open": %s, so the %s stops before the actuator\'s own end stop.' % (reeds[1], VR.v()['what']), 114 * mm, 7.6))
    for i, ln in enumerate(lines):
        text(c, bx, y0 + 21 * mm - i * 3.6 * mm, ln, 7.6, raw=True)
    text(c, M, y0 + 6 * mm, 'Unplug everything while you wire. Mains only through the KOPPLA strip and the plug-in adapter.', 8.5, bold=True, color=RED)
    footer(c, pg)


# ---------------------------------------------------------------- page: steps 18 + 19
def p_s18(c, pg):
    W2 = PW - 2 * M
    y0 = PH / 2 + 10 * mm; h = PH - M - y0
    panel(c, 18, M, y0, W2, h, 'Station + robot')

    def sc18(b):
        b.metod('old', back_holes=False); b.slides_fixed('old'); b.fascia('old'); b.worktop('old')
        b.drawer(560, 'old')
        b.sc.box(-300, 300, 15, 17, -565 + 560, -165 + 560, 'mid')
        b.station(560, 'new')
    tp = put(c, sc18, M, y0 + 6 * mm, 104 * mm, h - 18 * mm, az=-34, el=24, px=0.62)
    bx = M + 110 * mm
    note(c, bx, y0 + h - 20 * mm, [('Silicone mat on the tray,', True), ('station against the back edge.', True), '',
                                    'Robot on the station (docked).', '', ('Check: robot front at least', True),
                                    *([('25 mm behind the door line.', True), '', 'Home Assistant, robot docked:', '"Door beam" = Clear.',
                                       'Hand in the beam: "Detected".'] if VR.v()['beam'] else
                                      [('15 mm behind the lift panel.', True), '', 'Home Assistant: set', '"Beam type" = None', '(no light barrier).'])], size=8.2)
    # step 19
    y1 = 18 * mm; h1 = y0 - y1 - 4 * mm
    panel(c, 19, M, y1, W2, h1, 'Final test', sep=False)
    w = VR.v()['what']
    tests = ['Drawer: pull out with a full station – runs smooth, tray never touches the floor', VR.v()['test']]
    if VR.v()['beam']:
        tests += ['Light barrier: hand in the doorway while closing → %s stops and opens again' % w,
                  'Self-test: no "Door beam fault" after a few closes (mode switch on L)']
    tests += [{'LYFTA': 'Stall stop: hold the door lightly while closing → it stops',
               'VIPPA': 'Stall stop: a rolled towel in the doorway while it closes → it stops',
               'FÄLLA': 'Stall stop: a rolled towel under the flap while it closes → it stops',
               'HISSA': 'Stall stop: hold the panel down lightly while it opens → the actuator stops'}[VR.KEY]]
    if not VR.v()['beam']:
        tests += ['Panel going down: your hand under it → it just rests there, no force']
    tests += [
             'Robot: leaves over the ramp, comes back and docks; %s closes after 1 min' % w,
             'Tanks: drawer out, lift the tanks straight up',
             'Fan runs when the cabinet gets humid; LED + button work',
             'Cabinet 40 mm from the wall, mains cable through the Ø45 hole']
    for i, t in enumerate(tests):
        yy = y1 + h1 - 20 * mm - i * 9 * mm
        checkbox(c, M, yy - 1 * mm, 4 * mm)
        text(c, M + 7 * mm, yy, t, 9)
    text(c, M, y1 + 6 * mm, 'PARKERA is done. Enjoy the clean floors.', 10, bold=True)
    footer(c, pg)



STEP_PAGES = [p_s1, p_s3, p_s5, p_s6, p_s8, p_s10, p_s12, p_s13, p_s14, p_s16, p_s17, p_s18]


def step_pages():
    import doorsteps as DS
    door = {'LYFTA': [p_s12, p_s13, p_s14], 'VIPPA': [p_s12, DS.p_v13, DS.p_v14],
            'FÄLLA': [p_s12, DS.p_f13, DS.p_f14], 'HISSA': [DS.p_h12, DS.p_h14]}[VR.KEY]
    return [p_s1, p_s3, p_s5, p_s6, p_s8, p_s10] + door + [p_s16, p_s17, p_s18]
