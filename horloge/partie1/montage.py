"""LA VILLE-HORLOGE — Partie 1. Coupes franches, plongées, contre-plongées, travellings.
python3 montage.py apercu [t...] | rendu
"""
import importlib.util, math, os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
ROOT = os.path.dirname(SERIE)
sys.path.insert(0, SERIE)
_argv = sys.argv
sys.argv = sys.argv[:1]
_spec = importlib.util.spec_from_file_location('mir1', os.path.join(ROOT, 'miroirs', 'partie1', 'montage.py'))
P1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P1)
sys.argv = _argv
import numpy as np
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST
import persos as PS
import couches as K
from couches import calque, halo, vgrad
import monde as M
from monde import R1, R2, pol, ang_q, projette, matrice_vue, ville, engrenage

titre, etiquette, plan, eteindre = P1.titre, P1.etiquette, P1.plan, P1.eteindre
JAUNE, ROUGE, SAFE_CX = P1.JAUNE, P1.ROUGE, P1.SAFE_CX
KW_PERSO = P1.KW_PERSO
CIEL = ['#5FB2EE', '#D9F1FB']
COUCHANT = ['#3A3F78', '#E8807A', '#FFC98A']


def _fix(words):
    n = 0
    for w in words:
        if w['t'] == "L'HORLOGE":
            n += 1
            if 48.5 < w['s'] < 49.5:
                w['t'] = "L'HORLOGER"


V = S.Voix(HERE, fix={'DESCENDU': 'DESCENDUE', 'AUX': 'AU'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 1.4, 2)


# ------------------------------------------------------------------ décors de profil (au niveau des ponts)
def bord_lointain(c, y, gt, coul='#E8C8A0', nums=(5, 6, 7), dx=0.0, lum=False):
    """L'autre rive du gouffre : falaise, maisons serrées, grands numéros sur pancartes."""
    rnd = random.Random(11)
    shape(c, rrect(-3000, y, 7000, 2000, 0), '#8C7A66', 5)
    x = -3000
    while x < 4000:
        w = rnd.uniform(70, 130); h = rnd.uniform(90, 200)
        coulm = rnd.choice(M.COUL_Q)
        shape(c, poly([(x + w, y), (x + w + 26, y - 14), (x + w + 26, y - h - 14), (x + w, y - h)]), K.teinte(coulm, -0.25), 4)
        shape(c, rrect(x, y - h, w, h, 4), coulm, 4)
        shape(c, poly([(x - 8, y - h), (x + w + 8, y - h), (x + w + 30, y - h - 14), (x + w / 2 + 14, y - h - 62), (x + w / 2, y - h - 50)]), rnd.choice(M.TOITS), 4)
        for k in range(int(h // 50)):
            c.drawRect(skia.Rect.MakeXYWH(x + w * 0.3, y - h + 20 + k * 50, w * 0.4, 24), P('#FFE7A0' if lum and rnd.random() < 0.6 else '#5A6A8A'))
        x += w + rnd.uniform(4, 20)
    for k, n in enumerate(nums):
        px = -700 + k * 900
        c.drawLine(px, y, px, y - 330, P(LINE, 'stroke', 10))
        c.drawPath(rrect(px - 80, y - 480, 160, 160, 34), P('#FFFFFF')); c.drawPath(rrect(px - 80, y - 480, 160, 160, 34), P(LINE, 'stroke', 7))
        text(c, str(n), px, y - 360, 120, LINE)


def vide(c, y0, gt):
    """Le gouffre vu de profil : dégradé vers le noir, brume."""
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, y0 + 1600)], [K.col('#3A4470'), K.col('#141B3A'), K.col('#05060F')], [0, 0.4, 1]))
    c.drawRect(skia.Rect.MakeLTRB(-3000, y0, 4000, y0 + 3000), p)
    rnd = random.Random(5)
    for k in range(18):
        x = rnd.uniform(-2000, 3000) + gt * rnd.uniform(10, 30)
        yy = y0 + rnd.uniform(100, 900)
        c.drawPath(oval(x, yy, rnd.uniform(200, 420), rnd.uniform(30, 60)), P('#B8C4E8', a=30))


def pont_profil(c, x0, x1, y, epais=60, coul='#3A4470'):
    """Une aiguille-pont vue de profil."""
    shape(c, rrect(x0, y, x1 - x0, epais, 10), coul, 6)
    for x in range(int(x0) + 40, int(x1), 120):  # rambarde
        c.drawLine(x, y, x, y - 80, P(LINE, 'stroke', 6))
    c.drawLine(x0, y - 80, x1, y - 80, P(LINE, 'stroke', 7))
    for x in range(int(x0) + 60, int(x1), 240):  # rivets
        c.drawCircle(x, y + epais / 2, 7, P(K.teinte(coul, 0.3)))


def ciel(c, cols=CIEL, soleil=None):
    vgrad(c, skia.Rect.MakeLTRB(-3000, -3000, 4000, 3000), cols)
    if soleil:
        halo(c, soleil[0], soleil[1], 600, '#FFE7A0', 200); c.drawCircle(soleil[0], soleil[1], 110, P('#FFE7A0'))


def horloge_txt(c, s, y=300, size=96, coul='#FFFFFF'):
    w = D.measure(s, size) + 70
    c.drawPath(rrect(SAFE_CX - w / 2, y - size * 0.95, w, size * 1.35, 24), P('#1A1E34', a=230))
    c.drawPath(rrect(SAFE_CX - w / 2, y - size * 0.95, w, size * 1.35, 24), P(LINE, 'stroke', 6))
    text(c, s, SAFE_CX, y + size * 0.18, size, coul)


def perso_sur(c, m, qui, x, y, h, emo='fier', t=0.0, look=0.0, mains=None, back=False):
    sx, sy, k = projette(m, x, y)
    PS.perso(c, sx, sy, h * k, qui, emo, mains=None if mains is None else [(sx + a * k, sy + b * k) for a, b in mains], t=t, look=look, back=back, ombre=False, bob=False)


# ------------------------------------------------------------------ plans
def s_ouverture(c, lt, gt):
    u = lt / 3.06
    m = matrice_vue(0, 0, lerp(0.62, 0.36, ease(u)), lerp(-25, 5, u), lerp(0.35, 0.0, u))
    ville(c, m, 13.0 + lt * 0.9, gt, sec=gt * 120, cle='vue')
    titre(c, 'ON VIT DANS', 250, 100)
    titre(c, 'UNE HORLOGE', 370, 130, JAUNE)


def s_chiffres(c, lt, gt):
    u = lt / 1.52
    m = matrice_vue(0, 250, 0.42, lerp(-30, -8, u), 0.85, 540, 1050)
    pop = lambda n: back_out(clamp((lt - (n - 1) * 0.08) / 0.25))
    ville(c, m, 13.7, gt, sec=gt * 120, cle='oblique', pop=pop, taille_num=1.4)


def s_gouffre(c, lt, gt):
    u = lt / 1.98
    z = lerp(0.9, 2.4, ease(u))
    for k, (p, a) in enumerate(((0.4, 0), (0.7, 1), (1.0, 2))):
        c.save(); c.translate(540, 960); c.scale(z ** p, z ** p); c.rotate(gt * (4 + k * 3))
        if k == 0:
            M.gouffre(c, gt)
        else:
            rnd = random.Random(k)
            for j in range(14):
                x, y = pol(rnd.uniform(0, 360), rnd.uniform(100, 700))
                c.drawPath(oval(x, y, rnd.uniform(120, 260), rnd.uniform(40, 90)), P('#B8C4E8', a=40 + k * 10))
        c.restore()
    # caillou qui tombe
    s = lerp(1.0, 0.05, ease(lt / 1.6))
    c.save(); c.translate(560, 900 + lt * 60); c.scale(s, s)
    shape(c, poly([(-40, -20), (10, -45), (45, -5), (20, 35), (-30, 30)]), '#8C7A66', 5)
    c.restore()
    titre(c, 'UN GOUFFRE', 300, 130, '#FFFFFF')


def s_ponts(c, lt, gt):
    """Travelling rasant le long de la grande aiguille, des passants marchent dessus."""
    u = lt / 2.88
    am = 200.0
    ax, ay = pol(am, 1)
    cx, cy = ax * lerp(500, 250, u), ay * lerp(500, 250, u)
    m = matrice_vue(cx, cy, 0.95, -am + 180, 1.0, 540, 1350)

    def gens(c, m):
        for k, (qui, d) in enumerate((('facteur', 380), ('mamie2', 560), ('voisin', 720), ('ado', 300))):
            dd = d - (lt * 40 if k % 2 else -lt * 40)
            x, y = ax * dd + (12 if k % 2 else -12) * math.cos(math.radians(am)), ay * dd
            perso_sur(c, m, qui, x, y, 120, 'fier', gt + k, look=0.3, back=k % 2 == 0)
    ville(c, m, (am / 30.0) + 0.0001 + 0.5 * 0, gt, sec=None, cle='rase_pont', gens=(0, 0), nums=False, persos=gens)
    etiquette(c, 'LES AIGUILLES = DES PONTS', SAFE_CX, 280, 60, JAUNE, LINE, clamp(lt / 0.3))


def s_tournent(c, lt, gt):
    """Contre-plongée : depuis le bord du gouffre, l'aiguille géante balaie le ciel au-dessus de nous."""
    ciel(c, ['#6FBCEB', '#EAF6FC'], soleil=(820, 380))
    a = lerp(8, 62, lt / 0.84)
    c.save(); c.translate(-500, 2500); c.rotate(a)
    shape(c, rrect(-170, -4200, 340, 4200, 40), '#2E3550', 8)
    for y in range(-4100, -100, 220):  # poutres vues de dessous
        c.drawLine(-170, y, 170, y + 120, P('#4A5480', 'stroke', 10)); c.drawLine(170, y, -170, y + 120, P('#4A5480', 'stroke', 10))
    for k in range(6):  # silhouettes de passants sur le bord
        y = -900 - k * 520
        c.drawCircle(-200, y, 22, P(LINE)); c.drawRect(skia.Rect.MakeLTRB(-220, y + 18, -180, y + 90), P(LINE))
    c.restore()
    shape(c, poly([(-100, 1500), (1180, 1350), (1180, 2100), (-100, 2100)]), '#7A6A5A', 7)  # bord du gouffre au premier plan
    shape(c, poly([(-100, 1640), (1180, 1500), (1180, 2100), (-100, 2100)]), '#5A4A3E', 0)
    titre(c, 'ET ELLES TOURNENT', 330, 100, '#FFFFFF')


def s_facteur(c, lt, gt):
    """Profil : le facteur court sur la trotteuse, travelling rapide."""
    cam = lt * 900
    sky = lambda c: ciel(c)
    plan(c, [(0.05, sky, None), (0.3, lambda c: bord_lointain(c, 1180, gt, nums=(8, 9, 10)), dict(contour=2, voile=('#D9F1FB', 0.35))),
             (0.6, lambda c: vide(c, 1250, gt), None)], cam, 0, 1.0)

    def scene(c):
        pont_profil(c, -2000, 5000, 1300, 40, '#C2453A')
        x = 540 + cam
        jambes = math.sin(gt * 18) * 70
        PS.perso(c, x, 1300, 520, 'facteur', 'choc', mains=[(x - 140, 1010 + jambes * 0.5), (x + 170, 990 - jambes * 0.5)], t=gt, look=0.8, bob=False)
        for k in range(5):  # lettres qui s'envolent
            lx = x - 150 - k * 140 - (gt * 300 % 140)
            ly = 980 - math.sin(gt * 6 + k) * 60 - k * 30
            c.save(); c.translate(lx, ly); c.rotate(math.sin(gt * 5 + k) * 30)
            shape(c, rrect(-34, -22, 68, 44, 4), '#FFFFFF', 4); c.drawLine(-34, -22, 0, 4, P(LINE, 'stroke', 3)); c.drawLine(34, -22, 0, 4, P(LINE, 'stroke', 3))
            c.restore()
    plan(c, [(1.0, scene, KW_PERSO)], cam, 0, 1.0)
    for k in range(6):  # traits de vitesse
        y = 700 + k * 110
        c.drawLine(0, y, 260 - k * 20, y, P('#FFFFFF', 'stroke', 6, a=120))


def s_skate(c, lt, gt):
    cam = lt * 600
    sky = lambda c: ciel(c, soleil=(900, 260))
    plan(c, [(0.05, sky, None), (0.3, lambda c: bord_lointain(c, 1150, gt, nums=(2, 3, 4)), dict(contour=2, voile=('#D9F1FB', 0.35))),
             (0.6, lambda c: vide(c, 1250, gt), None)], cam, 0, 1.0)

    def scene(c):
        pont_profil(c, -2000, 5000, 1300, 70, '#3A4470')
        x = 540 + cam
        saut = max(0.0, math.sin((lt - 0.6) * 2.6)) * 260 if lt > 0.6 else 0
        y = 1300 - saut
        c.save(); c.translate(x, y - 14); c.rotate(-saut * 0.05)
        shape(c, rrect(-130, -14, 260, 24, 12), '#E8553E', 5)
        for s in (-1, 1):
            c.drawCircle(s * 85, 18, 18, P('#F2C14E')); c.drawCircle(s * 85, 18, 18, P(LINE, 'stroke', 4))
        c.restore()
        PS.perso(c, x, y - 30, 560, 'ado', 'fier', mains=[(x - 240, y - 460), (x + 230, y - 420)], t=gt, look=0.6, bob=False)
    plan(c, [(1.0, scene, KW_PERSO)], cam, 0, 1.0)
    etiquette(c, 'GRANDE AIGUILLE', SAFE_CX, 280, 60, '#FFFFFF', LINE, clamp(lt / 0.3))


def s_centre(c, lt, gt):
    """Au centre, sur le moyeu : ceux qui traînent attendent la prochaine heure."""
    z = lerp(1.0, 1.12, lt / 3.8)
    sky = lambda c: ciel(c)

    def meca(c):
        engrenage(c, 540, 700, 520, 24, gt * 8, '#C9A24A', 7)
        engrenage(c, 120, 1150, 260, 14, -gt * 16, '#B8873A', 6)
        engrenage(c, 980, 1100, 300, 16, -gt * 14, '#D9B45A', 6)

    def scene(c):
        shape(c, rrect(-200, 1500, 1500, 600, 0), '#8C5A3C', 7)  # plateforme du moyeu
        shape(c, rrect(150, 1380, 440, 50, 10), '#6B3A22', 6)  # banc
        for x in (190, 550):
            c.drawRect(skia.Rect.MakeLTRB(x - 12, 1430, x + 12, 1500), P(LINE))
        PS.perso(c, 370, 1520, 620, 'grincheux', 'neutre', mains=[(300, 1250), (440, 1250)], t=gt, look=0.5, blink=True)
        shape(c, rrect(280, 1180, 190, 140, 6), '#F7EEDC', 5)  # journal
        c.drawLine(300, 1210, 450, 1210, P(LINE, 'stroke', 3)); c.drawLine(300, 1240, 420, 1240, P(LINE, 'stroke', 3))
        c.drawLine(820, 1500, 820, 1080, P(LINE, 'stroke', 10))  # panneau
        shape(c, rrect(660, 900, 330, 200, 16), '#FFFFFF', 6)
        text(c, 'PROCHAINE', 825, 970, 44, LINE)
        text(c, 'HEURE : 14h', 825, 1050, 56, ROUGE)
    plan(c, [(0.05, sky, None), (0.5, meca, dict(contour=2, voile=('#D9F1FB', 0.25), ombre=(14, 20, 10, 100))), (1.0, scene, KW_PERSO)], 0, 0, z)
    etiquette(c, 'LE CENTRE', SAFE_CX, 280, 70, JAUNE, LINE, clamp(lt / 0.3))


def s_couples(c, lt, gt):
    u = lt / 3.08
    m = matrice_vue(0, 0, lerp(0.36, 0.42, u), 0, 0.0)

    def amoureux(c, m):
        for n, qui in ((3, 'marie'), (9, 'mariee')):
            x, y = pol(ang_q(n), R1 + 230)
            sx, sy, k = projette(m, x, y)
            PS.perso(c, sx, sy, 230, qui, 'fier', mains=[(sx - 50, sy - 230), (sx + 50, sy - 240)], t=gt, look=0.0, ombre=False, bob=False)
            for j in range(3):
                hy = sy - 280 - ((gt * 80 + j * 40) % 120)
                c.save(); c.translate(sx + (j - 1) * 40, hy); c.scale(0.8, 0.8)
                c.drawCircle(-12, 0, 16, P(ROUGE)); c.drawCircle(12, 0, 16, P(ROUGE)); c.drawPath(poly([(-27, 6), (27, 6), (0, 34)]), P(ROUGE))
                c.restore()
    h = 9.25 + lt * 0.15
    ville(c, m, h, gt, cle='dessus', lum=(3, 9), persos=amoureux)
    etiquette(c, '2 FOIS PAR JOUR', SAFE_CX, 280, 70, JAUNE, LINE, clamp(lt / 0.3))


def s_mariage(c, lt, gt):
    """Le mariage à 15 h pile, sur la jonction de deux aiguilles… qui repartent."""
    z = lerp(1.0, 1.1, lt / 3.5)
    tp = wt('PLUS', 24)
    sep = ease((gt - tp + 0.4) / 0.6)
    sky = lambda c: ciel(c, soleil=(880, 300))
    plan(c, [(0.05, sky, None), (0.3, lambda c: bord_lointain(c, 1180, gt, nums=(3, 9)), dict(contour=2, voile=('#D9F1FB', 0.35))),
             (0.6, lambda c: vide(c, 1300, gt), None)], 0, 0, z)

    def scene(c):
        # pont gauche fixe, pont droit qui s'écarte en tournant
        pont_profil(c, -600, 540, 1350, 60)
        c.save(); c.translate(1800, 1350); c.rotate(-sep * 14); c.translate(-1800, -1350)
        pont_profil(c, 540, 2400, 1350, 60, '#2E3550')
        PS.perso(c, lerp(660, 700, sep), 1350, 620, 'mariee', 'choc' if sep > 0.3 else 'fier', mains=[(560, 960), (760, 1000)], t=gt, look=-0.8)
        c.restore()
        PS.perso(c, 420, 1350, 660, 'marie', 'choc' if sep > 0.3 else 'fier', mains=[(lerp(540, 600, sep), lerp(960, 900, sep)), (300, 1050)], t=gt, look=0.8)
        if sep < 0.2:
            for j in range(2):
                hy = 640 - ((gt * 90 + j * 60) % 140)
                c.drawCircle(530, hy, 20, P(ROUGE)); c.drawCircle(560, hy, 20, P(ROUGE)); c.drawPath(poly([(512, hy + 8), (578, hy + 8), (545, hy + 44)]), P(ROUGE))
    plan(c, [(1.0, scene, KW_PERSO)], 0, 0, z)
    horloge_txt(c, '15:00:00' if gt < tp - 0.2 else '15:00:01', 300, 100, JAUNE)


def rue6(c, gt):
    ciel(c, soleil=(900, 280))
    bord_lointain(c, 1500, gt, nums=(6,))
    c.drawRect(skia.Rect.MakeLTRB(-3000, 1500, 4000, 3000), P('#D9CBB4')); c.drawLine(-3000, 1500, 4000, 1500, P(LINE, 'stroke', 6))


def s_lina(c, lt, gt):
    u = lt / 1.88
    sky = lambda c: ciel(c, soleil=(900, 280))

    def maisons(c):
        rnd = random.Random(61)
        x = -400
        while x < 1600:
            w = rnd.uniform(240, 330); h = rnd.uniform(500, 800)
            cm = rnd.choice(M.COUL_Q)
            shape(c, poly([(x + w, 1480), (x + w + 40, 1460), (x + w + 40, 1480 - h - 20), (x + w, 1480 - h)]), K.teinte(cm, -0.25), 6)
            shape(c, rrect(x, 1480 - h, w, h, 6), cm, 6)
            shape(c, poly([(x - 14, 1480 - h), (x + w + 14, 1480 - h), (x + w / 2, 1480 - h - 120)]), rnd.choice(M.TOITS), 6)
            for k in range(int(h // 170)):
                shape(c, rrect(x + w * 0.25, 1480 - h + 40 + k * 170, w * 0.5, 100, 6), '#BFE3F2', 4)
            x += w + 70
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1480, 4000, 3000), P('#D9CBB4')); c.drawLine(-3000, 1480, 4000, 1480, P(LINE, 'stroke', 6))
        c.drawLine(880, 1480, 880, 900, P(LINE, 'stroke', 12))
        c.drawPath(rrect(760, 680, 240, 240, 50), P('#FFFFFF')); c.drawPath(rrect(760, 680, 240, 240, 50), P(LINE, 'stroke', 8))
        text(c, '6', 880, 870, 200, LINE)

    def lina(c):
        PS.perso(c, 420, 1560, 900, 'lina', 'fier', mains=[(300, 1180), (620, 880)], t=gt, look=0.5)
    plan(c, [(0.05, sky, None), (0.7, maisons, dict(contour=2, ombre=(16, 22, 10, 100))), (1.0, lina, KW_PERSO)], lerp(-40, 40, u), 0, lerp(1.08, 1.0, ease(u)))
    tl = wt('LINA', 25)
    if gt > tl - 0.1:
        etiquette(c, 'LINA, QUARTIER 6', SAFE_CX, 280, 70, JAUNE, LINE, (gt - tl + 0.1) / 0.25, rot=-3)


def s_papa12(c, lt, gt):
    """Travelling aérien : du quartier 6 au-dessus du gouffre jusqu'au 12, où vit papa."""
    u = ease(lt / 3.56)
    x6, y6 = pol(180, R1 + 260)
    x12, y12 = pol(0, R1 + 260)
    m = matrice_vue(lerp(x6, x12, u), lerp(y6, y12, u), 0.75, 0, 0.45, 540, 1000)

    def gens(c, m):
        perso_sur(c, m, 'lina', x6, y6, 160, 'fier', gt, look=0.0, mains=[(-40, -170), (40, -170)])
        perso_sur(c, m, 'papa', x12, y12, 180, 'fier', gt, look=0.0, mains=[(-50, -190), (50, -190)])
    ville(c, m, 15.0, gt, cle='papa12', lum=(6, 12), persos=gens)
    tp = wt('DOUZE', 28)
    if gt > tp - 0.1:
        etiquette(c, 'PAPA, QUARTIER 12', SAFE_CX, 280, 70, '#FFFFFF', LINE, (gt - tp + 0.1) / 0.25, rot=3)


def s_18h(c, lt, gt):
    """Le système : à 18 h, les deux aiguilles forment une ligne droite, le 6 et le 12 sont reliés."""
    td = wt('DROITE', 34)
    h = lerp(17.55, 18.0, ease(clamp((gt - (td - 3.5)) / 3.5)))
    m = matrice_vue(0, 0, 0.36, 0, 0.0)
    ville(c, m, h, gt, sec=(gt * 60) % 360, cle='dessus18', lum=(6, 12) if gt > td - 0.05 else ())
    hh, mm = int(h), int(round((h % 1) * 60)) % 60
    horloge_txt(c, f'{hh}:{mm:02d}', 300, 110, JAUNE if gt > td - 0.05 else '#FFFFFF')
    if gt > td - 0.05:
        p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
        k = 0.5 + 0.5 * math.sin(gt * 8)
        p.setColor(K.col('#FFE7A0', int(120 + 80 * k)))
        c.drawRect(skia.Rect.MakeLTRB(540 - 40, 960 - 360, 540 + 40, 960 + 360), p)
        etiquette(c, 'LIGNE DROITE !', SAFE_CX, 1110, 64, JAUNE, LINE, (gt - td + 0.05) / 0.25)


def s_course(c, lt, gt):
    """Plan rasant au coucher du soleil : Lina court sur l'aiguille vers le centre, papa arrive de l'autre côté."""
    u = lt / 4.18
    x6 = pol(180, 1)
    d = lerp(780, 380, u)
    m = matrice_vue(0, d + 150, 1.1, 180, 1.0, 540, 1250)

    def gens(c, m):
        perso_sur(c, m, 'papa', 0, -lerp(700, 300, u), 150, 'fier', gt, look=0.0)
        perso_sur(c, m, 'lina', 0, d, 150, 'fier', gt, back=True)
    vgrad(c, skia.Rect.MakeLTRB(0, 0, W, H), COUCHANT)
    halo(c, 540, 560, 700, '#FFC98A', 200)
    ville(c, m, 18.0, gt, cle='course', lum=(6, 12), gens=(0, 0), nums=False, persos=gens, fond=False)
    p = skia.Paint(); p.setBlendMode(skia.BlendMode.kSoftLight); p.setColor(skia.Color(255, 140, 80, 110)); c.drawRect(skia.Rect.MakeWH(W, H), p)
    horloge_txt(c, '18:00', 300, 110, JAUNE)


def s_minute(c, lt, gt):
    """Profil : la minute ensemble au milieu de l'aiguille, croissant, compte à rebours."""
    z = lerp(1.0, 1.12, lt / 3.46)
    sky = lambda c: (vgrad(c, skia.Rect.MakeLTRB(-3000, -3000, 4000, 3000), COUCHANT), halo(c, 860, 700, 600, '#FFC98A', 220), c.drawCircle(860, 760, 120, P('#FFC98A')))
    plan(c, [(0.05, sky, None), (0.3, lambda c: bord_lointain(c, 1200, gt, nums=(12,), lum=True), dict(contour=2, voile=('#E8807A', 0.3))),
             (0.6, lambda c: vide(c, 1300, gt), None)], 0, 0, z)
    tc = wt('CROISSANT', 41)
    donne = ease((gt - tc + 0.3) / 0.5)

    def scene(c):
        pont_profil(c, -1000, 2200, 1360, 70)
        PS.perso(c, 330, 1360, 680, 'lina', 'fier', mains=[(lerp(420, 520, donne), lerp(1060, 1010, donne)), (230, 1120)], t=gt, look=0.8)
        PS.perso(c, 760, 1360, 820, 'papa', 'fier', mains=[(lerp(620, 560, donne), lerp(1000, 1000, donne)), (860, 1110)], t=gt, look=-0.8)
        cx = lerp(620, 540, donne)
        shape(c, poly([(cx - 60, 1000), (cx - 20, 960), (cx + 20, 950), (cx + 60, 970), (cx + 70, 1010), (cx, 1030)]), '#E0A243', 5)
    plan(c, [(1.0, scene, KW_PERSO)], 0, 0, z)
    sec = max(0, 59 - int(lt * 17))
    horloge_txt(c, f'0:{sec:02d}', 300, 110, ROUGE if sec < 10 else '#FFFFFF')


def s_repart(c, lt, gt):
    """Plongée : l'aiguille repart, la ligne droite se casse, Lina et papa s'éloignent."""
    h = 18.0 + ease(lt / 1.0) * 0.06
    m = matrice_vue(0, 0, 0.95, 0, 0.0)

    def gens(c, m):
        ah, am = M.heure_angles(h)
        x, y = pol(ah, 320); perso_sur(c, m, 'lina', x, y, 120, 'triste', gt)
        x, y = pol(am, 320); perso_sur(c, m, 'papa', x, y, 130, 'triste', gt)
    ville(c, m, h, gt, cle='repart', gens=(0, 0), nums=False, persos=gens)


def s_ralentit(c, lt, gt):
    """Dans la salle des machines : tout ralentit, le balancier traîne, la trotteuse hoquette."""
    lent = lerp(1.0, 0.15, ease(lt / 4.2))
    tt = gt * lent
    z = lerp(1.0, 1.15, lt / 4.2)
    plan(c, [(0.5, lambda c: M.salle_fond(c, tt), dict(contour=2)),
             (0.8, lambda c: M.salle_milieu(c, tt, 1.0), dict(contour=2, ombre=(18, 26, 14, 140), anim=True)),
             (1.1, lambda c: M.salle_avant(c, tt, 1.0), dict(contour=2, ombre=(18, 26, 14, 120), anim=True))], lerp(-40, 40, lt / 4.2), 0, z)
    sec = int(gt * lent * 1.5) % 60
    horloge_txt(c, f'18:00:{sec:02d}', 300, 100, '#FFFFFF')
    tr = wt('RALENTIT', 47.5)
    if gt > tr - 0.1:
        titre(c, "L'HORLOGE RALENTIT", 1100, 90, ROUGE, tr, gt)


def s_horloger(c, lt, gt):
    """L'horloger dans son atelier : ce soir, elle s'arrête."""
    z = lerp(1.05, 1.2, ease(lt / 3.4))

    def atelier(c):
        vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), ['#E9D9B6', '#C9A06A'])
        for k in range(5):  # horloges au mur
            x, y = 140 + k * 210, 380 + (k % 2) * 160
            c.drawCircle(x, y, 80, P('#F7EEDC')); c.drawCircle(x, y, 80, P(LINE, 'stroke', 6))
            c.drawLine(x, y, x + math.sin(gt + k) * 50, y - math.cos(gt + k) * 50, P(LINE, 'stroke', 5)); c.drawLine(x, y, x + 30, y + 20, P(LINE, 'stroke', 6))
        c.drawRect(skia.Rect.MakeLTRB(-300, 1500, W + 300, H + 300), P('#8C5A3C'))
        engrenage(c, 820, 1380, 140, 12, gt * 3, '#C9A24A', 5)

    def horloger(c):
        info = PS.perso(c, 460, 2200, 1500, 'horloger', 'triste', t=gt, look=0.3, ombre=False, bob=False)
        x, hcy, r = info['head']
        c.drawCircle(x + r * 0.32, hcy, r * 0.32, P('#BFE6F7', a=170)); c.drawCircle(x + r * 0.32, hcy, r * 0.32, P(LINE, 'stroke', 8))
    plan(c, [(0.6, atelier, dict(contour=2)), (1.0, horloger, KW_PERSO)], 0, 0, z)
    ts = wt('SOIR', 50)
    if gt > ts - 0.1:
        D.bubble(c, 90, 170, 820, 200, (500, 560), (gt - ts + 0.1) / 0.2)
        text(c, '« CE SOIR, ELLE S\'ARRÊTE. »', SAFE_CX, 300, 62, LINE)


def s_mauvais(c, lt, gt):
    """Plongée : aiguilles figées à la mauvaise heure, le 6 et le 12 séparés par le gouffre."""
    u = lt / 2.64
    m = matrice_vue(0, 0, lerp(0.55, 0.4, ease(u)), 0, 0.35)

    def gens(c, m):
        x, y = pol(180, R1 + 60); perso_sur(c, m, 'lina', x, y, 160, 'triste', gt)
        x, y = pol(0, R1 + 60); perso_sur(c, m, 'papa', x, y, 170, 'triste', gt)
    ville(c, m, 14.25, 0, cle='mauvais', lum=(6, 12), persos=gens)
    p = skia.Paint(); p.setColor(skia.Color(10, 12, 30, 90)); c.drawRect(skia.Rect.MakeWH(W, H), p)
    tj = wt('JAMAIS', 54)
    if gt > tj - 0.1:
        titre(c, 'PLUS JAMAIS', 300, 130, ROUGE, tj, gt)


def s_descend(c, lt, gt):
    """Plongée dans le puits du mécanisme : murs de pierre, lampes, engrenages dans les parois ; Lina descend l'échelle."""
    u = lt / 2.28
    off = lt * 520

    def puits(c):
        M.mur_pierre(c, -300, -800, W + 300, H + 1600, '#5A4A3C')
        g = skia.Paint(); g.setShader(skia.GradientShader.MakeLinear([(0, -800), (0, H + 1600)], [K.col('#000000', 0), K.col('#000000', 220)]))
        c.drawRect(skia.Rect.MakeLTRB(-300, -800, W + 300, H + 1600), g)
        for k in range(6):  # engrenages encastrés dans les parois
            y = -600 + k * 520
            x = -60 if k % 2 == 0 else W + 60
            engrenage(c, x, y, 260, 16, gt * 14 * (1 if k % 2 else -1), ['#C9A24A', '#B8873A', '#8C6A2A'][k % 3], 6)
        for k in range(5):  # lampes murales
            y = -400 + k * 560
            M.lampe(c, 200 if k % 2 else 880, y, gt, fil=60)
        M.tuyau(c, [(950, -800), (950, H + 1600)], '#6A7A8A', 30)

    plan(c, [(0.6, puits, dict(contour=2)),], 0, off * 0.6 - 200, 1.0)
    c.drawLine(470, -100, 470, 2100, P(LINE, 'stroke', 22)); c.drawLine(610, -100, 610, 2100, P(LINE, 'stroke', 22))
    c.drawLine(470, -100, 470, 2100, P('#8C5A3C', 'stroke', 14)); c.drawLine(610, -100, 610, 2100, P('#8C5A3C', 'stroke', 14))
    for y in range(-100 - int(off) % 120 + 120, 2100, 120):
        c.drawLine(470, y, 610, y, P(LINE, 'stroke', 16)); c.drawLine(470, y, 610, y, P('#A87A4A', 'stroke', 10))
    calque(c, lambda c: PS.perso(c, 540, 1500, 620, 'lina', 'decide', mains=[(470, 1000 + math.sin(gt * 6) * 40), (610, 1000 - math.sin(gt * 6) * 40)], t=gt, back=True, ombre=False, bob=False), **{k: v for k, v in KW_PERSO.items() if k != 'anim'})
    halo(c, 540, 300, 500, '#FFD27A', 80)


def levier_scene(c, gt, tire=0.0, main=True):
    M.salle_fond(c, gt * 0.3)
    M.salle_milieu(c, gt * 0.3)
    M.passerelle(c, -200, W + 200, 1580)
    M.lampe(c, 540, 330, gt, fil=330)
    M.tuyau(c, [(300, 1580), (300, 1250), (160, 1250), (160, -100)], '#8C6A4A', 28)
    for k, x in enumerate((820, 940)):  # manomètres
        c.drawCircle(x, 1000, 60, P('#F7EEDC')); c.drawCircle(x, 1000, 60, P(LINE, 'stroke', 7))
        a = math.radians(-120 + 60 * k + math.sin(gt * 3 + k) * 20)
        c.drawLine(x, 1000, x + math.sin(a) * 45, 1000 - math.cos(a) * 45, P(ROUGE, 'stroke', 6))
    shape(c, rrect(300, 900, 480, 640, 30), '#5A4A3A', 7)  # boîtier
    for j in range(4):
        c.drawCircle(330 + j * 140 if j < 2 else 330 + (j - 2) * 420, 930 if j < 2 else 1510, 12, P('#3A2E24'))
    shape(c, rrect(380, 1380, 320, 60, 14), '#3A2E24', 5)
    c.save(); c.translate(540, 1410); c.rotate(lerp(-35, 35, tire))
    shape(c, rrect(-24, -460, 48, 460, 20), '#B8BEC8', 6)
    c.drawCircle(0, -470, 70, P('#E8553E')); c.drawCircle(0, -470, 70, P(LINE, 'stroke', 7)); c.drawCircle(-20, -490, 18, P('#FFFFFF', a=180))
    m = c.getTotalMatrix()
    c.restore()
    if main:
        inv = skia.Matrix(); c.getTotalMatrix().invert(inv)
        kp = m.mapXY(0, -470); kp = inv.mapXY(kp.x(), kp.y())
        kx, ky = kp.x(), kp.y()
        c.drawLine(kx, ky + 40, kx - 260, 2200, P(LINE, 'stroke', 150)); c.drawLine(kx, ky + 40, kx - 260, 2200, P('#4FA3D9', 'stroke', 136))
        c.drawCircle(kx, ky + 30, 74, P('#F1D0B4')); c.drawCircle(kx, ky + 30, 74, P(LINE, 'stroke', 7))
        for j in range(3):
            c.drawLine(kx - 40 + j * 30, ky - 10, kx - 40 + j * 30, ky + 40, P(LINE, 'stroke', 4))
    halo(c, 540, 940, 420, '#E8553E', 60)
    shape(c, rrect(330, 1460, 420, 70, 10), '#F2C14E', 5)
    text(c, 'ARRÊT', 540, 1512, 52, LINE)


def s_levier(c, lt, gt):
    z = lerp(1.25, 1.05, ease(lt / 1.7))
    plan(c, [(1.0, lambda c: levier_scene(c, gt, 0.0, main=lt > 0.6), dict(contour=2, ombre=(18, 26, 14, 140)))], 0, 0, z)
    etiquette(c, "LE LEVIER D'ARRÊT", SAFE_CX, 280, 70, ROUGE, '#FFFFFF', clamp(lt / 0.3), rot=-4)


def s_pont(c, lt, gt):
    """Si elle s'arrête à 18 h pile : le pont 6-12 reste pour toujours (vue oblique qui tourne)."""
    u = lt / 4.92
    m = matrice_vue(0, 0, lerp(0.42, 0.5, u), lerp(-20, 20, u), 0.7, 540, 1000)

    def gens(c, m):
        perso_sur(c, m, 'lina', 0, 120, 160, 'fier', gt, mains=[(30, -110), (60, -100)])
        perso_sur(c, m, 'papa', 0, -120, 180, 'fier', gt, mains=[(-30, -120), (-60, -110)])
    ville(c, m, 18.0, gt, cle='pont', lum=(6, 12), persos=gens)
    horloge_txt(c, '18:00', 300, 110, JAUNE)
    tt = wt('TOUJOURS', 63)
    if gt > tt - 0.1:
        titre(c, 'POUR TOUJOURS', 1100, 100, JAUNE, tt, gt)


def s_separes(c, lt, gt):
    """Mais tous les autres quartiers s'éteignent, un à un."""
    u = lt / 2.78
    autres = [n for n in (1, 2, 3, 4, 5, 7, 8, 9, 10, 11)]
    k = int(clamp((lt - 0.2) / 1.6) * len(autres))
    m = matrice_vue(0, 0, lerp(0.4, 0.34, u), 0, 0.25)

    def gens(c, m):
        for n, qui in ((3, 'marie'), (9, 'mariee'), (4, 'facteur'), (10, 'ado')):
            x, y = pol(ang_q(n), R1 + 120)
            perso_sur(c, m, qui, x, y, 150, 'triste', gt + n)
    ville(c, m, 18.0, 0, cle=('separes', k), lum=(6, 12), eteint=tuple(autres[:k]), persos=gens)
    tj = wt('JAMAIS', 65.5)
    if gt > tj - 0.1:
        titre(c, 'SÉPARÉS À JAMAIS', 300, 100, ROUGE, tj, gt)


def s_choix(c, lt, gt):
    plan(c, [(1.0, lambda c: levier_scene(c, gt, 0.15 * math.sin(gt * 3) * 0.3, True), dict(contour=2, ombre=(18, 26, 14, 140)))], 0, 0, 1.05)
    sh = skia.Paint(); sh.setColor(skia.Color(10, 8, 6, 110)); c.drawRect(skia.Rect.MakeWH(W, H), sh)
    pulse = lambda ph: 1 + 0.03 * math.sin(gt * 6 + ph)
    for (t0, y, colr, txt, ph) in ((wt('TIRE', 66.5) - 0.1, 620, ROUGE, 'JE TIRE LE LEVIER', 0), (wt('LAISSE', 68) - 0.1, 900, '#3FB950', "JE LAISSE L'HORLOGE", 2)):
        if gt > t0:
            sc = back_out((gt - t0) / 0.22) * pulse(ph)
            c.save(); c.translate(SAFE_CX, y); c.scale(sc, sc)
            shape(c, rrect(-380, -115, 760, 210, 56), colr, 10)
            f = 100 if D.measure(txt, 100) < 680 else 100 * 680 / D.measure(txt, 100)
            text(c, txt, 0, 36, f, '#FFFFFF', LINE, 12)
            c.restore()
    tr = wt('RÉPONDS', 69.5)
    if gt > tr - 0.1:
        text(c, 'RÉPONDS EN COMMENTAIRE', SAFE_CX, 1100, 60, JAUNE, LINE, 10, scale=back_out((gt - tr + 0.1) / 0.25))


def _c(word, after=0, nth=1, d=0.05):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_ouverture, 'left', False),
    (_c('CHAQUE', 2.8), s_chiffres, 'left', True),
    (_c('ET', 4.4), s_gouffre, 'left', True),
    (_c('POUR', 6.4), s_ponts, 'left', True),
    (_c('ET', 9.3), s_tournent, 'left', True),
    (_c('LE', 10.1), s_facteur, 'left', True),
    (_c('LES', 12.2), s_skate, 'left', True),
    (_c('ET', 14.4), s_centre, 'left', True),
    (_c('AU', 18.2), s_couples, 'left', True),
    (_c('LES', 21.3), s_mariage, 'left', True),
    (_c('MOI', 24.9), s_lina, 'left', True),
    (_c('MON', 26.8), s_papa12, 'left', True),
    (_c('LE', 30.3), s_18h, 'left', True),
    (_c('ALORS', 36), s_course, 'left', True),
    (_c('ON', 40.2), s_minute, 'left', True),
    (_c('ET', 43.7), s_repart, 'left', True),
    (_c('SAUF', 44.7), s_ralentit, 'left', True),
    (_c("L'HORLOGER", 48.9), s_horloger, 'left', True),
    (_c('SI', 52.4), s_mauvais, 'left', True),
    (_c('ALORS', 55), s_descend, 'left', True),
    (_c('ET', 57.3), s_levier, 'left', True),
    (_c('SI', 59), s_pont, 'left', True),
    (_c('MAIS', 63.9), s_separes, 'left', True),
    (_c('JE', 66.7), s_choix, 'left', True),
]


class Final(P1.Final):
    def frame(self, c, t):  # coupes franches, comme au cinéma
        self.draw_shot(c, self.shot_index(t), t, 0, 0)
        self.captions(c, t)

    def mix(self, events):
        import sfx
        base = os.path.join(self.folder, 'voix_long.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(self.folder, 'voix.wav'), '-af',
                        f'apad=whole_dur={self.end}', '-t', str(self.end), '-ar', '48000', '-ac', '1', base], check=True)
        sfx.mix(base, list(events), os.path.join(self.folder, 'mix.wav'), level=0.38)


def build():
    ep = Final(HERE, V, PLAN, END, name='horloge_p1', cap_y=1280,
               key_y={'HORLOGE', 'QUARTIER', 'AIGUILLES', 'TROTTEUSE', 'GRANDE', 'LINA', 'SIX', 'DOUZE', '18', 'MINUTE', 'CROISSANT', 'LEVIER', 'PONT'},
               key_r={'GOUFFRE', 'TOURNENT', 'COINCÉS', 'RALENTIT', "S'ARRÊTE", 'TOUJOURS', 'JAMAIS', 'SÉPARÉS', 'MAUVAIS'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.05), (cu[23], END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts
    ev = []
    tr = wt('RALENTIT', 47.5)
    t = 0.0
    while t < END - 0.5:  # tic-tac permanent, qui ralentit
        ev.append((t, L['tick'](), 0.35))
        pas = 0.5 if t < tr - 3 else lerp(0.5, 1.4, clamp((t - tr + 3) / 6))
        t += pas
    ev += [(0.0, L['wind'](3), 0.3), (cu[2], L['wind'](2), 0.5), (cu[4], 'whoosh', 0.7), (cu[5], 'whoosh', 0.5), (cu[6] + 0.6, 'whoosh', 0.5),
           (cu[6] + 1.3, L['thud'](), 0.4), (wt('PLUS', 24) - 0.1, 'boing', 0.5), (cu[10], 'pop', 0.4),
           (wt('DROITE', 34) - 0.05, 'ding', 0.6), (wt('DROITE', 34) + 0.6, 'ding', 0.4), (cu[13], L['wind'](4), 0.3),
           (wt('CROISSANT', 41), 'pop', 0.4), (cu[15], 'powerdown', 0.3), (wt("S'ARRÊTE", 50.5) - 0.05, 'impact', 0.6),
           (cu[18] + 0.1, 'heartbeat', 0.5), (cu[19], 'scrub', 0.5), (cu[20], 'impact', 0.5), (cu[21] + 0.2, 'ding', 0.4),
           (cu[22] + 0.3, 'powerdown', 0.5), (cu[23], 'heartbeat', 0.6), (wt('TIRE', 66.5) - 0.1, 'pop', 0.6), (wt('LAISSE', 68) - 0.1, 'pop', 0.6),
           (wt('RÉPONDS', 69.5), 'ting', 0.5)]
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
        cols, rows = 8, (len(ts) + 7) // 8
        s = Image.new('RGB', (cols * 200, rows * 356), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((200, 356)), ((i % cols) * 200, (i // cols) * 356))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
