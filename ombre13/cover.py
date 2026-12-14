"""Affiche LES OMBRES DE 13 ANS : Sami de dos, minuscule, devant son immense dragon d'ombre sur un ciel de feu."""
import importlib.util, os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location('o13', os.path.join(HERE, 'montage.py'))
MT = importlib.util.module_from_spec(spec); spec.loader.exec_module(MT)
import skia
import persos as PS
import couches as K
from dessin import W, H, P, text, LINE, shape, rrect

SS = 3


def affiche(c):
    K.vgrad(c, skia.Rect.MakeLTRB(-10, -10, W + 10, H + 10), ['#3A1030', '#C2402A', '#FF9A3C', '#FFD27A'])
    K.halo(c, 560, 1000, 900, '#FFE0A0', 200)
    MT.B.dragon(c, 400, 1720, 1.4, 0.6, 250, 1.0, '#FF8A20', '#FFB020', gueule=0.6)
    rnd = random.Random(3)
    for k in range(60):
        c.drawCircle(rnd.uniform(0, W), rnd.uniform(500, H), rnd.uniform(3, 8), P(rnd.choice(('#FFB020', '#FF6A20', '#FFE07A')), a=200))
    c.drawRect(skia.Rect.MakeLTRB(0, 1700, W, H), P('#2A1828'))
    K.halo(c, 560, 1760, 400, '#FF8A20', 120)
    MT.B.pied(c, 560, 1780, 160)
    MT.calque(c, lambda cc: PS.perso(cc, 560, 1800, 560, 'sami', 'decide', t=0.6, look=0.0, ombre=False, bob=False), contour=5, ombre=(14, 18, 12, 90))
    # tampon
    c.save(); c.translate(MT.SAFE_CX, 1830); c.rotate(-4); c.scale(0.8, 0.8)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-300, -70, 300, 70), 18, 18), P('#FFFFFF', 'stroke', 10))
    text(c, 'RANG : AUCUN', 0, 28, 76, '#FFFFFF', LINE, 8)
    c.drawLine(-280, 10, 280, -20, P('#C2453A', 'stroke', 16))
    c.restore()
    MT.titre(c, 'À 13 ANS, MON OMBRE', 330, 92, '#FFFFFF')
    MT.titre(c, 'A FAIT RIRE TOUT LE MONDE', 440, 80, MT.JAUNE)


def main():
    from PIL import Image
    surf = skia.Surface(W * SS, H * SS); c = surf.getCanvas(); c.scale(SS, SS)
    affiche(c)
    big = Image.fromarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)).convert('RGB')
    for nom, (w, h) in (('4k', (2160, 3840)), ('1080p', (1080, 1920))):
        im = big.resize((w, h), Image.LANCZOS)
        im.save(os.path.join(HERE, f'affiche_{nom}.png'), optimize=True)
        k = w / W
        im.crop((0, int(240 * k), w, int(1680 * k))).save(os.path.join(HERE, f'affiche_{nom}_3x4.png'), optimize=True)


if __name__ == '__main__':
    main()
