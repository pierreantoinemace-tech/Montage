"""LES MIROIRS — Partie 1 : l'ombre qui monte.
Style « soleil / ombre » : persos 2D cernés, décor en couches avec parallaxe, ombre grise qui monte.
python3 montage.py apercu [t...] | rendu
"""
import math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
ROOT = os.path.dirname(SERIE)
sys.path.insert(0, SERIE)
sys.path.insert(0, os.path.join(ROOT, 'souvenirs'))
sys.path.insert(0, os.path.join(ROOT, 'survie'))
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST
import persos as PS
import couches as K
from couches import calque, tour, vgrad, halo, rayons, nino_corde, rose_fenetre, pigeon, tour_quad

JAUNE = ST['key']
ROUGE = '#FF5A3C'
SAFE_CX, SAFE_W = 500, 800
CIEL = ['#62B8F0', '#CDEBFA']
LOIN, MILIEU, PROCHE = '#B4C5DE', '#8CA4C8', '#F0D2A8'
PROCHE2 = '#E6C2B4'

PS.CAST['maire'] = dict(peau='#F0C7A8', cheveux=('#D9D4CC', 'chauve'), haut=('#2E3550', 'gilet', '#F4F4F4'), bas=('#2E3550', 'pantalon'),
                        chaussures='#1A1A1A', moustache='#E8E4DE', ventre=True, largeur=0.42, joues=True)
PS.CAST['riche'] = dict(peau='#F4D7C2', cheveux=('#E8C26A', 'court'), haut=('#F7F2E6', 'gilet', '#9FD3E8'), bas=('#F7F2E6', 'pantalon'),
                        chaussures='#8C5A3C', lunettes='#1A1A1A', largeur=0.36)
PS.CAST['riche2'] = dict(peau='#EBC3A0', cheveux=('#2A1A14', 'carre'), haut=('#E8C26A', 'robe', '#FFF3C4'), bas=('#C99A3A', 'jupe'),
                         chaussures='#F4F4F4', lunettes='#1A1A1A', levres='#C2453A', cils=True, largeur=0.3)
PS.CAST['voisin'] = dict(peau='#D9A27E', cheveux=('#3A2A1A', 'boucles'), haut=('#C2453A', 'rayures', '#F2C14E'), bas=('#3D5A80', 'jean'),
                         chaussures='#5A3A28', largeur=0.36)
PS.CAST['mamie2'] = dict(peau='#F1D2BC', cheveux=('#C9C2BA', 'carre'), haut=('#C96B8A', 'gilet', '#F7EEDC'), bas=('#4A5A7A', 'jupe'),
                         chaussures='#3A2A20', lunettes='#7A5A3A', levres='#B8475A', cils=True, largeur=0.34)


def _fix(words):
    out = []
    for w in words:
        if w['t'] == 'QUAND' and 16.3 < w['s'] < 16.6:  # « En bas » entendu « Quand en bas »
            continue
        out.append(w)
    for w in out:
        if w['t'] == 'EN' and 16.5 < w['s'] < 16.8:
            w['t'] = 'EN'
    words[:] = out


V = S.Voix(HERE, fix={'FÉBLIT': 'FAIBLIT', 'FÉBLIÉ': 'FAIBLI', 'GRIMPER': 'GRIMPÉ', 'OÙ': 'OU', '81E': '81E'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 1.6, 2)


# ------------------------------------------------------------------ outils
def flou(c, r, fn, b=None):
    p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(r, r)); c.saveLayer(b, p); fn(); c.restore()


def titre(c, s, y, size, colr='#FFFFFF', t0=None, gt=0.0, rot=0):
    sc = back_out((gt - t0 + 0.1) / 0.2) if t0 is not None else 1.0
    if sc <= 0:
        return
    k = min(1.0, SAFE_W / max(1, D.measure(s, size)))
    hw = D.measure(s, size * k) / 2 + 80
    flou(c, 10, lambda: text(c, s, SAFE_CX, y + 10, size * k, '#000000', '#000000', 14, rot=rot, scale=sc),
         skia.Rect.MakeLTRB(SAFE_CX - hw * 1.3, y - size * 1.4, SAFE_CX + hw * 1.3, y + size * 0.8))
    text(c, s, SAFE_CX, y, size * k, colr, LINE, 14, rot=rot, scale=sc)


def etiquette(c, s, x, y, size=44, fond='#FFFFFF', coul=LINE, prog=1.0, rot=0):
    if prog <= 0:
        return
    sc = back_out(prog)
    w = D.measure(s, size) + 50
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.drawPath(rrect(-w / 2, -size * 0.85, w, size * 1.3, 14), P(fond)); c.drawPath(rrect(-w / 2, -size * 0.85, w, size * 1.3, 14), P(LINE, 'stroke', 6))
    text(c, s, 0, size * 0.3, size, coul)
    c.restore()


def eteindre(c, y0, doux=70, force=0.92, sombre=0.55, x0=-3000, x1=4000, y1=9000):
    """Ombre qui monte : sous y0 (coordonnées courantes), tout ce qui est déjà dessiné perd ses couleurs et s'assombrit."""
    g = force
    lr, lg, lb = 0.2126 * g, 0.7152 * g, 0.0722 * g
    s = 1 - g
    o = (1 - sombre) * 0.6
    m = [sombre * (lr + s), sombre * lg, sombre * lb, 0, o * 30 / 255,
         sombre * lr, sombre * (lg + s), sombre * lb, 0, o * 34 / 255,
         sombre * lr, sombre * lg, sombre * (lb + s), 0, o * 52 / 255,
         0, 0, 0, 1, 0]
    p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Matrix(m))
    r = skia.Rect.MakeLTRB(x0, y0 - doux, x1, y1)
    c.save(); c.clipRect(r)
    c.saveLayer(skia.Canvas.SaveLayerRec(r, p, skia.Canvas.kInitWithPrevious_SaveLayerFlag))
    gp = skia.Paint(); gp.setBlendMode(skia.BlendMode.kDstIn)
    gp.setShader(skia.GradientShader.MakeLinear([(0, y0 - doux), (0, y0 + doux)], [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 255)]))
    c.drawRect(r, gp)
    c.restore(); c.restore()


def plan(c, couches, camx=0.0, camy=0.0, zoom=1.0, rot=0.0, cle=None):
    """couches : liste de (p, fn, kw). p = facteur de parallaxe (0 = infini, 1 = plan focal, >1 = premier plan).
    Les calques statiques (kw sans 'anim') sont mis en cache, clé = lieu d'appel."""
    if cle is None:
        f = sys._getframe(1)
        cle = (f.f_code.co_name, f.f_lineno)
    for k, (p, fn, kw) in enumerate(couches):
        c.save()
        c.translate(540, 960)
        z = 1 + (zoom - 1) * p
        c.scale(z, z)
        if rot:
            c.rotate(rot * p)
        c.translate(-540 - camx * p, -960 - camy * p)
        if kw is None:
            fn(c)
        elif cle and not kw.get('anim'):
            K.calque_fixe(c, (cle, k), fn, **kw)
        else:
            calque(c, fn, **{a: b for a, b in kw.items() if a != 'anim'})
        c.restore()


def ciel(c, cols=CIEL, soleil=(820, 300), sc='#FFF1C2', force=1.0, gt=0.0, r=80):
    vgrad(c, skia.Rect.MakeLTRB(-1500, -3000, W + 1500, H + 3000), cols)
    if soleil:
        halo(c, soleil[0], soleil[1], 560 * force, sc, int(190 * force))
        c.drawCircle(soleil[0], soleil[1], r, P(sc, a=int(255 * min(1, force + 0.2))))


def ville_loin(seed=1, y0=640, coul=LOIN, n=11, allume=0.2, x0=-500, x1=1600):
    rnd = random.Random(seed)
    tours = []
    x = x0
    while x < x1:
        w = rnd.uniform(80, 140)
        tours.append((x, y0 + rnd.uniform(-120, 140), w, rnd.random()))
        x += w * rnd.uniform(0.75, 1.05)

    def f(c):
        for i, (x, y, w, r) in enumerate(tours):
            tour(c, x, y, w, 16, coul, -1 if r > 0.5 else 1, 10, seed=seed * 100 + i, lw=2.2, allume=allume, y_bas=5000)
    return f


def ville_mil(seed=2, y0=860, coul=MILIEU, allume=0.2, x0=-500, x1=1600):
    rnd = random.Random(seed)
    tours = []
    x = x0
    while x < x1:
        w = rnd.uniform(170, 260)
        tours.append((x, y0 + rnd.uniform(-160, 160), w, rnd.random()))
        x += w * rnd.uniform(0.9, 1.3)

    def f(c):
        for i, (x, y, w, r) in enumerate(tours):
            tour(c, x, y, w, 40, coul, -1 if r > 0.5 else 1, 20, seed=seed * 100 + i, lw=3.2, allume=allume, y_bas=6000)
    return f


KW_LOIN = dict(contour=1.6, flou=1.6, voile=(CIEL[1], 0.45), ombre=(8, 12, 8, 90))
KW_MIL = dict(contour=2.0, voile=(CIEL[1], 0.2), ombre=(14, 20, 10, 120))
KW_PROCHE = dict(contour=2.4, ombre=(22, 30, 12, 140))
KW_PERSO = dict(contour=5, ombre=(20, 28, 14, 120), anim=True)
KW_AVANT = dict(contour=3, flou=7, ombre=(24, 30, 16, 110))


def cable(c):  # premier plan : câble électrique avec pigeons
    p = skia.Path(); p.moveTo(-200, 300); p.quadTo(540, 520, 1300, 260)
    c.drawPath(p, P(LINE, 'stroke', 12))
    pigeon(c, 300, 395, 1.6, 0, '#7A7A8C')
    pigeon(c, 820, 365, 1.4, 0, '#8C8C9C')


def num_etage(c, x, y, n, coul='#FFFFFF'):
    s = str(n)
    w = D.measure(s, 34) + 24
    c.drawPath(rrect(x - w / 2, y - 26, w, 44, 10), P(coul)); c.drawPath(rrect(x - w / 2, y - 26, w, 44, 10), P(LINE, 'stroke', 4))
    text(c, s, x, y + 8, 34, LINE)


# ------------------------------------------------------------------ plans
def s_ville(c, lt, gt):
    """Plan large d'ouverture : la ville de tours, l'ombre grise qui monte déjà."""
    u = lt / 3.8
    cx, cy, z = lerp(-40, 40, u), lerp(80, -20, u), lerp(1.0, 1.12, ease(u))
    sky = lambda c: (ciel(c, gt=gt), rayons(c, 820, 300, 7, 2600, '#FFF1C2', 50, gt))

    def proche(c):
        tour(c, -260, 250, 420, 90, PROCHE, 1, 46, seed=5, lw=4.5, allume=0.0, y_bas=4000, fen_h=70, fen_pas=120)
        tour(c, 820, 160, 460, 110, PROCHE2, -1, 46, seed=6, lw=4.5, allume=0.0, y_bas=4000, fen_h=70, fen_pas=120)
    plan(c, [(0.05, sky, None), (0.25, ville_loin(1), KW_LOIN), (0.55, ville_mil(2), KW_MIL), (1.0, proche, KW_PROCHE)], cx, cy, z)
    eteindre(c, lerp(1330, 1210, ease(lt / 3.6)))
    plan(c, [(1.7, cable, KW_AVANT)], cx, cy, z)
    titre(c, 'CHAQUE ANNÉE,', 250, 96)
    titre(c, "L'OMBRE MONTE", 370, 120, JAUNE)


def s_monte(c, lt, gt):
    """Vue plongeante le long d'une façade : la ligne d'ombre gagne un étage."""
    ciel(c, ['#7BB8DA', '#3B4A66'], soleil=None)
    vx, vy = 540, H + 2400
    dz = lerp(1.0, 1.08, lt / 3)

    def vers(x, y, k):
        return lerp(x, vx, k), lerp(y, vy, k)

    def fond(c):
        for i, (x0, x1, k) in enumerate([(-420, -60, 0.5), (1140, 1500, 0.5)]):
            q = [(x0, -100), (x1, -100), vers(x1, -100, k), vers(x0, -100, k)]
            tour_quad(c, q, MILIEU, 3, 18, seed=i, lw=3, allume=0.2)

    q = [(20, -100), (1060, -100), vers(1060, -100, 0.62), vers(20, -100, 0.62)]

    def facade(c):
        tour_quad(c, q, PROCHE, 5, 20, seed=8, lw=5, allume=0.08)
        for j in range(20):
            x, y = K._bil(q, 0.03, (j + 0.46) / 20)
            if 5 <= j <= 15:
                num_etage(c, x + 40, y, 90 - j, '#FFFFFF')

    c.save(); c.translate(540, 700); c.scale(dz, dz); c.rotate(math.sin(lt * 0.8) * 1.2); c.translate(-540, -700)
    K.calque_fixe(c, 'monte_fond', fond, contour=1.5, flou=2, ombre=(8, 12, 8, 80))
    K.calque_fixe(c, 'monte_facade', facade, contour=2.4, ombre=(16, 22, 10, 130))
    tm = wt('MONTE', 4)
    pr = ease((gt - tm) / 0.7)
    yl0 = K._bil(q, 0.5, (11 + 0.95) / 20)[1]
    yl1 = K._bil(q, 0.5, (10 + 0.95) / 20)[1]
    eteindre(c, lerp(yl0, yl1, pr), doux=30)
    c.restore()
    if gt > tm - 0.1:
        etiquette(c, "+1 ÉTAGE", SAFE_CX, 300, 80, JAUNE, LINE, (gt - tm + 0.1) / 0.25)


def s_soleil(c, lt, gt):
    """Depuis 80 ans, le soleil faiblit : le soleil pâlit au-dessus des toits."""
    u = lt / 2.4
    f = lerp(1.0, 0.45, ease(u))
    sky = lambda c: (ciel(c, ['#5AA9DE', '#BFE0F2'], soleil=(540, 640), force=f, r=lerp(150, 120, u), gt=gt))
    plan(c, [(0.05, sky, None), (0.3, ville_loin(3, 1300), KW_LOIN), (0.6, ville_mil(4, 1500), KW_MIL)], 0, lerp(60, -60, u), lerp(1.0, 1.06, u))
    an = int(lerp(1946, 2026, ease(u * 1.2)))
    etiquette(c, str(an), SAFE_CX, 300, 90, '#FFFFFF', LINE, clamp(lt / 0.25))
    tf = wt('FAIBLIT', 7)
    if gt > tf - 0.1:
        titre(c, 'LE SOLEIL FAIBLIT', 1040, 92, '#FFFFFF', tf, gt)


def s_noir(c, lt, gt):
    """Panoramique vertical le long de la tour : du soleil au noir, les 80 étages."""
    u = ease(lt / 3.3)
    camy = lerp(-500, 900, u)
    sky = lambda c: ciel(c, gt=gt)

    def tourp(c):
        tour(c, 150, -1600, 780, 120, PROCHE, -1, 60, seed=12, lw=4.5, allume=0.05, y_bas=5000, fen_h=80, fen_pas=150)
        for k in range(26):
            y = -1600 + 40 + k * 150 + 40
            num_etage(c, 110, y, 100 - k)

    plan(c, [(0.05, sky, None), (0.35, ville_loin(5, -200), KW_LOIN), (0.65, ville_mil(6, 0), KW_MIL), (1.0, tourp, KW_PROCHE)], 0, camy, 1.0)
    # ligne d'ombre au 80e (coordonnées monde, plan focal)
    c.save(); c.translate(0, -camy)
    y80 = -1600 + 40 + 20 * 150 - 10
    eteindre(c, y80, doux=40)
    c.restore()
    t80 = wt('80', 9.5)
    if gt > t80 - 0.1:
        titre(c, 'ÉTAGES 1 À 80', 280, 100, '#FFFFFF', t80, gt)
        titre(c, 'DANS LE NOIR', 400, 110, ROUGE, t80 + 0.2, gt)


def couloir_gris(c, gt):
    vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), ['#E8D9BC', '#D2BF9A'])
    for k in range(6):  # papier peint
        c.drawRect(skia.Rect.MakeLTRB(-300 + k * 260, -300, -300 + k * 260 + 120, 1350), P('#E0CCA6'))
    shape(c, rrect(620, 520, 300, 820, 10), '#8C5A3C', 6)  # porte
    c.drawCircle(860, 950, 16, P('#E0B84A')); c.drawCircle(860, 950, 16, P(LINE, 'stroke', 4))
    num_etage(c, 770, 600, 64)
    c.drawRect(skia.Rect.MakeLTRB(-300, 1340, W + 300, H + 300), P('#A8865E'))
    c.drawLine(-300, 1340, W + 300, 1340, P(LINE, 'stroke', 6))


def s_couleurs(c, lt, gt):
    """Gros plan : un voisin perd ses couleurs, des cheveux aux pieds."""
    z = lerp(1.05, 1.18, lt / 4)
    tc, ty, tt = wt('CHEVEUX', 13), wt('YEUX', 14), wt('TOUT', 15.5)

    def decor(c):
        couloir_gris(c, gt)

    def perso(c):
        PS.perso(c, 420, 2050, 1500, 'voisin', 'triste' if gt > ty else 'neutre', t=gt, look=0.3)
    plan(c, [(0.6, decor, dict(contour=2))], 0, 0, z)
    eteindre(c, -2000, doux=10)  # le couloir est déjà dans l'ombre
    plan(c, [(1.0, perso, KW_PERSO)], 0, 0, z)
    # le perso perd ses couleurs de haut en bas
    hy = 960 + (2050 - 1500 * 0.86 - 960) * z  # haut des cheveux (approx.)
    yy = -1000
    if gt > tc - 0.1:
        yy = lerp(hy - 200, hy + 140, ease((gt - tc + 0.1) / 0.4))
    if gt > ty - 0.1:
        yy = lerp(hy + 140, hy + 330, ease((gt - ty + 0.1) / 0.4))
    if gt > tt - 0.1:
        yy = lerp(hy + 330, H + 300, ease((gt - tt + 0.1) / 0.6))
    if yy > -900:
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-100, -100, W + 100, yy)); eteindre(c, -2000, doux=10, sombre=0.85); c.restore()
    etiquette(c, 'ÉTAGE 64', SAFE_CX, 270, 60, '#FFFFFF', LINE, clamp(lt / 0.25))


def s_mamies(c, lt, gt):
    """En bas, les mamies tricotent en noir et blanc."""
    z = lerp(1.0, 1.08, lt / 2.4)

    def salon(c):
        vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), ['#E6D3B0', '#CDB58C'])
        shape(c, rrect(120, 520, 340, 420, 10), '#BFE3F2', 7)  # fenêtre
        c.drawLine(290, 520, 290, 940, P(LINE, 'stroke', 6))
        c.drawRect(skia.Rect.MakeLTRB(-300, 1420, W + 300, H + 300), P('#9C7A54'))
        shape(c, rrect(60, 1180, 960, 300, 70), '#C25A6E', 7)  # canapé
        shape(c, rrect(90, 1050, 900, 200, 70), '#D46F82', 7)

    def mamies(c):
        a = math.sin(gt * 9) * 14
        for x, qui, lk in ((330, 'mamie2', 0.4), (720, 'rose', -0.4)):
            PS.perso(c, x, 1720, 820, qui, 'fier', mains=[(x - 60 + a, 1330), (x + 60 - a, 1330)], t=gt, look=lk)
            c.drawLine(x - 60 + a, 1330, x + 40 + a, 1250, P('#7A5A3A', 'stroke', 6))
            c.drawLine(x + 60 - a, 1330, x - 40 - a, 1250, P('#7A5A3A', 'stroke', 6))
            shape(c, rrect(x - 70, 1330, 140, 70, 20), '#E86A8A', 5)  # tricot
        shape(c, oval(530, 1650, 60, 52), '#E86A8A', 5)  # pelote
        p = skia.Path(); p.moveTo(530, 1600); p.quadTo(480, 1450, 400, 1360); c.drawPath(p, P('#E86A8A', 'stroke', 5))
    plan(c, [(0.6, salon, dict(contour=2)), (1.0, mamies, KW_PERSO)], 0, 0, z)
    eteindre(c, -2000, doux=10, sombre=0.8)


def s_riches(c, lt, gt):
    """Grue vers le haut : les terrasses des riches au soleil."""
    u = ease(lt / 1.6)
    camy = lerp(500, -470, u)
    sky = lambda c: (ciel(c, gt=gt, soleil=(780, 260)), rayons(c, 780, 260, 7, 2600, '#FFF1C2', 60, gt))

    def tours(c):
        tour(c, 60, 700, 960, 120, '#F4E1C0', -1, 60, seed=20, lw=4.5, allume=0.0, y_bas=5000, fen_h=80, fen_pas=150)
        shape(c, rrect(40, 640, 1000, 70, 8), '#FFFFFF', 5)  # terrasse
        shape(c, rrect(560, 560, 400, 90, 30), '#6FD0F0', 5)  # piscine
        for k in range(5):
            c.drawLine(590 + k * 80, 590, 620 + k * 80, 590, P('#FFFFFF', 'stroke', 5))
        shape(c, poly([(200, 460), (200, 640), (215, 640), (215, 460)]), '#FFFFFF', 4)  # parasol
        shape(c, poly([(80, 480), (340, 480), (207, 400)]), '#FF8FB1', 5)

    def riche(c):
        info = PS.perso(c, 380, 665, 440, 'riche', 'fier', mains=[(320, 480), (470, 455)], t=gt, look=0.4)
        x, hcy, r = info['head']
        for s in (-1, 1):
            c.drawCircle(x + s * r * 0.32 + r * 0.12, hcy + r * 0.05, r * 0.2, P('#1A1A1A'))
        shape(c, rrect(458, 405, 30, 50, 8), '#FFE08A', 4)  # verre
    plan(c, [(0.05, sky, None), (0.4, ville_loin(7, 500), KW_LOIN), (1.0, tours, KW_PROCHE), (1.0, riche, KW_PERSO)], 0, camy, 1.25)


def s_demenage(c, lt, gt):
    """Ceux qui peuvent remontent d'un étage : une famille porte ses cartons dans l'escalier."""
    z = lerp(1.0, 1.06, lt / 2)

    def coupe(c):
        vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), ['#E9D9B6', '#D9C49C'])
        for k in range(3):  # paliers
            y = 450 + k * 520
            c.drawRect(skia.Rect.MakeLTRB(-300, y, W + 300, y + 40), P('#9C7A54')); c.drawLine(-300, y, W + 300, y, P(LINE, 'stroke', 5))
        for k in range(9):  # marches
            shape(c, rrect(160 + k * 90, 1490 - k * 58, 120, 58, 4), '#B89668', 4)
        num_etage(c, 960, 520, 82); num_etage(c, 960, 1040, 81)
    st = lt * 0.5

    def famille(c):
        for k, (qui, h, d) in enumerate((('voisin', 620, 0), ('mamie2', 560, 0.35), ('enfant', 420, 0.7))):
            u = clamp(st - d * 0.4)
            x = lerp(220, 900, u) - d * 160
            y = lerp(1490, 980, u) + d * 90
            PS.perso(c, x, y, h, qui, 'neutre', mains=[(x - 50, y - h * 0.62), (x + 50, y - h * 0.62)], t=gt + k, look=0.6)
            shape(c, rrect(x - 70, y - h * 0.8, 140, 100, 6), '#C9A06A', 5)
            c.drawLine(x - 70, y - h * 0.75, x + 70, y - h * 0.75, P('#8C6A3A', 'stroke', 4))
    plan(c, [(0.7, coupe, dict(contour=2)), (1.0, famille, KW_PERSO)], 0, 0, z)
    eteindre(c, 1530, doux=60)


def s_gris(c, lt, gt):
    """Ceux qui ne peuvent pas deviennent gris : un vieil homme à sa fenêtre."""
    z = lerp(1.0, 1.15, ease(lt / 2))

    def facade(c):
        tour(c, -100, -400, 1280, 0, PROCHE, -1, 140, seed=40, lw=5, allume=0.0, y_bas=3000, fen_h=200, fen_pas=420)

    def homme(c):
        x, y, w, h = 330, 760, 420, 420
        shape(c, rrect(x, y, w, h, 8), '#5A5A66', 7)
        clip = skia.Path(); clip.addRect(skia.Rect.MakeXYWH(x, y, w, h))
        c.save(); c.clipPath(clip, doAntiAlias=True)
        PS.perso(c, x + w / 2, y + h * 2.0, h * 2.2, 'oncle', 'triste', t=gt, look=-0.2, ombre=False, bob=False)
        c.restore()
        shape(c, rrect(x - 14, y + h - 8, w + 28, 26, 4), '#E9E2D6', 5)
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(LINE, 'stroke', 8))
    plan(c, [(0.9, facade, KW_PROCHE), (1.0, homme, KW_PERSO)], 0, 0, z)
    eteindre(c, -2000, doux=10, sombre=0.6)
    tg = wt('GRIS', 24)
    if gt > tg - 0.1:
        titre(c, 'GRIS.', 330, 150, '#FFFFFF', tg, gt)


def scene_nino(c, lt, gt, camx=0.0, camy=0.0, zoom=1.0, ligne=1380, emo='fier', rose=True, look=0.6, nino=True):
    sky = lambda c: (ciel(c, gt=gt), rayons(c, 850, 260, 7, 2400, '#FFF1C2', 45, gt))

    def proche(c):
        tour(c, 470, 380, 720, 110, PROCHE, -1, 62, seed=30, lw=4.5, allume=0.0, fen_h=100, fen_pas=180, y_bas=4000)
        if rose:
            rose_fenetre(c, 700, 1120, 220, 230, gt, emo='fier' if emo != 'choc' else 'triste', look=-0.6)
        shape(c, rrect(470, 1345, 720, 26, 4), K.teinte(PROCHE, -0.2), 4.5)
    couches = [(0.05, sky, None), (0.3, ville_loin(8, 760), KW_LOIN), (0.6, ville_mil(9, 980, x1=480), KW_MIL), (1.0, proche, KW_PROCHE)]
    plan(c, couches, camx, camy, zoom, cle=('scene_nino', rose))
    # ligne d'ombre (plan focal)
    c.save(); c.translate(540, 960); c.scale(zoom, zoom); c.translate(-540 - camx, -960 - camy)
    eteindre(c, ligne, doux=50)
    c.restore()
    if nino:
        plan(c, [(1.0, lambda c: nino_corde(c, 520, 1560, 600, gt, emo=emo, look=look), KW_PERSO)], camx, camy, zoom)


def s_nino(c, lt, gt):
    u = lt / 3.9
    scene_nino(c, lt, gt, camx=lerp(-80, 40, u), camy=lerp(60, 0, u), zoom=lerp(1.12, 1.0, ease(u)), rose=False)
    tn = wt('NINO', 25)
    if gt > tn - 0.1:
        etiquette(c, 'NINO, 12 ANS', SAFE_CX, 300, 76, JAUNE, LINE, (gt - tn + 0.1) / 0.25, rot=-3)
    # coup de raclette : reflet qui balaie la vitre
    if int(gt * 1.2) % 2 == 0:
        pass


def s_rose(c, lt, gt):
    u = ease(lt / 3.6)
    t81 = wt('81E', 29)
    lig = lerp(1460, 1395, ease((gt - t81 + 0.3) / 1.2))
    scene_nino(c, lt, gt, camx=lerp(0, 230, u), camy=lerp(0, 270, u), zoom=lerp(1.0, 1.55, u), ligne=lig, emo='triste', nino=True, look=0.9)
    if gt > t81 - 0.1:
        etiquette(c, '81e ÉTAGE', SAFE_CX, 300, 76, '#FFFFFF', LINE, (gt - t81 + 0.1) / 0.25)
    tg = wt('GRAND-MÈRE', 31)
    if gt > tg - 0.1:
        titre(c, 'CHEZ MA GRAND-MÈRE', 420, 80, JAUNE, tg, gt)


def s_argent(c, lt, gt):
    """Gros plan : la tirelire de Nino, pas assez pour un étage."""
    z = lerp(1.0, 1.1, lt / 2.7)

    def table(c):
        vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), ['#E9D9B6', '#D9C49C'])
        c.drawRect(skia.Rect.MakeLTRB(-300, 1200, W + 300, H + 300), P('#A9744A')); c.drawLine(-300, 1200, W + 300, 1200, P(LINE, 'stroke', 6))
        shape(c, rrect(620, 560, 360, 260, 10), '#F7EEDC', 6)  # affiche des prix
        text(c, 'ÉTAGE 82', 800, 650, 50, LINE); text(c, '9 000 €', 800, 760, 76, ROUGE)

    def bocal(c):
        shape(c, rrect(250, 900, 360, 480, 60), '#DDEFF6', 7)
        for k in range(14):
            cx, cy = 300 + (k * 53) % 260, 1340 - (k // 5) * 40
            c.drawCircle(cx, cy, 26, P('#E0B84A')); c.drawCircle(cx, cy, 26, P(LINE, 'stroke', 4))
        shape(c, rrect(270, 860, 320, 60, 20), '#8C5A3C', 6)
        c.drawPath(rrect(280, 950, 40, 340, 20), P('#FFFFFF', a=110))
        etiquette(c, '312 €', 430, 1100, 60)
    plan(c, [(0.7, table, dict(contour=2, ombre=(10, 14, 8, 80))), (1.0, bocal, KW_PERSO)], 0, 0, z)
    eteindre(c, -2000, doux=10, force=0.5, sombre=0.85)


def s_interdit(c, lt, gt):
    """Tout en haut : vitres du sommet payées 10 fois plus… interdites aux gens d'en bas."""
    u = ease(lt / 3.4)
    sky = lambda c: ciel(c, gt=gt, soleil=(900, 220))

    def sommet(c):
        tour(c, 80, 620, 920, 120, '#F4E1C0', -1, 60, seed=50, lw=4.5, allume=0.0, y_bas=4000, fen_h=80, fen_pas=150)
        shape(c, rrect(220, 760, 640, 300, 16), '#FFFFFF', 7)
        text(c, 'VITRES DU SOMMET', 540, 860, 60, LINE)
        text(c, '× 10', 540, 1010, 140, '#3FB950')
    plan(c, [(0.05, sky, None), (0.35, ville_loin(11, 800), KW_LOIN), (1.0, sommet, KW_PROCHE)], 0, lerp(-80, 40, u), lerp(1.0, 1.08, u))
    ti = wt('INTERDIT', 37)
    if gt > ti - 0.1:
        etiquette(c, "INTERDIT AUX GENS D'EN BAS", SAFE_CX, 1180, 58, ROUGE, '#FFFFFF', (gt - ti + 0.1) / 0.22, rot=-6)


def s_grimpe(c, lt, gt):
    """À l'aube, Nino grimpe : la caméra le suit, la ville s'enfonce sous lui."""
    u = lt / 3.2
    camy = lerp(1300, -300, ease(u))
    aube = ['#F6A56B', '#FFE0B8']
    sky = lambda c: ciel(c, aube, soleil=(260, 900), sc='#FFD98A', gt=gt)

    def tourp(c):
        tour(c, 300, -2600, 900, 110, PROCHE, -1, 62, seed=60, lw=4.5, allume=0.0, fen_h=100, fen_pas=180, y_bas=5000)

    def nino(c):
        y = 1560 + camy * 1.0 - 0  # reste au milieu de l'écran
        x = 520
        a = math.sin(gt * 7) * 40
        c.drawLine(x - 30, -4000, x - 30, y + 400, P('#3A2A20', 'stroke', 7))
        PS.perso(c, x, y, 600, 'nino', 'decide', mains=[(x - 30, y - 560 + a), (x - 30, y - 450 - a)], t=gt, look=0.2, ombre=False, bob=False)
    plan(c, [(0.05, sky, None), (0.25, ville_loin(12, 900, coul='#C9B2C9'), dict(KW_LOIN, voile=(aube[1], 0.45))),
             (0.55, ville_mil(13, 1200, coul='#A48AA8'), dict(KW_MIL, voile=(aube[1], 0.2))), (1.0, tourp, KW_PROCHE), (1.0, nino, KW_PERSO)], 0, camy, 1.0)
    p = skia.Paint(); p.setBlendMode(skia.BlendMode.kSoftLight); p.setColor(skia.Color(255, 170, 90, 90)); c.drawRect(skia.Rect.MakeWH(W, H), p)
    th = wt('HAUT', 41)
    if gt > th - 0.1:
        titre(c, 'TOUT EN HAUT', 280, 120, '#FFFFFF', th, gt)


def miroirs_toit(c, gt, n_rangs=7, y0=900, faisceaux=True):
    """Champ de miroirs en perspective sur le toit, faisceaux vers les tours des riches (en haut à droite)."""
    shape(c, poly([(-300, y0), (1380, y0), (1700, H + 300), (-620, H + 300)]), '#9A9AA6', 5)
    pts = []
    for j in range(n_rangs):
        v = j / (n_rangs - 1)
        y = lerp(y0 + 40, 1750, v ** 1.3)
        s = lerp(0.45, 1.3, v)
        nx = int(lerp(13, 6, v))
        for i in range(nx):
            x = lerp(-120, 1200, (i + 0.5) / nx)
            pts.append((x, y, s))
    if faisceaux:
        p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
        for k, (x, y, s) in enumerate(pts[::3]):
            tx, ty = 1300, -400
            p.setShader(skia.GradientShader.MakeLinear([(x, y), (tx, ty)], [K.col('#FFF3C4', 120), K.col('#FFF3C4', 0)]))
            c.drawPath(poly([(x - 18 * s, y - 40 * s), (x + 18 * s, y - 40 * s), (tx + 60, ty), (tx - 60, ty)]), p)
    for x, y, s in pts:
        c.save(); c.translate(x, y); c.rotate(-18)
        shape(c, rrect(-55 * s, -80 * s, 110 * s, 80 * s, 6 * s), '#BFE6F7', 3.5)
        c.drawPath(poly([(-40 * s, -10 * s), (-10 * s, -70 * s), (10 * s, -70 * s), (-20 * s, -10 * s)]), P('#FFFFFF', a=190))
        c.drawLine(0, 0, 0, 30 * s, P(LINE, 'stroke', 4))
        c.restore()


def s_miroirs(c, lt, gt):
    """Révélation : des centaines de miroirs sur le toit, tournés vers les riches."""
    u = ease(lt / 3.7)
    sky = lambda c: (ciel(c, ['#F2B27A', '#FFE7C4'], soleil=(240, 520), sc='#FFD98A', gt=gt), rayons(c, 240, 520, 7, 2600, '#FFD98A', 60, gt, 300, 360))

    def riches(c):
        tour(c, 760, -200, 360, 60, '#F4E1C0', -1, 30, seed=70, lw=3.5, allume=0.6, y_bas=1000)
        halo(c, 940, 300, 500, '#FFF3C4', 200)

    def toit(c):
        miroirs_toit(c, gt)

    def nino(c):  # Nino de dos, qui passe la tête par-dessus le rebord
        PS.perso(c, 300, 2350, 1250, 'nino', 'choc', mains=[(120, 1700), (470, 1690)], t=gt, back=True, ombre=False, bob=False)
        shape(c, rrect(-200, 1700, 1500, 300, 0), '#7E7E8A', 6)
    plan(c, [(0.05, sky, None), (0.3, riches, dict(contour=2, ombre=(10, 14, 8, 90))), (0.7, toit, dict(contour=1.6, ombre=(12, 18, 10, 100))),
             (1.3, nino, KW_PERSO)], 0, lerp(-60, 60, u), lerp(1.2, 1.0, u))
    tc = wt('CENTAINES', 43)
    if gt > tc - 0.1:
        titre(c, 'DES CENTAINES', 260, 110, '#FFFFFF', tc, gt)
        titre(c, 'DE MIROIRS', 380, 120, JAUNE, tc + 0.15, gt)


def s_panneaux(c, lt, gt):
    """Là-haut, ils croient que ce sont des panneaux solaires."""
    z = lerp(1.0, 1.06, lt / 2)
    sky = lambda c: ciel(c, gt=gt, soleil=(820, 240))

    def terrasse(c):
        shape(c, rrect(-100, 1250, 1300, 900, 0), '#F7F2E6', 5)
        miroirs_toit(c, gt, 3, 900, faisceaux=False)

    def couple(c):
        for x, qui, lk in ((330, 'riche', 0.6), (650, 'riche2', -0.3)):
            info = PS.perso(c, x, 1800, 760, qui, 'fier', mains=[(x - 80, 1430), (x + 120, 1240)] if x == 330 else None, t=gt, look=lk)
            if True:
                hx, hcy, r = info['head']
                for s in (-1, 1):
                    c.drawCircle(hx + s * r * 0.32 + r * 0.12, hcy + r * 0.05, r * 0.2, P('#1A1A1A'))
    plan(c, [(0.05, sky, None), (0.7, terrasse, dict(contour=1.8, ombre=(10, 14, 8, 90))), (1.0, couple, KW_PERSO)], 0, 0, z)
    D.bubble(c, 80, 190, 840, 210, (420, 760), clamp(lt / 0.2))
    text(c, '« NOS PANNEAUX SOLAIRES ! »', SAFE_CX, 320, 60, LINE)


def s_vole(c, lt, gt):
    """Très gros plan sur Nino, des reflets lui balaient le visage."""
    z = lerp(1.0, 1.15, lt / 1.6)
    sky = lambda c: ciel(c, ['#F2B27A', '#FFE7C4'], soleil=None)

    def fond(c):
        miroirs_toit(c, gt, 4, 1100)

    def nino(c):
        PS.perso(c, 520, 3400, 2600, 'nino', 'decide', t=gt, look=0.0, ombre=False, bob=False)
    plan(c, [(0.05, sky, None), (0.6, fond, dict(contour=1.6, flou=5)), (1.0, nino, KW_PERSO)], 0, 0, z)
    p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
    for k in range(2):
        x = ((gt * 500 + k * 700) % 1800) - 400
        p.setShader(skia.GradientShader.MakeLinear([(x - 120, 0), (x + 120, 0)], [K.col('#FFF3C4', 0), K.col('#FFF3C4', 150), K.col('#FFF3C4', 0)], [0, 0.5, 1]))
        c.drawPath(poly([(x - 200, -100), (x + 40, -100), (x + 400, H + 100), (x + 160, H + 100)]), p)


def s_schema(c, lt, gt):
    """Le soleil a jamais faibli : schéma soleil → miroirs → riches, en bas le noir."""
    def sky(c):
        ciel(c, ['#3E8FD0', '#BFE3F7'], soleil=(160, 380), r=110, gt=gt)

    def villes(c):
        ville_mil(14, 1200, x1=1500)(c)
        tour(c, 680, 520, 300, 60, '#F4E1C0', -1, 30, seed=80, lw=3.5, allume=0.0, y_bas=4000)
        tour(c, 360, 760, 260, 50, '#F0D2A8', -1, 28, seed=81, lw=3.5, allume=0.0, y_bas=4000)
        for k in range(5):  # miroirs sur le toit de la tour du milieu
            c.save(); c.translate(390 + k * 50, 745); c.rotate(-30)
            shape(c, rrect(-20, -30, 40, 30, 4), '#BFE6F7', 3); c.restore()
    plan(c, [(0.05, sky, None), (0.6, villes, KW_MIL)], 0, 0, lerp(1.0, 1.05, lt / 2.4))
    eteindre(c, 1150, doux=60)
    pr = ease(lt / 0.9)
    p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
    p.setShader(skia.GradientShader.MakeLinear([(160, 380), (500, 740)], [K.col('#FFF3C4', 220), K.col('#FFF3C4', 160)]))
    x1, y1 = lerp(160, 480, pr), lerp(380, 735, pr)
    c.drawPath(poly([(150, 360), (170, 400), (x1 + 10, y1 + 10), (x1 - 10, y1 - 10)]), p)
    if pr >= 1:
        q = ease((lt - 0.9) / 0.7)
        x2, y2 = lerp(480, 830, q), lerp(735, 560, q)
        c.drawPath(poly([(470, 725), (490, 745), (x2 + 10, y2 + 10), (x2 - 10, y2 - 10)]), p)
        halo(c, 830, 560, 260 * q, '#FFF3C4', 200)
    tv = wt('VOLENT', 50)
    if gt > tv - 0.1:
        titre(c, 'ILS NOUS LE VOLENT', 1080, 100, ROUGE, tv, gt)


def bureau(c, gt):
    vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), ['#F2D58A', '#E0B860'])
    shape(c, rrect(160, 300, 760, 640, 10), '#BFE6F7', 7)  # baie vitrée
    c.drawLine(540, 300, 540, 940, P(LINE, 'stroke', 6))
    halo(c, 700, 500, 500, '#FFF3C4', 200)
    c.drawRect(skia.Rect.MakeLTRB(-300, 1450, W + 300, H + 300), P('#7A2E3A')); c.drawLine(-300, 1450, W + 300, 1450, P(LINE, 'stroke', 6))


def s_maire(c, lt, gt):
    """Le maire convoque Nino dans son bureau doré, tout en haut."""
    z = lerp(1.0, 1.08, lt / 1.9)

    def maire(c):
        shape(c, rrect(330, 520, 420, 640, 60), '#8C2E3A', 7)  # fauteuil
        PS.perso(c, 540, 1500, 900, 'maire', 'fier', mains=[(430, 1220), (650, 1220)], t=gt, look=0.0)
        shape(c, rrect(120, 1200, 840, 140, 10), '#6B3A22', 7)  # bureau
        shape(c, rrect(100, 1180, 880, 40, 6), '#8C5232', 6)

    def nino(c):
        PS.perso(c, 300, 2100, 1100, 'nino', 'neutre', t=gt, back=True, ombre=False, bob=False)
    plan(c, [(0.6, lambda c: bureau(c, gt), dict(contour=2)), (0.9, maire, KW_PERSO), (1.3, nino, KW_PERSO)], 0, 0, z)
    tm = wt('MAIRE', 52)
    if gt > tm - 0.1:
        etiquette(c, 'LE MAIRE', SAFE_CX, 280, 70, '#FFFFFF', LINE, (gt - tm + 0.1) / 0.25)


def s_offre(c, lt, gt):
    """Gros plan : la clé d'un appartement au soleil… si tu te tais."""
    z = lerp(1.0, 1.12, ease(lt / 3))

    def fond(c):
        bureau(c, gt)

    def main(c):
        PS.perso(c, 720, 2700, 1700, 'maire', 'fier', t=gt, look=-0.5, ombre=False, bob=False)
        x, y = 300, 1180 + math.sin(gt * 2) * 8
        shape(c, rrect(x - 10, y - 240, 22, 190, 8), '#E0B84A', 5)  # clé
        c.drawCircle(x + 1, y - 270, 50, P('#E0B84A')); c.drawCircle(x + 1, y - 270, 50, P(LINE, 'stroke', 5)); c.drawCircle(x + 1, y - 270, 18, P('#F2D58A'))
        c.drawCircle(x, y, 70, P('#F0C7A8')); c.drawCircle(x, y, 70, P(LINE, 'stroke', 6))
        c.drawPath(rrect(x - 90, y + 40, 180, 300, 40), P('#2E3550')); c.drawPath(rrect(x - 90, y + 40, 180, 300, 40), P(LINE, 'stroke', 6))
        etiquette(c, 'ÉTAGE 200', x + 40, y - 400, 48, JAUNE, LINE, rot=-5)
    plan(c, [(0.5, fond, dict(contour=2, flou=4)), (1.0, main, KW_PERSO)], 0, 0, z)
    ts = wt('SI', 55)
    if gt > ts - 0.1:
        D.bubble(c, 90, 170, 820, 200, (520, 560), (gt - ts + 0.1) / 0.2)
        text(c, '« …SI TU TE TAIS. »', SAFE_CX, 300, 72, LINE)


def s_choix(c, lt, gt):
    scene_nino(c, lt, gt, camx=-20, camy=-80, zoom=1.0, ligne=1395, emo='decide', look=0.0, nino=True)
    sh = skia.Paint(); sh.setColor(skia.Color(20, 14, 30, 90)); c.drawRect(skia.Rect.MakeWH(W, H), sh)
    td = wt('DIS', 56.5)
    pulse = lambda ph: 1 + 0.03 * math.sin(gt * 6 + ph)
    for (t0, y, colr, txt, ph) in ((td - 0.1, 600, ROUGE, 'JE DIS TOUT', 0), (wt('SAUVE', 57) - 0.1, 890, '#3FB950', 'JE LA SAUVE', 2)):
        if gt > t0:
            sc = back_out((gt - t0) / 0.22) * pulse(ph)
            c.save(); c.translate(SAFE_CX, y); c.scale(sc, sc)
            shape(c, rrect(-360, -120, 720, 220, 56), colr, 10)
            text(c, txt, 0, 50, 120, '#FFFFFF', LINE, 14)
            c.restore()
    tr = wt('RÉPONDS', 58)
    if gt > tr - 0.1:
        text(c, 'RÉPONDS EN COMMENTAIRE', SAFE_CX, 1100, 60, JAUNE, LINE, 10, scale=back_out((gt - tr + 0.1) / 0.25))


def _c(word, after=0, nth=1, d=0.06):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_ville, 'left', False),
    (_c('ET', 3.5), s_monte, 'down', True),
    (_c('DEPUIS', 6.4), s_soleil, 'up', True),
    (_c('ALORS', 8.8), s_noir, 'down', True),
    (_c('ET', 12.2), s_couleurs, 'left', True),
    (_c('EN', 16.3), s_mamies, 'left', True),
    (_c('PLUS', 18.5), s_riches, 'up', True),
    (_c('LES', 21), s_demenage, 'left', True),
    (_c('MAIS', 23.1), s_gris, 'left', True),
    (_c('MOI', 25), s_nino, 'up', True),
    (_c('ET', 29), s_rose, 'left', True),
    (_c('POUR', 32.7), s_argent, 'left', True),
    (_c('LES', 35.5), s_interdit, 'up', True),
    (_c('ALORS', 39), s_grimpe, 'up', True),
    (_c('ET', 42.2), s_miroirs, 'up', True),
    (_c('LÀ-HAUT', 46), s_panneaux, 'left', True),
    (_c('MAIS', 47.8), s_vole, 'left', True),
    (_c('LE', 49.3), s_schema, 'up', True),
    (_c('CE', 51.7), s_maire, 'left', True),
    (_c('UN', 53.6), s_offre, 'left', True),
    (_c('JE', 56.7), s_choix, 'down', True),
]


class Final(S.Episode):
    def captions(self, c, t):
        for a, b in self.no_cap:
            if a <= t < b:
                return
        for s0, e, ch in self.chunks:
            if s0 <= t < e:
                f = 96
                words = [w['t'] for w in ch]
                ws = [D.measure(x, f) for x in words]
                total = sum(ws) + 26 * (len(ws) - 1)
                sc = min(1.0, SAFE_W / total)
                pop = lerp(0.82, 1.0, back_out((t - s0) / 0.12))
                c.save(); c.translate(SAFE_CX, self.cap_y); c.scale(sc * pop, sc * pop)
                x = -total / 2
                for wd, ww, w in zip(words, ws, ch):
                    colr = ST['key'] if wd in self.key_y else (ROUGE if wd in self.key_r else '#FFFFFF')
                    text(c, wd, x, 0, f, colr, LINE, 20, align='left', alpha=255 if t >= w['s'] - 0.03 else 150)
                    x += ww + 26
                c.restore()
                return


def build():
    ep = Final(HERE, V, PLAN, END, name='miroirs_p1', cap_y=1280,
               key_y={'SOLEIL', 'COULEURS', 'RICHE', 'HAUT', 'NINO', 'GRAND-MÈRE', 'SOMMET', 'MIROIRS', 'RICHES', 'SOLAIRES', 'APPARTEMENT'},
               key_r={"L'OMBRE", 'NOIR', 'GRIS', 'INTERDIT', 'VOLENT', 'TAIS', 'FAIBLIT', 'FAIBLI', '81E'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.05), (cu[20], END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts
    ev = [(0.0, L['wind'](3.6), 0.35), (wt('MONTE', 4) - 0.05, 'powerdown', 0.5), (cu[2], 'hum', 0.3), (cu[3] + 0.3, 'rise', 0.4),
          (wt('CHEVEUX', 13), 'blink', 0.35), (wt('YEUX', 14), 'blink', 0.35), (wt('TOUT', 15.5), 'powerdown', 0.5),
          (cu[6] + 0.1, 'sparkle', 0.5), (wt('GRIS', 24) - 0.05, 'impact', 0.4), (cu[9], L['wind'](3.6), 0.3),
          (wt('81E', 29) - 0.1, 'heartbeat', 0.5), (cu[11] + 0.2, 'ding', 0.3), (wt('INTERDIT', 37) - 0.05, 'impact', 0.6),
          (cu[13], 'rise', 0.5), (wt('CENTAINES', 43) - 0.1, 'sparkle', 0.8), (wt('CENTAINES', 43), 'impact', 0.5),
          (cu[16] + 0.1, 'heartbeat', 0.5), (wt('VOLENT', 50) - 0.05, 'impact', 0.7), (cu[18], L['thud'](), 0.5),
          (wt('SI', 55) - 0.1, 'ding', 0.3), (wt('DIS', 56.5) - 0.1, 'pop', 0.6), (wt('SAUVE', 57) - 0.1, 'pop', 0.6), (wt('RÉPONDS', 58), 'ting', 0.5)]
    return ev


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        n = len(PLAN)
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < n else END - 0.8 for i in range(n)]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        ep.apercu(ts)
        from PIL import Image
        cols, rows = 7, (len(ts) + 6) // 7
        s = Image.new('RGB', (cols * 240, rows * 427), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((240, 427)), ((i % cols) * 240, (i // cols) * 427))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
