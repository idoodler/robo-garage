"""Small i18n layer for the build plan.

tr(s) maps an English string to the current language (LANG).
Lookup: exact match in i18n_de.DE, then a number-agnostic match
(digits -> '#', the numbers of the English string are filled back in order).
German output uses a decimal comma (24.5 -> 24,5).

place() is called by pdfkit.text() for every string it draws. In German it
also shrinks a string that would run into something else: the free room
around each text is measured on the English page (fit map, see measure()).
"""
import glob
import math
import os
import re
import subprocess
import tempfile

LANG = 'en'
SEEN, MISSING = set(), set()
LOG = []                  # draws of this run: (page, x, y, anchor, font, size, src, out, width)
FIT = {}                  # German run: free room per text position, from the English page
SHRUNK, TIGHT = [], []    # (page, text, scale): shrunk to fit / still too long at MIN_SCALE
ONINK = []                # (page, text, extra pt): longer than English, English already sat on ink
MIN_SCALE = 0.84
EDGE = 8 * 72 / 25.4      # keep text 8 mm away from the paper edge
CLEAR = 3.0               # pt gap kept to the next ink
INK = 0.8                 # luminance below this counts as ink

_NUM = re.compile(r'\d+(?:[.,]\d+)?')
_DE = _IDX = _VALUES = None


def _load():
    global _DE, _IDX, _VALUES
    from i18n_de import DE
    _DE = DE
    _VALUES = set(DE.values())
    _IDX = {}
    for en, de in DE.items():
        if _NUM.search(en) and len(_NUM.findall(en)) == len(_NUM.findall(de)):
            _IDX.setdefault(_NUM.sub('#', en), _NUM.split(de))


def _dec(s):
    return re.sub(r'(?<=\d)\.(?=\d)', ',', s)


def _upper(s):
    return all(not ch.isalpha() or ch.isupper() for ch in s)


def tr(s):
    if not s:
        return s
    alpha = any(ch.isalpha() for ch in s)
    if LANG == 'en':
        if alpha:
            SEEN.add(s)
        return s
    if not alpha:
        return _dec(s)
    SEEN.add(s)
    if _DE is None:
        _load()
    t = _DE.get(s)
    if t is None:
        parts = _IDX.get(_NUM.sub('#', s))
        if parts is not None:
            t = parts[0]
            for n, p in zip(_NUM.findall(s), parts[1:]):
                t += n + p
    if t is None:
        if not (s in _VALUES or _upper(s)):
            MISSING.add(s)
        t = s
    return _dec(t)


def reset(lang, fit=None, draw=True):
    global LANG, FIT, DRAW
    LANG, DRAW = lang, draw
    FIT = fit or {}
    LOG.clear(); SHRUNK.clear(); TIGHT.clear()


DRAW = True               # False: only measure and log the texts (graphics-only render)


def _key(pg, x, y, anchor):
    return '%d|%.1f|%.1f|%s' % (pg, x, y, anchor)


def axis(c):
    """True if text on this canvas is drawn upright at 1:1 (only such text is fitted)"""
    a, b, cc, d, e, f = c._currentMatrix
    return abs(b) < 1e-6 and abs(cc) < 1e-6 and abs(a - 1) < 1e-6 and abs(d - 1) < 1e-6


def place(c, x, y, s, size, font, anchor, raw=False):
    """translate s, shrink it if it would run into something; returns (text, size)"""
    from reportlab.pdfbase.pdfmetrics import stringWidth
    out = s if raw else tr(s)
    if not axis(c):
        return out, size                      # rotated / scaled text: leave it
    a, b, cc, d, e, f = c._currentMatrix
    X, Y, pg = x + e, y + f, c.getPageNumber()
    w = stringWidth(out, font, size)
    room = FIT.get(_key(pg, X, Y, anchor))
    if room is not None and w > room + 0.3:
        k = room / w
        (SHRUNK if k >= MIN_SCALE else TIGHT).append((pg, out, round(k, 2)))
        size = size * max(k, MIN_SCALE)
        w = stringWidth(out, font, size)
    LOG.append((pg, X, Y, anchor, font, size, s, out, w))
    return out, size


def _box(entry):
    pg, X, Y, anchor, font, size, s, out, w = entry
    x0 = X - (w if anchor == 'r' else w / 2 if anchor == 'c' else 0)
    return x0, x0 + w, Y + 0.02 * size, Y + 0.62 * size        # x-height core of the line


def measure(pdf, log_en, log_de, dpi=300):
    """free width for every German text, from the German page rendered without text.

    Ink of the drawing and the boxes of the other German texts are obstacles.
    A text whose English version already sat on ink (or on a dark pill) is left alone."""
    import numpy as np
    from PIL import Image
    from reportlab.lib.pagesizes import A4
    PW, PH = A4
    tmp = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-r', str(dpi), '-gray', '-png', pdf, os.path.join(tmp, 'p')], check=True)
    files = sorted(glob.glob(os.path.join(tmp, 'p-*.png')), key=lambda p: int(re.findall(r'(\d+)\.png$', p)[0]))
    k = dpi / 72.0
    ONINK.clear()
    en = {_key(*e[:4]): e for e in log_en}
    EN_BOX.clear()
    EN_BOX.update({kk: _box(e)[:2] for kk, e in en.items()})
    pages = {}
    for i, e in enumerate(log_de):
        pages.setdefault(e[0], []).append(i)
    fit = {}
    for pg, idx in pages.items():
        img = np.asarray(Image.open(files[pg - 1]).convert('L'), dtype=np.float32) / 255.0
        H, Wd = img.shape
        lim0, lim1 = int(EDGE * k), int((PW - EDGE) * k)
        boxes = {i: _box(log_de[i]) for i in idx}
        for i in idx:
            e = log_de[i]
            key = _key(*e[:4])
            x0, x1, b0, b1 = boxes[i]
            r0, r1 = max(0, int((PH - b1) * k)), min(H, int(math.ceil((PH - b0) * k)) + 1)
            band = img[r0:r1]
            if band.size == 0:
                continue
            c0, c1 = max(0, int(x0 * k)), min(Wd - 1, int(math.ceil(x1 * k)))
            if band[:, c0:c1 + 1].mean() < 0.5:
                continue                                           # white text on a dark pill
            ink = band < INK
            rows = ink[:, c0:c1 + 1].mean(axis=1) < 0.6           # ignore lines running along the text
            col = ink[rows].any(axis=0) if rows.any() else np.zeros(Wd, bool)
            ref = en.get(key)
            if ref is not None:
                ex0, ex1 = _box(ref)[:2]
                if col[max(0, int(ex0 * k) + 1):max(0, int(ex1 * k))].any():
                    if e[8] > ref[8] + 3:
                        ONINK.append((pg, e[7], round(e[8] - ref[8], 1)))
                    continue                                       # English text sat on ink: by design
                ref_box = _box(ref)
            else:
                ref_box = None
            col = col.copy()
            for j in idx:                                          # other texts on this line
                if j == i:
                    continue
                ox0, ox1, ob0, ob1 = boxes[j]
                if ob0 >= b1 or b0 >= ob1:
                    continue
                oref = en.get(_key(*log_de[j][:4]))
                if ref_box is not None and oref is not None:
                    q = _box(oref)
                    if q[0] < ref_box[1] and ref_box[0] < q[1] and q[2] < ref_box[3] and ref_box[2] < q[3]:
                        continue                                   # overlapped in English too
                col[max(0, int(ox0 * k)):min(Wd, int(math.ceil(ox1 * k)) + 1)] = True
            cx = int(round(e[1] * k))
            anchor = e[3]
            dl = dr = None
            if anchor in ('l', 'c'):
                j = cx
                while j < lim1 and not col[j]:
                    j += 1
                dr = (j - cx) / k - CLEAR
            if anchor in ('r', 'c'):
                j = cx
                while j > lim0 and not col[j]:
                    j -= 1
                dl = (cx - j) / k - CLEAR
            room = dr if anchor == 'l' else dl if anchor == 'r' else 2 * min(dl, dr)
            if ref is not None:
                room = max(room, ref[8])                           # never less than the English text
            fit[key] = max(room, 0.0)
    for p in files:
        os.remove(p)
    os.rmdir(tmp)
    return fit


EN_BOX = {}


def edges():
    """German texts that run off the printable page (further than their English text)"""
    from reportlab.lib.pagesizes import A4
    PW = A4[0]
    out = []
    for e in LOG:
        x0, x1 = _box(e)[:2]
        r = EN_BOX.get(_key(*e[:4]))
        lo, hi = EDGE - 0.5, PW - EDGE + 0.5
        if r is not None:
            lo, hi = min(lo, r[0] - 0.5), max(hi, r[1] + 0.5)
        if x0 < lo or x1 > hi:
            out.append((e[0], e[7]))
    return out


def overlaps():
    """pairs of German texts on one page whose boxes overlap (and did not in English)"""
    boxes = {}
    for (pg, X, Y, anchor, font, size, s, out, w) in LOG:
        x0 = X - (w if anchor == 'r' else w / 2 if anchor == 'c' else 0)
        boxes.setdefault(pg, []).append((x0 + 0.5, Y - 0.2 * size, x0 + w - 0.5, Y + 0.72 * size, out))
    hits = {}
    for pg, bb in boxes.items():
        for i in range(len(bb)):
            for j in range(i + 1, len(bb)):
                a, b = bb[i], bb[j]
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    hits[(pg, i, j)] = (a[4], b[4])
    return hits
