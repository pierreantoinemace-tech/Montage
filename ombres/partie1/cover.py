"""Affiche LES OMBRES DU SOIR — partie 1, v2 : l'ombre de maman tend la main vers Inès. 4K + 1080p, 9:16 et 3:4."""
import importlib.util, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location('omb1', os.path.join(HERE, 'montage.py'))
MT = importlib.util.module_from_spec(spec); spec.loader.exec_module(MT)
import skia
import persos as PS
import couches as K
from dessin import W, H, P, rrect, text, poly, LINE

SS = 3
CORAIL = '#E8553E'


def affiche(c):
    # mur nu, dégradé doux du couchant
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, 1640)], [K.col('#F6CF9A'), K.col('#EFA07E'), K.col('#D9837A')], [0, 0.6, 1]))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 1640), p)
    K.halo(c, 980, 180, 900, '#FFF1D0', 150)
    # sol
    p.setShader(skia.GradientShader.MakeLinear([(0, 1640), (0, H)], [K.col('#8A5E66'), K.col('#4E3446')]))
    c.drawRect(skia.Rect.MakeLTRB(0, 1640, W, H), p)
    c.drawLine(0, 1640, W, 1640, P('#6E4656', 'stroke', 4))
    # la grande ombre de maman, floue et douce
    MT.silhouette(c, lambda cc: PS.perso(cc, 760, 1640, 940, 'mere', 'fier', mains=[(515, 1205), (900, 1320)], t=0.6, ombre=False, bob=False), a=150, flou=5)
    # Inès, petite, qui tend la main
    PS.ombre_sol(c, 250, 1730, 560)
    MT.calque(c, lambda cc: PS.perso(cc, 250, 1730, 560, 'ines', 'triste', mains=[(190, 1560), (500, 1215)], t=0.6, look=0.9, ombre=False, bob=False),
              contour=5, ombre=(14, 18, 12, 90))
    K.halo(c, 507, 1210, 90, '#FFF4C8', 230)
    K.halo(c, 507, 1210, 30, '#FFFFFF', 220)
    # textes
    text(c, 'LES OMBRES DU SOIR  ·  PARTIE 1', MT.SAFE_CX, 330, 44, '#FFFFFF')
    MT.titre(c, 'MAMAN REVIENT', 470, 104, '#FFFFFF')
    MT.titre(c, 'MAIS PAS CHEZ NOUS', 590, 104, MT.JAUNE)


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
