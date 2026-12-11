"""Affiche LES MIROIRS — partie 1 : 4K + 1080p, 9:16 et 3:4 (rendu suréchantillonné)."""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location('mir1', os.path.join(HERE, 'montage.py'))
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
import skia
from dessin import W, H, P, rrect, text, LINE

SS = 3
CORAIL = '#E8553E'


def affiche(c):
    gt = 0.6
    M.scene_nino(c, 0, gt, camx=-20, camy=-40, zoom=1.0, ligne=1395, emo='decide', look=0.2)
    # bandeau titre
    M.titre(c, 'LES MIROIRS', 440, 150, '#FFFFFF')
    c.drawPath(rrect(M.SAFE_CX - 170, 495, 340, 84, 42), P(CORAIL)); c.drawPath(rrect(M.SAFE_CX - 170, 495, 340, 84, 42), P(LINE, 'stroke', 6))
    text(c, 'PARTIE 1', M.SAFE_CX, 557, 60, '#FFFFFF')
    M.titre(c, 'ILS NOUS VOLENT', 740, 110, '#FFFFFF')
    M.titre(c, 'LE SOLEIL', 870, 130, M.JAUNE)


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
