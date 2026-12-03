"""PARKERA build plan, part pages 1-10 (cover, tools, parts, cut list, part drawings). Run make_plan.py."""
import math
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

import geometry as G
from geometry import Build
from render3d import View, render, Scene
from pdfkit import *
from sheet2d import Sheet
import variant as VR
import doorgeo as DG
from i18n import tr

PX = 1.0          # px per mm for renders (scaled on the page)


def scene_img(build_fn, az=-32, el=20, px=PX, line=2.4, bounds=None):
    b = Build()
    build_fn(b)
    return render(b.sc, View(az, el), px_per_mm=px, ss=2, line_px=line, bounds=bounds)


def put(c, build_fn, x, y, w, h, az=-32, el=20, px=PX, line=2.4):
    im, m = scene_img(build_fn, az, el, px, line)
    return place_image(c, im, x, y, w, h, m)


def title(c, s, sub=None, y=None, mod=None):
    y = y or PH - M - 8 * mm
    text(c, M, y, s, 20, bold=True)
    if mod:
        modpill(c, M + text_w(s, 20, True) + 4 * mm, y + 1.2 * mm, mod, 10)
    if sub:
        text(c, M, y - 6.5 * mm, sub, 9, color=GREY)



def head(c, x, y, s, mod):
    """part sub-heading + module pill"""
    text(c, x, y, s, 9.5, bold=True)
    modpill(c, x + text_w(s, 9.5, True) + 2.5 * mm, y, mod, 7)


# ====================================================================== page 1: cover
def p_cover(c, pg):
    V = VR.v()
    text(c, M, PH - M - 16 * mm, 'PARKERA', 44, bold=True)
    modpill(c, M + text_w('PARKERA', 44, True) + 6 * mm, PH - M - 14.2 * mm, VR.KEY, 20)
    text(c, M, PH - M - 25 * mm, 'Robot vacuum garage · build plan · %s' % V['kind'], 16)
    text(c, M, PH - M - 32 * mm, 'For IKEA METOD 60 × 60 × 80. PARKERA = Swedish for "to park".', 8.5, color=GREY)
    text(c, M, PH - M - 36.5 * mm, '%s = "%s": the %s %s.' % (VR.KEY, V['mean'], V['what'], V['motion']), 8.5, color=GREY)

    def full(b):
        b.metod('new', back_holes=False); b.worktop('new'); b.fascia('new'); b.slides_fixed('new'); b.drawer(0, 'new')
    put(c, full, M + 10 * mm, 76 * mm, PW - 2 * M - 20 * mm, PH - 2 * M - 111 * mm, az=-32, el=18, px=1.2, line=2.6)
    # the PARKERA family
    text(c, M, 70 * mm, 'PARKERA is made of', 9, bold=True)
    fam = VR.family()
    gw = 3 * mm
    nb = len(fam)
    bw = (PW - 2 * M - (nb - 1) * gw) / nb
    for i, (name, what, mean, st) in enumerate(fam):
        x = M + i * (bw + gw)
        frame(c, x, 44 * mm, bw, 22 * mm, lw=0.8, color=BLACK, radius=2 * mm, fill=(0.97, 0.97, 0.97))
        modpill(c, x + bw / 2, 59 * mm, name, 10, anchor='c')
        text(c, x + bw / 2, 53.5 * mm, what, 8, bold=True, anchor='c')
        text(c, x + bw / 2, 49.5 * mm, mean, 7, color=GREY, anchor='c')
        text(c, x + bw / 2, 46 * mm, st, 7, anchor='c')
    own = [n for n, *_ in fam if n != 'METOD']
    text(c, M, 39.5 * mm, 'Only METOD comes from IKEA. %s and %s you build with this plan.' % (', '.join(own[:-1]), own[-1]), 8, color=GREY)
    if not V['beam']:
        text(c, PW - M, 39.5 * mm, 'No light barrier: the %s cannot pinch.' % V['what'], 8, color=GREY, anchor='r')
    # info row
    y = 23 * mm
    person(c, M + 6 * mm, y); person(c, M + 13 * mm, y)
    text(c, M + 20 * mm, y + 7 * mm, '2 persons', 9, bold=True)
    text(c, M + 20 * mm, y + 2.5 * mm, 'worktop + drawer', 8, color=GREY)
    icon(c, 'printer', M + 62 * mm, y - 1 * mm, 13 * mm)
    text(c, M + 78 * mm, y + 7 * mm, 'Print first', 9, bold=True)
    text(c, M + 78 * mm, y + 2.5 * mm, VR.v()['print_first'], 8, color=GREY)
    icon(c, 'tape', M + 125 * mm, y - 1 * mm, 13 * mm)
    text(c, M + 141 * mm, y + 7 * mm, 'All sizes in mm', 9, bold=True)
    text(c, M + 141 * mm, y + 2.5 * mm, 'measure twice, cut once', 8, color=GREY)
    footer(c, pg)


# ====================================================================== page 2: before you start
def p_start(c, pg):
    title(c, 'Before you start')
    tools = [('tape', 'Tape + pencil'), ('square', 'Square'), ('drill', 'Drill / driver'), ('countersink', 'Bits Ø3–8 + countersink'),
             ('forstner', 'Forstner Ø19 + Ø30'), ('holesaw', 'Hole saw Ø115'), ('jigsaw', 'Jigsaw'), ('circsaw', 'Saw + guide rail'),
             ('router', 'Router 13 × 3 mm'), ('plane', 'Plane / belt sander'), ('clamp', 'Clamps ×2'), ('glue', 'Wood glue'),
             ('sand', 'Sandpaper'), ('paint', 'White paint'), ('hacksaw', 'Hacksaw'), ('file', 'Metal file'),
             ('iron', 'Iron (edge tape)'), ('printer', '3D printer'), ('glasses', 'Safety glasses'), ('ears', 'Ear protection')]
    x0, y0 = M + 2 * mm, PH - M - 40 * mm
    cols = 10; cw = (PW - 2 * M) / cols
    for i, (k, lab) in enumerate(tools):
        r, col = divmod(i, cols)
        x = x0 + col * cw + (cw - 13 * mm) / 2 - 1 * mm
        y = y0 - r * 26 * mm
        icon(c, k, x, y, 13 * mm)
        for j, part in enumerate(_split(tr(lab), 13)):
            text(c, x + 6.5 * mm, y - 3.4 * mm - j * 3.0 * mm, part, 6.2, anchor='c', raw=True)
    text(c, M, y0 + 17 * mm, 'Tools', 11, bold=True)

    # measure first
    bx, by, bw, bh = M, 128 * mm, PW - 2 * M, 72 * mm
    callout_box(c, bx, by, bw, bh, '!  Measure first – before the first cut', warn=True)
    s = Sheet(c, bx + 2 * mm, by + 3 * mm, 118 * mm, bh - 11 * mm, (-30, -60, 660, 330), pad=5 * mm)
    s.line(-30, 0, 660, 0, lw=1.2)
    s.rect(0, 3, 505, 15, fill=(0.90, 0.90, 0.90), lw=0.6)                      # tray
    s.poly([(505, 3), (565, 3), (565, 4), (505, 15)], fill=(0.80, 0.80, 0.80), lw=0.6)   # inside ramp
    s.poly([(0, 15), (340, 15), (340, 250), (330, 262), (320, 250), (310, 262), (300, 250), (290, 262), (280, 250), (0, 250)],
           fill=(0.97, 0.97, 0.97), lw=0.8)                                       # station (cut off)
    s.label(170, 200, 'station', 8, color=GREY)
    s.poly([(190, 27), (500, 27), (540, 48), (540, 105), (515, 124), (190, 124)], fill=(1, 1, 1), lw=1.3)   # robot
    s.label(370, 66, 'robot, docked', 7.5)
    V = VR.v()
    if V['beam']:
        s.rect(565, 17, 583, 221, fill=(1, 1, 1), lw=1.0)                        # door
        s.label(565, 232, V['what'], 8, color=RED, anchor='l')
        gap_x, gap = 565, '≥ 25'
    else:
        s.rect(555, 15, 561, 235, fill=(1, 1, 1), lw=1.0)                        # lift panel, behind the cheek front edge
        s.label(574, 246, 'panel', 8, color=RED)
        gap_x, gap = 555, '≥ 15'
    s.line(540, 110, 540, 258, lw=0.5)
    s.dim((0, 250), (540, 250), 'D  ≤ 540', off=4.5 * mm, bold=True)
    s.dim((540, 40), (gap_x, 40), gap, off=-7 * mm, size=7)
    s.label(535, -40, 'ramp + beam' if V['beam'] else 'ramp', 7, color=GREY)
    tx = bx + 124 * mm
    yy = by + bh - 15 * mm
    for ln, b, col in [('Dock the robot on its station.', False, BLACK),
                       ('Measure D: robot front →', False, BLACK), ('back of the station.', False, BLACK), ('', 0, 0),
                       ('D ≤ 540 mm', True, BLACK), ('', 0, 0),
                       ('Then the docked robot stays', False, BLACK),
                       *([('25 mm behind the %s and' % VR.v()['what'], False, BLACK), ('clear of the light beam.', False, BLACK)]
                         if VR.v()['beam'] else [('15 mm behind the lift panel.', False, BLACK), ('', 0, 0)]), ('', 0, 0),
                       ('More? Stop and ask first.', True, RED)]:
        if ln:
            text(c, tx, yy, ln, 9 if b else 8.5, bold=b, color=col)
        yy -= 4.7 * mm

    # have ready
    y = 117 * mm
    text(c, M, y, 'Have ready', 11, bold=True)
    items = [('IKEA parts', 'page 3'), ('Wood cut to size', 'pages 4–5')] + VR.v()['printed'] + [('Printed PCB case (base + lid)', 'repo: case/')]
    yy = y - 7 * mm
    for a, b in items:
        checkbox(c, M, yy - 0.8 * mm)
        text(c, M + 6 * mm, yy, a, 8.5, bold=True)
        text(c, M + 6 * mm + text_w(a, 8.5, True) + 2 * mm, yy, b, 8.5, color=GREY)
        yy -= 6 * mm

    # order of work
    y = 72 * mm
    text(c, M, y, 'Order of work', 11, bold=True)
    text(c, M + max(32 * mm, text_w('Order of work', 11, True) + 1.7 * mm), y, 'dark labels = the parts of PARKERA (names on page 1)', 7.5, color=GREY)
    beam = VR.v()['beam']
    steps = [('Cut', None, 'all parts', 'p. 4–10'), ('', 'METOD', 'cabinet', 'steps 1–4'),
             ('', 'RULLA', 'drawer', 'steps 5–12' if beam else 'steps 5–11'),
             ('', VR.KEY, VR.v()['what'], VR.v()['steps']), ('Fit', None, 'drawer in', 'step 16'), ('', 'STYRA', 'electronics', 'step 17'),
             ('Test', None, 'robot', 'steps 18–19')]
    bw2 = (PW - 2 * M - 6 * 4 * mm) / 7
    for i, (a, mod, what, b) in enumerate(steps):
        x = M + i * (bw2 + 4 * mm)
        frame(c, x, y - 22 * mm, bw2, 16 * mm, lw=0.8, color=BLACK, radius=2 * mm, fill=(0.97, 0.97, 0.97))
        if mod:
            modpill(c, x + bw2 / 2, y - 11 * mm, mod, 8.5, anchor='c')
        else:
            text(c, x + bw2 / 2, y - 11 * mm, a, 9, bold=True, anchor='c')
        text(c, x + bw2 / 2, y - 15.2 * mm, what, 7.2, anchor='c')
        text(c, x + bw2 / 2, y - 19.2 * mm, b, 7, color=GREY, anchor='c')
        if i < 6:
            arrow_head(c, x + bw2 + 3.4 * mm, y - 14 * mm, 0, 2 * mm)
    text(c, M, 38 * mm, 'Safety: unplug everything before you wire it. Wear glasses when you cut or drill.', 8.5)
    text(c, M, 33 * mm, 'Stand the cabinet 40 mm from the wall (fan exhaust + cables).', 8.5)
    footer(c, pg)


def _split(s, n):
    """break a label into lines of about n characters; '\n' forces a break"""
    out = []
    for chunk in s.split('\n'):
        line = ''
        for w in chunk.split():
            if len((line + ' ' + w).strip()) > n and line:
                out.append(line); line = w
            else:
                line = (line + ' ' + w).strip()
        if line:
            out.append(line)
    return out


# ====================================================================== page 3: what you need
HW = [  # id, picture kind, label, qty, use
    (1, 'screw', '4 × 25', 23, 'tray → cheeks, rails, blocks J + K'),
    (2, 'screw', '4 × 40', 4, 'cheek → top rail'),
    (3, 'screw', '3.5 × 30', 3, 'top rail → VEDDINGE'),
    (4, 'screw', '3.5 × 16', 22, 'angles → cheeks / sides, door brackets'),
    (5, 'screw', '3.5 × 12', 16, 'angles → VEDDINGE, fascia'),
    (6, 'angle', '30 × 30', 8, '4 VEDDINGE + 4 fascia'),
    (7, 'shim', '2 mm', 5, 'behind VEDDINGE'),
    (8, 'dowel', 'Ø6 × 30', 7, 'legs + ramp wedge'),
    (9, 'bolt', 'M8 × 35', 2, '+ nut + 1 washer each: wheels'),
    (10, 'screw', '4 × 20', 11, 'door modules (8), top mount (3)'),
    (11, 'bolt', 'M6', 2, '+ nyloc + washers: actuator'),
    (12, 'screw', '4 × 30', 6, 'worktop through METOD rails'),
    (13, 'screw', '4 × 16', 4, 'PCB case under the top'),
    (14, 'bolt', 'M4 × 25', 4, '+ nuts: fan on the back panel'),
    (15, 'felt', 'Ø30', 4, 'under the METOD sides'),
    (16, 'screw', '3 × 20', 2, 'sensor on its block'),
]


def hw_pic(c, kind, x, y, s=1.0):
    setstroke(c, BLACK); setfill(c, (1, 1, 1)); c.setLineWidth(0.8)
    if kind == 'screw':
        p = c.beginPath(); p.moveTo(x, y + 2.2 * mm); p.lineTo(x + 2 * mm, y + 0.8 * mm); p.lineTo(x + 2 * mm, y - 0.8 * mm)
        p.lineTo(x, y - 2.2 * mm); p.close(); c.drawPath(p, stroke=1, fill=1)
        c.line(x + 2 * mm, y + 0.8 * mm, x + 11 * mm, y + 0.8 * mm); c.line(x + 2 * mm, y - 0.8 * mm, x + 11 * mm, y - 0.8 * mm)
        c.line(x + 11 * mm, y + 0.8 * mm, x + 12.5 * mm, y); c.line(x + 11 * mm, y - 0.8 * mm, x + 12.5 * mm, y)
        for i in range(6):
            c.line(x + (4 + i * 1.3) * mm, y + 0.8 * mm, x + (4.6 + i * 1.3) * mm, y - 0.8 * mm)
    elif kind == 'bolt':
        c.rect(x, y - 2.2 * mm, 2 * mm, 4.4 * mm, stroke=1, fill=1)
        c.rect(x + 2 * mm, y - 1 * mm, 10 * mm, 2 * mm, stroke=1, fill=1)
        for i in range(6):
            c.line(x + (6 + i * 1.0) * mm, y + 1 * mm, x + (6.5 + i * 1.0) * mm, y - 1 * mm)
    elif kind == 'angle':
        p = c.beginPath(); p.moveTo(x, y + 3 * mm); p.lineTo(x, y - 3 * mm); p.lineTo(x + 6 * mm, y - 3 * mm); p.lineTo(x + 6 * mm, y - 2 * mm)
        p.lineTo(x + 1 * mm, y - 2 * mm); p.lineTo(x + 1 * mm, y + 3 * mm); p.close(); c.drawPath(p, stroke=1, fill=1)
    elif kind == 'shim':
        c.rect(x, y - 2.5 * mm, 1 * mm, 5 * mm, stroke=1, fill=1)
    elif kind == 'dowel':
        c.roundRect(x, y - 1.2 * mm, 11 * mm, 2.4 * mm, 0.6 * mm, stroke=1, fill=1)
        for i in range(5):
            c.line(x + (2 + i * 1.8) * mm, y + 1.2 * mm, x + (2.6 + i * 1.8) * mm, y - 1.2 * mm)
    elif kind == 'felt':
        c.circle(x + 3 * mm, y, 3 * mm, stroke=1, fill=1)
        c.setDash(1, 1); c.circle(x + 3 * mm, y, 2 * mm, stroke=1, fill=0); c.setDash()


def p_parts(c, pg):
    title(c, 'What you need')
    text(c, M, PH - M - 22 * mm, 'IKEA', 11, bold=True)
    items = [
        ('METOD', 'frame 60 × 60 × 80, white', '1', lambda b: b.sc.box(-300, 300, 0, 800, -590, 0, 'new')),
        ('VEDDINGE', 'drawer front 60 × 40, white', '1', lambda b: b.sc.box(-298.5, 298.5, 0, 397, 0, 16, 'new')),
        ('HACKÅS', 'handle 100 mm (use 1 of 2)', '1', lambda b: (b.sc.box(-50, 50, 0, 24, 0, 6, 'new'), b.sc.box(-37, -27, 6, 18, -12, 0, 'new'), b.sc.box(27, 37, 6, 18, -12, 0, 'new'))),
        ('JÄRSTORP', 'worktop 186 × 63.5 × 2.8, white', '1', lambda b: b.sc.box(-930, 930, 0, 28, -635, 0, 'new')),
        ('KOPPLA', '3-way power strip', '1', lambda b: (b.sc.box(-105, 105, 0, 36, -22, 22, 'new'), [b.sc.disc((-60 + 60 * i, 36, 0), (0, 1, 0), 14, style='hole') for i in range(3)])),
    ]
    cw = (PW - 2 * M) / 5
    for i, (name, desc, q, fn) in enumerate(items):
        x = M + i * cw
        put(c, fn, x + 2 * mm, PH - M - 70 * mm, cw - 4 * mm, 42 * mm, az=-30, el=22, px=0.6, line=2.6)
        text(c, x + cw / 2, PH - M - 75 * mm, name, 9.5, bold=True, anchor='c')
        text(c, x + cw / 2, PH - M - 79.5 * mm, desc, 6.8, color=GREY, anchor='c')
        text(c, x + cw / 2, PH - M - 85 * mm, '×' + q, 10, bold=True, anchor='c')
    c.setLineWidth(0.5); setstroke(c, LIGHT); c.line(M, PH - M - 90 * mm, PW - M, PH - M - 90 * mm)
    text(c, PW - M, PH - M - 22 * mm, 'Not needed: METOD bottom panel, legs, plinth', 7.5, color=RED, anchor='r')

    # bought parts
    y = PH - M - 98 * mm
    text(c, M, y, 'Other parts', 11, bold=True)
    k = VR.KEY
    door_part = {'LYFTA': [('Steel square rod 8 × 8 mm, 1 m (cut 486)', '1')],
                 'FÄLLA': [('Piano hinge 32 mm wide, 500 mm (cut 490)', '1')],
                 'VIPPA': [('A little grease (for the tracks)', '–')],
                 'HISSA': [('Zip tie + 1.75 mm filament (2 short pieces)', '–')]}[k]
    bought = [('Full-extension slides 550 mm, 45 kg, soft-close', '1 pair'),
              ('PU wheel Ø30 × 10 mm with 608 bearing', '2'),
              ('Linear actuator 12 V, 150 mm stroke, 50 N', '1')] + door_part + \
             ([('Light barrier, retroreflective (E3Z-R61 type) + reflector', '1')] if VR.v()['beam'] else []) + [
              ('Drag chain 10 × 15 mm, 1 m', '1'),
              ('ARCTIC P12 Slim fan', '1'),
              ('Mean Well GST36E12 12 V adapter', '1'),
              ('Silicone mat 60 × 40 (under the station)', '1'),
              ('LED strip SK6812 RGBW 144/m, 50 cm', '1'),
              ('Vandal button 19 mm with LED ring', '1'),
              ('Controller PCB + ESP32 + case, 3 reed switches', '1'),
              (('Wood glue + PU glue (door brackets), edge tape' if k in ('LYFTA', 'VIPPA') else 'Wood glue, edge tape'), '–'),
              ('White paint for MDF (match VEDDINGE)', '–')]
    yy = y - 6.5 * mm
    for i, (a, q) in enumerate(bought):
        col = i % 2; row = i // 2
        x = M + col * (PW - 2 * M) / 2
        yr = yy - row * 5.6 * mm
        checkbox(c, x, yr - 0.9 * mm)
        text(c, x + 5.5 * mm, yr, a, 7.6)
        text(c, x + (PW - 2 * M) / 2 - 6 * mm, yr, q, 7.6, bold=True, anchor='r')

    # hardware
    y = yy - ((len(bought) + 1) // 2) * 5.6 * mm - 6 * mm
    text(c, M, y, 'Hardware', 11, bold=True)
    text(c, M + max(24 * mm, text_w('Hardware', 11, True) + 2.7 * mm), y, 'the numbers in the steps', 7.5, color=GREY)
    yy = y - 8 * mm
    cw = (PW - 2 * M) / 2
    for i, (n, kind, lab, q, use, _k) in enumerate(VR.hw_list()):
        col = i % 2; row = i // 2
        x = M + col * cw
        yr = yy - row * 9.2 * mm
        hwtag(c, x, yr, n)
        hw_pic(c, kind, x + 9 * mm, yr)
        text(c, x + 24 * mm, yr + 0.6 * mm, lab, 8.5, bold=True)
        text(c, x + 24 * mm, yr - 3.4 * mm, use, 6.8, color=GREY)
        text(c, x + cw - 6 * mm, yr - 1.2 * mm, '×%s' % q, 10, bold=True, anchor='r')
    footer(c, pg)


# ====================================================================== page 4: cut list
CUT = [  # letter, name, material, size, qty, drawing page
    ('A', 'Cheek', 'Birch plywood 18', '250 × 607, then 2 cuts', 2, 6),
    ('B', 'Side rail', 'Birch plywood 18', '315 × 32', 2, 8),
    ('C', 'Top rail', 'Birch plywood 18', '502 × 40', 1, 8),
    ('H', 'Wheel block', 'Birch plywood 18', '34 × 28', 2, 8),
    ('J', 'Sensor block', 'Birch plywood 18', '22 × 60', 1, 8),
    ('K', 'Reflector block', 'Birch plywood 18', '45 × 60', 1, 8),
    ('T', 'Tray', 'Birch plywood 12', '538 × 565', 1, 7),
    ('G', 'Ramp wedge', 'Hardwood 12 (beech)', '400 × 60, 12 → 1 mm', 1, 8),
    ('F', 'Fascia', 'MDF 18, paint white', '596 × 172', 1, 9),
    ('D', 'Door', 'MDF 18, paint white', '492 × 204, 45° chamfer', 1, 9),
    ('E', 'Front leg', 'MDF 18, paint white', '49 × 208', 2, 9),
    ('W', 'Worktop', 'JÄRSTORP 28 (1860 long)', '600 × 635', 1, 10),
    ('R', 'Rod', 'Steel 8 × 8', '486', 1, 10),
]

PART_MOD = {'A': 'RULLA', 'B': 'RULLA', 'C': 'RULLA', 'H': 'RULLA', 'J': 'VAKTA', 'K': 'VAKTA', 'T': 'RULLA',
            'G': 'KILA', 'F': 'STYRA', 'D': 'LYFTA', 'E': 'RULLA', 'W': 'METOD', 'R': 'LYFTA'}


def cut_list():
    D = VR.v()['D']
    rows = []
    for r in CUT:
        L = r[0]
        if L in 'JK' and not VR.v()['beam']:
            continue
        if L == 'R' and VR.KEY != 'LYFTA':
            continue
        if L == 'D':
            r = ('D', D['name'], D['mat'], D['size'], 1, 9)
        rows.append(r)
    return rows


def part_mod(L):
    return VR.KEY if L == 'D' else PART_MOD[L]


def thumb(c, letter_, x, y, w, h):
    """small 2D outline of each part (not to scale between parts)"""
    shapes = {
        'A': [(0, 0), (250, 0), (250, 32), (100, 232), (100, 607), (0, 607)],
        'B': [(0, 0), (315, 0), (315, 32), (0, 32)], 'C': [(0, 0), (502, 0), (502, 40), (0, 40)],
        'H': [(0, 0), (34, 0), (34, 28), (0, 28)], 'J': [(0, 0), (22, 0), (22, 60), (0, 60)], 'K': [(0, 0), (45, 0), (45, 60), (0, 60)],
        'T': [(0, 0), (538, 0), (538, 565), (469, 565), (469, 505), (69, 505), (69, 565), (0, 565)],
        'G': [(0, 0), (60, 0), (60, 1), (0, 12)], 'F': [(0, 0), (596, 0), (596, 172), (0, 172)],
        'D': [(0, 0), (VR.v()['D']['w'], 0), (VR.v()['D']['w'], VR.v()['D']['h']), (0, VR.v()['D']['h'])], 'E': [(0, 0), (49, 0), (49, 208), (0, 208)],
        'W': [(0, 0), (600, 0), (600, 635), (0, 635)], 'R': [(0, 0), (486, 0), (486, 8), (0, 8)],
    }
    pts = shapes[letter_]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    s = Sheet(c, x, y, w, h, (min(xs), min(ys), max(xs), max(ys)), pad=1 * mm)
    s.poly(pts, fill=(0.95, 0.95, 0.95), lw=0.8)
    if letter_ == 'T':
        for x0 in (19, 482.9):
            s.rect(x0, 565 - 87, x0 + 36.1, 565 - 53, fill=(1, 1, 1), lw=0.6)


def p_cutlist(c, pg):
    title(c, 'Cut list', 'Letters = parts in the steps. Dark label = where the part goes. Sizes in mm: length × width.')
    y = PH - M - 30 * mm
    cols = [(M, 'Part'), (M + 40 * mm, ''), (M + 62 * mm, 'Material'), (M + 103 * mm, 'Size'), (M + 152 * mm, 'Qty'), (M + 166 * mm, 'Page')]
    for x, h in cols:
        text(c, x, y, h, 8, bold=True, color=GREY)
    c.setLineWidth(0.5); setstroke(c, BLACK); c.line(M, y - 2 * mm, PW - M, y - 2 * mm)
    rh = 12.2 * mm
    CL = cut_list()
    for i, (L, name, mat, size, q, page) in enumerate(CL):
        yr = y - 2 * mm - (i + 1) * rh + 4 * mm
        if i % 2 == 0:
            setfill(c, (0.965, 0.965, 0.965)); c.rect(M, yr - 4 * mm, PW - 2 * M, rh, stroke=0, fill=1)
        letter(c, M + 4 * mm, yr + 2 * mm, L)
        text(c, M + 10 * mm, yr + 1.4 * mm, name, 9.5, bold=True)
        modpill(c, M + 10 * mm, yr - 2.9 * mm, part_mod(L), 6)
        thumb(c, L, M + 40 * mm, yr - 3.2 * mm, 18 * mm, 10.5 * mm)
        text(c, M + 62 * mm, yr + 0.8 * mm, mat, 8.5)
        text(c, M + 103 * mm, yr + 0.8 * mm, size, 8.5, bold=True)
        text(c, M + 152 * mm, yr + 0.8 * mm, '×%d' % q, 10, bold=True)
        text(c, M + 166 * mm, yr + 0.8 * mm, str(page), 9)
        checkbox(c, PW - M - 5 * mm, yr - 0.2 * mm)
    # also
    y2 = y - 2 * mm - len(CL) * rh - 6 * mm
    text(c, M, y2, 'Also:', 9, bold=True)
    text(c, M + max(12 * mm, text_w('Also:', 9, True) + 3 * mm), y2, 'VEDDINGE: 2 holes for the handle (page 10).   METOD back panel: fan + cable hole (page 10).', 8.5)
    # store list
    bh = 44 * mm
    by = y2 - 8 * mm - bh
    callout_box(c, M, by, PW - 2 * M, bh, 'Take to the hardware store (straight cuts, they can saw these):')
    D = VR.v()['D']
    rows = [('Birch plywood 18 mm', '2 × 250 × 607,  2 × 315 × 32,  1 × 502 × 40,  ' +
             ('1 strip 300 × 60 (blocks H, J, K)' if VR.v()['beam'] else '1 strip 100 × 60 (blocks H)')),
            ('Birch plywood 12 mm', '1 × 538 × 565')]
    if D['t'] == 18:
        rows.append(('MDF 18 mm', '1 × 596 × 172,  1 × %d × %d,  2 × 49 × 208' % (D['w'], D['h'])))
    else:
        rows += [('MDF 18 mm', '1 × 596 × 172,  2 × 49 × 208'), ('MDF 6 mm', '1 × %d × %d (lift panel D)' % (D['w'], D['h']))]
    rows.append(('Hardwood 12 mm', '1 × 400 × 60 (beech or oak strip)'))
    if VR.KEY == 'LYFTA':
        rows.append(('Steel square rod 8 × 8', '1 m (you cut 486 at home)'))
    yy = by + bh - 13 * mm
    for a, b in rows:
        text(c, M + 4 * mm, yy, a, 8.5, bold=True)
        text(c, M + 46 * mm, yy, b, 8.5)
        yy -= 5.6 * mm
    text(c, M, by - 7 * mm, 'Ask for clean, square edges. Mark the good face of every part with a pencil arrow.', 8.5)
    footer(c, pg)


# ====================================================================== page 5: cutting diagrams
def p_diagrams(c, pg):
    title(c, 'Cutting diagrams', 'Where the parts come from. Saw kerf 4 mm. Grey = offcut.')
    # plywood 18: panel 625 x 625
    x, y, w, h = M, PH - M - 140 * mm, 100 * mm, 112 * mm
    text(c, x, y + h + 2 * mm, 'Birch plywood 18 mm  ·  625 × 625', 9, bold=True)
    s = Sheet(c, x, y, w, h, (0, 0, 625, 625), pad=4 * mm)
    s.rect(0, 0, 625, 625, fill=(0.85, 0.85, 0.85), lw=0.8)
    for x0 in (0, 254):
        s.rect(x0, 0, x0 + 250, 607, fill=(1, 1, 1), lw=0.9)
        s.poly([(x0, 0), (x0 + 250, 0), (x0 + 250, 32), (x0 + 100, 232), (x0 + 100, 607), (x0, 607)], fill=(1, 1, 1), lw=1.3)
        s.poly([(x0 + 100, 607), (x0 + 250, 607), (x0 + 250, 32), (x0 + 100, 232)], fill=(0.93, 0.93, 0.93), lw=0.6)
        s.label(x0 + 50, 300, 'A', 12, bold=True)
    s.label(254 + 175, 450, 'offcut', 7, color=GREY)
    xr = 508
    for i, (wd, L, lab) in enumerate([(32, 315, 'B'), (32, 315, 'B'), (40, 502, 'C')]):
        s.rect(xr, 0, xr + wd, L, fill=(1, 1, 1), lw=0.9)
        s.label(xr + wd / 2, L / 2, lab, 9, bold=True)
        xr += wd + 4
    if VR.v()['beam']:
        s.rect(508, 319, 568, 619, fill=(1, 1, 1), lw=0.9); s.label(538, 469, 'H J K', 6.5, bold=True)
    else:
        s.rect(508, 319, 568, 419, fill=(1, 1, 1), lw=0.9); s.label(538, 369, 'H', 6.5, bold=True)
    s.dim((0, 607), (250, 607), '250', off=4 * mm, size=6.5)
    s.dim((0, 0), (0, 607), '607', off=4 * mm, size=6.5)

    # plywood 12: tray
    x2, y2 = M + 108 * mm, PH - M - 82 * mm
    text(c, x2, y2 + 56 * mm, 'Birch plywood 12 mm  ·  600 × 600', 9, bold=True)
    s2 = Sheet(c, x2, y2, 70 * mm, 54 * mm, (0, 0, 600, 600), pad=3 * mm)
    s2.rect(0, 0, 600, 600, fill=(0.85, 0.85, 0.85), lw=0.8)
    s2.poly([(0, 0), (538, 0), (538, 565), (469, 565), (469, 505), (69, 505), (69, 565), (0, 565)], fill=(1, 1, 1), lw=1.2)
    s2.rect(69, 505, 469, 565, fill=(0.93, 0.93, 0.93), lw=0.6)
    s2.label(269, 260, 'T', 12, bold=True)
    s2.label(269, 530, 'notch offcut', 6, color=GREY)

    # MDF 18
    x3, y3 = M + 108 * mm, PH - M - 140 * mm
    text(c, x3, y3 + 50 * mm, 'MDF 18 mm  ·  600 × 400', 9, bold=True)
    s3 = Sheet(c, x3, y3, 70 * mm, 48 * mm, (0, 0, 600, 400), pad=3 * mm)
    s3.rect(0, 0, 600, 400, fill=(0.85, 0.85, 0.85), lw=0.8)
    s3.rect(0, 0, 596, 172, fill=(1, 1, 1), lw=1.0); s3.label(298, 80, 'F', 11, bold=True)
    D = VR.v()['D']
    if D['t'] == 18:
        s3.rect(0, 176, D['w'], 176 + D['h'], fill=(1, 1, 1), lw=1.0); s3.label(D['w'] / 2, 270, 'D', 11, bold=True)
    else:
        text(c, x3, y3 - 4 * mm, 'Lift panel D: MDF 6 mm, %d × %d (separate sheet).' % (D['w'], D['h']), 8)
    s3.rect(496, 176, 545, 384, fill=(1, 1, 1), lw=1.0); s3.label(520.5, 280, 'E', 9, bold=True)
    s3.rect(549, 176, 598, 384, fill=(1, 1, 1), lw=1.0); s3.label(573.5, 280, 'E', 9, bold=True)

    # cheek cut detail
    x4, y4 = M, 22 * mm
    text(c, x4, y4 + 98 * mm, 'Cheek A: 2 cuts from each 250 × 607 piece', 9, bold=True)
    s4 = Sheet(c, x4, y4, 70 * mm, 95 * mm, (-60, -40, 330, 640), pad=4 * mm)
    s4.rect(0, 0, 250, 607, fill=(0.93, 0.93, 0.93), lw=0.6)
    s4.poly([(0, 0), (250, 0), (250, 32), (100, 232), (100, 607), (0, 607)], fill=(1, 1, 1), lw=1.3)
    s4.line(100, 607, 100, 232, lw=1.4, color=RED, dash=(4, 2)); s4.line(100, 232, 250, 32, lw=1.4, color=RED, dash=(4, 2))
    s4.label(115, 450, '1', 9, bold=True, color=RED); s4.label(185, 160, '2', 9, bold=True, color=RED)
    s4.dim((0, 607), (100, 607), '100', off=4 * mm, size=7)
    s4.dim((100, 607), (250, 607), '150', off=4 * mm, size=7)
    s4.dim((250, 0), (250, 32), '32', off=-4 * mm, size=7)
    s4.dim((250, 32), (250, 232), '200', off=-4 * mm, size=7)
    s4.dim((0, 0), (0, 232), '232', off=4 * mm, size=7)
    s4.label(50, 300, 'A', 12, bold=True)
    text(c, x4 + 72 * mm, y4 + 88 * mm, 'Mark from the front-bottom corner:', 8.5, bold=True)
    for i, ln in enumerate(['cut 1: straight down at 100 mm,', '        from the top to 232 mm high', 'cut 2: from there to the back edge,',
                            '        32 mm above the bottom', '', 'Same for the 2nd cheek.', 'Then decide left / right (page 6).',
                            '', 'Jigsaw: fine blade, good face down.', 'Sand the edges.']):
        text(c, x4 + 72 * mm, y4 + 82 * mm - i * 4.6 * mm, ln, 8.2)
    # wedge
    x5, y5 = M + 128 * mm, 22 * mm
    text(c, x5, y5 + 62 * mm, 'Wedge G (side view)', 9, bold=True)
    s5 = Sheet(c, x5, y5 + 30 * mm, 50 * mm, 28 * mm, (-5, -5, 65, 18), pad=4 * mm)
    s5.poly([(0, 0), (60, 0), (60, 1), (0, 12)], fill=(1, 1, 1), lw=1.2)
    s5.dim((0, 0), (60, 0), '60', off=-4 * mm, size=7)
    s5.dim((0, 0), (0, 12), '12', off=4 * mm, size=7)
    s5.label(66, 0.2, '1', 7, anchor='l')
    text(c, x5, y5 + 24 * mm, 'Plane or sand the slope.', 8.2)
    text(c, x5, y5 + 19.4 * mm, 'Thick end = back (at the tray).', 8.2)
    text(c, x5, y5 + 14.8 * mm, 'Length 400 mm (across).', 8.2)
    footer(c, pg)


# ====================================================================== page 6: cheeks A
def cheek_view(c, x, y, w, h, side, scale_bounds=(-120, -70, 330, 680), marks=True):
    """inside face of a cheek. side=-1 left cheek (front edge on the LEFT of the drawing), +1 right (front on the right)."""
    s = Sheet(c, x, y, w, h, scale_bounds, pad=4 * mm)
    f = (lambda u: u) if side < 0 else (lambda u: 250 - u)          # u = depth behind the front edge
    pts = [(f(u), v) for u, v in G.CHEEK]
    s.poly(pts, fill=(1, 1, 1), lw=1.4)
    if not marks:
        return s
    door_zones(s, f, side)
    # VEDDINGE angles
    for ya in G.ANGLES_V:
        v = ya - 15
        s.rect(min(f(0), f(30)), v, max(f(0), f(30)), v + 17, fill=(0.75, 0.75, 0.75), lw=0.6)
    s.dim((f(0), 0), (f(0), G.ANGLES_V[0] - 15), str(G.ANGLES_V[0] - 15), off=(1 if side < 0 else -1) * 7 * mm, size=7)
    s.dim((f(0), 0), (f(0), G.ANGLES_V[1] - 15), str(G.ANGLES_V[1] - 15), off=(1 if side < 0 else -1) * 13 * mm, size=7)
    # top rail screws (from outside)
    for v in (577, 597):
        s.circle(f(9), v, 2, fill=(0, 0, 0), cross=False)
    # actuator top mount (left only)
    if side < 0 and VR.KEY in DG.MOUNT_BOLT:
        u0, v0 = DG.MOUNT_BOLT[VR.KEY][0], DG.MOUNT_BOLT[VR.KEY][1] - 15
        bx = [p for pts in DG.outline(DG.MOUNT_BOX[VR.KEY]) for p in pts]
        ua, ub = min(p[0] for p in bx), max(p[0] for p in bx); va, vb = min(p[1] for p in bx) - 15, max(p[1] for p in bx) - 15
        s.poly([(f(ua), va), (f(ub), va), (f(ub), vb), (f(ua), vb)], fill=(0.88, 0.93, 1.0), lw=0.6, color=BLUE, dash=(2, 1.5))
        s.circle(f(u0), v0, 4, fill=(1, 1, 1))
        s.dim((f(0), v0), (f(u0), v0), '%.0f' % u0, off=8 * mm, size=7)
        s.dim((f(u0), 0), (f(u0), v0), '%.0f' % v0, off=-10 * mm, size=7, color=BLUE)
        s.label(max(f(ub) + 12, f(100) + 8), vb + 12, 'actuator top mount', 7, color=BLUE, anchor='l')
    # outline dims
    s.dim((f(0), 607), (f(100), 607), '100', off=5 * mm, size=7)
    s.dim((f(0), 0), (f(250), 0), '250', off=-6 * mm, size=7)
    s.label(f(0), -38, 'FRONT', 8, bold=True)
    s.label(f(125), 300, 'A', 16, bold=True)
    return s


def door_zones(s, f, side):
    """printed door parts on a cheek's inside face (u = behind the front edge, v = above the tray)"""
    k = VR.KEY
    zfill = dict(fill=(0.88, 0.93, 1.0), lw=0.6, color=BLUE, dash=(2, 1.5))
    if k == 'LYFTA':
        zone = [(0, 0), (160, 0), (160, 105), (110, 215), (0, 215)]
        s.poly([(f(u), v) for u, v in zone], **zfill)
        if side < 0:
            s.label(f(44), 120, 'door module', 7, color=BLUE); s.label(f(44), 108, '(paper template)', 6.5, color=BLUE)   # left of the mount dimension
    elif k == 'VIPPA':
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
        g = unary_union([Polygon(p) for key in ('uo_plate', 'uo_track') for p in DG.outline(key)]).convex_hull
        s.poly([(f(x), y - 15) for x, y in list(g.exterior.coords)[:-1]], **zfill)
        if side < 0:
            s.label(f(108), 76, 'door module', 7, color=BLUE); s.label(f(108), 64, '+ track', 6.5, color=BLUE)
            s.label(f(108), 52, '(printed template)', 6.5, color=BLUE)            # inside the zone, right of the mount dimension
    elif k == 'HISSA':
        s.poly([(f(2), 0), (f(22), 0), (f(22), 380), (f(2), 380)], **zfill)
        if side < 0:
            s.label(f(30), 330, 'channels', 7, color=BLUE, anchor='l' if side < 0 else 'r')
            s.poly([(f(19), 145), (f(57), 145), (f(57), 167), (f(19), 167)], **zfill)
            s.label(f(62), 152, 'clamp', 7, color=BLUE, anchor='l')
            s.dim((f(57), 0), (f(57), 145), '145', off=-7 * mm, size=7, color=BLUE)


def p_cheeks(c, pg):
    title(c, 'A  Cheeks ×2', 'Inside faces (robot side). Plywood 18 mm. Mark before you assemble.', mod='RULLA')
    top = PH - M - 30 * mm
    text(c, M + 50 * mm, top, 'LEFT cheek', 10, bold=True, anchor='c')
    cheek_view(c, M, 62 * mm, 104 * mm, top - 66 * mm, -1, scale_bounds=(-80, -60, 300, 650))
    text(c, M + 134 * mm, top, 'RIGHT cheek', 10, bold=True, anchor='c')
    text(c, M + 134 * mm, top - 4.5 * mm, 'mirror image, no clamp' if VR.KEY == 'HISSA' else 'mirror image, no actuator mount', 7, color=GREY, anchor='c')
    s2 = Sheet(c, M + 108 * mm, 62 * mm, 52 * mm, top - 66 * mm, (-10, -60, 290, 650), pad=3 * mm)
    s2.poly([(250 - u, v) for u, v in G.CHEEK], fill=(1, 1, 1), lw=1.3)
    door_zones(s2, lambda u: 250 - u, 1)
    for ya in G.ANGLES_V:
        s2.rect(220, ya - 15, 250, ya - 15 + 17, fill=(0.75, 0.75, 0.75), lw=0.6)
    for v in (577, 597):
        s2.circle(250 - 9, v, 2, fill=(0, 0, 0), cross=False)
    s2.label(250, -38, 'FRONT', 8, bold=True)
    s2.label(125, 300, 'A', 14, bold=True)
    xs = M + 163 * mm
    text(c, xs + 10 * mm, top, 'front edge', 9, bold=True, anchor='c')
    se = Sheet(c, xs, 62 * mm, 22 * mm, top - 66 * mm, (-40, -60, 30, 650), pad=2 * mm)
    se.rect(0, 0, 18, 607, fill=(1, 1, 1), lw=1.2)
    for v in [d - 15 for d in G.DOWELS_LEG]:
        se.circle(9, v, 3, fill=(1, 1, 1))
    se.dim((0, 0), (0, G.DOWELS_LEG[0] - 15), str(G.DOWELS_LEG[0] - 15), off=4 * mm, size=6.5)
    se.dim((0, 0), (0, G.DOWELS_LEG[1] - 15), str(G.DOWELS_LEG[1] - 15), off=9 * mm, size=6.5)
    y = 52 * mm
    setfill(c, (0.75, 0.75, 0.75)); c.rect(M, y - 1, 6 * mm, 3 * mm, stroke=0, fill=1)
    text(c, M + 9 * mm, y, 'Steel angle %d (holds VEDDINGE): at the front edge, 30 mm deep, lower edge %d and %d mm up.'
         % (VR.hn('angle'), G.ANGLES_V[0] - 15, G.ANGLES_V[1] - 15), 8)
    setfill(c, (0, 0, 0)); c.circle(M + 3 * mm, y - 6 * mm + 1, 1.2 * mm, stroke=0, fill=1)
    text(c, M + 9 * mm, y - 6 * mm, 'Ø3 through, countersink on the OUTSIDE (flush): screws %d into the top rail C,' % VR.hn('s4x40'), 8)
    text(c, M + 9 * mm, y - 10 * mm, '9 mm from the front edge, 10 and 30 mm below the top.', 8)
    c.setLineWidth(0.6); setstroke(c, BLUE); setfill(c, (0.88, 0.93, 1.0)); c.setDash(2, 1.5)
    c.rect(M, y - 17 * mm, 6 * mm, 3 * mm, stroke=1, fill=1); c.setDash()
    text(c, M + 9 * mm, y - 16 * mm, {'LYFTA': 'Printed door parts: the paper template sets their holes (step 13). Nothing to drill now.',
                                      'VIPPA': 'Printed door parts: the printed template sets their holes (step 13). Nothing to drill now.',
                                      'FÄLLA': 'Actuator top mount: its slots set the holes (step 15). Nothing to drill now.',
                                      'HISSA': 'Channels + clamp: screwed on in steps 13 and 14. Nothing to drill now.'}[VR.KEY], 8, color=BLUE)
    setstroke(c, BLACK); c.setLineWidth(0.8); c.circle(M + 3 * mm, y - 22 * mm + 1, 1.4 * mm, stroke=1, fill=0)
    text(c, M + 9 * mm, y - 22 * mm, 'Front edge: 2 dowel holes Ø6, 15 deep, centred in the 18 mm (front legs E).', 8)
    text(c, M + 9 * mm, y - 28 * mm, 'The slide (step 8) goes on the OUTSIDE of the foot + rail B. Nothing to mark now.', 8, color=GREY)
    footer(c, pg)


# ====================================================================== page 7: tray T
def p_tray(c, pg):
    title(c, 'T  Tray ×1', 'Birch plywood 12 mm, seen from ABOVE. Front at the bottom.', mod='RULLA')
    s = Sheet(c, M, 52 * mm, PW - 2 * M, PH - 2 * M - 70 * mm, (-80, -75, 620, 625), pad=3 * mm)
    out = [(0, 0), (69, 0), (69, 60), (469, 60), (469, 0), (538, 0), (538, 565), (0, 565)]
    s.poly(out, fill=(1, 1, 1), lw=1.5)
    s.rect(40.5, 225, 497.5, 565, fill=None, lw=0.7, color=GREY, dash=(4, 3))
    s.label(269, 420, 'station on the silicone mat, against the back edge', 8, color=GREY)
    for (x0, x1), (b0, b1) in [((19, 55.1), (37.1, 55.1)), ((482.9, 519), (482.9, 500.9))]:
        s.rect(x0, 53, x1, 87, fill=(0.82, 0.82, 0.82), lw=1.1)
        s.hatch(b0, 53, b1, 87)
        s.rect(b0, 53, b1, 87, fill=None, lw=0.6)
    if VR.v()['beam']:
        s.rect(472, 15.5, 494, 33.5, fill=None, lw=0.8, color=BLUE, dash=(2, 1.5)); s.label(483, 38, 'J', 7, bold=True, color=BLUE)
        s.rect(49, 3, 67, 48, fill=None, lw=0.8, color=BLUE, dash=(2, 1.5)); s.label(58, 52, 'K', 7, bold=True, color=BLUE)
    else:
        s.rect(42, 16, 66, 48, fill=None, lw=0.8, color=BLUE, dash=(2, 1.5)); s.label(54, 30, 'foot', 6, bold=True, color=BLUE)
    hy = [15, 70, 125, 180, 235, 270, 340, 410, 480, 545]
    for xh in (9, 529):
        for yh in hy:
            s.circle(xh, yh, 2, fill=(0, 0, 0), cross=False)
    for (xh, yh) in ([(483, 24.5), (58, 14), (58, 37)] if VR.v()['beam'] else []):
        s.circle(xh, yh, 2, fill=(0, 0, 0), cross=False)
    for xd in (119, 269, 419):
        s.rect(xd - 3, 60, xd + 3, 75, fill=None, lw=0.6, dash=(1.5, 1))
    s.dim((0, 565), (538, 565), '538', off=7 * mm)
    s.dim((538, 0), (538, 565), '565', off=-8 * mm)
    s.dim((69, 0), (469, 0), '400', off=-7 * mm)
    s.dim((0, 0), (69, 0), '69', off=-7 * mm, size=7)
    s.dim((469, 60), (469, 0), '60', off=-5 * mm, size=7)
    s.dim((0, 0), (0, 53), '53', off=7 * mm, size=7)
    s.dim((0, 53), (0, 87), '34', off=7 * mm, size=7)
    s.dim((19, 87), (55.1, 87), '36', off=4 * mm, size=7)
    s.dim((0, 87), (19, 87), '19', off=10 * mm, size=6.5)
    s.dim((119, 75), (269, 75), '150', off=4 * mm, size=6.5)
    s.dim((269, 75), (419, 75), '150', off=4 * mm, size=6.5)
    s.label(269, 30, 'notch for the ramp wedge G', 8)
    s.label(269, -58, 'FRONT', 9, bold=True)
    s.label(269, 300, 'T', 20, bold=True)
    y = 53 * mm
    setfill(c, BLACK); c.circle(M + 2 * mm, y + 1, 1.2 * mm, stroke=0, fill=1)
    text(c, M + 7 * mm, y, 'Ø4.5 through, countersink from BELOW. Heads flush or deeper: the tray runs 3 mm above the floor.', 8)
    text(c, M + 7 * mm, y - 4.5 * mm, 'Lines 9 mm from both side edges: cheek feet 15–235 (5), rails 270–545 (5).', 8)
    c.setLineWidth(0.6); setstroke(c, BLACK); c.setDash(1.5, 1); c.rect(M, y - 11 * mm, 4 * mm, 3 * mm, stroke=1, fill=0); c.setDash()
    text(c, M + 7 * mm, y - 10 * mm, 'Ø6 dowel holes, 15 deep, into the notch edge, centred in the 12 mm (wedge G).', 8)
    setfill(c, (0.82, 0.82, 0.82)); c.rect(M, y - 16 * mm, 4 * mm, 3 * mm, stroke=0, fill=1)
    text(c, M + 7 * mm, y - 15 * mm, 'Cut-out 36 × 34 through: drill Ø8 in the 4 corners, then jigsaw.', 8)
    sh = Sheet(c, M, y - 22 * mm, 4 * mm, 4 * mm, (0, 0, 10, 10), pad=0)
    sh.hatch(0, 0, 10, 10)
    text(c, M + 7 * mm, y - 20.5 * mm, 'Hatched = wheel block H, glued in later (inner side of the cut-out).', 8)
    c.setLineWidth(0.8); setstroke(c, BLUE); c.setDash(2, 1.5); c.rect(M, y - 26.5 * mm, 4 * mm, 3 * mm, stroke=1, fill=0); c.setDash()
    if VR.v()['beam']:
        text(c, M + 7 * mm, y - 25.5 * mm, 'Blue = blocks J + K (step 12). K: 2 holes, 58 from the LEFT edge, 14 and 37 from the front.', 8)
        text(c, M + 7 * mm, y - 30 * mm, 'J: 1 hole, 55 from the RIGHT edge, 24.5 from the front.', 8)
    else:
        text(c, M + 7 * mm, y - 25.5 * mm, 'Blue = actuator foot (step 14): centre 54 from the LEFT edge, 32 from the front.', 8)
        text(c, M + 7 * mm, y - 30 * mm, 'Its 2 screws go in from above. Nothing to drill now.', 8)
    footer(c, pg)


# ====================================================================== page 8: small parts
def p_small(c, pg):
    title(c, 'B  C  G  H  J  K' if VR.v()['beam'] else 'B  C  G  H', 'Small parts. Plywood 18 mm (wedge G: hardwood 12 mm).')
    # B
    s = Sheet(c, M, PH - M - 52 * mm, 85 * mm, 30 * mm, (-20, -20, 335, 60), pad=3 * mm)
    s.rect(0, 0, 315, 32, lw=1.2); s.label(157, 9, 'B', 10, bold=True)
    s.dim((0, 32), (315, 32), '315', off=4 * mm, size=7); s.dim((315, 0), (315, 32), '32', off=-4 * mm, size=7)
    head(c, M, PH - M - 21 * mm, 'B  Side rail ×2', 'RULLA')
    # C
    head(c, M + 92 * mm, PH - M - 21 * mm, 'C  Top rail ×1  (seen from the back)', 'RULLA')
    s = Sheet(c, M + 92 * mm, PH - M - 56 * mm, PW - 2 * M - 92 * mm, 34 * mm, (-20, -25, 522, 62), pad=3 * mm)
    s.rect(0, 0, 502, 40, lw=1.2); s.label(150, 12, 'C', 10, bold=True)
    for xh in (51, 251, 451):
        s.circle(xh, 20, 2.2, fill=(0, 0, 0), cross=False)
    for xh in (0, 502):
        for yh in (10, 30):
            s.line(xh, yh, xh + (9 if xh == 0 else -9), yh, lw=0.8, dash=(1.5, 1))
    s.dim((0, 40), (502, 40), '502', off=4 * mm, size=7); s.dim((502, 0), (502, 40), '40', off=-4 * mm, size=7)
    s.dim((51, 0), (251, 0), '200', off=-4 * mm, size=6.5); s.dim((251, 0), (451, 0), '200', off=-4 * mm, size=6.5)
    text(c, M + 92 * mm, PH - M - 60 * mm, '3 × Ø4 through, countersink on this back face:', 7.5)
    text(c, M + 92 * mm, PH - M - 64 * mm, 'screws %d go into VEDDINGE.' % VR.hn('s35x30'), 7.5)
    text(c, M + 92 * mm, PH - M - 68 * mm, 'Ends: pilot holes Ø3, 10 and 30 mm from the top', 7.5)
    text(c, M + 92 * mm, PH - M - 72 * mm, '(screws %d come through the cheeks).' % VR.hn('s4x40'), 7.5)

    # G wedge top view
    y0 = PH - M - 140 * mm
    head(c, M, y0 + 58 * mm, 'G  Ramp wedge ×1  (seen from above, front at the bottom)', 'KILA')
    s = Sheet(c, M, y0 + 10 * mm, 110 * mm, 44 * mm, (-25, -25, 425, 85), pad=3 * mm)
    s.rect(0, 0, 400, 60, lw=1.2)
    for xd in (50, 200, 350):
        s.rect(xd - 3, 60, xd + 3, 75, fill=None, lw=0.6, dash=(1.5, 1))
    s.label(200, 22, 'G', 10, bold=True)
    s.label(200, 4, 'thin edge (1 mm) = front', 6.5, color=GREY)
    s.dim((0, 0), (400, 0), '400', off=-4 * mm, size=7); s.dim((400, 0), (400, 60), '60', off=-4 * mm, size=7)
    s.dim((50, 75), (200, 75), '150', off=3 * mm, size=6.5); s.dim((200, 75), (350, 75), '150', off=3 * mm, size=6.5)
    s.dim((0, 75), (50, 75), '50', off=3 * mm, size=6.5)
    sv = Sheet(c, M + 118 * mm, y0 + 14 * mm, 60 * mm, 32 * mm, (-6, -6, 66, 18), pad=3 * mm)
    sv.poly([(0, 0), (60, 0), (60, 1), (0, 12)], lw=1.2)
    sv.rect(-0.01, 4.5, 15, 7.5, fill=None, lw=0.5, dash=(1.5, 1))
    sv.dim((0, 0), (60, 0), '60', off=-4 * mm, size=7); sv.dim((0, 0), (0, 12), '12', off=4 * mm, size=7)
    text(c, M + 118 * mm, y0 + 10 * mm, 'side view: back 12 mm, front 1 mm', 7.5)
    text(c, M, y0 + 6 * mm, '3 dowel holes Ø6 × 15 in the thick back edge, centred (6 mm from the bottom). Same spacing as the tray notch.', 7.5)

    # H wheel block
    y1 = 70 * mm
    head(c, M, y1 + 52 * mm, 'H  Wheel block ×2', 'RULLA')
    s = Sheet(c, M, y1 + 4 * mm, 55 * mm, 44 * mm, (-14, -14, 48, 38), pad=3 * mm)
    s.rect(0, 0, 34, 28, lw=1.2)
    s.circle(17, 12, 4, fill=(1, 1, 1))
    s.dim((0, 28), (34, 28), '34', off=4 * mm, size=7); s.dim((34, 0), (34, 28), '28', off=-4 * mm, size=7)
    s.dim((0, 0), (0, 12), '12', off=4 * mm, size=7)
    text(c, M, y1 + 2 * mm, 'Ø8 through the 18 mm, square to the face.', 7.5)
    text(c, M, y1 - 2.5 * mm, 'Drill press or a drill guide: the wheel must run', 7.5)
    text(c, M, y1 - 7 * mm, 'straight and touch the floor.', 7.5)

    if not VR.v()['beam']:
        footer(c, pg)
        return
    # J sensor block
    head(c, M + 66 * mm, y1 + 52 * mm, 'J  Sensor block ×1', 'VAKTA')
    s = Sheet(c, M + 66 * mm, y1 + 4 * mm, 40 * mm, 44 * mm, (-14, -12, 30, 70), pad=3 * mm)
    s.rect(0, 0, 22, 60, lw=1.2)
    s.rect(1, 14.5, 21, 45.5, fill=(0.35, 0.35, 0.35), lw=0.6)
    s.dim((0, 60), (22, 60), '22', off=3.5 * mm, size=7); s.dim((0, 0), (0, 60), '60', off=4 * mm, size=7)
    s.dim((22, 0), (22, 14.5), '14.5', off=-4 * mm, size=6.5)
    s.label(0, -9, '← lens side (to K)', 6.5, anchor='l', color=GREY)
    text(c, M + 66 * mm, y1 + 2 * mm, 'Sensor on the 22 mm face,', 7.5)
    text(c, M + 66 * mm, y1 - 2.5 * mm, 'lens toward K. Mark through', 7.5)
    text(c, M + 66 * mm, y1 - 7 * mm, 'its 2 holes, screws %d (3 × 20).' % VR.hn('s3x20'), 7.5)

    # K reflector block
    head(c, M + 118 * mm, y1 + 52 * mm, 'K  Reflector block ×1', 'VAKTA')
    s = Sheet(c, M + 118 * mm, y1 + 4 * mm, 55 * mm, 44 * mm, (-14, -12, 58, 70), pad=3 * mm)
    s.rect(0, 0, 45, 60, lw=1.2)
    s.rect(0, 10, 40, 50, fill=(0.9, 0.3, 0.25), lw=0.6)
    s.label(0, -9, '← front', 6.5, anchor='l', color=GREY)
    s.dim((0, 60), (45, 60), '45', off=3.5 * mm, size=7); s.dim((45, 0), (45, 60), '60', off=-4 * mm, size=7)
    text(c, M + 118 * mm, y1 + 2 * mm, 'Reflector on the 45 mm face (inside),', 7.5)
    text(c, M + 118 * mm, y1 - 2.5 * mm, 'flush with the front end of K,', 7.5)
    text(c, M + 118 * mm, y1 - 7 * mm, 'centre 30 mm up.', 7.5)
    footer(c, pg)


# ====================================================================== page 9: MDF fronts
def door_drawing(c, y1):
    k = VR.KEY; D = VR.v()['D']; w, h = D['w'], D['h']
    head(c, M, y1 + 60 * mm, 'D  %s ×1' % D['name'] + ('  (MDF 6 mm)' if D['t'] == 6 else ''), k)
    s = Sheet(c, M, y1, 100 * mm, 54 * mm, (-30, -30, 520, 240), pad=3 * mm)
    s.rect(0, 0, w, h, lw=1.3); s.label(w / 2, 90, 'D', 14, bold=True)
    s.dim((0, h), (w, h), str(w), off=4 * mm, size=7.5); s.dim((w, 0), (w, h), str(h), off=-5 * mm, size=7.5)
    if k == 'LYFTA':
        s.line(0, 187, 492, 187, lw=0.5, dash=(2, 1.5))
        text(c, M + 108 * mm, y1 + 60 * mm, 'side section', 7.5, color=GREY)
        ss = Sheet(c, M + 106 * mm, y1 + 2 * mm, 36 * mm, 54 * mm, (-14, -15, 30, 215), pad=2 * mm)
        ss.poly([(0, 0), (18, 0), (18, 204), (17, 204), (0, 187)], lw=1.2)
        ss.dim((0, 187), (0, 204), '17', off=4 * mm, size=6.5)
        ss.label(9, -12, 'front →', 6.5, color=GREY)
        lines = [('45° chamfer on the', False), ('TOP BACK edge,', True), ('leave 1 mm flat at', False), ('the front.', False), ('', False),
                 ('Table saw at 45°,', False), ('or plane it and', False), ('check with a square.', False)]
        tx = M + 146 * mm
    elif k == 'VIPPA':
        for x0 in (0, w - 17):
            s.rect(x0, 23, x0 + 17, 128, fill=None, lw=0.6, dash=(2, 1.5))
        s.dim((w, 0), (w, 23), '23', off=-12 * mm, size=6.5)
        lines = [('Straight edges, no chamfer.', True), ('2 mm lower than the other', False), ('doors: 6 mm gap under', False),
                 ('VEDDINGE.', False), ('', False), ('Dashed (back face): the', False), ('2 printed brackets, step 14,', False),
                 ('bottom 23 mm up, flush', False), ('with the side edges.', False)]
        tx = M + 108 * mm
    elif k == 'FÄLLA':
        s.rect(0, h - 14, w, h, fill=(0.85, 0.85, 0.85), lw=0.5)
        s.rect(3, h - 80, 15, h, fill=None, lw=0.6, dash=(2, 1.5))
        s.dim((0, h - 80), (3, h - 80), '3', off=-4 * mm, size=6.5); s.dim((15, h), (15, h - 80), '80', off=-4 * mm, size=6.5)
        lines = [('Straight edges, no chamfer.', True), ('', False), ('Grey (front, top edge): the', False), ('piano hinge leaf, step 13.', False),
                 ('', False), ('Dashed (back face): the', False), ('printed lever, step 14: 3 mm', False), ('from the LEFT edge, lower', False),
                 ('end 80 mm below the top.', False)]
        tx = M + 108 * mm
    else:
        s.circle(33, h - 5, 3, fill=(1, 1, 1))
        s.rect(18, h - 78, 48, h + 5, fill=None, lw=0.6, dash=(2, 1.5))
        s.dim((0, h + 5), (33, h + 5), '33', off=9 * mm, size=6.5)
        lines = [('MDF 6 mm. Paint the front.', True), ('', False), ('Hole Ø3.4 through for the', False), ('saddle bolt (step 12): 33 mm', False),
                 ('from the LEFT edge, 5 mm', False), ('below the top.', False), ('', False), ('Dashed: the printed saddle.', False),
                 ('Straight, square edges: it', False), ('slides in the channels.', False)]
        tx = M + 108 * mm
    yy = y1 + 48 * mm
    for ln, b in lines:
        if ln:
            text(c, tx, yy, ln, 7.5, bold=b)
        yy -= 4 * mm



def p_fronts(c, pg):
    title(c, 'F  D  E  –  MDF fronts', ('MDF 18 mm' if VR.v()['D']['t'] == 18 else 'MDF 18 mm (lift panel D: 6 mm)') +
          '. Sand, then paint white (match VEDDINGE). Seen from the front.')
    y0 = PH - M - 92 * mm
    head(c, M, y0 + 64 * mm, 'F  Fascia ×1', 'STYRA')
    s = Sheet(c, M, y0, PW - 2 * M, 60 * mm, (-30, -45, 626, 200), pad=3 * mm)
    s.rect(0, 0, 596, 172, lw=1.3)
    bx = 596 - 78
    s.circle(bx, 86, 9.5, fill=(1, 1, 1))
    s.circle(bx, 86, 15, fill=None, lw=0.6, dash=(1.5, 1), cross=False)
    s.rect(38, 0, 558, 13, fill=None, lw=0.6, dash=(2, 1.5))
    for xa in (16, 550):
        for ya in (15, 135):
            s.rect(xa, ya, xa + 30, ya + 17, fill=(0.85, 0.85, 0.85), lw=0.4, dash=(1, 1))
    s.label(200, 100, 'F', 14, bold=True)
    s.dim((0, 172), (596, 172), '596', off=5 * mm, size=7.5)
    s.dim((596, 0), (596, 172), '172', off=-6 * mm, size=7.5)
    s.dim((bx, 172), (596, 172), '78', off=10 * mm, size=7)
    s.dim((bx, 0), (bx, 86), '86', off=6 * mm, size=7)
    s.dim((0, 0), (38, 0), '38', off=-5 * mm, size=7)
    s.dim((38, 0), (558, 0), 'groove 520 long (bottom edge)', off=-5 * mm, size=7)
    yy = y0 - 4 * mm
    for ln in ['Button: Ø19 through. From the BACK a Ø30 recess, 8 deep (dashed circle): the nut needs it.',
               'Bottom edge: groove 13 wide × 3 deep, centred in the 18 mm, 520 long (LED strip, 50 cm).',
               "At the groove's left end: a 6 mm notch through the back lip (LED cable).",
               'Grey dashed (back face): 4 steel angles %d in step 3, 16 mm from the side edges, 15 and 135 mm up.' % VR.hn('angle')]:
        text(c, M, yy, ln, 8); yy -= 4.5 * mm
    sg = Sheet(c, PW - M - 36 * mm, yy - 30 * mm, 36 * mm, 28 * mm, (-12, -10, 30, 30), pad=2 * mm)
    sg.poly([(0, 0), (2.5, 0), (2.5, 3), (15.5, 3), (15.5, 0), (18, 0), (18, 25), (0, 25)], lw=1.1)
    sg.dim((2.5, 3), (15.5, 3), '13', off=4 * mm, size=6.5)
    sg.dim((18, 0), (18, 3), '3', off=-3 * mm, size=6.5)
    text(c, PW - M - 36 * mm, yy - 33 * mm, 'groove, end view', 7, color=GREY)

    y1 = 72 * mm
    door_drawing(c, y1)

    y2 = 18 * mm
    head(c, M, y2 + 46 * mm, 'E  Front legs ×2  (seen from the back)', 'RULLA')
    for i in range(2):
        s = Sheet(c, M + 6 * mm + i * 32 * mm, y2 - 4 * mm, 30 * mm, 46 * mm, (-22, -10, 60, 230), pad=2 * mm)
        s.rect(0, 0, 49, 208, lw=1.2)
        xd = 11 if i == 0 else 38
        for v in (43, 163):
            s.circle(xd, v, 3, fill=(1, 1, 1))
        s.label(24.5, 100, 'E', 10, bold=True)
        s.label(24.5, 218, 'left' if i == 0 else 'right', 6.5, color=GREY)
        if i == 0:
            s.dim((0, 0), (0, 208), '208', off=4 * mm, size=6.5)
            s.dim((0, 0), (11, 0), '11', off=-3 * mm, size=6)
    yy = y2 + 34 * mm
    for ln, b in [('Dowel holes Ø6 × 15 deep, 11 mm from the INNER', False), ('long edge (towards the door), 43 and 163 mm', False),
                  ('from the bottom. Leg 49 × 208.', False), ('', False), ('Left and right legs are mirror images:', True),
                  ('mark one, flip it over, mark the other.', False)]:
        if ln:
            text(c, M + 74 * mm, yy, ln, 8, bold=b)
        yy -= 4.5 * mm
    footer(c, pg)


# ====================================================================== page 10: worktop, VEDDINGE, METOD back, rod
def p_ikea_cuts(c, pg):
    title(c, {'LYFTA': 'W  VEDDINGE  METOD  R', 'FÄLLA': 'W  VEDDINGE  METOD  hinge'}.get(VR.KEY, 'W  VEDDINGE  METOD'),
          'Cuts and holes in the IKEA parts.' + {'LYFTA': ' Steel rod R.', 'FÄLLA': ' Piano hinge.'}.get(VR.KEY, ''))
    y0 = PH - M - 66 * mm
    head(c, M, y0 + 42 * mm, 'W  JÄRSTORP: cut 1860 → 600', 'METOD')
    s = Sheet(c, M, y0, PW - 2 * M, 38 * mm, (-30, -40, 1890, 700), pad=3 * mm)
    s.rect(0, 0, 1860, 635, fill=(0.95, 0.95, 0.95), lw=0.8)
    s.rect(0, 0, 600, 635, fill=(1, 1, 1), lw=1.4)
    s.line(600, -30, 600, 665, lw=1.4, color=RED, dash=(4, 2))
    s.label(300, 300, 'W', 14, bold=True); s.label(1230, 300, 'spare 1256', 8, color=GREY)
    s.dim((0, 635), (600, 635), '600', off=4 * mm, size=7.5)
    s.dim((1860, 0), (1860, 635), '635', off=-5 * mm, size=7.5)
    text(c, M, y0 - 3 * mm, 'Masking tape on the cut line. Laminate face DOWN for a jigsaw or circular saw (fine blade, guide rail).', 8)
    text(c, M, y0 - 7.5 * mm, 'Seal BOTH short edges (the cut and the old end) with iron-on edge tape or 2 coats of varnish.', 8)

    y1 = PH - M - 168 * mm
    head(c, M, y1 + 82 * mm, 'VEDDINGE: handle holes', 'RULLA')
    text(c, M, y1 + 77.5 * mm, 'seen from the front', 7.5, color=GREY)
    s = Sheet(c, M, y1, 88 * mm, 74 * mm, (-30, -40, 630, 450), pad=3 * mm)
    s.rect(0, 0, 597, 397, lw=1.3)
    hy = 397 - 47
    for xh in (298.5 - 32, 298.5 + 32):
        s.circle(xh, hy, 2.5, fill=(1, 1, 1))
    s.rect(248.5, hy - 12, 348.5, hy + 12, fill=None, lw=0.5, dash=(2, 1.5))
    s.dim((298.5 - 32, hy - 12), (298.5 + 32, hy - 12), '64', off=-5 * mm, size=7)
    s.dim((597, hy), (597, 397), '47', off=-5 * mm, size=7)
    s.dim((0, 397), (298.5, 397), 'centre', off=5 * mm, size=7)
    s.dim((0, 0), (597, 0), '597', off=-5 * mm, size=7)
    s.label(298.5, 150, 'VEDDINGE', 9, bold=True)
    yy = y1 - 4 * mm
    for ln in ['Ø5 through, 47 mm below the TOP edge,', 'centred. Drill from the front into a scrap', 'block: no chipping at the back.']:
        text(c, M, yy, ln, 8); yy -= 4.3 * mm

    xb = M + 98 * mm
    head(c, xb, y1 + 82 * mm, 'METOD back panel', 'STYRA')
    text(c, xb, y1 + 77.5 * mm, 'seen from the FRONT (inside), heights above the floor', 7.5, color=GREY)
    s = Sheet(c, xb, y1, PW - M - xb, 74 * mm, (-80, -40, 640, 860), pad=3 * mm)
    s.rect(0, 0, 564, 782, lw=1.2)
    s.line(282, 0, 282, 782, lw=0.4, dash=(4, 2, 1, 2), color=GREY)
    fx, fy = 282 + G.FAN['x'], G.FAN['y']
    s.circle(fx, fy, G.FAN['hole'] / 2, fill=(1, 1, 1))
    for dx in (-52.5, 52.5):
        for dy in (-52.5, 52.5):
            s.circle(fx + dx, fy + dy, 2.5, fill=None, cross=False)
    cx, cy = 282 + G.CABLE_HOLE['x'], G.CABLE_HOLE['y']
    s.circle(cx, cy, G.CABLE_HOLE['d'] / 2, fill=(1, 1, 1))
    s.label(fx, fy - 90, 'fan Ø115', 7); s.label(cx, cy - 45, 'Ø45', 7)
    s.dim((fx, 782), (282, 782), '120', off=5 * mm, size=7)
    s.dim((282, 782), (cx, 782), '200', off=5 * mm, size=7)
    s.dim((0, 0), (0, fy), '700', off=6 * mm, size=7)
    s.dim((564, 0), (564, cy), '740', off=-6 * mm, size=7)
    yy = y1 - 4 * mm
    for ln in ['Fan: 4 × Ø4.5 on a 105 mm square, fan inside.', 'Ø45: KOPPLA plug out to the wall socket.',
               'Thin fibreboard: jigsaw or hole saw.']:
        text(c, xb, yy, ln, 8); yy -= 4.3 * mm

    y2 = 32 * mm
    if VR.KEY == 'FÄLLA':
        head(c, M, y2 + 22 * mm, 'Piano hinge 32 mm: cut 500 → 490', 'FÄLLA')
        s = Sheet(c, M, y2, 120 * mm, 18 * mm, (-20, -20, 520, 36), pad=3 * mm)
        s.rect(0, 0, 490, 32, fill=(0.85, 0.85, 0.85), lw=1.0)
        s.rect(490, 0, 500, 32, fill=(0.96, 0.96, 0.96), lw=0.6)
        s.line(0, 16, 500, 16, lw=0.5)
        s.line(490, -8, 490, 40, lw=1.3, color=RED, dash=(3, 2))
        s.dim((0, 32), (490, 32), '490', off=4 * mm, size=7)
        yy = y2 + 14 * mm
        for ln in ['Hacksaw between two screw holes,', 'file the cut end smooth.', '490 = flap width (492) − 2.']:
            text(c, M + 126 * mm, yy, ln, 8); yy -= 4.3 * mm
        footer(c, pg)
        return
    if VR.KEY != 'LYFTA':
        footer(c, pg)
        return
    head(c, M, y2 + 22 * mm, 'R  Steel rod 8 × 8: cut 486', 'LYFTA')
    s = Sheet(c, M, y2, 120 * mm, 18 * mm, (-20, -12, 1010, 20), pad=3 * mm)
    s.rect(0, 0, 486, 8, fill=(0.85, 0.85, 0.85), lw=1.0)
    s.rect(486, 0, 1000, 8, fill=(0.96, 0.96, 0.96), lw=0.6)
    s.line(486, -8, 486, 16, lw=1.3, color=RED, dash=(3, 2))
    s.dim((0, 8), (486, 8), '486', off=4 * mm, size=7)
    yy = y2 + 14 * mm
    for ln in ['Hacksaw, then file a small chamfer', 'on both ends. 486 = space between', 'the cheeks (502) − 16.']:
        text(c, M + 126 * mm, yy, ln, 8); yy -= 4.3 * mm
    footer(c, pg)


PAGES = [p_cover, p_start, p_parts, p_cutlist, p_diagrams, p_cheeks, p_tray, p_small, p_fronts, p_ikea_cuts]

