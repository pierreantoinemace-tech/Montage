"""Affiche LES OMBRES DU SOIR — partie 1 : 4K + 1080p, 9:16 et 3:4."""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location('omb1', os.path.join(HERE, 'montage.py'))
MT = importlib.util.module_from_spec(spec); spec.loader.exec_module(MT)
import skia
import persos as PS
from dessin import W, H, P, rrect, text, LINE

SS = 3
CORAIL = '#E8553E'


def affiche(c):
    c.save(); c.translate(540, 960); c.scale(1.05, 1.05); c.translate(-540, -900)
    MT.ciel_vivant(c, 0.6, soleil=(980, 520))
    MT.garage_complet(c, 0.6, 1.0, traits=True)
    c.restore()
    MT.chaud(c, 100)
    MT.titre(c, 'LES OMBRES DU SOIR', 400, 110, '#FFFFFF')
    c.drawPath(rrect(MT.SAFE_CX - 150, 445, 300, 76, 38), P(CORAIL)); c.drawPath(rrect(MT.SAFE_CX - 150, 445, 300, 76, 38), P(LINE, 'stroke', 6))
    text(c, 'PARTIE 1', MT.SAFE_CX, 503, 54, '#FFFFFF')
    MT.titre(c, 'POURQUOI MAMAN', 1430, 100, '#FFFFFF')
    MT.titre(c, 'REVIENT ICI ?', 1550, 120, MT.JAUNE)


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
