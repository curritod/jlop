"""Build the Hershey TrueType fonts shipped with jlop.

The Hershey fonts are single-stroke vector fonts (the ones drawn by IDL,
SuperMongo and PGPLOT). TrueType cannot store a stroke, so each glyph is
drawn with a round pen of a chosen width and the resulting outline is stored.
The pen width is what sets the font weight, so it is chosen to match the
line widths of the jlop retro/idl styles.

Each output font merges a Roman alphabet with the matching Greek alphabet
(mapped to the Unicode Greek block), a set of math symbols and the
astronomical sun/earth symbols, so that matplotlib mathtext can use it for
labels such as ``$M_\\odot$`` or ``$\\alpha \\pm \\sigma$``.

Development only; needs:  pip install Hershey-Fonts shapely fonttools

    python tools/build_hershey_fonts.py              # writes src/jlop/fonts/Hershey
    python tools/build_hershey_fonts.py --weight 0.06 --out /tmp/x
"""

import argparse
import os

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from HersheyFonts import HersheyFonts
from shapely.geometry import LineString, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity

UPM = 1000
CAP_HEIGHT = 660  # in font units, close to Times/Computer Modern

# Hershey Greek sets put the Greek letters on the Latin keys.
GREEK = {
    'A': [0x391], 'B': [0x392], 'C': [0x3A7], 'D': [0x394], 'E': [0x395],
    'F': [0x3A6], 'G': [0x393], 'H': [0x397], 'I': [0x399], 'K': [0x39A],
    'L': [0x39B], 'M': [0x39C], 'N': [0x39D], 'O': [0x39F], 'P': [0x3A0],
    'Q': [0x398], 'R': [0x3A1], 'S': [0x3A3], 'T': [0x3A4], 'U': [0x3A5],
    'W': [0x3A9], 'X': [0x39E], 'Y': [0x3A8], 'Z': [0x396],
    'a': [0x3B1], 'b': [0x3B2], 'c': [0x3C7], 'd': [0x3B4],
    'e': [0x3B5, 0x3F5], 'f': [0x3C6, 0x3D5], 'g': [0x3B3], 'h': [0x3B7],
    'i': [0x3B9], 'k': [0x3BA], 'l': [0x3BB], 'm': [0x3BC, 0xB5],
    'n': [0x3BD], 'o': [0x3BF], 'p': [0x3C0], 'q': [0x3B8, 0x3D1],
    'r': [0x3C1], 's': [0x3C3], 't': [0x3C4], 'u': [0x3C5], 'w': [0x3C9],
    'x': [0x3BE], 'y': [0x3C8], 'z': [0x3B6],
    'J': [0xB7], 'V': [0xB0],
}

MATH = {
    '!': [0xB1], '"': [0x2213], '#': [0xD7], '$': [0x22C5], '&': [0x2264],
    "'": [0x2265], '?': [0x2260], '@': [0x2261], '^': [0x221D],
    '_': [0x221E], 'b': [0x221A], 'd': [0x2282], 'e': [0x222A],
    'f': [0x2283], 'g': [0x2229], 'h': [0x2208], 'i': [0x2192],
    'j': [0x2191], 'k': [0x2190], 'l': [0x2193], 'm': [0x2202],
    'n': [0x2207], 'p': [0x222B], 'v': [0x2203], 'x': [0xF7],
    'y': [0x2225], 'z': [0x22A5], '|': [0x2220], '~': [0x2234],
    '\x7f': [0x223C],
}

ASTRO = {'#': [0x2299, 0x2609], '&': [0x2295, 0x2641]}

# In this Hershey data set the period, comma, colon and semicolon sit 3 units
# above the baseline (the dots of '!' and '?' sit on it), so drop them.
DROP = {'.': 3, ',': 3, ':': 3, ';': 3}

FONTS = {
    # The single-stroke Simplex needs a slightly heavier pen than the
    # double-stroke Complex to look as dark next to the same plot lines.
    'Simplex': {'roman': 'futural', 'greek': 'greek', 'weight': 0.058},
    'Complex': {'roman': 'timesr', 'greek': 'timesg', 'weight': 0.050},
}


def load(name):
    h = HersheyFonts()
    h.load_default_font(name)
    return h.all_glyphs


def glyph_outline(glyph, scale, baseline, pen, drop=0):
    """Stroke a Hershey glyph with a round pen; return (polygons, advance)."""
    left = glyph.left_offset
    lines = []
    for stroke in glyph.strokes:
        pts = [((x - left) * scale + pen / 2, (baseline - y - drop) * scale) for x, y in stroke]
        lines.append(LineString(pts) if len(pts) > 1 else Point(pts[0]))
    advance = glyph.char_width * scale + pen
    if not lines:
        return None, advance
    shape = unary_union([g.buffer(pen / 2, quad_segs=6) for g in lines])
    return shape, advance


def draw(shape):
    tt = TTGlyphPen(None)
    if shape is None:
        return tt.glyph()
    polys = shape.geoms if hasattr(shape, 'geoms') else [shape]
    for poly in polys:
        poly = orient(poly.simplify(2), sign=-1.0)  # TrueType: outer clockwise
        for ring in [poly.exterior, *poly.interiors]:
            pts = []
            for x, y in list(ring.coords)[:-1]:
                p = (round(x), round(y))
                if not pts or pts[-1] != p:
                    pts.append(p)
            if len(pts) > 1 and pts[0] == pts[-1]:
                pts.pop()
            if len(pts) < 3:
                continue
            tt.moveTo(pts[0])
            for p in pts[1:]:
                tt.lineTo(p)
            tt.closePath()
    return tt.glyph()


def build(style, weight, out_dir):
    pen = weight * UPM
    roman = load(FONTS[style]['roman'])
    sets = [
        (roman, {c: [ord(c)] for c in roman if 0x20 <= ord(c) < 0x7F}),
        (load(FONTS[style]['greek']), GREEK),
        (load('mathlow'), MATH),
        (load('astrology'), ASTRO),
    ]

    # Common scale and baseline from the roman 'H'
    (_, cap), (_, base) = roman['H'].draw_box
    scale = CAP_HEIGHT / (base - cap)

    order, cmap, glyphs, metrics = ['.notdef'], {}, {}, {}
    glyphs['.notdef'] = draw(None)
    metrics['.notdef'] = (round(0.5 * UPM), 0)

    def add(name, shape, advance, codes):
        order.append(name)
        glyphs[name] = draw(shape)
        lsb = round(shape.bounds[0]) if shape is not None else 0
        metrics[name] = (round(advance), lsb)
        for code in codes:
            cmap.setdefault(code, name)

    for i, (glyph_set, mapping) in enumerate(sets):
        for key, codes in mapping.items():
            if all(c in cmap for c in codes):
                continue
            drop = DROP.get(key, 0) if i == 0 else 0
            shape, adv = glyph_outline(glyph_set[key], scale, base, pen, drop)
            add(f'uni{codes[0]:04X}', shape, adv, codes)

    # Extras built from existing glyphs
    mshape = glyph_outline(roman['-'], scale, base, pen)
    add('uni2212', mshape[0], mshape[1], [0x2212])
    add('uni00A0', None, glyph_outline(roman[' '], scale, base, pen)[1], [0xA0])
    sim, adv = glyph_outline(sets[2][0]['\x7f'], scale, base, pen)
    approx = unary_union([affinity.translate(sim, 0, 0.11 * UPM),
                          affinity.translate(sim, 0, -0.11 * UPM)])
    add('uni2248', approx, adv, [0x2248])

    family = f'Jlop Hershey {style}'
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    asc, desc = round(0.85 * UPM), round(-0.28 * UPM)
    fb.setupHorizontalHeader(ascent=asc, descent=desc)
    fb.setupNameTable({
        'familyName': family,
        'styleName': 'Regular',
        'uniqueFontIdentifier': f'{family} Regular; weight {weight}',
        'fullName': f'{family} Regular',
        'psName': family.replace(' ', '') + '-Regular',
        'version': 'Version 1.000',
        'licenseDescription': (
            'Generated from the Hershey fonts. The Hershey Fonts were originally '
            'created by Dr. A. V. Hershey while working at the U. S. National '
            'Bureau of Standards.'),
    })
    xh = (roman['x'].draw_box[1][1] - roman['x'].draw_box[0][1]) * scale
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0,
                usWinAscent=asc, usWinDescent=-desc, usWeightClass=400,
                sxHeight=round(xh), sCapHeight=CAP_HEIGHT, achVendID='JLOP')
    fb.setupPost()
    fb.setupHead(unitsPerEm=UPM)

    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f'JlopHershey{style}.ttf')
    fb.save(path)
    print(f'{path}: {len(order)} glyphs, {len(cmap)} code points')


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--weight', type=float, default=None,
                        help='pen width as a fraction of the em (default: per font)')
    parser.add_argument('--out', default=os.path.join(here, '..', 'src', 'jlop', 'fonts', 'Hershey'))
    args = parser.parse_args()
    for style in FONTS:
        build(style, args.weight or FONTS[style]['weight'], args.out)
