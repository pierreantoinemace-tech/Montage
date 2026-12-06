"""Couvertures de série LES IMITATEURS (parties 1 à 5), même charte pour que la suite se voie dans la grille du profil.
python3 covers_serie.py  ->  partieN/cover_serie_9x16.png (2160x3840) + cover_serie_3x4.png (recadrage grille TikTok)
"""
import importlib.util, math, os, sys
SERIE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(SERIE), 'survie'))
sys.path.insert(0, SERIE)
import skia
import dessin as D
import decors as DC
import serie as S
from dessin import W, H, P, shape, rrect, oval, poly, text, LINE, ST


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SERIE, rel))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


p1 = _load('imi1', 'partie1/montage.py')
p2 = _load('imi2', 'partie2/montage.py')
p3 = _load('imi3', 'partie3/montage.py')
p4 = _load('imi4', 'partie4/montage.py')
p5 = _load('imi5', 'partie5/montage.py')
MONSTRE = p1.MONSTRE
GT = 0.7


# ------------------------------------------------------------------ une image forte par épisode (sans texte)
def img1(c):
    p1.maison(c)
    info = D.person(c, 540, 2350, 1650, 'mere', 'fier', 'bas', t=GT, blink=False)
    p1.monstrify(c, info, GT, tongue=0.6)


def img2(c):
    c.save(); c.translate(540, 1250); c.scale(1.5, 1.5); c.translate(-540, -1450)
    p2.deux_meres(c, GT, flick=False)
    c.restore()


def img3(c):
    c.save(); c.translate(0, -280)
    p3.camp_fond(c, GT)
    p3.barbecue(c, 540, 1330, GT)
    p3.foule_souriante(c, GT, frozen=True, n=4, y=1880, h=640, xs=(120, 360, 720, 960))
    c.restore()


def img4(c):
    p4.murs_blancs(c, GT)
    def refl(cc):
        cc.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), P('#D8DEE6'))
        info = D.person(cc, 540, 2350, 1600, 'toi', 'choc', 'bas', t=GT, blink=False)
        p4.six_yeux(cc, info, GT)
        p4.sueur(cc, info, GT)
    p4.miroir(c, 120, 420, 960, 1700, refl)


def img5(c):
    p5.labo_sombre(c, GT)
    kinds = ('pere', 'voisine', 'facteur', 'mere')
    for k in range(4):
        p5.cuve(c, 150 + k * 260, 1650, 240, 1050, kinds[k], GT, k)


EPISODES = [
    (img1, 'MA MÈRE', 'A 6 YEUX'),
    (img2, 'DEUX MÈRES.', 'UNE FAUSSE.'),
    (img3, 'LE CAMP', 'QUI SOURIT'),
    (img4, 'JE NE SUIS', 'PAS HUMAIN'),
    (img5, "C'ÉTAIT", 'EUX.'),
]
N = len(EPISODES)


# ------------------------------------------------------------------ charte commune
def oeil(c, x, y, r):
    shape(c, oval(x, y, r * 1.2, r), '#FFE14D', 3)
    c.drawCircle(x, y, r * 0.45, P('#B3261E'))


def logo(c, y):
    """Bandeau titre de la série, toujours au même endroit."""
    shape(c, rrect(90, y - 95, 900, 150, 34), '#1A0E26', 6, MONSTRE)
    text(c, 'LES IMITATEURS', 540, y + 20, 104, '#FFFFFF', LINE, 12)
    for k in range(3):  # six yeux en déco
        for row in range(2):
            oeil(c, 60 + k * 26, y - 40 + row * 30, 10)
            oeil(c, 970 + k * 26, y - 40 + row * 30, 10)


def badge(c, n, x=225, y=660, s=0.78):
    """Gros numéro de partie, identique d'un épisode à l'autre (seul le chiffre change)."""
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-4); c.translate(-x, -y)
    c.drawPath(rrect(x - 190 + 14, y - 190 + 16, 380, 380, 60), P('#000000', a=110))
    shape(c, rrect(x - 190, y - 190, 380, 380, 60), '#FFD23F' if n < N else '#E8452C', 10)
    text(c, 'PARTIE', x, y - 100, 74, LINE)
    text(c, str(n), x, y + 150, 300, LINE if n < N else '#FFFFFF')
    if n == N:
        shape(c, rrect(x - 110, y + 175, 220, 70, 35), LINE, 0)
        text(c, 'FINALE', x, y + 230, 54, '#FFFFFF')
    c.restore()


def progression(c, n, y):
    w, gap = 150, 22
    x0 = 540 - (N * w + (N - 1) * gap) / 2
    for k in range(N):
        on = k < n
        shape(c, rrect(x0 + k * (w + gap), y - 16, w, 32, 16), ('#FFD23F' if k < n - 1 else ST['accent']) if on else '#2A2D36', 5)
    text(c, f'{n} / {N}', 540, y + 80, 58, '#FFFFFF', LINE, 8)


def degrade(c, y0, y1, a0, a1):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [skia.Color(6, 4, 14, a0), skia.Color(6, 4, 14, a1)]))
    c.drawRect(skia.Rect.MakeLTRB(0, y0, W, y1), p)


def cover(n, img, l1, l2, scale=2):
    surf = skia.Surface(W * scale, H * scale); c = surf.getCanvas(); c.scale(scale, scale)
    img(c)
    p2.grade(c, 0)
    degrade(c, 0, 900, 200, 0)
    degrade(c, 1150, H, 0, 235)
    logo(c, 370)
    badge(c, n)
    text(c, l1, 540, 1320, 120, '#FFFFFF', LINE, 14)
    text(c, l2, 540, 1470, 150, '#FFD23F' if n < N else '#FF5A3C', LINE, 16)
    progression(c, n, 1585)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), P(MONSTRE, 'stroke', 24))
    out = os.path.join(SERIE, f'partie{n}')
    path = os.path.join(out, 'cover_serie_9x16.png')
    surf.makeImageSnapshot().save(path, skia.kPNG)
    from PIL import Image
    Image.open(path).crop((0, 240 * scale, W * scale, 1680 * scale)).save(os.path.join(out, 'cover_serie_3x4.png'))
    return path


if __name__ == '__main__':
    from PIL import Image
    paths = [cover(n + 1, *e) for n, e in enumerate(EPISODES)]
    # aperçu de la grille du profil (recadrage 3:4 côte à côte)
    g = Image.new('RGB', (5 * 300 + 40, 400), 'black')
    for k in range(N):
        im = Image.open(os.path.join(SERIE, f'partie{k + 1}', 'cover_serie_3x4.png')).resize((300, 400))
        g.paste(im, (k * 310, 0))
    g.save(os.path.join(SERIE, 'grille_covers.png'))
    print('\n'.join(paths))
