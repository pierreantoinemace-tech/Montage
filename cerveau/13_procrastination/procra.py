"""« Tu procrastines ? T'es trop intelligent » — style « Tes yeux » / « projecteur » : DA sombre, perso expressif en buste, hook unique
+ action à l'image 0, plans changés dans les silences, éléments calés sur les mots, bruitages, chute drôle."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ('01_nez', '02_tache_aveugle', '03_passe', '04_porte', ''): sys.path.insert(0, os.path.join(HERE, '..', d))
import nez as N
import tache as TA
import porte as PO
from nez import (W, H, SC, OW_, OH_, PX, PY, HERO, OTHER, FONT, clamp, back, banded_sky, hill, striped_sun, plant, dots, BIG,
                 opath, rect, pop, CREAM, GOLD, sym, OUT, P, C, mix, rad, circle, ease, ease_out, qmark, brain, skia, X)
from tache import BGS, INK
from porte import label
from video import figure
from acteur import actor
import numpy as np, subprocess
from multiprocessing import Pool

WORK = os.path.join(HERE, '..', 'work', '13')
N.WORK = WORK; FPS = 30
N.KEYS = {'PROCRASTINES', 'NORMAL', 'INTELLIGENT', 'CALCUL', 'TROIS', 'HEURES', 'PANIQUE', 'VINGT', 'MINUIT', 'FLEMME', 'TÂCHE', 'MALAISE',
          'STRESS', "L'ENNUI", 'PEUR', 'CHAMBRE', 'PINGOUINS', 'COULEUR', 'MARCHE', 'PROPRE', 'EXAMEN', 'DÉFAUT', 'TALENT', 'SEMAINES',
          'NUIT', 'CAFÉ', 'PYJAMA', 'CAPACITÉS', 'PAGES', 'PERSONNE', 'COMMENT', 'TOI'}
FIX = {'RANGERS': 'RANGER', 'REGARDEZ': 'REGARDER', 'TRIEZ': 'TRIER', '20': 'VINGT', 'ÉCRIT': 'ÉCRIT'}
WORDS = []
for w in N.load_words():
    w[0] = FIX.get(w[0], w[0]); w[3] = w[0] in N.KEYS; WORDS.append(w)
N.WORDS = WORDS
X.WORDS = [(w, s, k) for w, s, e, k, b in WORDS]


def _w(word, after=0.0):
    for w in WORDS:
        if w[0] == word and w[1] >= after: return w
    raise KeyError(word)


A = {'calcul': _w('TON')[1], 'flemme': _w('BON')[1], 'propose': _w('ALORS')[1], 'propre': _w('ET', 21.5)[1], 'talent': _w('FAIRE', 26)[1],
     'nuit': _w('TOI', 31)[1], 'doute': _w('ALORS', 34)[1], 'fin': _w('PERSONNE', 40)[1]}
T3H = _w('TROIS')[1]; T20 = _w('VINGT')[1]; MINUIT = _w('MINUIT')[1]; TACHE = _w('TÂCHE')[1]; MALAISE = _w('MALAISE')[1]
STRESS = _w('STRESS')[1]; ENNUI = _w("L'ENNUI")[1]; PEUR = _w('PEUR')[1]; RANGER = _w('RANGER')[1]; PING = _w('REGARDER')[1]
TRIER = _w('TRIER')[1]; EXAMEN = _w('EXAMEN')[1]; DEFAUT = _w('DÉFAUT')[1]; TALENT = _w('TALENT')[1]; CAFE = _w('CAFÉ')[1]
PYJ = _w('PYJAMA')[1]; DOSSIER = _w('DOSSIER')[1]; HEURES2 = _w('HEURES', 39)[1]; MEME = _w('MÊME', 41)[1]
N.DUR = DUR = round(_w('TOI', 41.5)[2] + 2.0, 2)
N.CHUNKS = [c for c in N.make_chunks() if c[0] >= A['calcul'] - 0.2]
TW = 0.14


def S0(k): return A[k] - TW


def bust_y(s): return 1930 - 2.05 * s


def card(cv, x, y, lines, u, col=GOLD, rot=-3):
    if u <= 0: return
    cv.save(); cv.translate(x, y); cv.scale(u, u); cv.rotate(rot)
    wmax = max(skia.Font(FONT, s).measureText(t) for t, s in lines)
    h = sum(s * 1.1 for t, s in lines) + 60
    opath(cv, rect(-wmax / 2 - 50, -h / 2, wmax + 100, h, 40), col, 9)
    yy = -h / 2 + 30
    for t, s in lines: yy += s * 0.95; label(cv, 0, yy, t, s, INK)
    cv.restore()


def stamp(cv, x, y, txt, u, size=120, col='#E8304A', rot=-10):
    if u <= 0: return
    sc = 1.8 - 0.8 * ease_out(min(1, u)); a = int(255 * min(1, u * 2))
    f = skia.Font(FONT, size); tw = f.measureText(txt)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(sc, sc)
    cv.drawRoundRect(skia.Rect.MakeLTRB(-tw / 2 - 40, -size * 0.75, tw / 2 + 40, size * 0.45), 20, 20, P(col, a, stroke=16))
    label(cv, 0, size * 0.1, txt, size, col, a); cv.restore()


def clock(cv, x, y, r, t, hh=11.98, speed=0.0, col='#EFE6D8'):
    opath(cv, skia.Path().addCircle(x, y, r), col, 9)
    for k in range(12):
        g = k * math.pi / 6; cv.drawLine(x + math.cos(g) * r * 0.78, y + math.sin(g) * r * 0.78, x + math.cos(g) * r * 0.9, y + math.sin(g) * r * 0.9, P(INK, 255, stroke=7))
    h = hh + speed * t
    gm = (h % 1) * 2 * math.pi - math.pi / 2; gh = (h % 12) / 12 * 2 * math.pi - math.pi / 2
    cv.drawLine(x, y, x + math.cos(gm) * r * 0.75, y + math.sin(gm) * r * 0.75, P(INK, 255, stroke=9))
    cv.drawLine(x, y, x + math.cos(gh) * r * 0.5, y + math.sin(gh) * r * 0.5, P(INK, 255, stroke=13)); circle(cv, x, y, 12, '#E8304A')


def paper(cv, x, y, s, rot, a=255):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    if a < 255: cv.saveLayerAlpha(None, a)
    opath(cv, rect(-s * 0.4, -s * 0.5, s * 0.8, s, 6), '#F4EEE2', 4)
    for k in range(4): cv.drawLine(-s * 0.28, -s * 0.3 + k * s * 0.18, s * 0.28, -s * 0.3 + k * s * 0.18, P('#9A8AB8', 255, stroke=4))
    if a < 255: cv.restore()
    cv.restore()


def broom(cv, x, y, s, rot):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    cv.drawLine(0, -s, 0, s * 0.4, P(OUT, 255, stroke=22)); cv.drawLine(0, -s, 0, s * 0.4, P('#9A6A3A', 255, stroke=12))
    br = skia.Path(); br.moveTo(-s * 0.3, s * 0.4); br.lineTo(s * 0.3, s * 0.4); br.lineTo(s * 0.4, s * 0.85); br.lineTo(-s * 0.4, s * 0.85); br.close()
    opath(cv, br, '#E0B860', 6); cv.restore()


def penguin(cv, x, y, s, t):
    opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(x - s * 0.45, y - s * 0.7, x + s * 0.45, y + s * 0.7)), '#1A1A28', 5)
    cv.drawOval(skia.Rect.MakeLTRB(x - s * 0.3, y - s * 0.3, x + s * 0.3, y + s * 0.65), P('#F4F4F4'))
    for k in (-1, 1): circle(cv, x + k * s * 0.15, y - s * 0.4, s * 0.07, '#FFFFFF'); circle(cv, x + k * s * 0.15, y - s * 0.4, s * 0.035, OUT)
    bk = skia.Path(); bk.moveTo(x - s * 0.1, y - s * 0.25); bk.lineTo(x + s * 0.1, y - s * 0.25); bk.lineTo(x, y - s * 0.12); bk.close(); opath(cv, bk, '#F09A3A', 3)
    for k in (-1, 1):
        cv.save(); cv.translate(x + k * s * 0.45, y); cv.rotate(k * (20 + 20 * math.sin(t * 8)))
        opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(-s * 0.08, -s * 0.05, s * 0.08, s * 0.45)), '#1A1A28', 3); cv.restore()


APP_COLS = ['#E8304A', '#F0903A', '#FFD23A', '#7AE8A0', '#5AB8F0', '#B48AF0']


# ---------------- plans ----------------
def s_hook(cv, t, lt):
    """Image 0 : le perso, lunettes de soleil, posé tranquille pendant que la deadline brûle : horloge qui tourne, papiers qui volent."""
    banded_sky(cv, BGS[0], -600, 2400, t); dots(cv, 121, 140, (-100, -100, W + 100, H), '#B8A8D0')
    clock(cv, 820, 900, 140, t, speed=2.5)
    rnd = random.Random(4)
    for k in range(10):
        u = (t * 0.35 + k / 10) % 1
        paper(cv, rnd.uniform(60, 1020), 1900 - u * 1500, 90, t * 120 + k * 40, int(255 * (1 - u)))
    actor(cv, t, 360, bust_y(230), 230, 'smug', look=(0.3, 0.2))
    y = bust_y(230) - 0.05 * 230                                # lunettes de soleil (classe)
    for k in (-1, 1): opath(cv, rect(360 + k * 69 - 62, y - 42, 124, 84, 30), '#14101C', 6)
    cv.drawLine(360 - 8, y, 360 + 8, y, P('#14101C', 255, stroke=10))


def s_calcul(cv, t, lt):
    """« Ton cerveau a déjà fait le calcul : pourquoi faire en trois heures ce que tu peux faire en panique en vingt minutes, la veille à minuit ? »"""
    cv.drawRect(BIG, P('#14101C'))
    opath(cv, rect(70, 900, 940, 520, 26), '#1E3A2E', 12)                     # tableau noir
    if t > T3H: label(cv, 300, 1110, '3 H', 140, CREAM, int(255 * clamp((t - T3H) / 0.2)))
    if t > T3H + 0.3: label(cv, PX, 1110, '>', 140, CREAM)
    if t > T20: label(cv, 780, 1110, '20 MIN', 120, GOLD, int(255 * clamp((t - T20) / 0.2)))
    if t > MINUIT:
        label(cv, 780, 1260, 'À 23H59', 70, '#E8304A', int(255 * clamp((t - MINUIT) / 0.2)))
        for k in range(5):                                       # flammes de panique
            fx = 600 + k * 80; fy = 1390 + 12 * math.sin(t * 10 + k)
            fl = skia.Path(); fl.moveTo(fx, fy); fl.quadTo(fx - 30, fy - 60, fx, fy - 110); fl.quadTo(fx + 30, fy - 60, fx, fy); opath(cv, fl, '#FF8A3A', 4)
    brain(cv, 260, 1650, 150, t)
    for k in (-1, 1):
        opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(260 + k * 50 - 24, 1625, 260 + k * 50 + 24, 1680)), '#FFFFFF', 5); circle(cv, 260 + k * 50 + 6, 1650, 11, OUT)
    actor(cv, t, 800, bust_y(150) + 60, 150, 'smug', look=(-0.6, -0.8))


def s_flemme(cv, t, lt):
    """« c'est pas de la flemme. Ton cerveau ne fuit pas la tâche… il fuit le malaise : le stress, l'ennui, la peur de mal faire. »"""
    banded_sky(cv, BGS[2], -600, 2000, t); dots(cv, 123, 120, (-100, -100, W + 100, H), '#D8C0E0')
    if t < TACHE + 0.4:
        stamp(cv, PX, 1120, 'FLEMME ?', 1.0 if lt > 0.3 else lt / 0.3, 110, CREAM, -6)
        if t > A['flemme'] + 1.2: cv.drawLine(PX - 300, 1010, PX + 300, 1200, P('#E8304A', 255, stroke=24))
    else:                                                        # le nuage du malaise, qui grossit
        g = clamp((t - MALAISE) / 0.8) if t > MALAISE else 0.2
        cx, cy = 640, 1100; r = 140 + 100 * g
        cl = skia.Path()
        for dx, dy, rr in ((-0.6, 0.1, 0.55), (-0.15, -0.25, 0.7), (0.4, -0.05, 0.6), (0.05, 0.25, 0.6)): cl.addCircle(cx + dx * r, cy + dy * r, rr * r)
        cl.setFillType(skia.PathFillType.kWinding); cv.drawPath(cl, P(OUT, 255, stroke=14)); cv.drawPath(cl, P('#3A3050'))
        for k in range(6):
            u = (t * 1.5 + k / 6) % 1; cv.drawLine(cx - r * 0.6 + k * r * 0.24, cy + r * 0.5 + u * 250, cx - r * 0.62 + k * r * 0.24, cy + r * 0.5 + u * 250 + 40, P('#5AB8F0', 220, stroke=6))
        for k, (tt, txt, dx, dy) in enumerate(((STRESS, 'STRESS', -0.5, -0.2), (ENNUI, 'ENNUI', 0.4, -0.35), (PEUR, 'PEUR DE MAL FAIRE', 0.0, 0.15))):
            if t > tt:
                u = pop(t, tt, 0.25); cv.save(); cv.translate(cx + dx * r, cy + dy * r); cv.scale(u, u)
                f = skia.Font(FONT, 44); tw = f.measureText(txt); opath(cv, rect(-tw / 2 - 20, -40, tw + 40, 70, 20), '#E8304A', 4); label(cv, 0, 14, txt, 44, CREAM); cv.restore()
    run = clamp((t - TACHE) / 0.6) if t > TACHE else 0
    actor(cv, t, 280 - 120 * run, bust_y(170) + 50, 170, 'shock' if t > TACHE else 'neutral', look=(0.9, -0.6), tilt=-10 * run)


def s_propose(cv, t, lt):
    """« Alors il te propose mieux : ranger ta chambre. Regarder un documentaire sur les pingouins. Trier tes applis par couleur. »"""
    banded_sky(cv, BGS[3], -600, 2000, t); dots(cv, 125, 120, (-100, -100, W + 100, H), '#B8A8D0')
    if t < RANGER:
        brain(cv, PX, 460, 180, t)
        card(cv, PX, 1120, (('J’AI MIEUX', 80),), pop(t, A['propose'] + 0.2, 0.3), GOLD)
        actor(cv, t, PX, bust_y(150) + 40, 150, 'neutral', look=(0, -1))
        return
    if t < PING:                                                 # ranger
        broom(cv, 760, 1350, 240, 25 * math.sin(t * 8))
        for k in range(8):
            g = k * 0.8 + t * 2; sym(cv, 'star4', 760 + math.cos(g) * 220, 1200 + math.sin(g) * 160, 26, 0, CREAM, t)
        actor(cv, t, 300, bust_y(190) + 40, 190, 'happy', arms='reach', look=(0.8, 0))
        tag = 'RANGER TA CHAMBRE'
    elif t < TRIER:                                              # pingouins
        opath(cv, rect(470, 920, 560, 420, 24), '#14101C', 10)
        cv.drawRect(skia.Rect.MakeLTRB(500, 950, 1000, 1310), P('#BFE6FF'))
        cv.drawRect(skia.Rect.MakeLTRB(500, 1210, 1000, 1310), P('#F4F8FF'))
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(500, 950, 1000, 1310), doAntiAlias=True)
        penguin(cv, 700 + 40 * math.sin(t * 2), 1160, 160, t); penguin(cv, 880, 1180, 110, t + 1); cv.restore()
        actor(cv, t, 260, bust_y(190) + 40, 190, 'happy', look=(0.9, -0.3))
        tag = 'LES PINGOUINS'
    else:                                                        # applis par couleur
        opath(cv, rect(580, 900, 400, 760, 50), '#14101C', 10)
        cv.drawRect(skia.Rect.MakeLTRB(610, 960, 950, 1600), P('#2A2240'))
        sort = clamp((t - TRIER) / 1.0)
        rnd = random.Random(3); cols = [rnd.choice(APP_COLS) for _ in range(24)]
        order = sorted(range(24), key=lambda i: APP_COLS.index(cols[i]))
        for i in range(24):
            j = order.index(i)
            x0, y0 = 640 + (i % 4) * 80, 990 + (i // 4) * 100; x1, y1 = 640 + (j % 4) * 80, 990 + (j // 4) * 100
            x = x0 + (x1 - x0) * ease(sort); y = y0 + (y1 - y0) * ease(sort)
            opath(cv, rect(x, y, 60, 60, 14), cols[i], 3)
        actor(cv, t, 260, bust_y(190) + 40, 190, 'smug', look=(0.9, 0))
        tag = 'TRIER TES APPLIS'
    card(cv, PX, 470, ((tag, 60),), 1.0, CREAM, -3)


def s_propre(cv, t, lt):
    """« Et le pire, c'est que ça marche : ta chambre n'est jamais aussi propre que la veille d'un examen. »"""
    cv.drawRect(BIG, P('#2A2238'))
    for k in range(-2, 14): cv.drawLine(k * 90, -100, k * 90, 1500, P('#251E33', 255, stroke=30))
    cv.drawRect(skia.Rect.MakeLTRB(-100, 1500, W + 100, H + 100), P('#3A3048'))
    opath(cv, rect(660, 960, 320, 380, 16), '#EFE6D8', 8)                     # calendrier
    cv.drawRect(skia.Rect.MakeLTRB(660, 960, 980, 1060), P('#E8304A')); label(cv, 820, 1030, 'DEMAIN', 54, CREAM)
    label(cv, 820, 1270, 'EXAM', 110, INK)
    for k in range(14):                                          # tout brille
        rnd = random.Random(k); sym(cv, 'star4', rnd.uniform(60, 1020), rnd.uniform(300, 1700), 24 + 10 * math.sin(t * 6 + k), t * 50, '#FFFFFF', t)
    actor(cv, t, 300, bust_y(190) + 40, 190, 'smug' if t < EXAMEN else 'cringe', look=(0.8, -0.4))
    broom(cv, 520, 1580, 200, -20)
    if t > EXAMEN: qmark(cv, 520, 1150, 140 * pop(t, EXAMEN, 0.3), 10, GOLD)


def s_talent(cv, t, lt):
    """« Faire tout à la dernière minute, c'est pas un défaut. C'est un talent. Les autres bossent trois semaines… »"""
    banded_sky(cv, ['#2A1A10', '#3A2414', '#4A2E18', '#5A381C', '#6A4220', '#7A4C24'], -600, 2000, t)
    for k in range(12):
        g = k * math.pi / 6 + lt * 0.4
        p = skia.Path(); p.moveTo(PX, 900); p.lineTo(PX + math.cos(g) * 1600, 900 + math.sin(g) * 1600); p.lineTo(PX + math.cos(g + 0.15) * 1600, 900 + math.sin(g + 0.15) * 1600); p.close()
        cv.drawPath(p, P('#FFD23A', 26))
    if t < _w('LES', 29.5)[1]:
        if t > DEFAUT - 0.1: stamp(cv, PX, 480, 'DÉFAUT', (t - DEFAUT) / 0.2, 100, CREAM, -6)
        if t > TALENT:                                           # trophée
            u = pop(t, TALENT, 0.35); cv.save(); cv.translate(780, 1200); cv.scale(u * 0.85, u * 0.85)
            cup = skia.Path(); cup.moveTo(-150, -150); cup.lineTo(150, -150); cup.quadTo(140, 80, 0, 110); cup.quadTo(-140, 80, -150, -150); cup.close()
            opath(cv, cup, GOLD, 9); opath(cv, rect(-30, 100, 60, 90, 8), GOLD, 7); opath(cv, rect(-120, 180, 240, 60, 14), '#8A5A3A', 7)
            label(cv, 0, -20, 'TALENT', 70, INK); cv.restore()
        actor(cv, t, 290, bust_y(190) + 40, 190, 'smug' if t > TALENT else 'neutral', look=(0.6, -0.6), pulse=clamp(1 - abs(t - TALENT - 0.1) / 0.25))
    else:                                                        # les autres, trois semaines de travail
        for k in range(3):
            x = 200 + k * 340; figure(cv, x, 1860, 110, ['#8FC8C0', '#E0B890', '#D89AAE'][k])
            opath(cv, rect(x - 110, 1560, 220, 60, 10), '#3A3050', 5)
        opath(cv, rect(220, 920, 640, 460, 20), '#EFE6D8', 8)
        for r in range(3):
            for c in range(7):
                x = 250 + c * 85; y = 1000 + r * 120
                opath(cv, rect(x, y, 70, 90, 8), '#F4EEE2', 3)
                if r * 7 + c < int((t - _w('LES', 29.5)[1]) * 18): cv.drawLine(x + 8, y + 8, x + 62, y + 82, P('#E8304A', 255, stroke=8))
        label(cv, 540, 500, '3 SEMAINES', 80, CREAM)


def s_nuit(cv, t, lt):
    """« Toi, tu fais pareil en une nuit. Avec un café. En pyjama. » : à minuit, il tape comme un fou, café, pyjama rayé."""
    cv.drawRect(BIG, P('#0A0814')); dots(cv, 127, 160, (-100, -100, W + 100, 900), '#D8D8F0')
    cv.drawCircle(860, 330, 80, P('#E8E4F4')); cv.drawCircle(890, 310, 72, P('#0A0814'))
    clock(cv, 200, 380, 110, t, hh=11.98, speed=1.2)
    sh = 5 * math.sin(t * 40)
    pal = dict(skin=HERO['skin'], hair=HERO['hair'], robe='#4A6AAA')
    actor(cv, t, PX + sh, bust_y(210) - 60, 210, 'shock', look=(0, 0.8), seed=5)
    if t > PYJ:                                                  # rayures de pyjama
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0, bust_y(210) - 60 + 1.3 * 210, W, H), doAntiAlias=True)
        for k in range(10): cv.drawLine(PX - 300 + k * 60, 1500, PX - 300 + k * 60, H, P('#BFE6FF', 140, stroke=14))
        cv.restore()
        card(cv, 820, 1000, (('PYJAMA', 56),), pop(t, PYJ, 0.3), CREAM, 6)
    opath(cv, rect(PX - 330, 1560, 660, 60, 14), '#3A3A4A', 7)                # laptop
    cv.drawRect(skia.Rect.MakeLTRB(PX - 300, 1580, PX + 300, 1600), P('#9BEFFF'))
    for k in range(int((t - A['nuit']) * 6)):                    # pages qui sortent
        u = ((t - A['nuit']) * 1.2 - k * 0.15) % 1.5
        if 0 <= u < 1: paper(cv, PX + 250 + u * 300 + (k * 37) % 120, 1520 - u * 700 + (k * 53) % 200, 90, k * 37 + u * 200, int(255 * (1 - u)))
    if t > CAFE:
        u = pop(t, CAFE, 0.3); cv.save(); cv.translate(250, 1500); cv.scale(u, u)
        opath(cv, rect(-60, -80, 120, 140, 16), '#F4EEE2', 6); cv.drawArc(skia.Rect.MakeLTRB(40, -50, 110, 20), -90, 180, False, P(OUT, 255, stroke=12))
        for k in range(3):
            v = (t * 1.2 + k / 3) % 1; cv.drawLine(-30 + k * 30, -100 - v * 80, -20 + k * 30, -130 - v * 80, P('#FFFFFF', int(200 * (1 - v)), stroke=6))
        cv.restore()


def s_dossier(cv, t, lt):
    """« si un jour tu doutes de tes capacités… souviens-toi : t'as déjà rendu un dossier de vingt pages écrit en deux heures. »"""
    banded_sky(cv, BGS[1], -600, 2000, t); dots(cv, 129, 120, (-100, -100, W + 100, H), '#A8C8D0')
    if t < DOSSIER:
        actor(cv, t, PX, bust_y(220), 220, 'sad', look=(0, 0.5))
        qmark(cv, 820, 1080, 120, 10, CREAM)
    else:
        n = min(20, int((t - DOSSIER) * 14) + 1)
        for k in range(n):                                       # la pile de 20 pages qui monte
            paper(cv, 300 + 6 * math.sin(k * 1.7), 1650 - k * 18, 200, 3 * math.sin(k * 2.3))
        label(cv, 300, 1650 - n * 18 - 150, f'{n} PAGES', 76, GOLD)
        clock(cv, 820, 1060, 110, t, hh=0, speed=0.0)
        if t > HEURES2: label(cv, 820, 1250, '2 H', 90, '#E8304A', int(255 * clamp((t - HEURES2) / 0.2)))
        actor(cv, t, 790, bust_y(160) + 60, 160, 'smug', look=(-0.8, -0.4), pulse=clamp(1 - abs(t - HEURES2 - 0.1) / 0.25))


def s_fin(cv, t, lt):
    """« Personne ne sait comment. Même pas toi. » : le perso, perdu, haussement d'épaules, entouré de « ? »."""
    cv.drawRect(BIG, P('#140E22')); dots(cv, 131, 120, (-100, -100, W + 100, H), '#9A8AB8')
    actor(cv, t, PX, bust_y(280), 280, 'neutral' if t < MEME else 'shock', look=(0.7 * math.sin(t * 2), -0.3), arms='open' if t > MEME else None)
    for k in range(6):
        g = k * math.pi / 3 + t * 0.6; u = pop(t, A['fin'] + k * 0.12, 0.3)
        if u > 0: qmark(cv, PX + math.cos(g) * 420, 1000 + math.sin(g) * 300, 110 * u, 15 * math.sin(t * 3 + k), [GOLD, CREAM][k % 2])


SCENES = [(0.0, s_hook, None), (S0('calcul'), s_calcul, 'pan_r'), (S0('flemme'), s_flemme, 'pan_d'), (S0('propose'), s_propose, 'pan_l'),
          (S0('propre'), s_propre, 'pan_u'), (S0('talent'), s_talent, 'pan_r'), (S0('nuit'), s_nuit, 'pan_d'), (S0('doute'), s_dossier, 'pan_l'),
          (S0('fin'), s_fin, 'pan_u')]
N.SCENES = SCENES; PO.SCENES = SCENES
N.TW = TW; PO.TW = TW
N.draw_scene = TA._ds


def hook_title(cv, t):
    a = 1.0 if t < A['calcul'] - 0.35 else max(0.0, 1 - (t - A['calcul'] + 0.35) / 0.25)
    s = 1 + 0.04 * math.sin(t * 5)
    cv.save(); cv.translate(W / 2, 300); cv.scale(s, s)
    for i, (txt, col, size) in enumerate((('TU PROCRASTINES ?', CREAM, 104), ("T'ES TROP INTELLIGENT", GOLD, 96))):
        f = skia.Font(FONT, size); tw = f.measureText(txt)
        if tw > 990: f.setSize(size * 990 / tw); tw = 990
        y = i * 150
        o = P(OUT, int(255 * a), stroke=f.getSize() * 0.17); o.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawString(txt, -tw / 2 + 4, y + 8, f, o); cv.drawString(txt, -tw / 2, y, f, o); cv.drawString(txt, -tw / 2, y, f, P(col, int(255 * a)))
    cv.restore()


EVENTS = [(0.0, 'impact', 0.5)] + [(k * 0.4, 'click', 0.35) for k in range(8)] + [(0.6, 'flip', 0.4), (1.4, 'flip', 0.4)]
for s0, _, kind in SCENES[1:]:
    if kind in N.DIRS: EVENTS.append((s0 - TW + 0.03, 'whoosh', 0.4))
EVENTS += [(s, 'pop', 0.2) for w, s, e, k, b in WORDS if k and s > A['calcul']]
EVENTS += [(T3H, 'click', 0.6), (T20, 'click', 0.6), (MINUIT, 'impact', 0.6), (A['flemme'] + 0.2, 'pop', 0.7), (A['flemme'] + 1.2, 'scrub', 0.6),
           (TACHE, 'whoosh', 0.5), (MALAISE, 'hum', 0.6), (STRESS, 'pop', 0.6), (ENNUI, 'pop', 0.6), (PEUR, 'pop', 0.6),
           (RANGER, 'scrub', 0.6), (RANGER + 0.3, 'sparkle', 0.5), (PING + 0.2, 'boing', 0.5), (TRIER, 'flip', 0.4), (TRIER + 0.3, 'flip', 0.4),
           (TRIER + 0.6, 'flip', 0.4), (A['propre'] + 0.2, 'sparkle', 0.7), (EXAMEN, 'boing', 0.6), (DEFAUT, 'impact', 0.6), (TALENT, 'ding', 0.8),
           (TALENT + 0.05, 'sparkle', 0.7), (A['nuit'], 'impact', 0.4), (CAFE, 'pop', 0.7), (PYJ, 'pop', 0.7), (HEURES2, 'ding', 0.6),
           (MEME, 'boing', 0.7)]
EVENTS += [(A['nuit'] + k * 0.09, 'click', 0.25) for k in range(30)] + [(DOSSIER + k * 0.07, 'flip', 0.3) for k in range(20)]


def frame(fi):
    t = fi / FPS
    surf = skia.Surface(OW_, OH_); cv = surf.getCanvas(); cv.scale(SC, SC)
    cv.save(); cv.translate(PX, PY); cv.rotate(0.3 * math.sin(t * 0.35)); cv.scale(1.03, 1.03); cv.translate(-PX + 8 * math.sin(t * 0.4), -PY + 8 * math.cos(t * 0.33))
    PO.scene(cv, t); cv.restore()
    cv.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(W / 2, H / 2, 1250, [C('#000000', 0), C('#000000', 0), C('#000000', 70)], [0, 0.7, 1])))
    if t < A['calcul']: hook_title(cv, t)
    N.draw_text(cv, t)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--preview':
        from PIL import Image
        ims = []
        for ts in sys.argv[2].split(','):
            arr = np.frombuffer(frame(int(float(ts) * FPS)), np.uint8).reshape(OH_, OW_, 4)
            ims.append(Image.fromarray(arr[..., :3]).resize((270, 480), Image.LANCZOS))
        m = Image.new('RGB', (270 * min(6, len(ims)), 480 * ((len(ims) + 5) // 6)))
        for k, im in enumerate(ims): m.paste(im, ((k % 6) * 270, (k // 6) * 480))
        m.save(sys.argv[3]); sys.exit()
    import sfx
    sfx.mix(os.path.join(WORK, 'voice.wav'), EVENTS, os.path.join(WORK, 'mix.wav'), level=0.3)
    out = os.path.join(HERE, 'procra_4k.mp4'); hd = os.path.join(HERE, 'procra_1080p.mp4')
    n = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{OW_}x{OH_}', '-r', str(FPS), '-i', '-',
                           '-i', os.path.join(WORK, 'mix.wav'),
                           '-filter_complex', '[0:v]format=yuv420p,split=2[v4][vh];[vh]scale=1080:1920:flags=lanczos[v1];[1:a]apad,asplit=2[a1][a2]',
                           '-map', '[v4]', '-map', '[a1]', '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '5.1', '-preset', 'slow', '-crf', '15',
                           '-maxrate', '25M', '-bufsize', '50M', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', out,
                           '-map', '[v1]', '-map', '[a2]', '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.2', '-preset', 'slow', '-crf', '14',
                           '-maxrate', '20M', '-bufsize', '40M', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', hd],
                          stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for i, b in enumerate(pool.imap(frame, range(n), chunksize=2)):
            ff.stdin.write(b)
            if i % 300 == 0: print(i, '/', n, flush=True)
    ff.stdin.close(); ff.wait()
    print('ok')
