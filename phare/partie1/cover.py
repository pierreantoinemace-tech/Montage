"""Affiche de couverture LE PHARE — épisode 1 (rendu x3 suréchantillonné -> 2160x3840 + recadrage 3:4)."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'survie'))
import skia
import sil as L
from dessin import W, H, P, rrect, oval, poly, text, LINE
from sil import NOIR, halo, blurred, silhouette, phare, ciel, mer, vgrad

SS, OUT = 3, 2
ACCENT = '#FFB45C'


def neon(c, s, x, y, size, fill, glow, sigma=18, sw=12, font='anton'):
    blurred(c, sigma, lambda: text(c, s, x, y, size, glow, glow, sw * 2, font=font))
    blurred(c, 6, lambda: text(c, s, x + 8, y + 12, size, '#000000', '#000000', sw, font=font))
    text(c, s, x, y, size, fill, LINE, sw, font=font)


def affiche(c):
    gt = 0.6
    ciel(c, 'couchant', 1330, sx=640)
    rnd = random.Random(9)
    for _ in range(60):  # premières étoiles en haut
        c.drawCircle(rnd.uniform(0, W), rnd.uniform(0, 500), rnd.uniform(1, 2.6), P('#FFFFFF', a=rnd.randint(60, 200)))
    mer(c, gt, 1330, sx=640)
    # silhouettes debout dans la mer, de plus en plus proches
    for k, (x, d) in enumerate(((610, 0.05), (690, 0.07), (780, 0.06), (870, 0.1), (960, 0.14), (1040, 0.2), (720, 0.24), (900, 0.32))):
        h = 120 + d * 1500
        fy = 1330 + d * 900
        wl = fy - h * 0.36
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-200, -400, W + 200, wl))
        silhouette(c, x, fy, h, 'ombre', 'debout', yeux=0.7 if d > 0.12 else 0.35)
        c.restore()
        c.drawPath(oval(x, wl, h * 0.22, h * 0.03), P('#FFC27A', 'stroke', 2 + d * 6, a=150))
    # le phare, faisceau vers la mer
    phare(c, 230, 1500, 760, gt, beam=0.2, beam_a=1.3)
    # toi, petit, au pied du phare, qui regarde la mer
    silhouette(c, 470, 1585, 260, 'toi', 'debout', face=1, rim=ACCENT)
    c.drawPath(poly([(-200, 1620), (300, 1560), (620, 1600), (700, H + 300), (-200, H + 300)]), P(NOIR))
    # étalonnage : vignette + fondus haut/bas pour le texte
    vg = skia.Paint(AntiAlias=True)
    vg.setShader(skia.GradientShader.MakeRadial((560, 1050), 1200, [skia.Color(0, 0, 0, 0), skia.Color(4, 2, 10, 220)], [0.42, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), vg)
    for y0, y1, a0, a1 in ((0, 700, 230, 0), (1120, H, 0, 245)):
        g = skia.Paint(AntiAlias=True)
        g.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [skia.Color(6, 3, 14, a0), skia.Color(6, 3, 14, a1)]))
        c.drawRect(skia.Rect.MakeLTRB(0, y0, W, y1), g)
    # titre de série
    for side in (-1, 1):
        c.drawLine(540 + side * 270, 380, 540 + side * 470, 380, P('#FFFFFF', 'stroke', 3, a=170))
    neon(c, 'LE PHARE', 540, 430, 150, '#FFFFFF', ACCENT, sigma=22, sw=12)
    # badge épisode
    x, y = 540, 610
    blurred(c, 16, lambda: c.drawPath(rrect(x - 260, y - 95, 520, 140, 70), P(ACCENT, a=170)))
    c.drawPath(rrect(x - 260, y - 95, 520, 140, 70), P('#0B0814', a=230))
    c.drawPath(rrect(x - 260, y - 95, 520, 140, 70), P(ACCENT, 'stroke', 7))
    text(c, 'ÉPISODE 1', x, y + 18, 96, ACCENT, LINE, 6)
    # accroche
    neon(c, 'LA LUMIÈRE NE DOIT', 540, 1290, 92, '#FFFFFF', ACCENT, sigma=14, sw=10)
    neon(c, 'JAMAIS', 540, 1420, 140, '#FFD23F', ACCENT, sigma=20, sw=12)
    neon(c, "S'ÉTEINDRE", 540, 1560, 140, '#FFD23F', ACCENT, sigma=20, sw=12)


def main():
    from PIL import Image
    surf = skia.Surface(W * SS, H * SS); c = surf.getCanvas(); c.scale(SS, SS)
    affiche(c)
    arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    big = Image.fromarray(arr).convert('RGB')
    for nom, (w, h) in (('4k', (2160, 3840)), ('1080p', (1080, 1920))):
        im = big.resize((w, h), Image.LANCZOS)
        im.save(os.path.join(HERE, f'affiche_{nom}.png'), optimize=True)
        k = w / W
        im.crop((0, int(240 * k), w, int(1680 * k))).save(os.path.join(HERE, f'affiche_{nom}_3x4.png'), optimize=True)

if __name__ == '__main__':
    main()
