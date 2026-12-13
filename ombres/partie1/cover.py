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
    # mur de briques au couchant, cadré serré
    c.save(); c.translate(540, 960); c.scale(1.35, 1.35); c.translate(-560, -1000)
    MT.ciel_vivant(c, 0.6, soleil=(1100, 380))
    MT.mur_brique(c, -300, -300, 1500, 1600, '#C98A6A', 4)
    MT.traits_taille(c, 160, 1600, 1.0)
    c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#6A5A4E')); c.drawLine(-3000, 1600, 4000, 1600, P(LINE, 'stroke', 6))
    MT.silhouette(c, lambda cc: PS.perso(cc, 720, 1600, 980, 'mere', 'fier', mains=[(525, 1020), (860, 1200)], t=0.6, ombre=False, bob=False), a=185, flou=3)
    c.restore()
    # rayons de lumière chaude venant de la droite
    p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
    for k in range(5):
        y0 = 200 + k * 180
        p.setShader(skia.GradientShader.MakeLinear([(1100, y0), (0, y0 + 700)], [K.col('#FFD9A0', 90), K.col('#FFD9A0', 0)]))
        c.drawPath(poly([(1100, y0), (1100, y0 + 60), (0, y0 + 760), (0, y0 + 640)]), p)
    MT.chaud(c, 110)
    # Inès au premier plan, en larmes, qui tend la main vers l'ombre
    MT.calque(c, lambda cc: PS.perso(cc, 290, 1930, 900, 'ines', 'triste', mains=[(200, 1650), (520, 1060)], t=0.6, look=0.9, ombre=False, bob=False),
              contour=6, ombre=(20, 28, 16, 120))
    K.halo(c, 528, 1030, 110, '#FFE7A0', 230)  # les deux mains qui se frôlent
    # titre et accroche (dans la zone 3:4)
    MT.titre(c, 'LES OMBRES DU SOIR', 330, 100, '#FFFFFF')
    c.drawPath(rrect(MT.SAFE_CX - 150, 375, 300, 76, 38), P(CORAIL)); c.drawPath(rrect(MT.SAFE_CX - 150, 375, 300, 76, 38), P(LINE, 'stroke', 6))
    text(c, 'PARTIE 1', MT.SAFE_CX, 433, 54, '#FFFFFF')
    MT.titre(c, 'MAMAN REVIENT', 1490, 100, '#FFFFFF')
    MT.titre(c, 'MAIS PAS CHEZ NOUS', 1610, 100, MT.JAUNE)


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
