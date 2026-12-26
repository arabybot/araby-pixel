"""Builds Araby Pixel. Needs fontTools only: python3 build.py"""
import os, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import grid

HERE = os.path.dirname(os.path.abspath(__file__))
PX, UPM, VERSION = 100, 1200, '1.000'
DAY = 3881088000  # a fixed date (seconds since 1904), so that two builds give the same file


def read(name):
    out = {}
    for line in open(os.path.join(HERE, name), encoding='utf-8'):
        if line.strip() and not line.startswith('# '):
            key, below, art = line.split()
            assert key not in out, key
            rows = art.split('/')
            wide = max(map(len, rows))
            assert all(len(r) == wide for r in rows) or name == 'latin.txt', (key, [len(r) for r in rows])
            rows = [r.ljust(wide, '.') for r in rows]
            out[key] = (rows, int(below))
    return out


def cells(rows, below, dx=0, dy=0):
    h = len(rows)
    return {(x + dx, h - 1 - r - below + dy) for r, row in enumerate(rows) for x, c in enumerate(row) if c == '#'}


LATIN, ARABIC = read('latin.txt'), read('arabic.txt')
FONT, CMAP, ADV, INFO = {}, {}, {}, {}   # name -> cells, unicode -> name, name -> advance in px, name -> anchors


def add(name, code, body, left, right, top=None, bottom=None, centre=None):
    """left, right: the columns where the letter starts and ends (the advance runs between them)."""
    FONT[name] = {(x - left, y) for x, y in body}
    ADV[name] = right - left
    if centre is not None:
        INFO[name] = (centre - left, max(y for _, y in body) + 1, min(y for _, y in body))
    for c in ([code] if isinstance(code, int) else code or []):
        assert c not in CMAP, hex(c)
        CMAP[c] = name


# ------------------------------------------------------------------ Latin
from fontTools.agl import AGL2UV as AGL
AGL2UV = dict(AGL, onesuperior=0xB9, twosuperior=0xB2, threesuperior=0xB3)
OWN = {'arrowleft': 0x2190, 'arrowup': 0x2191, 'arrowright': 0x2192, 'arrowdown': 0x2193, 'check': (0x2713, 0x2714), 'checks': 0x1F5F8,
       'heart': (0x2665, 0x2764), 'star': (0x2605, 0x2B50), 'bubble': (0x1F4AC, 0x1F5E8), 'robot': 0x1F916, 'dotlessj': 0x237,
       'hyphen': (0x2D, 0xAD, 0x2010, 0x2011), 'periodcentered': (0xB7, 0x2219), 'quotesingle': 0x27}
for name, (rows, below) in LATIN.items():
    body = cells(rows, below)
    add(name, OWN.get(name, AGL2UV.get(name)), body, 0, len(rows[0]) + 1)
add('space', (0x20, 0xA0), set(), 0, 3)
ACCENT = {'grave': '#../.#.', 'acute': '..#/.#.', 'circumflex': '.#./#.#', 'dieresis': '#.#', 'tilde': '.#.#/#.#.', 'ring': '.#./#.#/.#.', 'caron': '#.#/.#.'}
PAIRS = {'grave': 'AEIOUaeiou', 'acute': 'AEIOUYaeiouy', 'circumflex': 'AEIOUaeiou', 'dieresis': 'AEIOUYaeiouy', 'tilde': 'ANOano', 'ring': 'Aa', 'caron': 'SZsz'}
for accent, letters in PAIRS.items():
    rows = ACCENT[accent].split('/')
    for ch in letters:
        base = 'dotlessi' if ch == 'i' else ch
        body = FONT[base]
        wide = ADV[base] - 1
        x = (wide - len(rows[0]) + 1) // 2
        if ch == 'i':
            x = 0
        name = ch + accent
        add(name, AGL2UV[name], body | cells(rows, 0, x, max(y for _, y in body) + 2), 0, wide + 1)
for ch in 'Cc':
    add(ch + 'cedilla', AGL2UV[ch + 'cedilla'], FONT[ch] | cells(['..#', '.##'], 0, 0, -2), 0, ADV[ch])

# ------------------------------------------------------------------ Arabic
# where the dots of a skeleton go: above (middle column, lowest row), below (middle column, highest row)
SPOT = {'beh': ((4, 3), (4, -2)), 'beh.i': ((1, 5), (1, -2)), 'beh.m': ((1, 5), (1, -2)), 'beh.f': ((4, 3), (4, -2)), 'behwide.m': ((2, 5), (2, -2)),
        'noon': ((3, 2), None), 'noon.f': ((3, 2), None), 'yeh': ((4, 5), (3, -4)), 'yeh.f': ((4, 3), (4, -6)),
        'hah': ((2, 5), (3, -1)), 'hah.f': ((2, 5), (3, -2)), 'hah.i': ((2, 5), (3, -2)), 'hah.m': ((2, 5), (3, -2)),
        'dal': ((1, 6), None), 'dal.f': ((1, 6), None), 'reh': ((3, 3), None), 'reh.f': ((3, 2), None),
        'seen': ((8, 4), None), 'seen.i': ((3, 4), None), 'seen.m': ((3, 4), None), 'seen.f': ((8, 4), None),
        'sad': ((9, 5), None), 'sad.i': ((4, 5), None), 'sad.m': ((4, 5), None), 'sad.f': ((9, 5), None),
        'tah': ((5, 5), None), 'tah.i': ((5, 5), None), 'tah.m': ((5, 5), None), 'tah.f': ((5, 5), None),
        'ain': ((3, 6), None), 'ain.i': ((3, 5), None), 'ain.m': ((2, 5), None), 'ain.f': ((2, 5), None),
        'feh': ((6, 6), None), 'feh.i': ((2, 6), None), 'feh.m': ((2, 5), None), 'feh.f': ((6, 5), None),
        'qaf': ((5, 5), None), 'qaf.f': ((5, 5), None), 'heh': ((2, 6), None), 'heh.f': ((2, 6), None),
        'waw': ((2, 4), None), 'waw.f': ((2, 4), None), 'alefshort': ((0, 8), (0, -2)), 'alefshort.f': ((0, 8), (0, -2)),
        'alef': ((0, 9), None), 'alef.f': ((0, 9), None), 'lamalef': ((1, 9), (2, -2)), 'lamalef.f': ((1, 9), (2, -2)),
        'kaf': ((4, 9), None), 'kaf.f': ((4, 9), None), 'kaf.i': ((3, 9), None), 'kaf.m': ((3, 9), None)}
DEEP = {'hah': (3, -6), 'hah.f': (3, -6)}
# letter: code, skeleton (alone/final, initial/medial), mark, side, joins on the left
L = {}


def letter(name, code, skel, mark=None, side=0, dual=True, inner=None):
    L[name] = (code, skel, mark, side, dual, inner or skel)


letter('hamza-ar', 0x621, 'hamza', dual=None)
letter('alefMadda-ar', 0x622, 'alefshort', 'md', 0, False)
letter('alefHamzaabove-ar', 0x623, 'alefshort', 'hz', 0, False)
letter('wawHamzaabove-ar', 0x624, 'waw', 'hz', 0, False)
letter('alefHamzabelow-ar', 0x625, 'alefshort', 'hz', 1, False)
letter('yehHamzaabove-ar', 0x626, 'yeh', 'hz', 0, True, 'beh')
letter('alef-ar', 0x627, 'alef', dual=False)
letter('beh-ar', 0x628, 'beh', 'd1', 1)
letter('tehMarbuta-ar', 0x629, 'heh', 'd2', 0, False)
letter('teh-ar', 0x62A, 'beh', 'd2')
letter('theh-ar', 0x62B, 'beh', 'd3')
letter('jeem-ar', 0x62C, 'hah', 'd1', 1)
letter('hah-ar', 0x62D, 'hah')
letter('khah-ar', 0x62E, 'hah', 'd1')
letter('dal-ar', 0x62F, 'dal', dual=False)
letter('thal-ar', 0x630, 'dal', 'd1', 0, False)
letter('reh-ar', 0x631, 'reh', dual=False)
letter('zain-ar', 0x632, 'reh', 'd1', 0, False)
letter('seen-ar', 0x633, 'seen')
letter('sheen-ar', 0x634, 'seen', 'd3')
letter('sad-ar', 0x635, 'sad')
letter('dad-ar', 0x636, 'sad', 'd1')
letter('tah-ar', 0x637, 'tah')
letter('zah-ar', 0x638, 'tah', 'd1')
letter('ain-ar', 0x639, 'ain')
letter('ghain-ar', 0x63A, 'ain', 'd1')
letter('feh-ar', 0x641, 'feh', 'd1')
letter('qaf-ar', 0x642, 'qaf', 'd2', 0, True, 'feh')
letter('kaf-ar', 0x643, 'kaf')
letter('lam-ar', 0x644, 'lam')
letter('meem-ar', 0x645, 'meem')
letter('noon-ar', 0x646, 'noon', 'd1', 0, True, 'beh')
letter('heh-ar', 0x647, 'heh')
letter('waw-ar', 0x648, 'waw', dual=False)
letter('alefMaksura-ar', 0x649, 'yeh', None, 0, True, 'beh')
letter('yeh-ar', 0x64A, 'yeh', 'd2', 1, True, 'beh')
letter('alefWasla-ar', 0x671, 'alefshort', 'wasla', 0, False)
letter('peh-ar', 0x67E, 'beh', 'd3', 1)
letter('tcheh-ar', 0x686, 'hah', 'd3', 1)
letter('jeh-ar', 0x698, 'reh', 'd3', 0, False)
letter('veh-ar', 0x6A4, 'feh', 'd3')
letter('keheh-ar', 0x6A9, 'kaf')
letter('gaf-ar', 0x6AF, 'kaf', 'gaf')
letter('yehFarsi-ar', 0x6CC, 'yeh', None, 0, True, 'beh')
ARABIC['gaf'] = (['..##', '##..'], 0)

FORMS = {}


def arabic(name, code, skel, form, mark, side):
    key = skel + form
    rows, below = ARABIC[key]
    body = cells(rows, below)
    left, right = 0, len(rows[0])
    joined_left, joined_right = form in ('.i', '.m'), form in ('.m', '.f')
    centre = (left + right) / 2
    if mark:
        mrows = ARABIC[mark][0]
        x, y = SPOT[key][side]
        if mark == 'd3' and side == 1:
            mrows = mrows[::-1]
            x, y = DEEP.get(key, (x, y))
        low = y if side == 0 else y - len(mrows) + 1
        extra = cells(mrows, 0, x - len(mrows[0]) // 2, low)
        assert not extra & body, (name, form, 'dots over the letter')
        body |= extra
        low_part = [c for c in extra if c[1] < 8]
        if low_part:
            if not joined_left:
                left = min([left] + [c[0] for c in low_part])
            if not joined_right:
                right = max([right] + [c[0] + 1 for c in low_part])
        centre = x + .5 if side == 0 else centre
    add(name + {'': '', '.i': '.init', '.m': '.medi', '.f': '.fina'}[form], code, body, left - (0 if joined_left else 1), right, centre=centre)


for name, (code, skel, mark, side, dual, inner) in L.items():
    arabic(name, code, skel, '', mark, side)
    if dual is not None:
        arabic(name, None, skel, '.f', mark, side)
    if dual:
        arabic(name, None, inner, '.i', mark, side)
        arabic(name, None, 'behwide' if inner == 'beh' and mark in ('d2', 'd3') else inner, '.m', mark, side)
LAMALEF = {'alef-ar': (None, 0), 'alefMadda-ar': ('md', 0), 'alefHamzaabove-ar': ('hz', 0), 'alefHamzabelow-ar': ('hz', 1), 'alefWasla-ar': ('wasla', 0)}
for a, (mark, side) in LAMALEF.items():
    for form in ('', '.f'):
        arabic('lam_' + a, None, 'lamalef', form, mark, side)
add('tatweel-ar', 0x640, cells(['###'], 0), 0, 3, centre=1.5)
for i in range(10):
    rows, below = ARABIC['n%d' % i]
    add('n%d-ar' % i, 0x660 + i, cells(rows, below), -1, len(rows[0]))
for n, c in (('comma', 0x60C), ('semicolon', 0x61B), ('question', 0x61F)):
    rows, below = ARABIC['ar' + n]
    add(n + '-ar', c, cells(rows, below), -1, len(rows[0]) + (n != 'question'))
add('percent-ar', 0x66A, cells(['#...#', '...#.', '..#..', '.#...', '#...#'], -1), -1, 5)
MARKS = {'fathatan': (0x64B, 0), 'dammatan': (0x64C, 0), 'kasratan': (0x64D, 1), 'fatha': (0x64E, 0), 'damma': (0x64F, 0), 'kasra': (0x650, 1),
         'shadda': (0x651, 0), 'sukun': (0x652, 0), 'alefabove': (0x670, 0)}
for n, (c, side) in MARKS.items():
    rows = ARABIC[n][0]
    add(n + '-ar', c, cells(rows, 0), 0, 0)
    INFO[n + '-ar'] = (len(rows[0]) / 2, len(rows), 0)
for c, n in ((0x200C, 'zwnj'), (0x200D, 'zwj'), (0x200E, 'lrm'), (0x200F, 'rlm')):
    add(n, c, set(), 0, 0)
add('.notdef', None, cells(['#####', '#...#', '#...#', '#...#', '#...#', '#...#', '#####'], 0), 0, 6)

# ------------------------------------------------------------------ kerning, measured on the drawings
KERN = []
UP, LOW = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'
TAIL = ['period', 'comma']


def gap(a, b):
    """The smallest distance between two letters, a corner counting as touching."""
    best = 99
    for x, y in FONT[a]:
        for u, v in FONT[b]:
            if abs(y - v) <= 1:
                best = min(best, u + ADV[a] - x - 1)
    return best


for a in UP + LOW:
    for b in list(UP + LOW) + TAIL:
        if a in UP or b in LOW or b in TAIL:
            g = gap(a, b)
            if g >= 2:
                KERN.append((a, b, -min(g - 1, 2 if b in TAIL else 1)))

# ------------------------------------------------------------------ features
fea = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'languagesystem arab dflt;']
for tag, end in (('init', '.init'), ('medi', '.medi'), ('fina', '.fina')):
    subs = ['  sub %s by %s;' % (n, n + end) for n in L if n + end in FONT]
    fea.append('feature %s {\n%s\n} %s;' % (tag, '\n'.join(subs), tag))
rl = []
for a in LAMALEF:
    rl.append('  sub lam-ar.init %s.fina by lam_%s;' % (a, a))
    rl.append('  sub lam-ar.medi %s.fina by lam_%s.fina;' % (a, a))
fea.append('feature rlig {\n  lookupflag IgnoreMarks;\n%s\n} rlig;' % '\n'.join(rl))
fea.append('feature kern {\n%s\n} kern;' % '\n'.join('  pos %s %s %d;' % (a, b, v * PX) for a, b, v in KERN))


def anchor(x, y):
    return '<anchor %d %d>' % (round(x * PX), round(y * PX))


above = [n + '-ar' for n, (c, s) in MARKS.items() if s == 0]
below = [n + '-ar' for n, (c, s) in MARKS.items() if s == 1]
for n in above:
    w, h, _ = INFO[n]
    fea.append('markClass %s %s @ABOVE;' % (n, anchor(w, 0)))
for n in below:
    w, h, _ = INFO[n]
    fea.append('markClass %s %s @BELOW;' % (n, anchor(w, h)))
bases = [n for n in FONT if n in INFO and n not in above and n not in below]
simple = [n for n in bases if not n.startswith('lam_')]
fea.append('feature mark {\n%s\n} mark;' % '\n'.join('  pos base %s %s mark @ABOVE %s mark @BELOW;' % (n, anchor(INFO[n][0], INFO[n][1] + 1), anchor(INFO[n][0], INFO[n][2] - 1)) for n in bases))
fea.append('feature mkmk {\n%s\n} mkmk;' % '\n'.join('  pos mark %s %s mark @ABOVE;' % (n, anchor(INFO[n][0], INFO[n][1] + 1)) for n in above))
fea.append('table GDEF {\n  GlyphClassDef [%s], [%s], [%s], ;\n} GDEF;' % (
    ' '.join(n for n in FONT if n not in above + below and not n.startswith('lam_') and n != '.notdef'), ' '.join(n for n in FONT if n.startswith('lam_')), ' '.join(above + below)))
FEA = '\n'.join(fea)


def main(out):
    order = ['.notdef', 'space'] + sorted(n for n in FONT if n not in ('.notdef', 'space'))
    glyphs, metrics = {}, {}
    for n in order:
        pen = TTGlyphPen(None)
        body = FONT[n]
        if body:
            x0, x1 = min(x for x, _ in body), max(x for x, _ in body)
            y0, y1 = min(y for _, y in body), max(y for _, y in body)
            rows = [''.join('#' if (x, y) in body else '.' for x in range(x0, x1 + 1)) for y in range(y1, y0 - 1, -1)]
            grid.draw(pen, rows, -y0, PX, shift=x0 * PX)
        glyphs[n] = pen.glyph()
        metrics[n] = (ADV[n] * PX, min((x for x, _ in body), default=0) * PX)
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(CMAP)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1200, descent=-600)
    fb.updateHead(fontRevision=float(VERSION), created=DAY, modified=DAY, lowestRecPPEM=12)
    lic = 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'
    fb.setupNameTable({'copyright': 'Copyright 2026 ArabyBot (https://arabybot.com)', 'familyName': 'Araby Pixel', 'styleName': 'Regular',
                       'uniqueFontIdentifier': VERSION + ';ARBY;ArabyPixel-Regular', 'fullName': 'Araby Pixel Regular', 'version': 'Version ' + VERSION,
                       'psName': 'ArabyPixel-Regular', 'manufacturer': 'ArabyBot', 'designer': 'ArabyBot Team', 'description':
                       'A pixel typeface for Arabic and Latin on one grid, with joined letters, vowel marks and Eastern Arabic digits. Sharp at 12 pixels and its multiples.',
                       'vendorURL': 'https://arabybot.com', 'designerURL': 'https://arabybot.com', 'licenseDescription': lic, 'licenseInfoURL': 'https://openfontlicense.org',
                       'sampleText': 'مرحبا بالعالم Hello world'}, mac=False)
    fb.setupOS2(version=4, sTypoAscender=1200, sTypoDescender=-600, sTypoLineGap=0, usWinAscent=1400, usWinDescent=900, sxHeight=500,
                sCapHeight=700, achVendID='ARBY', fsType=0, fsSelection=0x40 | 0x80, usWeightClass=400, usWidthClass=5,
                ulUnicodeRange1=(1 << 0) | (1 << 1) | (1 << 13) | (1 << 31), ulCodePageRange1=(1 << 0) | (1 << 6))
    fb.setupPost(isFixedPitch=0, underlinePosition=-200, underlineThickness=100)
    addOpenTypeFeaturesFromString(fb.font, FEA)
    fb.font['gasp'] = gasp = newTable('gasp')
    gasp.version, gasp.gaspRange = 1, {0xFFFF: 0x000A}  # smooth edges, no grid fitting
    fb.font.recalcTimestamp = False
    os.makedirs(out, exist_ok=True)
    fb.save(os.path.join(out, 'ArabyPixel-Regular.ttf'))
    fb.font.flavor = 'woff2'
    try:
        fb.save(os.path.join(out, 'ArabyPixel-Regular.woff2'))
    except ImportError:
        print('no brotli module: woff2 skipped')
    print(len(order), 'glyphs', len(CMAP), 'characters', len(KERN), 'kerning pairs')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'fonts'))
