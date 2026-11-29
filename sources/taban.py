"""Çözünürlük'ün temel fontunu üretir (10 piksellik ızgara, düz piksel). cozunurluk.py bunu çağırır ve üstüne
5 ve 20 piksellik harf takımlarını, opsz eksenini ekler. Harf iskeletleri Modul ile ortaktır (glifler.py, genis.py).
kern, tnum, zero, ccmp, mark, mkmk ve GDEF build_pro.make_fea'dan gelir."""
import unicodedata, os, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from build import pixels, draw_solid, PX
from genis import full_set, compose, MARKS
import build_pro as bp

FAMILY = 'Cozunurluk'
VERSION = '1.000'  # Google Fonts en az 1.000 ister; herkese açık ad yalnızca "Çözünürlük" (iç adı Cozunurluk)
REPO = 'https://github.com/serkankosemek-maker/cozunurluk'
UPM = 2048
LINE_ASC, LINE_DESC = 15 * PX, -5 * PX   # satır aralığı 20 px = 1,25 em (Google Fonts en az 1,2 ister)
DESC = ('Cozunurluk: a pixel typeface whose resolution follows its size. 5-pixel grid when small, '
        '10 when text, 20 when large.')


def skeleton(bold):
    G, _ = full_set()
    if not bold: return G
    BG = {}
    for ch, tr in G.items():
        dec = unicodedata.decomposition(ch)
        if ch not in bp.BOLD_OVR and len(dec.split()) == 2 and not dec.startswith('<'): continue
        BG[ch] = bp.BOLD_OVR.get(ch) or bp.embolden(*tr)[0]
    for ch in G:
        if ch not in BG:
            r = compose(ch, BG, bp.bold_acc)
            BG[ch] = r if r else bp.embolden(*G[ch])[0]
    return {ch: BG[ch] for ch in G}


def build(style, weight, bold, path):
    G = skeleton(bold)
    order = ['.notdef', 'space']; cmap = {32: 'space', 0xA0: 'space'}; glyphs = {}; adv = {}
    pen = TTGlyphPen(None)
    pen.moveTo((128, 0)); pen.lineTo((128, 1280)); pen.lineTo((768, 1280)); pen.lineTo((768, 0)); pen.closePath()
    pen.moveTo((256, 128)); pen.lineTo((640, 128)); pen.lineTo((640, 1152)); pen.lineTo((256, 1152)); pen.closePath()
    glyphs['.notdef'] = pen.glyph(); adv['.notdef'] = 896
    glyphs['space'] = TTGlyphPen(None).glyph(); adv['space'] = (4 + (1 if bold else 0)) * PX
    # names: karakter → glif adı; döşemeler (ch, i) anahtarıyla eklenir ki make_fea onları GDEF ve mark'a katsın
    names = {}; geom = {}

    def add(name, top, rows, seed, mark=False):
        px, w = pixels(top, rows)
        a = (w + 1) * PX; sx = 0
        if mark:  # sıfır genişlik; önceki küçük harfin ortasına denk gelecek kadar sola (Modul ile aynı kural)
            sx = -4 - (w - 1) // 2 - (1 if w % 2 == 0 else 0)
            px = [(x + sx, y) for x, y in px]; a = 0
        p = TTGlyphPen(None); draw_solid(p, px)
        glyphs[name] = p.glyph(); order.append(name); adv[name] = a
        geom[name] = (w, top, top - len(rows), sx)

    for ch, (top, rows) in G.items():
        name = bp.gname(ch); names[ch] = name; cmap[ord(ch)] = name
        if ch == '-': cmap[0x2010] = name; cmap[0x2011] = name
        add(name, top, rows, f'{ch}-0', mark=ch in MARKS)
    digits = '0123456789'
    tw = max(len(G[d][1][0]) for d in digits)
    zs = bp.BOLD_OVR['zero.slash'] if bold else bp.SLASH_ZERO
    extra = {bp.gname(d) + '.tf': bp.tab(G[d], tw) for d in digits}
    extra['zero.slash'] = zs; extra['zero.slash.tf'] = bp.tab(zs, max(tw, len(zs[1][0])))
    for n, (top, rows) in extra.items(): add(n, top, rows, n)

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
    hm = {}
    for n in order:
        g = fb.font['glyf'][n]; g.recalcBounds(fb.font['glyf'])
        hm[n] = (adv[n], g.xMin if g.numberOfContours else 0)
    fb.setupHorizontalMetrics(hm)
    gl = [fb.font['glyf'][n] for n in order if fb.font['glyf'][n].numberOfContours]
    ymax, ymin = max(g.yMax for g in gl), min(g.yMin for g in gl)
    assert ymax <= LINE_ASC and ymin >= LINE_DESC, (ymax, ymin)
    fb.setupHorizontalHeader(ascent=LINE_ASC, descent=LINE_DESC, lineGap=0)
    ribbi = style in ('Regular', 'Bold', 'Italic', 'Bold Italic')
    ps = f'{FAMILY}-{style}'
    nt = {'copyright': f'Copyright 2026 The {FAMILY} Project Authors ({REPO})',
          'familyName': FAMILY if ribbi else f'{FAMILY} {style}', 'styleName': style if ribbi else 'Regular',
          'uniqueFontIdentifier': f'{VERSION};BKYP;{ps}', 'fullName': f'{FAMILY} {style}',
          'version': f'Version {VERSION}', 'psName': ps,
          'manufacturer': 'barkodyap.com', 'designer': 'Serkan KÖSEMEK', 'description': DESC,
          'vendorURL': REPO, 'designerURL': 'https://barkodyap.com',
          'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1. '
                                'This license is available with a FAQ at: https://openfontlicense.org',
          'licenseInfoURL': 'https://openfontlicense.org'}
    if not ribbi: nt['typographicFamily'] = FAMILY; nt['typographicSubfamily'] = style
    fb.setupNameTable(nt, mac=False)
    fb.setupOS2(version=4, usWeightClass=weight, usWidthClass=5, fsType=0, achVendID='BKYP',
                fsSelection=0x40 | 0x80,
                sTypoAscender=LINE_ASC, sTypoDescender=LINE_DESC, sTypoLineGap=0,
                usWinAscent=max(LINE_ASC, ymax), usWinDescent=max(-LINE_DESC, -ymin),
                sxHeight=7 * PX, sCapHeight=10 * PX, usDefaultChar=0, usBreakChar=32,
                panose={'bFamilyType': 2, 'bSerifStyle': 11, 'bWeight': 5 if bold else 3, 'bProportion': 3,
                        'bContrast': 2, 'bStrokeVariation': 2, 'bArmStyle': 3, 'bLetterForm': 2, 'bMidline': 2, 'bXHeight': 4})
    fb.setupPost(isFixedPitch=0, underlinePosition=-2 * PX, underlineThickness=PX)
    fb.setupHead(unitsPerEm=UPM, fontRevision=float(VERSION), macStyle=0)
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); fb.font['prep'] = prep
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; fb.font['gasp'] = gasp

    fea = bp.make_fea(G, names, geom)
    # ccmp: i/j üstüne aksan gelince noktasız biçime geç (hazır harfi olmayan birleşimler için)
    top_marks = [names[m] for m in MARKS if ord(m) not in (0x0326, 0x0327, 0x0328)]
    if 'ı' in names and 'ȷ' in names:
        fea += (f"lookup DOTLESS {{ sub {names['i']} by {names['ı']}; sub {names['j']} by {names['ȷ']}; }} DOTLESS;\n"
                f"feature ccmp {{ sub [{names['i']} {names['j']}]' lookup DOTLESS [{' '.join(top_marks)}]; }} ccmp;\n")
    addOpenTypeFeaturesFromString(fb.font, fea)
    os2 = fb.font['OS/2']; os2.recalcUnicodeRanges(fb.font); os2.recalcCodePageRanges(fb.font)
    os2.usFirstCharIndex = min(cmap); os2.usLastCharIndex = max(c for c in cmap if c < 0x10000)
    fb.font['head'].created = fb.font['head'].modified = 0x0000_0000_E3C2_5A80
    fb.save(path)
    f = TTFont(path, recalcTimestamp=False); f.flavor = 'woff2'; f.save(path.replace('/ttf/', '/woff2/').replace('.ttf', '.woff2'))
    return len(order)

