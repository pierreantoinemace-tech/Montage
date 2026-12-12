"""Affiche LA VILLE-HORLOGE — partie 1 : 4K + 1080p, 9:16 et 3:4."""
import importlib.util, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location('horl1', os.path.join(HERE, 'montage.py'))
MT = importlib.util.module_from_spec(spec); spec.loader.exec_module(MT)
import skia
import monde as M
import couches as K
from dessin import W, H, P, rrect, text, LINE

SS = 3
NUIT = '#1E2A44'
CORAIL = '#E8553E'


def affiche(c):
    m = M.matrice_vue(0, 0, 0.36, 0, 0.32, 540, 1010)

    def gens(cc, m):
        MT.perso_sur(cc, m, 'lina', 0, 330, 240, 'fier', 0.6, mains=[(30, -130), (70, -150)])
        MT.perso_sur(cc, m, 'papa', 0, -330, 260, 'fier', 0.6, mains=[(-30, -140), (-70, -160)])
    M.ville(c, m, 18.0, 0.6, cle='cover', lum=(6, 12))
    p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
    p.setShader(skia.GradientShader.MakeLinear([(540, 700), (540, 1320)], [K.col('#FFE7A0', 30), K.col('#FFE7A0', 90), K.col('#FFE7A0', 30)], [0, 0.5, 1]))
    c.drawRect(skia.Rect.MakeLTRB(500, 650, 580, 1370), p)
    K.calque(c, lambda cc: gens(cc, m), contour=4, ombre=(10, 14, 8, 100))
    MT.titre(c, 'LA VILLE-HORLOGE', 420, 120, '#FFFFFF')
    c.drawPath(rrect(MT.SAFE_CX - 150, 465, 300, 76, 38), P(CORAIL)); c.drawPath(rrect(MT.SAFE_CX - 150, 465, 300, 76, 38), P(LINE, 'stroke', 6))
    text(c, 'PARTIE 1', MT.SAFE_CX, 523, 54, '#FFFFFF')
    MT.titre(c, 'UNE MINUTE', 1500, 110, '#FFFFFF')
    MT.titre(c, 'PAR JOUR', 1620, 120, MT.JAUNE)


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
