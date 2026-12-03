"""reportlab helpers for an IKEA-style plan: fonts, dimension lines, part letters, hardware tags, icons."""
import io
import math
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader



def _font(name):
    """path of a DejaVu font: $PARKERA_FONTS, then the usual Linux / macOS font folders"""
    import glob, os
    dirs = [os.environ.get('PARKERA_FONTS', ''), '/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/TTF',
            '/usr/share/fonts/dejavu', '/usr/share/fonts/dejavu-sans-fonts', '/usr/local/share/fonts',
            os.path.expanduser('~/.local/share/fonts'), os.path.expanduser('~/Library/Fonts'), '/Library/Fonts']
    for d in dirs:
        if d and os.path.isfile(os.path.join(d, name)):
            return os.path.join(d, name)
    hits = sorted(glob.glob('/usr/share/fonts/**/' + name, recursive=True))
    if hits:
        return hits[0]
    raise SystemExit('font %s not found: install DejaVu Sans (Debian/Ubuntu fonts-dejavu-core, Arch ttf-dejavu) '
                     'or set PARKERA_FONTS to the folder that has it' % name)


pdfmetrics.registerFont(TTFont('Sans', _font('DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('SansB', _font('DejaVuSans-Bold.ttf')))

PW, PH = A4
M = 12 * mm
BLACK = (0, 0, 0)
GREY = (0.55, 0.55, 0.55)
LIGHT = (0.88, 0.88, 0.88)
YELLOW = (1.0, 0.85, 0.20)
RED = (0.85, 0.15, 0.12)
GREEN = (0.10, 0.55, 0.25)
BLUE = (0.10, 0.35, 0.75)


def setfill(c, rgb):
    c.setFillColorRGB(*rgb)


def setstroke(c, rgb):
    c.setStrokeColorRGB(*rgb)


def text(c, x, y, s, size=9, bold=False, color=BLACK, anchor='l', font=None, raw=False):
    """draw a string; it is translated (i18n.tr) unless raw=True"""
    import i18n
    f = font or ('SansB' if bold else 'Sans')
    s, size = i18n.place(c, x, y, s, size, f, anchor, raw)
    if not i18n.DRAW and i18n.axis(c):
        return                                # measuring pass: upright text is measured, not drawn
    c.setFont(f, size)
    setfill(c, color)
    if anchor == 'c':
        c.drawCentredString(x, y, s)
    elif anchor == 'r':
        c.drawRightString(x, y, s)
    else:
        c.drawString(x, y, s)


def text_w(s, size=9, bold=False, font=None, raw=False):
    from i18n import tr
    return pdfmetrics.stringWidth(s if raw else tr(s), font or ('SansB' if bold else 'Sans'), size)


def wrap(c, x, y, s, width, size=9, lead=None, bold=False, color=BLACK):
    """simple word wrap, returns the y below the last line"""
    lead = lead or size * 1.28
    for line in wrap_lines(s, width, size, bold):
        text(c, x, y, line, size, bold, color, raw=True)
        y -= lead
    return y


def wrap_lines(s, width, size=9, bold=False):
    """translate s, then break it into lines no wider than width (pt)"""
    from i18n import tr
    out, line = [], ''
    for w in tr(s).split():
        t = (line + ' ' + w).strip()
        if text_w(t, size, bold, raw=True) > width and line:
            out.append(line)
            line = w
        else:
            line = t
    if line:
        out.append(line)
    return out


VERSION = 'v3 · 2026-12-03'


def footer(c, page, title=None):
    if title is None:
        import variant as VR
        title = 'PARKERA · %s %s · build plan' % (VR.KEY, VR.v()['what'])
    text(c, M, 8 * mm, title, 7, color=GREY)
    text(c, PW / 2, 8 * mm, str(page), 9, bold=True, anchor='c')
    text(c, PW - M, 8 * mm, VERSION, 7, color=GREY, anchor='r', raw=True)


def step_no(c, x, y, n, size=30):
    text(c, x, y, str(n), size, bold=True)


def frame(c, x, y, w, h, lw=0.6, color=LIGHT, radius=3 * mm, fill=None):
    c.setLineWidth(lw)
    setstroke(c, color)
    if fill:
        setfill(c, fill)
    c.roundRect(x, y, w, h, radius, stroke=1, fill=1 if fill else 0)


def place_image(c, im, x, y, w=None, h=None, mapping=None):
    """place a PIL image with its lower-left at (x, y); fit into w x h keeping aspect. Returns (scale, x0, y0top) map fn."""
    iw, ih = im.size
    s = min((w / iw) if w else 1e9, (h / ih) if h else 1e9)
    dw, dh = iw * s, ih * s
    ox = x + ((w - dw) / 2 if w else 0)
    oy = y + ((h - dh) / 2 if h else 0)
    buf = io.BytesIO(); im.save(buf, 'PNG'); buf.seek(0)
    c.drawImage(ImageReader(buf), ox, oy, dw, dh)

    def to_page(p3):
        u, v = mapping(p3)
        return ox + u * s, oy + dh - v * s
    return to_page


# ---------------------------------------------------------------- marks
def arrow_head(c, x, y, ang, size=2.2 * mm, color=BLACK):
    setfill(c, color)
    a1, a2 = ang + math.radians(160), ang - math.radians(160)
    p = c.beginPath()
    p.moveTo(x, y)
    p.lineTo(x + size * math.cos(a1), y + size * math.sin(a1))
    p.lineTo(x + size * math.cos(a2), y + size * math.sin(a2))
    p.close()
    c.drawPath(p, stroke=0, fill=1)


def dim(c, p1, p2, label, off=6 * mm, size=8, color=BLACK, ext=True, inside=True, lw=0.5, bold=False):
    """dimension between page points p1, p2, offset perpendicular by off (sign picks the side)."""
    (x1, y1), (x2, y2) = p1, p2
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    if L < 1e-6:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    a1 = (x1 + nx * off, y1 + ny * off); a2 = (x2 + nx * off, y2 + ny * off)
    c.setLineWidth(lw); setstroke(c, color)
    if ext:
        sgn = 1 if off >= 0 else -1
        c.line(x1 + nx * sgn * 1.0 * mm, y1 + ny * sgn * 1.0 * mm, a1[0] + nx * sgn * 1.2 * mm, a1[1] + ny * sgn * 1.2 * mm)
        c.line(x2 + nx * sgn * 1.0 * mm, y2 + ny * sgn * 1.0 * mm, a2[0] + nx * sgn * 1.2 * mm, a2[1] + ny * sgn * 1.2 * mm)
    c.line(a1[0], a1[1], a2[0], a2[1])
    ang = math.atan2(uy, ux)
    hs = min(2.0 * mm, L / 3)
    if inside:
        arrow_head(c, a1[0], a1[1], ang + math.pi, hs, color); arrow_head(c, a2[0], a2[1], ang, hs, color)
    else:
        arrow_head(c, a1[0], a1[1], ang, hs, color); arrow_head(c, a2[0], a2[1], ang + math.pi, hs, color)
        c.line(a1[0], a1[1], a1[0] - ux * 4 * mm, a1[1] - uy * 4 * mm)
        c.line(a2[0], a2[1], a2[0] + ux * 4 * mm, a2[1] + uy * 4 * mm)
    mx_, my_ = (a1[0] + a2[0]) / 2, (a1[1] + a2[1]) / 2
    deg = math.degrees(ang)
    if deg > 90.1 or deg < -89.9:
        deg += 180
    c.saveState()
    c.translate(mx_, my_)
    c.rotate(deg)
    tw = text_w(label, size, bold)
    setfill(c, (1, 1, 1))
    c.rect(-tw / 2 - 1, 0.6 * mm - 0.5, tw + 2, size * 0.95, stroke=0, fill=1)
    text(c, 0, 0.9 * mm, label, size, bold=bold, color=color, anchor='c')
    c.restoreState()


def leader(c, p_from, p_to, color=BLACK, lw=0.5, dot=True):
    c.setLineWidth(lw); setstroke(c, color)
    c.line(p_from[0], p_from[1], p_to[0], p_to[1])
    if dot:
        setfill(c, color)
        c.circle(p_to[0], p_to[1], 0.7, stroke=0, fill=1)


def letter(c, x, y, s, r=3.6 * mm, fill=(1, 1, 1), color=BLACK, size=None):
    c.setLineWidth(0.9); setstroke(c, color); setfill(c, fill)
    c.circle(x, y, r, stroke=1, fill=1)
    text(c, x, y - (size or r * 1.15) * 0.36, s, size or r * 1.15, bold=True, color=color, anchor='c')


def hwtag(c, x, y, num, qty=None, size=8):
    """hardware id in a rounded box, optional 'x qty' to the right"""
    s = str(num)
    w = text_w(s, size, True) + 3 * mm
    h = size + 2.4 * mm
    c.setLineWidth(0.8); setstroke(c, BLACK); setfill(c, (1, 1, 1))
    c.roundRect(x, y - h / 2, w, h, 1.2 * mm, stroke=1, fill=1)
    text(c, x + w / 2, y - size * 0.36, s, size, bold=True, anchor='c')
    if qty:
        text(c, x + w + 1.2 * mm, y - size * 0.36, '×%s' % qty, size + 1, bold=True)
    return w


def check(c, x, y, ok=True, s=4.2 * mm):
    c.setLineWidth(1.6)
    if ok:
        setstroke(c, GREEN)
        c.line(x, y + s * 0.45, x + s * 0.35, y + s * 0.1); c.line(x + s * 0.35, y + s * 0.1, x + s, y + s * 0.9)
    else:
        setstroke(c, RED)
        c.line(x, y, x + s, y + s); c.line(x, y + s, x + s, y)


def bigX(c, x, y, w, h, lw=2.2):
    c.setLineWidth(lw); setstroke(c, RED)
    c.line(x, y, x + w, y + h); c.line(x, y + h, x + w, y)


def checkbox(c, x, y, s=3.4 * mm):
    c.setLineWidth(0.7); setstroke(c, BLACK)
    c.rect(x, y, s, s, stroke=1, fill=0)


def callout_box(c, x, y, w, h, title=None, warn=False):
    frame(c, x, y, w, h, lw=1.0 if warn else 0.6, color=RED if warn else (0.6, 0.6, 0.6), radius=2.5 * mm,
          fill=(1, 0.96, 0.94) if warn else (0.97, 0.97, 0.97))
    if title:
        text(c, x + 3 * mm, y + h - 5.5 * mm, title, 9, bold=True, color=RED if warn else BLACK)


# ---------------------------------------------------------------- pictograms (simple, IKEA-like)
def _l(c, *pts, lw=1.0):
    c.setLineWidth(lw)
    p = c.beginPath(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    c.drawPath(p, stroke=1, fill=0)


def person(c, x, y, s=1.0):
    setstroke(c, BLACK); setfill(c, BLACK); c.setLineWidth(1.2 * s)
    c.circle(x, y + 11 * mm * s, 1.8 * mm * s, stroke=0, fill=1)
    _l(c, (x, y + 9 * mm * s), (x, y + 4 * mm * s), lw=1.6 * s)
    _l(c, (x - 3 * mm * s, y + 6.5 * mm * s), (x, y + 8 * mm * s), (x + 3 * mm * s, y + 6.5 * mm * s), lw=1.3 * s)
    _l(c, (x - 2.2 * mm * s, y), (x, y + 4 * mm * s), (x + 2.2 * mm * s, y), lw=1.4 * s)


def icon(c, kind, x, y, s=14 * mm, label=None):
    """draw a tool pictogram in an s x s square with lower-left (x, y)"""
    setstroke(c, BLACK); setfill(c, BLACK)
    u = s / 14.0
    X = lambda v: x + v * u
    Y = lambda v: y + v * u
    c.setLineWidth(1.0)
    if kind == 'tape':
        c.roundRect(X(1.5), Y(3), 8 * u, 8 * u, 1.5 * u, stroke=1, fill=0)
        c.circle(X(5.5), Y(7), 1.6 * u, stroke=1, fill=0)
        c.rect(X(9.5), Y(3), 4 * u, 1.6 * u, stroke=1, fill=0)
        _l(c, (X(11), Y(3)), (X(11), Y(4.6)), lw=0.6); _l(c, (X(12.5), Y(3)), (X(12.5), Y(4.6)), lw=0.6)
    elif kind == 'square':
        _l(c, (X(2), Y(12)), (X(2), Y(2)), (X(12), Y(2)), (X(12), Y(4)), (X(4), Y(4)), (X(4), Y(12)), (X(2), Y(12)))
        for i in range(5):
            _l(c, (X(5 + i * 1.5), Y(2)), (X(5 + i * 1.5), Y(3)), lw=0.5)
    elif kind == 'pencil':
        _l(c, (X(2), Y(2)), (X(3.2), Y(5)), (X(11), Y(12.8)), (X(12.8), Y(11)), (X(5), Y(3.2)), (X(2), Y(2)))
        _l(c, (X(3.2), Y(5)), (X(5), Y(3.2)), lw=0.7)
    elif kind == 'drill':
        c.roundRect(X(4), Y(7), 7.5 * u, 3.6 * u, 1 * u, stroke=1, fill=0)
        _l(c, (X(7), Y(7)), (X(6), Y(2)), (X(8.5), Y(2)), (X(9.5), Y(7)))
        c.rect(X(1.8), Y(7.8), 2.2 * u, 2 * u, stroke=1, fill=0)
        _l(c, (X(0.2), Y(8.8)), (X(1.8), Y(8.8)), lw=1.3)
    elif kind == 'countersink':
        _l(c, (X(7), Y(13)), (X(7), Y(7)))
        p = c.beginPath(); p.moveTo(X(4.5), Y(7)); p.lineTo(X(9.5), Y(7)); p.lineTo(X(7), Y(3)); p.close(); c.drawPath(p, stroke=1, fill=0)
        _l(c, (X(5.5), Y(6)), (X(8.5), Y(6)), lw=0.5)
    elif kind == 'forstner':
        _l(c, (X(7), Y(13)), (X(7), Y(7.5)))
        c.rect(X(3.5), Y(4), 7 * u, 3.5 * u, stroke=1, fill=0)
        _l(c, (X(7), Y(4)), (X(7), Y(2.5)), lw=1.2)
    elif kind == 'holesaw':
        _l(c, (X(7), Y(13)), (X(7), Y(9)))
        c.rect(X(2.5), Y(4), 9 * u, 5 * u, stroke=1, fill=0)
        for i in range(8):
            _l(c, (X(2.5 + i * 1.125), Y(4)), (X(3.05 + i * 1.125), Y(3.2)), (X(3.6 + i * 1.125), Y(4)), lw=0.6)
        _l(c, (X(7), Y(4)), (X(7), Y(1.5)), lw=1.2)
    elif kind == 'jigsaw':
        _l(c, (X(2), Y(8)), (X(2), Y(10)), (X(5), Y(12)), (X(12), Y(12)), (X(12), Y(8)), (X(2), Y(8)))
        c.rect(X(1), Y(6.5), 12 * u, 1.5 * u, stroke=1, fill=0)
        _l(c, (X(5), Y(6.5)), (X(5), Y(2)), lw=1.3)
        _l(c, (X(7.5), Y(12)), (X(9.5), Y(10)), lw=0.7)
    elif kind == 'circsaw':
        c.circle(X(7), Y(7), 4.6 * u, stroke=1, fill=0)
        for i in range(12):
            a = i * math.pi / 6
            _l(c, (X(7 + 4.6 * math.cos(a)), Y(7 + 4.6 * math.sin(a))), (X(7 + 5.4 * math.cos(a + 0.2)), Y(7 + 5.4 * math.sin(a + 0.2))), lw=0.6)
        c.circle(X(7), Y(7), 0.9 * u, stroke=1, fill=1)
        _l(c, (X(0.5), Y(1.2)), (X(13.5), Y(1.2)), lw=1.3)
    elif kind == 'router':
        c.roundRect(X(3.5), Y(5), 7 * u, 7.5 * u, 1.5 * u, stroke=1, fill=0)
        c.rect(X(1.5), Y(3.3), 11 * u, 1.7 * u, stroke=1, fill=0)
        c.rect(X(6.2), Y(1.3), 1.6 * u, 2 * u, stroke=1, fill=1)
    elif kind == 'plane':
        p = c.beginPath(); p.moveTo(X(1), Y(3)); p.lineTo(X(13), Y(3)); p.lineTo(X(12), Y(6)); p.lineTo(X(2), Y(6)); p.close()
        c.drawPath(p, stroke=1, fill=0)
        c.circle(X(4), Y(8), 1.5 * u, stroke=1, fill=0)
        _l(c, (X(7), Y(6)), (X(10), Y(10)), (X(12), Y(10)), lw=1.3)
    elif kind == 'clamp':
        _l(c, (X(3), Y(2)), (X(3), Y(12)), (X(11), Y(12)), (X(11), Y(9)))
        _l(c, (X(3), Y(4)), (X(11), Y(4)), (X(11), Y(6.5)))
        _l(c, (X(11), Y(9)), (X(11), Y(6.5)), lw=0.4)
        _l(c, (X(13), Y(4)), (X(11), Y(4)), lw=1.6)
    elif kind == 'glue':
        p = c.beginPath(); p.moveTo(X(4), Y(1.5)); p.lineTo(X(10), Y(1.5)); p.lineTo(X(10), Y(8)); p.lineTo(X(8), Y(10))
        p.lineTo(X(6), Y(10)); p.lineTo(X(4), Y(8)); p.close(); c.drawPath(p, stroke=1, fill=0)
        _l(c, (X(7), Y(10)), (X(7), Y(13)), lw=1.4)
        setfill(c, BLACK); c.circle(X(7), Y(4.8), 1.2 * u, stroke=0, fill=1)
    elif kind == 'sand':
        c.rect(X(2), Y(4), 10 * u, 4 * u, stroke=1, fill=0)
        for i in range(10):
            setfill(c, BLACK); c.circle(X(2.6 + i), Y(3.3), 0.3 * u, stroke=0, fill=1)
        _l(c, (X(4), Y(8)), (X(5), Y(11)), (X(9), Y(11)), (X(10), Y(8)))
    elif kind == 'paint':
        c.rect(X(5), Y(5), 4 * u, 3 * u, stroke=1, fill=0)
        _l(c, (X(7), Y(8)), (X(7), Y(13)), lw=1.3)
        for i in range(5):
            _l(c, (X(5.3 + i * 0.85), Y(5)), (X(5.3 + i * 0.85), Y(2)), lw=0.7)
    elif kind == 'hacksaw':
        _l(c, (X(2), Y(5)), (X(2), Y(10)), (X(12), Y(10)), (X(12), Y(5)))
        _l(c, (X(2), Y(5)), (X(12), Y(5)), lw=0.6)
        for i in range(9):
            _l(c, (X(2.5 + i * 1.1), Y(5)), (X(3.0 + i * 1.1), Y(4.4)), lw=0.5)
        c.roundRect(X(0.5), Y(5), 1.5 * u, 4 * u, 0.5 * u, stroke=1, fill=0)
    elif kind == 'file':
        p = c.beginPath(); p.moveTo(X(2), Y(6)); p.lineTo(X(10), Y(6)); p.lineTo(X(11), Y(7)); p.lineTo(X(10), Y(8)); p.lineTo(X(2), Y(8)); p.close()
        c.drawPath(p, stroke=1, fill=0)
        for i in range(7):
            _l(c, (X(3 + i), Y(6)), (X(3.6 + i), Y(8)), lw=0.4)
        _l(c, (X(11), Y(7)), (X(13.5), Y(7)), lw=1.6)
    elif kind == 'iron':
        p = c.beginPath(); p.moveTo(X(1.5), Y(3)); p.lineTo(X(12.5), Y(3)); p.lineTo(X(12.5), Y(5)); p.curveTo(X(10), Y(9), X(5), Y(8), X(1.5), Y(5)); p.close()
        c.drawPath(p, stroke=1, fill=0)
        _l(c, (X(5), Y(7.5)), (X(5), Y(10)), (X(10), Y(10)), (X(10), Y(7)), lw=1.0)
    elif kind == 'printer':
        c.rect(X(1.5), Y(1.5), 11 * u, 11 * u, stroke=1, fill=0)
        _l(c, (X(1.5), Y(10)), (X(12.5), Y(10)), lw=0.7)
        c.rect(X(6), Y(8.2), 2 * u, 1.8 * u, stroke=1, fill=1)
        c.rect(X(3.5), Y(3), 7 * u, 1.2 * u, stroke=1, fill=0)
        c.rect(X(5), Y(4.2), 4 * u, 2.5 * u, stroke=1, fill=0)
    elif kind == 'glasses':
        c.roundRect(X(1.5), Y(5), 4.5 * u, 3.5 * u, 1.2 * u, stroke=1, fill=0)
        c.roundRect(X(8), Y(5), 4.5 * u, 3.5 * u, 1.2 * u, stroke=1, fill=0)
        _l(c, (X(6), Y(7)), (X(8), Y(7)))
    elif kind == 'ears':
        p = c.beginPath(); p.moveTo(X(2.5), Y(5)); p.curveTo(X(2.5), Y(13.5), X(11.5), Y(13.5), X(11.5), Y(5)); c.drawPath(p, stroke=1, fill=0)
        c.roundRect(X(1), Y(3), 3 * u, 4 * u, 1 * u, stroke=1, fill=1)
        c.roundRect(X(10), Y(3), 3 * u, 4 * u, 1 * u, stroke=1, fill=1)
    elif kind == 'screwdriver':
        c.roundRect(X(1), Y(5.8), 5 * u, 2.4 * u, 1 * u, stroke=1, fill=0)
        _l(c, (X(6), Y(7)), (X(12), Y(7)), lw=1.4)
        _l(c, (X(12), Y(6.3)), (X(13.2), Y(7)), (X(12), Y(7.7)), lw=0.8)
    elif kind == 'level':
        c.rect(X(1), Y(5), 12 * u, 3.5 * u, stroke=1, fill=0)
        c.roundRect(X(5.5), Y(5.8), 3 * u, 1.9 * u, 0.9 * u, stroke=1, fill=0)
    elif kind == 'knife':
        _l(c, (X(1), Y(6)), (X(8), Y(6)), (X(8), Y(8.5)), (X(1), Y(8.5)), (X(1), Y(6)))
        _l(c, (X(8), Y(6)), (X(13), Y(6.8)), (X(10.5), Y(8.5)), (X(8), Y(8.5)))
    if label:
        text(c, x + s / 2, y - 3.2 * mm, label, 6.5, anchor='c')


MODS = {  # PARKERA family: Swedish verb for the job (like IKEA's MAXIMERA, UTRUSTA)
    'PARKERA': ('robot garage', 'to park'),
    'METOD': ('cabinet', 'IKEA part'),
    'RULLA': ('drawer', 'to roll'),
    'KILA': ('ramp', 'to wedge'),
    'VAKTA': ('light barrier', 'to guard'),
    'LYFTA': ('door', 'to lift'),
    'STYRA': ('top box + electronics', 'to steer'),
}


def modpill(c, x, y, name, size=8, anchor='l'):
    """module name in a dark pill; y = text baseline. Returns the width."""
    w = text_w(name, size, True) + 3.2 * mm
    h = size * 1.45
    if anchor == 'r':
        x -= w
    elif anchor == 'c':
        x -= w / 2
    setfill(c, (0.16, 0.16, 0.16))
    c.roundRect(x, y - size * 0.38, w, h, h / 2, stroke=0, fill=1)
    text(c, x + w / 2, y, name, size, bold=True, color=(1, 1, 1), anchor='c')
    return w
