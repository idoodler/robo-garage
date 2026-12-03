"""Build the PARKERA build plans: one PDF per door, English + German.

    python3 make_plan.py                  all 4 doors, en + de
    python3 make_plan.py LYFTA            one door, en + de
    python3 make_plan.py FÄLLA en         one door, English only

Output: en/parkera-<door>-build-plan.pdf and de/parkera-<door>-bauanleitung.pdf next to this script.
German pages are fitted to the English layout (needs pdftoppm from poppler-utils): a German text that
would run into the drawing or another text is set a little smaller; the report lists anything left.
"""
import os
import sys
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import variant as VR
import i18n
import plan, steps

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = {'en': os.path.join(HERE, 'en', 'parkera-%s-build-plan.pdf'), 'de': os.path.join(HERE, 'de', 'parkera-%s-bauanleitung.pdf')}
META = {'en': ('PARKERA with the %s %s – build plan', 'IKEA-style build plan: cuts and assembly'),
        'de': ('PARKERA mit %s (%s) – Bauanleitung', 'Bauanleitung im IKEA-Stil: Zuschnitt und Montage')}


def build(key, lang='en', fit=None, only=None, draw=True, out=None):
    """render one door variant in one language; returns (pdf, pages)"""
    VR.set(key)
    i18n.reset(lang, fit, draw)
    out = out or NAMES[lang] % VR.v()['file']
    os.makedirs(os.path.dirname(out), exist_ok=True)
    pages = plan.PAGES + steps.step_pages()
    c = canvas.Canvas(out, pagesize=A4, lang='de-DE' if lang == 'de' else 'en', invariant=True)   # same input, same bytes
    t, sub = META[lang]
    c.setTitle(t % (key, i18n.tr(VR.v()['what'])))
    c.setAuthor('robo-garage'); c.setSubject(sub)
    for i, fn in enumerate(pages, 1):
        if only and i not in only:
            continue
        fn(c, i); c.showPage()
    c.save()
    return out, len(pages)


def build_all(keys, langs=('en', 'de'), report=True):
    import shutil, tempfile
    for k in keys:
        pdf, n = build(k, 'en')
        print(os.path.relpath(pdf), n)
        if 'de' not in langs:
            continue
        log_en, en_hits = list(i18n.LOG), i18n.overlaps()
        fit = None
        if shutil.which('pdftoppm'):
            bare = os.path.join(tempfile.mkdtemp(), 'bare.pdf')
            build(k, 'de', draw=False, out=bare)             # German layout, drawing only
            fit = i18n.measure(bare, log_en, list(i18n.LOG))
            os.remove(bare)
        else:
            print('  pdftoppm not found (poppler-utils): German text is not fitted, check the pages by eye')
        pdf, n = build(k, 'de', fit)
        print(os.path.relpath(pdf), n)
        if report:
            new = {h: v for h, v in i18n.overlaps().items() if h not in en_hits}
            small = [t for t in i18n.SHRUNK if t[2] < 0.92]
            print('  shrunk %d (below 0.92: %d), too long %d, new overlaps %d, off page %d' % (
                len(i18n.SHRUNK), len(small), len(i18n.TIGHT), len(new), len(i18n.edges())))
            for t in small:
                print('  SMALL p%d %.2f %s' % (t[0], t[2], t[1]))
            for t in i18n.TIGHT:
                print('  TOO LONG p%d %.2f %s' % (t[0], t[2], t[1]))
            for h, v in sorted(new.items()):
                print('  OVERLAP p%d %r / %r' % (h[0], v[0], v[1]))
            for pg, s in i18n.edges():
                print('  OFF PAGE p%d %s' % (pg, s))
            for pg, s, d in i18n.ONINK:
                print('  ON INK p%d +%.1f %s' % (pg, d, s))
    if 'de' in langs and i18n.MISSING:
        print('MISSING %d' % len(i18n.MISSING))
        for s in sorted(i18n.MISSING):
            print('  ' + repr(s))


def door(arg):
    """door key from 'LYFTA', 'lyfta', 'FALLA', 'falla' ..."""
    for k in VR.ORDER:
        if arg.upper() in (k, k.replace('Ä', 'A')) or arg.lower() == VR.DATA[k]['file']:
            return k
    return None


if __name__ == '__main__':
    args = sys.argv[1:]
    bad = [a for a in args if a.lower() not in ('en', 'de') and not door(a)]
    if bad:
        sys.exit('unknown: %s\nusage: python3 make_plan.py [FALLA|HISSA|VIPPA|LYFTA ...] [en|de]' % ' '.join(bad))
    langs = [a.lower() for a in args if a.lower() in ('en', 'de')] or ['en', 'de']
    if 'de' in langs:
        langs = ['en', 'de']          # the German pages are fitted on the English ones
    keys = [door(a) for a in args if door(a)] or VR.ORDER
    build_all(keys, langs)
