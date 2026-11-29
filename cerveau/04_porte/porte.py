"""« La porte » — effet de la porte. Hook : UN seul texte au centre + action dès la frame 0 ; 3 mots à retenir ; la caméra passe une vraie
porte ; récompense à la fin (on redemande les mots) avec une barre « 3 MOTS »."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ('01_nez', '02_tache_aveugle', '03_passe', ''): sys.path.insert(0, os.path.join(HERE, '..', d))
import nez as N
import tache as TA
from video import figure
from nez import (W, H, SC, OW_, OH_, PX, PY, HERO, OTHER, FONT, clamp, back, hero, banded_sky, hill, striped_sun, plant, island, dots, BIG,
                 opath, rect, pop, CREAM, GOLD, sym, OUT, P, C, mix, rad, circle, ease, ease_out, qmark, brain, skia, X)
from tache import BGS, INK
import numpy as np, subprocess
from multiprocessing import Pool

WORK = os.path.join(HERE, '..', 'work', '04')
N.WORK = WORK; N.DUR = DUR = 37.95; FPS = 30
N.KEYS = {'PIÈCE', 'OUBLIÉ', 'MÉMOIRE', 'PORTE', 'TROIS', 'MOTS', 'CLÉ', 'ORANGE', 'LUNE', 'FIN', 'CHERCHEURS', 'LISTE', 'DIFFÉRENCE',
          'OUBLIAIENT', 'NETTEMENT', 'CERVEAU', 'ÉPISODE', 'SÉRIE', 'RANGE', 'SUITE', "L'ASTUCE", 'RÉPÈTE', 'CHERCHES', 'ENCORE', 'COMMENTAIRE'}
WORDS = N.load_words()
for w in WORDS: w[3] = w[0] in N.KEYS
N.WORDS = WORDS
X.WORDS = [(w, s, k) for w, s, e, k, b in WORDS]
N.CHUNKS = [c for c in N.make_chunks() if c[0] >= 3.0]       # pendant le hook : un seul texte, pas de sous-titres
QUIZ = 32.0
WALL = '#2A2240'; WOOD = '#8A5A3A'


# ---------------- décor ----------------
def door(cv, x, y, w, h, t, open_=0.0, col=WOOD, eyes=False):
    """Porte (x,y = bas centre). open_ : 0 fermée -> 1 grande ouverte."""
    opath(cv, rect(x - w / 2 - 28, y - h - 28, w + 56, h + 28, 10), '#5A3A2A', 8)
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, y - h, x + w / 2, y), P('#08060E'))
    ww = w * (1 - 0.85 * open_)
    opath(cv, rect(x - w / 2, y - h, ww, h, 6), col, 7)
    for k in range(2): opath(cv, rect(x - w / 2 + ww * 0.15, y - h + 40 + k * h * 0.48, ww * 0.7, h * 0.36, 8), mix(col, '#000000', 0.2), 4)
    if ww > 60: circle(cv, x - w / 2 + ww * 0.85, y - h * 0.48, 16, GOLD)
    if eyes:
        for k in (-1, 1):
            ex = x - w / 2 + ww / 2 + k * ww * 0.18; ey = y - h * 0.68
            opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(ex - 34, ey - 22, ex + 34, ey + 22)), '#F4ECFF', 5)
            circle(cv, ex + 8 * math.sin(t * 2), ey + 4, 12, OUT)
        p = skia.Path(); p.moveTo(x - w / 2 + ww * 0.3, y - h * 0.5); p.quadTo(x - w / 2 + ww / 2, y - h * 0.44, x - w / 2 + ww * 0.7, y - h * 0.5)
        cv.drawPath(p, P(OUT, 255, stroke=10))


def room(cv, t, col=WALL, floor='#1A1428'):
    cv.drawRect(BIG, P(col))
    for k in range(-2, 14): cv.drawLine(k * 90, -100, k * 90, 1550, P(mix(col, '#000000', 0.15), 255, stroke=30))
    cv.drawRect(skia.Rect.MakeLTRB(-600, 1550, W + 600, H + 600), P(floor)); cv.drawLine(-600, 1550, W + 600, 1550, P(OUT, 255, stroke=8))
    for k in range(-6, 16): cv.drawLine(PX + (k - 5) * 60, 1550, PX + (k - 5) * 260, H + 300, P(mix(floor, '#FFFFFF', 0.05), 255, stroke=5))


def key_obj(cv, x, y, s, t):
    opath(cv, skia.Path().addCircle(x - s * 0.5, y, s * 0.35), GOLD, 6); circle(cv, x - s * 0.5, y, s * 0.13, '#3A2A50')
    opath(cv, rect(x - s * 0.2, y - s * 0.09, s * 0.95, s * 0.18, 6), GOLD, 6)
    for k in range(2): opath(cv, rect(x + s * 0.45 + k * s * 0.2, y, s * 0.1, s * 0.25, 3), GOLD, 4)


def orange_obj(cv, x, y, s, t):
    opath(cv, skia.Path().addCircle(x, y, s * 0.45), '#F0903A', 7)
    for k in range(6): g = k * 1.05; circle(cv, x + math.cos(g) * s * 0.25, y + math.sin(g) * s * 0.25, s * 0.03, '#C8702A')
    lf = skia.Path(); lf.addOval(skia.Rect.MakeLTRB(x, y - s * 0.62, x + s * 0.35, y - s * 0.42)); opath(cv, lf, '#5AA05A', 5)


def moon_obj(cv, x, y, s, t):
    m = skia.Op(skia.Path().addCircle(x, y, s * 0.45), skia.Path().addCircle(x + s * 0.22, y - s * 0.12, s * 0.38), skia.PathOp.kDifference_PathOp)
    opath(cv, m, '#F0EBBE', 7)


OBJS = [(key_obj, 'CLÉ', 6.9), (orange_obj, 'ORANGE', 7.5), (moon_obj, 'LUNE', 8.36)]


def label(cv, x, y, txt, size=58, col=CREAM, a=255):
    f = skia.Font(FONT, size); tw = f.measureText(txt)
    if col != INK:
        o = P(OUT, a, stroke=size * 0.18); o.setStrokeJoin(skia.Paint.kRound_Join); cv.drawString(txt, x - tw / 2, y, f, o)
    cv.drawString(txt, x - tw / 2, y, f, P(col, a))


# ---------------- scènes ----------------
def s_entree(cv, t, lt):
    """Frame 0 : le perso franchit déjà la porte ; il se fige, regard vide ; gros plan ; « ? » qui pop."""
    room(cv, t, '#3A2A50', '#221A30')
    z = 1.0 + 1.1 * ease(clamp((lt - 0.9) / 1.2))
    cv.save(); cv.translate(PX, 1150); cv.scale(z, z); cv.translate(-PX, -1150)
    door(cv, PX - 160, 1560, 380, 820, t, open_=1.0)
    x = PX - 330 + 330 * ease_out(clamp(lt / 0.9)); bob = 14 * abs(math.sin(lt * 9)) * (1 - clamp(lt / 0.9))
    frozen = lt > 0.9
    hero(cv, t, x, 1150 - bob, 170, 'open', look=(0.0, 0.0) if frozen else (1.0, 0.0), arms=None if frozen else 'reach')
    cv.restore()
    if lt > 1.2:
        u = pop(lt, 1.2, 0.35); qmark(cv, PX + 300, 760, 260 * u, 12 + 6 * math.sin(t * 4), GOLD)


def s_memoire(cv, t, lt):
    """« C'est pas ta mémoire » : le cerveau, innocenté (grosse croix rouge sur « coupable »)."""
    banded_sky(cv, BGS[0], -600, 2000, t); dots(cv, 51, 120, (-100, -100, W + 100, H), '#B8A8D0')
    brain(cv, PX, 1180, 300, t)
    u = ease_out(clamp(lt / 0.3))
    cv.save(); cv.translate(PX, 1180); cv.scale(u, u)
    cv.drawLine(-260, -260, 260, 260, P(OUT, 255, stroke=70)); cv.drawLine(-260, -260, 260, 260, P('#E8304A', 255, stroke=46))
    cv.drawLine(260, -260, -260, 260, P(OUT, 255, stroke=70)); cv.drawLine(260, -260, -260, 260, P('#E8304A', 255, stroke=46))
    cv.restore()


def s_coupable(cv, t, lt):
    """« C'est la porte » : la porte sous la lampe d'interrogatoire, elle a des yeux."""
    cv.drawRect(BIG, P('#0C0812'))
    beam = skia.Path(); beam.moveTo(PX - 60, 300); beam.lineTo(PX + 60, 300); beam.lineTo(PX + 420, 1700); beam.lineTo(PX - 420, 1700); beam.close()
    cv.drawPath(beam, P('#FFF0C0', 40))
    opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(PX - 120, 230, PX + 120, 330)), '#5A5A6A', 7)
    door(cv, PX, 1650, 420, 900, t, eyes=True)
    u = pop(lt, 0.25, 0.3)
    if u > 0:
        cv.save(); cv.translate(PX, 1420); cv.rotate(-12); cv.scale(u, u)
        opath(cv, rect(-250, -70, 500, 140, 16), '#E8304A', 8); label(cv, 0, 30, 'COUPABLE', 84, CREAM); cv.restore()


def s_mots(cv, t, lt):
    """« Retiens ces trois mots : clé, orange, lune » : les trois objets arrivent un par un, en gros."""
    banded_sky(cv, BGS[3], -600, 2000, t); dots(cv, 53, 120, (-100, -100, W + 100, H), '#B8A8D0')
    for k, (fn, name, ts) in enumerate(OBJS):
        u = pop(t, ts, 0.4)
        if u <= 0: continue
        x = 200 + k * 340; y = 1180 + 20 * math.sin(t * 2 + k)
        cv.save(); cv.translate(x, y); cv.scale(u, u); cv.translate(-x, -y)
        cv.drawCircle(x, y, 165, P(mix(GOLD, '#000000', 0.6), 120)); fn(cv, x, y, 280, t); label(cv, x, y + 250, name, 70, GOLD)
        cv.restore()
    if lt > 3.4:
        hero(cv, t, PX, 1780, 110, 'lidded', look=(0.6, -0.8))


def s_labo(cv, t, lt):
    """« Des chercheurs ont fait marcher des gens… passer une porte, ou pas » : deux couloirs, l'un avec des portes."""
    cv.drawRect(BIG, P('#140E20'))
    for i, (y, doors) in enumerate(((1250, False), (1720, True))):
        opath(cv, rect(-40, y - 260, W + 80, 300, 20), ['#2A3A4A', '#3A2A4A'][i], 6)
        if doors:
            for k in range(3): door(cv, 260 + k * 300, y + 40, 120, 280, t, open_=0.9, col=GOLD if lt > 4.3 else WOOD)
        x = 60 + ((lt * 180) % (W + 100)) - 50
        figure(cv, x, y + 10 - 10 * abs(math.sin(lt * 8)), 70, ['#8FC8C0', '#E0B890'][i])
        for j in range(3):                                       # la liste qu'ils ont en tête
            opath(cv, rect(x - 70 + j * 50, y - 230 - 8 * math.sin(t * 3 + j), 40, 50, 4), '#F4EEE2', 3)
        label(cv, PX, y - 280 + 100, ['SANS PORTE', 'AVEC PORTES'][i], 54, [CREAM, GOLD][i])


def s_resultat(cv, t, lt):
    """« Ceux qui passaient une porte oubliaient nettement plus » : barres d'oubli."""
    banded_sky(cv, BGS[1], -600, 2000, t); dots(cv, 55, 110, (-100, -100, W + 100, H), '#A8C8D0')
    base = 1600; g = ease_out(clamp(lt / 1.2))
    for k, (x, hgt, col, name) in enumerate(((330, 380, '#8FC8C0', 'SANS'), (750, 820, '#E8506A', 'AVEC'))):
        hh = hgt * g; opath(cv, rect(x - 120, base - hh, 240, hh, 18), col, 8); label(cv, x, base + 90, name, 60)
    cv.drawLine(80, base, W - 80, base, P(OUT, 255, stroke=10))
    rnd = random.Random(2)
    for k in range(7):                                           # papiers qui s'envolent au-dessus de « avec »
        u = (lt * 0.7 + k / 7) % 1
        cv.save(); cv.translate(750 + rnd.uniform(-160, 160) + 60 * math.sin(u * 6 + k), base - 900 - u * 500); cv.rotate(u * 200 + k * 40)
        opath(cv, rect(-30, -38, 60, 76, 4), '#F4EEE2', 4); cv.restore()


def s_episodes(cv, t, lt):
    """« ton cerveau découpe ta vie en épisodes, comme une série » : pellicule de cartes d'épisodes qui défile."""
    cv.drawRect(BIG, P('#100A18'))
    y0 = 1000; off = (lt * 160) % 380
    cv.drawRect(skia.Rect.MakeLTRB(-100, y0 - 260, W + 100, y0 + 260), P('#1E1828'))
    for k in range(-1, 5):
        for yy in (y0 - 235, y0 + 205): opath(cv, rect(k * 380 - off + 20, yy, 50, 30, 6), '#0A0812', 0)
    names = ['CUISINE', 'COULOIR', 'SALON', 'CHAMBRE', 'GARAGE', 'BUREAU']
    for k in range(-1, 5):
        x = k * 380 - off + 40; idx = (k + int(lt * 160 // 380)) % len(names)
        opath(cv, rect(x, y0 - 190, 330, 380, 14), ['#4A3A6A', '#3A5A6A', '#6A4A3A'][idx % 3], 6)
        label(cv, x + 165, y0 - 110, f'ÉP. {idx + 1}', 52, GOLD); label(cv, x + 165, y0 + 120, names[idx], 44, CREAM)
        figure(cv, x + 165, y0 + 70, 60, ['#8FC8C0', '#E0B890', '#D89AAE'][idx % 3])
    hero(cv, t, PX, 1700, 120, 'lidded', look=(0, -0.9))


def s_fin_ep(cv, t, lt):
    """« pour lui, une porte… c'est la fin d'un épisode » : la porte se ferme, « FIN » s'affiche comme un générique."""
    cv.drawRect(BIG, P('#0A0610'))
    door(cv, PX, 1650, 440, 920, t, open_=1 - ease(clamp(lt / 0.8)))
    if lt > 1.2:
        a = clamp((lt - 1.2) / 0.4)
        cv.drawRect(BIG, P('#000000', int(150 * a)))
        label(cv, PX, 1200, 'FIN', 260, CREAM, int(255 * a)); label(cv, PX, 1330, "DE L'ÉPISODE", 70, GOLD, int(255 * a))


def s_range(cv, t, lt):
    """« Alors il range ce qui s'est passé avant, et passe à la suite » : un tiroir du cerveau se referme sur les souvenirs."""
    banded_sky(cv, BGS[2], -600, 2000, t); dots(cv, 57, 120, (-100, -100, W + 100, H), '#D8C0E0')
    brain(cv, PX, 620, 230, t)
    opath(cv, rect(140, 1000, 800, 700, 30), '#6A4A3A', 10)
    shut = ease(clamp((lt - 0.7) / 0.9)); dx = 400 * (1 - shut)
    cv.save(); cv.translate(0, -dx * 0.25)
    opath(cv, rect(180, 1150 + 0, 720, 330 + dx * 0.0, 20), '#8A5A3A', 8)
    for k in range(4): opath(cv, rect(230 + k * 165, 1060 - dx * 0.2 + 20 * math.sin(t * 2 + k), 120, 150, 8), ['#F4EEE2', '#8FC8C0', '#E0B890', '#D89AAE'][k], 5)
    cv.restore()
    opath(cv, rect(440, 1300, 200, 50, 25), GOLD, 6)


def s_astuce(cv, t, lt):
    """« L'astuce ? Répète ce que tu cherches au moment où tu passes la porte » : il passe la porte en répétant « MES CLÉS… »."""
    room(cv, t, '#2A3A4A', '#1A2430')
    door(cv, PX + 120, 1560, 360, 780, t, open_=1.0)
    x = 120 + 520 * clamp(lt / 3.6); bob = 12 * abs(math.sin(lt * 8))
    hero(cv, t, x, 1160 - bob, 150, 'open', look=(1.0, -0.3))
    for k in range(3):
        u = pop(lt, 0.6 + k * 0.8, 0.3)
        if u > 0:
            bx = 760; by = 1500 - k * 170
            cv.save(); cv.translate(bx, by); cv.scale(u, u)
            opath(cv, rect(-210, -65, 420, 130, 60), '#F4EEE2', 7); label(cv, 0, 24, 'MES CLÉS…', 68, INK); cv.restore()


def s_quiz(cv, t, lt):
    """« Les trois mots. Tu les as encore ? Écris-les en commentaire » : trois cartes « ? », le perso malicieux."""
    banded_sky(cv, ['#1E1838', '#2A2048', '#3A2A58', '#4C3466', '#5E4072', '#704C7C'], -600, 2000, t)
    dots(cv, 59, 120, (-100, -100, W + 100, H), '#D8C8E0')
    for k in range(3):
        u = pop(lt, 0.2 + k * 0.2, 0.4)
        if u <= 0: continue
        x = 220 + k * 320; y = 1130 + 15 * math.sin(t * 2 + k)
        cv.save(); cv.translate(x, y); cv.scale(u, u); cv.rotate(-6 + 6 * k)
        opath(cv, rect(-130, -170, 260, 340, 24), GOLD, 9); label(cv, 0, 70, '?', 220, INK); cv.restore()
    if lt > 2.5:                                                 # bulle « commentaire »
        u = pop(lt, 2.5, 0.4); cv.save(); cv.translate(PX - 120, 1440); cv.scale(u, u)
        opath(cv, rect(-300, -65, 600, 130, 60), '#F4EEE2', 7); label(cv, 0, 24, 'ÉCRIS-LES', 72, INK); cv.restore()
    hero(cv, t, PX + 330, 1700, 120, 'lidded', look=(-0.5, -0.8))


SCENES = [(0.0, s_entree, None), (3.1, s_memoire, 'pan_r'), (4.35, s_coupable, 'pan_l'), (5.55, s_mots, 'pan_u'), (9.95, s_labo, 'door'),
          (16.5, s_resultat, 'pan_d'), (19.35, s_episodes, 'pan_r'), (22.55, s_fin_ep, 'pan_l'), (25.35, s_range, 'pan_u'),
          (27.9, s_astuce, 'pan_r'), (QUIZ, s_quiz, 'pan_d')]
N.SCENES = SCENES; TW = N.TW
_ds = TA._ds
N.draw_scene = _ds


def scene(cv, t):
    """Comme nez.scene, plus le passage d'une vraie porte (la caméra la traverse ; derrière, la scène suivante est déjà là)."""
    i = 0
    for k, (s0, _, kind) in enumerate(SCENES):
        if t >= s0 - (TW if kind in N.DIRS else 0.45 if kind == 'door' else 0): i = k
    s0, _, kind = SCENES[i]
    if kind == 'door' and t < s0 + 0.45:
        p = (t - (s0 - 0.45)) / 0.9; u = p * p * p * (p * (6 * p - 15) + 10)
        _ds(i - 1, cv, t)
        z = 0.55 + 6 * u ** 2.2                                  # la porte grandit jusqu'à remplir l'écran : on passe à travers
        cv.save(); cv.translate(PX, PY); cv.scale(z, z); cv.translate(-PX, -PY)
        w, h = 360, 820; x0, y0 = PX - w / 2, PY + h / 2
        hole_ = skia.Path(); hole_.addRect(skia.Rect.MakeLTRB(x0, y0 - h, x0 + w, y0))
        full = skia.Path(); full.addRect(skia.Rect.MakeLTRB(-3000, -3000, W + 3000, H + 3000))
        cv.drawPath(skia.Op(full, hole_, skia.PathOp.kDifference_PathOp), P(WALL))
        opath(cv, rect(x0 - 30, y0 - h - 30, w + 60, h + 30, 10), '#5A3A2A', 8)
        cv.save(); cv.clipPath(hole_, doAntiAlias=True); cv.resetMatrix(); cv.scale(SC, SC); _ds(i, cv, t); cv.restore()
        door(cv, PX, y0, w, h, t, open_=clamp(p * 2.2)) if p < 0.45 else None
        cv.restore()
    elif kind in N.DIRS and t < s0 + TW:
        N.camera_move(cv, i, t, (t - (s0 - TW)) / (2 * TW))
    else:
        _ds(i, cv, t)


def progress(cv, t):
    if t < 5.6 or t > QUIZ + 0.3: return
    y = 1850; x0, x1 = 80, W - 80; fx = x0 + (x1 - x0) * QUIZ / DUR
    cv.drawRoundRect(skia.Rect.MakeLTRB(x0, y - 9, x1, y + 9), 9, 9, P('#000000', 120))
    cv.drawRoundRect(skia.Rect.MakeLTRB(x0, y - 9, x0 + (x1 - x0) * t / DUR, y + 9), 9, 9, P(GOLD))
    cv.drawLine(fx, y, fx, y - 90, P(OUT, 255, stroke=10)); cv.drawLine(fx, y, fx, y - 90, P(CREAM, 255, stroke=5))
    opath(cv, rect(fx - 190, y - 92, 190, 58, 10), '#C0304A', 5)
    f = skia.Font(FONT, 36); tw = f.measureText('3 MOTS'); cv.drawString('3 MOTS', fx - 95 - tw / 2, y - 50, f, P(CREAM))


def hook_title(cv, t):
    """UN seul texte, gros, au centre."""
    a = 1.0 if t < 2.8 else max(0.0, 1 - (t - 2.8) / 0.3)
    s = 1 + 0.04 * math.sin(t * 5)
    cv.save(); cv.translate(W / 2, N.TY); cv.scale(s, s)
    for i, (txt, col, size) in enumerate((("T'AS OUBLIÉ", CREAM, 150), ('POURQUOI ?', GOLD, 170))):
        f = skia.Font(FONT, size); tw = f.measureText(txt); y = -40 + i * 175
        o = P(OUT, int(255 * a), stroke=size * 0.17); o.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawString(txt, -tw / 2 + 4, y + 8, f, o); cv.drawString(txt, -tw / 2, y, f, o); cv.drawString(txt, -tw / 2, y, f, P(col, int(255 * a)))
    cv.restore()


EVENTS = [(0.0, 'whoosh', 0.6), (0.15, 'click', 0.5), (0.45, 'click', 0.5), (0.75, 'click', 0.5), (0.95, 'impact', 0.5), (1.2, 'boing', 0.8)]
for s0, _, kind in SCENES[1:]:
    if kind in N.DIRS: EVENTS.append((s0 - TW + 0.05, 'whoosh', 0.5))
    elif kind == 'door': EVENTS += [(s0 - 0.45, 'unroll', 0.6), (s0, 'rise', 0.5)]
EVENTS += [(s, 'pop', 0.22) for w, s, e, k, b in WORDS if k and s > 3.0]
EVENTS += [(3.15, 'powerdown', 0.4), (4.55, 'impact', 0.8), (4.6, 'ding', 0.4)]
EVENTS += [(ts, 'ding', 0.6) for _, _, ts in OBJS]
EVENTS += [(10.5 + k * 0.6, 'click', 0.3) for k in range(9)] + [(14.3, 'sparkle', 0.5), (16.6, 'rise', 0.5), (19.6, 'flip', 0.5), (20.4, 'flip', 0.5),
           (21.2, 'flip', 0.5), (22.6, 'unroll', 0.4), (23.3, 'impact', 0.7), (23.75, 'ding', 0.7), (26.1, 'unroll', 0.6), (27.0, 'impact', 0.5),
           (28.5, 'pop', 0.6), (29.3, 'pop', 0.6), (30.1, 'pop', 0.6), (32.2, 'pop', 0.8), (32.4, 'pop', 0.8), (32.6, 'pop', 0.8), (34.6, 'boing', 0.6)]


def frame(fi):
    t = fi / FPS
    surf = skia.Surface(OW_, OH_); cv = surf.getCanvas(); cv.scale(SC, SC)
    cv.save(); cv.translate(PX, PY); cv.rotate(0.3 * math.sin(t * 0.35)); cv.scale(1.03, 1.03); cv.translate(-PX + 8 * math.sin(t * 0.4), -PY + 8 * math.cos(t * 0.33))
    scene(cv, t); cv.restore()
    cv.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(W / 2, H / 2, 1250, [C('#000000', 0), C('#000000', 0), C('#000000', 70)], [0, 0.7, 1])))
    if t < 3.1: hook_title(cv, t)
    progress(cv, t)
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
    sfx.mix(os.path.join(WORK, 'voice.wav'), EVENTS, os.path.join(WORK, 'mix.wav'))
    out = os.path.join(HERE, 'porte_4k.mp4'); hd = os.path.join(HERE, 'porte_1080p.mp4')
    n = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{OW_}x{OH_}', '-r', str(FPS), '-i', '-',
                           '-i', os.path.join(WORK, 'mix.wav'),
                           '-filter_complex', '[0:v]format=yuv420p,split=2[v4][vh];[vh]scale=1080:1920:flags=lanczos[v1]',
                           '-map', '[v4]', '-map', '1:a', '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '5.1', '-preset', 'slow', '-crf', '15',
                           '-maxrate', '25M', '-bufsize', '50M', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', out,
                           '-map', '[v1]', '-map', '1:a', '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.2', '-preset', 'slow', '-crf', '14',
                           '-maxrate', '20M', '-bufsize', '40M', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', hd],
                          stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for i, b in enumerate(pool.imap(frame, range(n), chunksize=2)):
            ff.stdin.write(b)
            if i % 300 == 0: print(i, '/', n, flush=True)
    ff.stdin.close(); ff.wait()
    print('ok')
