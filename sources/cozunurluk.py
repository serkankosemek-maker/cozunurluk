"""Çözünürlük değişken fontunu üretir: python cozunurluk.py ../fonts  →  fonts/ttf/Cozunurluk[opsz].ttf ve fonts/woff2/

Tek font dosyası, üç ızgara. opsz (optik boyut) eksenine göre harf takımı değişir (OpenType rvrn, feature variations):
  opsz < 12          5 piksellik ızgara (mikro.py; elle çizilmiş küçük harf takımı)
  12 ≤ opsz < 28     10 piksellik ızgara (temel font, taban.py; Modul iskeleti)
  opsz ≥ 28          20 piksellik ızgara (temel harflerden Scale2x ile)
Tarayıcılar opsz'yi yazı boyutuna göre kendiliğinden seçer (font-optical-sizing: auto). Yazı küçüldükçe pikseller
büyür ve sadeleşir, büyüdükçe pikseller küçülür ve harf detay kazanır. Fontun iç adı ASCII'dir ("Cozunurluk",
Google Fonts kuralı); herkese açık yazımı "Çözünürlük"."""
import os, sys
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._f_v_a_r import Axis, NamedInstance
from fontTools.varLib.featureVars import addFeatureVariations
from build import pixels, trace, PX
import build_pro as bp
import taban
from genis import full_set, MARKS
from mikro import M5

FAMILY = taban.FAMILY
LO, DEF, HI = 6, 16, 72          # opsz ekseni (px / pt)
T_SMALL, T_LARGE = 12, 28        # 5 px ızgara < 12 ≤ 10 px ızgara < 28 ≤ 20 px ızgara


def scale2x(rows):
    """Scale2x (EPX): her pikseli 2×2'ye böler, çaprazları yumuşatır."""
    h, w = len(rows), len(rows[0])
    P = lambda x, y: rows[y][x] if 0 <= x < w and 0 <= y < h else '.'
    out = [[''] * (2 * w) for _ in range(2 * h)]
    for y in range(h):
        for x in range(w):
            p = P(x, y); A, B, C, D = P(x, y - 1), P(x + 1, y), P(x - 1, y), P(x, y + 1)
            e0 = A if (C == A and C != D and A != B) else p
            e1 = B if (A == B and A != C and B != D) else p
            e2 = C if (D == C and D != B and C != A) else p
            e3 = D if (B == D and B != A and D != C) else p
            out[2 * y][2 * x], out[2 * y][2 * x + 1], out[2 * y + 1][2 * x], out[2 * y + 1][2 * x + 1] = e0, e1, e2, e3
    return [''.join(r) for r in out]


def glyph_from(top, rows, unit):
    px, w = pixels(top, rows)
    pen = TTGlyphPen(None)
    for loop in trace(px):
        pts = [(x * unit, y * unit) for (x, y) in loop]
        pen.moveTo(pts[0]); [pen.lineTo(p) for p in pts[1:]]; pen.closePath()
    return pen.glyph(), w


def main(out):
    os.makedirs(out + '/ttf', exist_ok=True); os.makedirs(out + '/woff2', exist_ok=True)
    base = f'{out}/ttf/_taban.ttf'
    taban.build('Regular', 400, False, base)
    os.remove(base.replace('/ttf/', '/woff2/').replace('.ttf', '.woff2'))
    f = TTFont(base, lazy=False, recalcTimestamp=False)
    for n in f.getGlyphOrder(): f['glyf'][n]
    for t in ('GSUB', 'GPOS', 'GDEF', 'cmap'): f[t]
    G, _ = full_set(); cmap = f.getBestCmap(); glyf = f['glyf']; hmtx = f['hmtx']
    order = list(f.getGlyphOrder()); small, large = {}, {}
    for ch, (top, rows) in G.items():
        name = cmap.get(ord(ch))
        if not name or ch in MARKS: continue   # birleşen aksanlar sıfır genişlikli kalır; 10 px biçimleri her boyda kullanılır
        # 20 piksellik ızgara (Scale2x); aynı ilerleme genişliği
        g20, w20 = glyph_from(top * 2, scale2x(rows), PX // 2)
        n20 = name + '.px20'; glyf[n20] = g20; order.append(n20)
        hmtx.metrics[n20] = ((w20 + 2) * PX // 2, 0); large[name] = n20
        # 5 piksellik ızgara (yalnızca mikro.py'de çizilmiş karakterler)
        if ch in M5:
            t5, r5 = M5[ch]
            g5, w5 = glyph_from(t5, r5, PX * 2)
            n5 = name + '.px5'; glyf[n5] = g5; order.append(n5)
            hmtx.metrics[n5] = ((w5 + 1) * PX * 2, 0); small[name] = n5
    sp = cmap[32]; glyf['space.px5'] = TTGlyphPen(None).glyph(); order.append('space.px5')
    hmtx.metrics['space.px5'] = (3 * PX * 2, 0); small[sp] = 'space.px5'
    f.setGlyphOrder(order); glyf.glyphOrder = order
    for n in order:
        g = glyf[n]; g.recalcBounds(glyf)
        hmtx.metrics[n] = (hmtx.metrics[n][0], g.xMin if g.numberOfContours else 0)
    f['maxp'].numGlyphs = len(order)
    # --- değişken eksen: opsz ---
    fvar = newTable('fvar'); ax = Axis(); ax.axisTag = 'opsz'; ax.minValue, ax.defaultValue, ax.maxValue = LO, DEF, HI
    ax.axisNameID = f['name'].addMultilingualName({'en': 'Optical size'}, f, minNameID=256)
    fvar.axes = [ax]; inst = NamedInstance(); inst.subfamilyNameID = 2; inst.coordinates = {'opsz': DEF}
    inst.postscriptNameID = 6; fvar.instances = [inst]; f['fvar'] = fvar
    gvar = newTable('gvar'); gvar.version = 1; gvar.reserved = 0; gvar.variations = {}; f['gvar'] = gvar
    from fontTools.varLib import builder as vb
    from fontTools.ttLib.tables import otTables as ot
    vd = vb.buildVarData([], [[] for _ in order], optimize=False)
    hv = ot.HVAR(); hv.Version = 0x00010000; hv.VarStore = vb.buildVarStore(vb.buildVarRegionList([], ['opsz']), [vd])
    hv.AdvWidthMap = hv.LsbMap = hv.RsbMap = None; t = newTable('HVAR'); t.table = hv; f['HVAR'] = t
    from fontTools.otlLib.builder import buildStatTable
    REG = [6, 7, 8, 9, 10, 11, 12, 14, 16, 17, 18, 20, 24, 28, 36, 48, 60, 72]
    buildStatTable(f, [dict(tag='opsz', name='Optical size',
                            values=[dict(value=v, name=f'{v}pt', **({'flags': 2} if v == DEF else {})) for v in REG])])
    norm = lambda v: (v - DEF) / (DEF - LO) if v < DEF else (v - DEF) / (HI - DEF)
    addFeatureVariations(f, [([{'opsz': (-1.0, norm(T_SMALL) - 1e-4)}], small), ([{'opsz': (norm(T_LARGE), 1.0)}], large)],
                         featureTag='rvrn')
    ymax = max(glyf[n].yMax for n in order if glyf[n].numberOfContours)
    ymin = min(glyf[n].yMin for n in order if glyf[n].numberOfContours)
    f['OS/2'].usWinAscent = max(f['OS/2'].usWinAscent, ymax); f['OS/2'].usWinDescent = max(f['OS/2'].usWinDescent, -ymin)
    f['OS/2'].recalcAvgCharWidth(f)   # eklenen 5 ve 20 piksellik glifler ortalamaya girsin
    path = f'{out}/ttf/{FAMILY}[opsz].ttf'
    f.save(path); os.remove(base)
    w = TTFont(path, recalcTimestamp=False); w.flavor = 'woff2'; w.save(f'{out}/woff2/{FAMILY}[opsz].woff2')
    print(f'{FAMILY}[opsz]', len(order), 'glif;', len(small), 'küçük,', len(large), 'büyük')


if __name__ == '__main__':
    # feaLib tabloları kümelerin sırasına göre yerleştirir; sabit hash tohumu her derlemede bayt bayt aynı dosyayı verir
    if os.environ.get('PYTHONHASHSEED') != '0':
        os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable] + sys.argv)
    main(sys.argv[1] if len(sys.argv) > 1 else '../fonts')
