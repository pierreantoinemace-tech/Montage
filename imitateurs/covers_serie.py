"""Couvertures de série LES IMITATEURS (parties 1 à 5) — version « affiche ».
Même charte pour que la suite se voie dans la grille du profil.
Rendu suréchantillonné (x3) puis réduit en 2160x3840 (lanczos) pour des bords parfaitement lisses.
python3 covers_serie.py
"""
import importlib.util, math, os, random, sys
SERIE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(SERIE), 'survie'))
sys.path.insert(0, SERIE)
import skia
import dessin as D
import decors as DC
from dessin import W, H, P, shape, rrect, oval, poly, text, LINE


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SERIE, rel))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


p1 = _load('imi1', 'partie1/montage.py')
p2 = _load('imi2', 'partie2/montage.py')
p3 = _load('imi3', 'partie3/montage.py')
p4 = _load('imi4', 'partie4/montage.py')
p5 = _load('imi5', 'partie5/montage.py')
GT = 0.7
SS = 3          # suréchantillonnage
OUT = 2         # sortie 2160x3840


# ------------------------------------------------------------------ effets
def col(h, a=255):
    h = h.lstrip('#'); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def halo(c, x, y, r, colr, a=120):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col(colr, a), col(colr, 0)]))
    p.setBlendMode(skia.BlendMode.kScreen)
    c.drawCircle(x, y, r, p)


def blurred(c, sigma, fn):
    c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(sigma, sigma)))
    fn(); c.restore()


def neon_text(c, s, x, y, size, fill, glow, sigma=16, sw=12):
    blurred(c, sigma, lambda: text(c, s, x, y, size, glow, glow, sw * 2))
    blurred(c, 6, lambda: text(c, s, x + 8, y + 12, size, '#000000', '#000000', sw))  # ombre portée
    text(c, s, x, y, size, fill, LINE, sw)


def yeux_lumineux(c, info, colr='#FFE14D', six_dy=-0.32, r_glow=0.55):
    x, hcy, r = info['head']
    cy = hcy + r * 0.12
    for row in range(2):
        for k in (-1, 0, 1):
            halo(c, x + k * r * 0.3, cy + six_dy * r + row * r * 0.3, r * r_glow * 0.5, colr, 110)


def poussiere(c, cx, cy, rad, colr, n=70, seed=1):
    rnd = random.Random(seed)
    for _ in range(n):
        a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, rad)
        c.drawCircle(cx + math.cos(a) * d, cy + math.sin(a) * d, rnd.uniform(1.5, 5), P(colr, a=rnd.randint(40, 170)))


def finition(c, accent):
    """Étalonnage cinéma commun : désaturation douce, teinte d'accent, vignette, fondus haut/bas pour le texte."""
    p = skia.Paint(Color=skia.Color(60, 60, 90, 90)); p.setBlendMode(skia.BlendMode.kSaturation)
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    p = skia.Paint(Color=col(accent, 38)); p.setBlendMode(skia.BlendMode.kOverlay)
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    vg = skia.Paint(AntiAlias=True)
    vg.setShader(skia.GradientShader.MakeRadial((540, 980), 1150, [skia.Color(0, 0, 0, 0), skia.Color(4, 3, 12, 230)], [0.38, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), vg)
    for y0, y1, a0, a1 in ((0, 760, 235, 0), (1180, H, 0, 250)):
        g = skia.Paint(AntiAlias=True)
        g.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [skia.Color(5, 3, 14, a0), skia.Color(5, 3, 14, a1)]))
        c.drawRect(skia.Rect.MakeLTRB(0, y0, W, y1), g)


def zoom(c, cx, cy, z, dy=0):
    c.translate(cx, cy + dy); c.scale(z, z); c.translate(-cx, -cy)


# ------------------------------------------------------------------ une image forte par épisode
def img1(c, A):
    c.save(); zoom(c, 540, 960, 1.32, 60)
    p1.maison(c)
    halo(c, 540, 900, 750, '#FFB347', 110)  # lampe chaude derrière elle
    info = D.person(c, 540, 2350, 1650, 'mere', 'fier', 'bas', t=GT, blink=False)
    p1.monstrify(c, info, GT, tongue=0.55)
    yeux_lumineux(c, info)
    c.restore()
    poussiere(c, 540, 900, 700, '#FFE6A6', seed=11)


def img2(c, A):
    c.save(); zoom(c, 540, 1250, 1.5, -230)
    DC.cinema_salle(c, GT)
    c.restore()
    c.drawRect(skia.Rect.MakeWH(W, H), P('#05060C', a=120))
    halo(c, 540, 380, 900, '#BFE3FF', 120)  # faisceau du projecteur
    c.drawPath(poly([(470, -50), (610, -50), (1200, 1300), (-120, 1300)]), P('#DDEBFF', a=22))
    D.person(c, 300, 2330, 1480, 'mere2', 'triste', 'bas', t=GT, blink=False)
    b = D.person(c, 790, 2330, 1480, 'mere2', 'fier', 'bas', t=GT + 0.5, blink=False, look=-1)
    x, hcy, r = b['head']  # la fausse : six petits yeux jaunes qui transparaissent à peine
    cy = hcy + r * 0.12
    c.drawPath(oval(x, cy - r * 0.18, r * 0.62, r * 0.3), P(D.ST['skin']))
    for row in range(2):
        for k in (-1, 0, 1):
            ex, ey = x + k * r * 0.3, cy - r * 0.32 + row * r * 0.3
            halo(c, ex, ey, r * 0.16, '#FFE14D', 120)
            shape(c, oval(ex, ey, r * 0.1, r * 0.08), '#FFE14D', 3)
            c.drawCircle(ex, ey, r * 0.04, P('#B3261E'))
    poussiere(c, 540, 600, 700, '#DDEBFF', seed=22)


def img3(c, A):
    c.save(); zoom(c, 540, 1000, 1.25, -320)
    p3.camp_fond(c, GT)
    c.restore()
    for k in range(9):  # bokeh des guirlandes
        halo(c, 80 + k * 120, 520 + (k % 3) * 60, 90, ['#FF5A3C', '#FFD23F', '#7FD3FF'][k % 3], 90)
    infos = []
    for x, kind, fy, h in ((190, 'pere', 2250, 1350), (890, 'voisine', 2250, 1350), (540, 'facteur', 2350, 1500)):
        info = D.person(c, x, fy, h, kind, 'fier', 'bas', t=0, blink=False, bob=False)
        p3.sourire_fige(c, info)
        infos.append(info)
    halo(c, 540, 1700, 700, A, 60)


def img4(c, A):
    p4.murs_blancs(c, GT)
    c.drawRect(skia.Rect.MakeWH(W, H), P('#0A1A2A', a=110))
    def refl(cc):
        cc.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), P('#C9D6E4'))
        halo(cc, 540, 900, 700, '#FFFFFF', 140)
        info = D.person(cc, 540, 2650, 1850, 'toi', 'choc', 'bas', t=GT, blink=False)
        p4.six_yeux(cc, info, GT)
        p4.sueur(cc, info, GT)
        yeux_lumineux(cc, info, six_dy=-0.27)
    p4.miroir(c, 70, 330, 1010, 1760, refl)
    for k in range(5):  # fissure du miroir
        a = math.radians(200 + k * 37)
        c.drawLine(820, 520, 820 + math.cos(a) * 260, 520 + math.sin(a) * 260, P('#FFFFFF', 'stroke', 4, a=200))
    halo(c, 540, 1000, 800, A, 50)


def img5(c, A):
    p5.labo_sombre(c, GT)
    for x, kind in ((-60, 'voisine'), (1140, 'pere')):
        p5.cuve(c, x, 1700, 420, 1350, kind, GT, 3)
    halo(c, 540, 1000, 900, '#5BE08A', 120)
    p5.cuve(c, 540, 2020, 700, 1300, 'facteur', GT, 0)
    poussiere(c, 540, 1000, 600, '#CFFFE0', n=90, seed=55)


EPISODES = [  # image, accent, ligne 1, ligne 2
    (img1, '#B56CFF', 'MA MÈRE', 'A 6 YEUX'),
    (img2, '#3FD0C9', 'DEUX MÈRES.', 'UNE FAUSSE.'),
    (img3, '#FFB547', 'LE CAMP', 'QUI SOURIT'),
    (img4, '#7FD3FF', 'JE NE SUIS', 'PAS HUMAIN'),
    (img5, '#FF4D4D', "C'ÉTAIT", 'EUX.'),
]
N = len(EPISODES)


# ------------------------------------------------------------------ charte commune
def logo(c, y):
    for side in (-1, 1):
        c.drawLine(540 + side * 360, y - 30, 540 + side * 500, y - 30, P('#FFFFFF', 'stroke', 3, a=170))
    neon_text(c, 'LES IMITATEURS', 540, y, 86, '#FFFFFF', '#7A3FA0', sigma=14, sw=10)
    for row in range(2):  # six yeux sous le titre
        for k in (-1, 0, 1):
            x, yy = 540 + k * 34, y + 42 + row * 26
            shape(c, oval(x, yy, 13, 9), '#FFE14D', 3); c.drawCircle(x, yy, 4, P('#B3261E'))


def badge(c, n, A, x=190, y=560):
    blurred(c, 22, lambda: c.drawCircle(x, y, 132, P(A, a=200)))
    c.drawCircle(x, y, 122, P('#0B0814', a=235))
    c.drawCircle(x, y, 122, P(A, 'stroke', 9))
    c.drawCircle(x, y, 104, P('#FFFFFF', 'stroke', 2, a=90))
    text(c, 'PARTIE', x, y - 50, 40, A)
    text(c, str(n), x, y + 78, 150, '#FFFFFF', LINE, 8)
    if n == N:
        shape(c, rrect(x - 82, y + 98, 164, 50, 25), A, 4)
        text(c, 'FINALE', x, y + 136, 38, '#FFFFFF')


def progression(c, n, A, y):
    w, gap = 120, 16
    x0 = 540 - (N * w + (N - 1) * gap) / 2
    for k in range(N):
        r = skia.Rect.MakeXYWH(x0 + k * (w + gap), y - 7, w, 14)
        if k == n - 1:
            blurred(c, 10, lambda r=r: c.drawRoundRect(r, 7, 7, P(A)))
        c.drawRoundRect(r, 7, 7, P(A if k < n else '#FFFFFF', a=255 if k < n else 60))
    text(c, f'ÉPISODE {n} / {N}', 540, y + 62, 40, '#FFFFFF', alpha=210)


def cover(n, img, A, l1, l2):
    surf = skia.Surface(W * SS, H * SS); c = surf.getCanvas(); c.scale(SS, SS)
    img(c, A)
    finition(c, A)
    logo(c, 330)
    badge(c, n, A)
    neon_text(c, l1, 540, 1365, 112, '#FFFFFF', A, sigma=18, sw=12)
    neon_text(c, l2, 540, 1525, 158, A, A, sigma=24, sw=14)
    progression(c, n, A, 1600)
    out = os.path.join(SERIE, f'partie{n}')
    from PIL import Image
    arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    im = Image.fromarray(arr).convert('RGB').resize((W * OUT, H * OUT), Image.LANCZOS)
    im.save(os.path.join(out, 'cover_serie_9x16.png'), optimize=True)
    im.crop((0, 240 * OUT, W * OUT, 1680 * OUT)).save(os.path.join(out, 'cover_serie_3x4.png'), optimize=True)
    return os.path.join(out, 'cover_serie_9x16.png')


if __name__ == '__main__':
    from PIL import Image
    paths = [cover(n + 1, *e) for n, e in enumerate(EPISODES)]
    g = Image.new('RGB', (5 * 432 + 4 * 12, 576), '#000000')
    for k in range(N):
        im = Image.open(os.path.join(SERIE, f'partie{k + 1}', 'cover_serie_3x4.png')).resize((432, 576), Image.LANCZOS)
        g.paste(im, (k * 444, 0))
    g.save(os.path.join(SERIE, 'grille_covers.png'))
    print('\n'.join(paths))
