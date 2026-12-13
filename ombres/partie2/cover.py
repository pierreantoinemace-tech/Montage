"""Affiche LES OMBRES DU SOIR — partie 2 : l'ombre de maman tend ses deux mains vers Inès et Noah. 4K + 1080p, 9:16 et 3:4."""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location('omb2', os.path.join(HERE, 'montage.py'))
MT = importlib.util.module_from_spec(spec); spec.loader.exec_module(MT)
import skia
from dessin import W, H, text

SS = 3


def affiche(c):
    MT.mur_couchant(c)
    MT.mains_ombre(c, 0.6, 1.0, 1.0, 1.0)
    MT.calque(c, lambda cc: MT.enfants_mains(cc, 0.6, 1.0, 1.0), contour=5, ombre=(14, 18, 12, 90))
    MT.lueurs(c, 1.0, 1.0)
    text(c, 'LES OMBRES DU SOIR  ·  PARTIE 2', MT.SAFE_CX, 330, 44, '#FFFFFF')
    MT.titre(c, 'LE GARÇON', 470, 110, '#FFFFFF')
    MT.titre(c, "C'ÉTAIT MON FRÈRE", 595, 110, MT.JAUNE)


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
