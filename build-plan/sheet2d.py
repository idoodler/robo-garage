"""2D orthographic part drawings on a reportlab canvas (part coordinates in mm)."""
import math
from reportlab.lib.units import mm
from pdfkit import dim, setfill, setstroke, text, BLACK, GREY, LIGHT, arrow_head, text_w


class Sheet:
    def __init__(self, c, x, y, w, h, bounds, pad=10 * mm, flip_y=False):
        """fit part-space bounds (x0, y0, x1, y1) into the page box (x, y, w, h)."""
        self.c = c
        x0, y0, x1, y1 = bounds
        self.s = min((w - 2 * pad) / max(x1 - x0, 1e-6), (h - 2 * pad) / max(y1 - y0, 1e-6))
        self.ox = x + (w - (x1 - x0) * self.s) / 2 - x0 * self.s
        self.oy = y + (h - (y1 - y0) * self.s) / 2 - y0 * self.s
        self.flip = flip_y

    def P(self, x, y):
        return self.ox + x * self.s, self.oy + y * self.s

    def poly(self, pts, fill=(1, 1, 1), lw=1.1, color=BLACK, close=True, dash=None):
        c = self.c
        p = c.beginPath()
        q = [self.P(*pt) for pt in pts]
        p.moveTo(*q[0])
        for r in q[1:]:
            p.lineTo(*r)
        if close:
            p.close()
        c.setLineWidth(lw); setstroke(c, color)
        if dash:
            c.setDash(list(dash), 0)
        if fill is not None and close:
            setfill(c, fill)
            c.drawPath(p, stroke=1, fill=1)
        else:
            c.drawPath(p, stroke=1, fill=0)
        if dash:
            c.setDash()

    def rect(self, x0, y0, x1, y1, **kw):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **kw)

    def line(self, x0, y0, x1, y1, lw=0.6, color=BLACK, dash=None):
        c = self.c
        c.setLineWidth(lw); setstroke(c, color)
        if dash:
            c.setDash(list(dash), 0)
        a, b = self.P(x0, y0), self.P(x1, y1)
        c.line(a[0], a[1], b[0], b[1])
        if dash:
            c.setDash()

    def circle(self, x, y, r, fill=None, lw=0.9, color=BLACK, cross=True, dash=None):
        c = self.c
        px, py = self.P(x, y)
        c.setLineWidth(lw); setstroke(c, color)
        if dash:
            c.setDash(list(dash), 0)
        if fill is not None:
            setfill(c, fill)
        c.circle(px, py, r * self.s, stroke=1, fill=1 if fill is not None else 0)
        if dash:
            c.setDash()
        if cross:
            k = r * self.s + 1.4 * mm
            c.setLineWidth(0.35); setstroke(c, GREY)
            c.line(px - k, py, px + k, py); c.line(px, py - k, px, py + k)

    def dim(self, a, b, label, off=6 * mm, **kw):
        dim(self.c, self.P(*a), self.P(*b), label, off, **kw)

    def label(self, x, y, s, size=8, bold=False, anchor='c', color=BLACK, dy=0):
        px, py = self.P(x, y)
        text(self.c, px, py + dy, s, size, bold, color, anchor)

    def hatch(self, x0, y0, x1, y1, step=2.2 * mm, color=(0.6, 0.6, 0.6), lw=0.35):
        """45 deg hatch in a rectangle (part coords)"""
        c = self.c
        a, b = self.P(x0, y0), self.P(x1, y1)
        X0, Y0 = min(a[0], b[0]), min(a[1], b[1]); X1, Y1 = max(a[0], b[0]), max(a[1], b[1])
        c.saveState()
        p = c.beginPath(); p.rect(X0, Y0, X1 - X0, Y1 - Y0); c.clipPath(p, stroke=0, fill=0)
        c.setLineWidth(lw); setstroke(c, color)
        t = -(Y1 - Y0)
        while t < (X1 - X0):
            c.line(X0 + t, Y0, X0 + t + (Y1 - Y0), Y1)
            t += step
        c.restoreState()
