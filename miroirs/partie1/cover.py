"""Affiche LES MIROIRS — partie 1, version épurée : une seule tour, le soleil volé par les miroirs, l'ombre en bas.
4K + 1080p, 9:16 et 3:4 (rendu suréchantillonné)."""
import importlib.util, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location('mir1', os.path.join(HERE, 'montage.py'))
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
import skia
import couches as K
from dessin import W, H, P, rrect, poly, text, LINE, shape

SS = 3
NUIT = '#1E2A44'
CORAIL = '#E8553E'
LIGNE = 1300


def affiche(c):
    gt = 0.6
    # ciel clair, très doux
    K.vgrad(c, skia.Rect.MakeLTRB(0, 0, W, H), ['#8FD0F2', '#DDF1FB', '#FFF3DD'], [0, 0.45, 0.7])
    K.halo(c, 900, 170, 640, '#FFF1C2', 230)
    c.drawCircle(900, 170, 85, P('#FFF1C2'))
    # tours lointaines, pâles, en filigrane
    M.calque(c, M.ville_loin(21, 1050, coul='#C9D6E8', allume=0.0), contour=1.2, voile=('#EAF5FB', 0.55), ombre=(6, 8, 6, 50))

    # la tour, seule, au centre
    def tour(c):
        K.tour(c, 300, 560, 480, 70, M.PROCHE, -1, 46, seed=33, lw=4.5, allume=0.0, fen_h=74, fen_pas=136, y_bas=2300)
        K.rose_fenetre(c, 556, 1180, 132, 124, gt, emo='fier', look=-0.5)
        # les miroirs sur le toit
        for k, x in enumerate((350, 470, 590, 710)):
            c.save(); c.translate(x, 548); c.rotate(-24)
            shape(c, rrect(-46, -70, 92, 70, 6), '#BFE6F7', 4)
            c.drawPath(poly([(-34, -10), (-8, -62), (8, -62), (-18, -10)]), P('#FFFFFF', a=200))
            c.drawLine(0, 0, 0, 22, P(LINE, 'stroke', 4))
            c.restore()
    M.calque(c, tour, contour=2.6, ombre=(22, 30, 14, 120))

    # le faisceau volé : soleil -> miroirs -> vers le haut à gauche (les riches)
    p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
    p.setShader(skia.GradientShader.MakeLinear([(900, 170), (530, 500)], [K.col('#FFF3C4', 200), K.col('#FFE7A0', 170)]))
    c.drawPath(poly([(870, 140), (930, 200), (620, 520), (440, 520)]), p)
    p.setShader(skia.GradientShader.MakeLinear([(530, 500), (-100, 80)], [K.col('#FFE7A0', 190), K.col('#FFF3C4', 0)]))
    c.drawPath(poly([(440, 520), (620, 520), (-100, 220), (-100, -40)]), p)
    K.halo(c, 530, 500, 230, '#FFF3C4', 170)

    # l'ombre qui monte : tout le bas s'éteint
    M.eteindre(c, LIGNE, doux=60)

    # Nino, suspendu juste au-dessus de l'ombre, qui lève les yeux vers les miroirs
    M.calque(c, lambda c: K.nino_corde(c, 400, 1330, 400, gt, emo='choc', look=0.3), contour=4.5, ombre=(18, 24, 12, 110))

    # typographie épurée
    text(c, 'LES MIROIRS', 540, 1560, 150, '#FFFFFF')
    c.drawPath(rrect(540 - 150, 1600, 300, 76, 38), P(CORAIL))
    text(c, 'PARTIE 1', 540, 1658, 54, '#FFFFFF')
    text(c, 'ILS NOUS VOLENT', 630, 350, 74, NUIT, align='center')
    text(c, 'LE SOLEIL', 630, 445, 96, CORAIL, align='center')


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
