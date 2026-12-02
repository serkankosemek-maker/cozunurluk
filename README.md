# Çözünürlük

**A pixel typeface whose resolution follows its size.**

![Çözünürlük](documentation/cozunurluk.png)

Çözünürlük (Turkish for "resolution") is one variable font with three pixel grids. When it is set small, the letters switch to a 5-pixel grid with big, simple pixels that stay readable; at text sizes they use the 10-pixel grid of [Modul](https://github.com/serkankosemek-maker/modul); set large, they switch to a 20-pixel grid with finer pixels and more detail. The switch follows the `opsz` (optical size) axis, which browsers set from the font size by themselves.

![One letter, three grids](documentation/cozunurluk-grids.png)

## The axis

`opsz` (Optical size), 6 to 72, default 16. It does not interpolate shapes; it swaps whole letter sets (OpenType `rvrn` feature variations):

| opsz | Grid | Letters |
|---|---|---|
| 6 – 11 | 5 pixels | a hand-drawn micro set: A–Z, a–z, figures, Turkish letters and basic punctuation |
| 12 – 27 | 10 pixels | the full Modul skeleton |
| 28 – 72 | 20 pixels | the same letters at double resolution, with smoothed diagonals (Scale2x) |

```css
font-family: 'Cozunurluk';
font-optical-sizing: auto;   /* the default: the browser picks the grid from the font size */
```

![At real size](documentation/cozunurluk-sizes.png)

## Specs

- One variable font: `Cozunurluk[opsz].ttf` (the family name inside the font is the ASCII "Cozunurluk")
- Cap height 10 px, x-height 7 px on the 10-pixel grid; 1 pixel = 128 units of a 2048-unit em; default line height 1.25 em
- Latin: Turkish and all Western, Central and Eastern European alphabets (GF Latin Core), 361 characters plus 14 combining marks; characters without a 5-pixel drawing keep their 10-pixel form at small sizes
- OpenType: `rvrn`, `kern`, `tnum` (tabular figures), `zero` (slashed zero), `ccmp`, `mark`, `mkmk`

## Building

The letters are defined pixel by pixel in Python (`sources/glifler.py`, `sources/genis.py`, shared with Modul; `sources/mikro.py` for the 5-pixel set). `sources/taban.py` builds the 10-pixel base font, and `sources/cozunurluk.py` adds the other two grids and the axis. Every build gives byte-identical fonts.

```
cd sources
pip install -r requirements.txt
python cozunurluk.py ../fonts   # writes fonts/ttf and fonts/woff2
```

### UFO sources

The editable sources for font editors and for the Google Fonts toolchain are `sources/ufo/Cozunurluk.ufo` with all three grids and `sources/Cozunurluk.designspace`, whose rules switch to the 5- and 20-pixel glyphs along the optical size axis (OpenType `rvrn`). They are generated from the Python sources by `sources/ufo.py`, which runs the build and exports every font with its exact OpenType feature code (`features.fea`), so the two never drift apart. Built with fontmake or gftools, the designspace gives the same glyphs, metrics, features and shaping as the Python build.

```
cd sources
python ufo.py ../fonts          # rebuilds the fonts and regenerates the UFO sources
gftools builder config.yaml     # builds the fonts from the UFO sources (Google Fonts toolchain)
```

## License

Copyright 2026 The Cozunurluk Project Authors. This Font Software is licensed under the SIL Open Font License, Version 1.1 (see `OFL.txt`). The license is also available with a FAQ at https://openfontlicense.org

## Author

Serkan KÖSEMEK, Istanbul. More: [barkodyap.com/font](https://barkodyap.com/font)

---

**Türkçe:** Çözünürlük, boyutuna göre çözünürlüğü değişen bir piksel fonttur. Tek font dosyası, üç ızgara: yazı küçüldükçe pikseller büyür ve sadeleşir, büyüdükçe pikseller küçülür ve harf detay kazanır. Ücretsizdir; SIL Open Font License 1.1 ile kişisel ve ticari işlerde kullanılabilir, değiştirilebilir ve dağıtılabilir.
