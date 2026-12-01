"""TOI VS TON CERVEAU #1 — « 3 h du matin ». Sketch : champ/contrechamp entre TOI (perso aux trois yeux, au lit) et le CERVEAU (personnage),
retours en arrière sur les souvenirs gênants, fait scientifique + question à la fin."""
import math, os, random, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ('01_nez', '02_tache_aveugle', '03_passe', '04_porte', ''): sys.path.insert(0, os.path.join(HERE, '..', d))
import nez as N
import tache as TA
import porte as PO
from nez import (W, H, SC, OW_, OH_, PX, PY, HERO, OTHER, FONT, clamp, back, hero, banded_sky, hill, striped_sun, dots, BIG,
                 opath, rect, pop, CREAM, GOLD, sym, OUT, P, C, mix, rad, circle, ease, ease_out, qmark, brain, skia, X)
from tache import BGS, INK
from porte import label
from video import figure
from acteur import actor
import numpy as np, subprocess
from multiprocessing import Pool

WORK = os.path.join(HERE, '..', 'work', 's1')
N.WORK = WORK; FPS = 30
TL = json.load(open(os.path.join(WORK, 'timeline.json')))          # [réplique, début, fin]
PINK = '#F2A0C0'
N.DUR = DUR = round(TL[-1][2] + 4.2, 2)
T = {k: (s, e) for k, s, e in TL}


def speaker(t):
    for k, s, e in TL:
        if s - 0.05 <= t < e + 0.15: return k[0]
    return None


# ---------------- sous-titres : couleur selon qui parle ----------------
N.KEYS = set()
WORDS = N.load_words()
for w in WORDS:
    if w[0] == 'ON' and w[1] < 2.0: w[0] = 'IL'
    w[3] = False
N.WORDS = WORDS
X.WORDS = []
def wt(word, after=0.0):
    for w in WORDS:
        if w[0] == word and w[1] >= after: return w[1]
    raise KeyError(word)


M2 = wt('LE', T['C2'][0]) - 0.05; B2 = wt('BON', M2); A2 = wt('TOI', B2)
M3 = wt("T'AS", T['C3'][0]) - 0.05; F3 = wt('DERRIÈRE', M3)
M4 = wt('CM2', T['C4'][0]) - 0.08; MA4 = wt('MAMAN', M4)
OFF = T['C5'][1] + 0.1; FACT = T['C5'][1] + 0.4; QUEST = T['C5'][1] + 1.9
CH = []
for k, s, e in TL:                                               # blocs coupés aux changements de réplique
    ws = [w for w in WORDS if s - 0.1 <= w[1] < e + 0.1 or (k == 'T3' and s <= w[1] < e + 0.45)]
    for w in ws:                                                 # on recale les mots sur la réplique (whisper décale parfois)
        if w[1] < s or w[1] > e - 0.25: w[1] = s + 0.02
    cur = []
    for i, w in enumerate(ws):
        cur.append(w)
        if w[4] or len(cur) >= 3 or i == len(ws) - 1:
            CH.append((k[0], cur)); cur = []
CHUNKS = []
for j, (who, c) in enumerate(CH):
    s = c[0][1]; nxt = CH[j + 1][1][0][1] if j + 1 < len(CH) else c[-1][2] + 0.5
    CHUNKS.append((s, min(nxt, c[-1][2] + 0.5), c, who))


def draw_text(cv, t):
    for s, e, c, who in CHUNKS:
        if s <= t < e: break
    else: return
    col = PINK if who == 'C' else CREAM
    f = skia.Font(FONT, 140); sp = f.measureText(' ')
    ws = [f.measureText(w[0]) for w in c]; tot = sum(ws) + sp * (len(c) - 1)
    if tot > 960: k = 960 / tot; f.setSize(140 * k); sp *= k; ws = [x * k for x in ws]; tot = 960
    fs = f.getSize(); x = W / 2 - tot / 2; y = N.TY + fs * 0.35
    for (w, ws_, we, kk, _), wd in zip(c, ws):
        if t >= ws_ - 0.02:
            age = t - ws_; sc = 0.8 + 0.2 * back(clamp(age / 0.18)) if age < 0.18 else 1.0
            cx = x + wd / 2
            cv.save(); cv.translate(cx, y - fs * 0.35); cv.scale(sc, sc); cv.translate(-cx, -(y - fs * 0.35))
            o = P(OUT, 255, stroke=fs * 0.16); o.setStrokeJoin(skia.Paint.kRound_Join)
            cv.drawString(w, x + fs * 0.03, y + fs * 0.07, f, o); cv.drawString(w, x, y, f, o); cv.drawString(w, x, y, f, P(col))
            cv.restore()
        x += wd + sp


# ---------------- personnages ----------------
def brain_char(cv, x, y, s, t, mood='mischief', talk=False, look=(0, 0)):
    """Le CERVEAU en personnage : yeux, sourcils, bouche qui parle."""
    bob = 8 * math.sin(t * 3)
    brain(cv, x, y + bob, s, t)
    yy = y + bob + 0.05 * s
    for k in (-1, 1):
        ex = x + k * 0.33 * s
        opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(ex - 0.17 * s, yy - 0.2 * s, ex + 0.17 * s, yy + 0.2 * s)), '#FFFFFF', 6)
        circle(cv, ex + look[0] * 0.06 * s, yy + look[1] * 0.06 * s, 0.08 * s, OUT); circle(cv, ex + look[0] * 0.06 * s - 0.03 * s, yy - 0.04 * s, 0.025 * s, '#FFFFFF')
        tilt = {'mischief': -0.12 * k, 'happy': 0.0, 'evil': 0.2 * k}.get(mood, 0)
        cv.drawLine(ex - 0.17 * s, yy - 0.3 * s + tilt * s, ex + 0.17 * s, yy - 0.3 * s - tilt * s, P(OUT, 255, stroke=0.05 * s))
    op = (0.5 + 0.5 * math.sin(t * 22)) if talk else 0.0
    mw = 0.32 * s; mh = 0.05 * s + 0.16 * s * op
    m = skia.Path(); m.moveTo(x - mw, yy + 0.32 * s); m.quadTo(x, yy + 0.32 * s + (0.18 * s if mood in ('mischief', 'happy', 'evil') else 0), x + mw, yy + 0.32 * s)
    m.quadTo(x, yy + 0.32 * s + 0.18 * s + mh, x - mw, yy + 0.32 * s); m.close()
    opath(cv, m, '#5A1E3E', 6)
    for k in (-1, 1):                                            # petits bras
        cv.drawLine(x + k * 0.9 * s, y + bob + 0.2 * s, x + k * 1.2 * s, y + bob + 0.05 * s + 0.1 * s * math.sin(t * 6 + k), P(OUT, 255, stroke=0.12 * s))
        cv.drawLine(x + k * 0.9 * s, y + bob + 0.2 * s, x + k * 1.2 * s, y + bob + 0.05 * s + 0.1 * s * math.sin(t * 6 + k), P(PINK, 255, stroke=0.07 * s))


def bedroom(cv, t, dark=1.0):
    cv.drawRect(BIG, P(mix('#1A1430', '#05040C', 0.3 * dark)))
    opath(cv, rect(700, 220, 300, 380, 20), '#0C1226', 10)                     # fenêtre
    cv.drawCircle(880, 330, 60, P('#E8E4F4')); cv.drawCircle(905, 315, 55, P('#0C1226'))
    for k in range(6): circle(cv, 730 + k * 45, 480 + 30 * math.sin(k * 2.1), 3, '#FFFFFF', 200)
    cv.drawLine(700, 410, 1000, 410, P(OUT, 255, stroke=10)); cv.drawLine(850, 220, 850, 600, P(OUT, 255, stroke=10))
    beam = skia.Path(); beam.moveTo(700, 600); beam.lineTo(1000, 600); beam.lineTo(760, 1900); beam.lineTo(240, 1900); beam.close()
    cv.drawPath(beam, P('#B8C8FF', 16))


def clock(cv, x, y, s, t, txt='03:00'):
    opath(cv, rect(x - s, y - s * 0.45, 2 * s, s * 0.9, 16), '#14101C', 8)
    f = skia.Font(FONT, s * 0.62); tw = f.measureText(txt)
    blink = (t % 1) < 0.6
    cv.drawString(txt if blink else txt.replace(':', ' '), x - tw / 2, y + s * 0.22, f, P('#FF4060'))


def bed(cv, t, y=1500):
    opath(cv, rect(60, y - 60, 960, 520, 40), '#3A2A58', 10)
    opath(cv, rect(120, y - 170, 380, 170, 60), '#E8E0F0', 8)                 # oreiller
    q = skia.Path(); q.moveTo(40, y + 40); q.cubicTo(300, y - 30, 700, y + 60, 1040, y + 10); q.lineTo(1040, y + 520); q.lineTo(40, y + 520); q.close()
    opath(cv, q, '#4A5A9A', 10)
    for k in range(5): cv.drawLine(120 + k * 200, y + 60, 160 + k * 200, y + 500, P('#3E4C88', 255, stroke=16))


def memory(cv, t, M, mood, draw_mem):
    """Avant M : le cerveau parle dans la chambre. À M : une bulle de pensée sort de sa tête et grandit jusqu'à remplir l'écran (le souvenir)."""
    bedroom(cv, t); brain_char(cv, PX, 1150, 300, t, mood, talk=speaker(t) == 'C')
    if t < M: return
    u = ease_out(clamp((t - M) / 0.4)); r = 60 + 2300 * u
    cl = skia.Path().addCircle(PX, 900, r * 0.62)
    for k in range(10):
        g = k * math.pi / 5; cl = skia.Op(cl, skia.Path().addCircle(PX + math.cos(g) * r * 0.55, 900 + math.sin(g) * r * 0.55, r * 0.4), skia.PathOp.kUnion_PathOp)
    cv.save(); cv.clipPath(cl, doAntiAlias=True); draw_mem(cv, t, t - M); cv.restore()
    if u < 1: cv.drawPath(cl, P(OUT, 255, stroke=14)); cv.drawPath(cl, P(CREAM, 255, stroke=6))


def flash_frame(cv, t, lt, tag):
    """Cadre « souvenir » : bord ondulé, teinte chaude, étiquette."""
    cv.drawRect(BIG, P('#F0C890', 26))
    a = 255
    for k in range(2):
        cv.drawRect(skia.Rect.MakeLTRB(26 + k * 18, 26 + k * 18, W - 26 - k * 18, H - 26 - k * 18), P(CREAM if k else OUT, a, stroke=10))
    opath(cv, rect(PX - 260, 200, 520, 90, 20), '#C0304A', 6)
    label(cv, PX, 262, tag, 50, CREAM)


# ---------------- plans ----------------
def s_c1(cv, t, lt):
    """C1 « Psst. T'es réveillé ? » : le cerveau penché au-dessus du perso endormi."""
    bedroom(cv, t); bed(cv, t)
    actor(cv, t, 310, 1310, 150, 'asleep')
    bed_cover = skia.Path(); bed_cover.moveTo(40, 1540); bed_cover.cubicTo(300, 1470, 700, 1560, 1040, 1510); bed_cover.lineTo(1040, 2100); bed_cover.lineTo(40, 2100); bed_cover.close()
    opath(cv, bed_cover, '#4A5A9A', 10)
    brain_char(cv, 680, 1080, 170, t, 'mischief', talk=speaker(t) == 'C', look=(-0.8, 0.5))
    for k in range(3): label(cv, 470 + k * 50, 1150 - k * 60 - (t * 40 % 30), 'z', 40 + k * 10, CREAM, 160)


def s_t1(cv, t, lt):
    """T1 « Il est trois heures du matin » : gros plan, yeux ouverts dans le noir, réveil 03:00."""
    bedroom(cv, t)
    actor(cv, t, PX, 1250, 330, 'sleepy' if lt < 0.4 else 'angry', talk=speaker(t) == 'T', look=(0.6, -0.2), tilt=-4)
    clock(cv, 830, 1720, 150, t)


def s_c2(cv, t, lt):
    """C2 « Tu te souviens quand | le serveur t'a dit bon appétit… et que t'as répondu toi aussi ? »"""
    def mem(cv, t, mt):
        banded_sky(cv, ['#5A3A2A', '#6A4430', '#7A4E36', '#8A583C', '#9A6242', '#AA6C48'], -600, 2000, t)
        opath(cv, rect(-50, 1350, W + 100, 70, 10), '#8A5A3A', 8)
        opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(200, 1300, 420, 1360)), '#F4EEE2', 5)
        figure(cv, 820, 1420, 230, '#F4EEE2'); opath(cv, rect(740, 1000, 160, 40, 6), OUT, 3)
        actor(cv, t, 300, 1050, 150, 'happy' if t < A2 + 0.55 else 'cringe', talk=A2 <= t < A2 + 0.55, look=(0.9, 0), pulse=clamp(1 - abs(t - A2 - 0.15) / 0.3))
        u1 = pop(t, B2, 0.3); u2 = pop(t, A2, 0.3)
        if u1 > 0:
            cv.save(); cv.translate(760, 1010); cv.scale(u1, u1); opath(cv, rect(-230, -70, 460, 140, 60), '#F4EEE2', 7); label(cv, 0, 24, 'BON APPÉTIT', 62, INK); cv.restore()
        if u2 > 0:
            cv.save(); cv.translate(330, 1560); cv.scale(u2, u2); opath(cv, rect(-200, -70, 400, 140, 60), GOLD, 7); label(cv, 0, 24, 'TOI AUSSI', 64, INK); cv.restore()
        flash_frame(cv, t, mt, 'IL Y A 6 ANS')
    memory(cv, t, M2, 'happy', mem)


def s_t2(cv, t, lt):
    """T2 « C'était il y a six ans ! » : il se redresse, exaspéré, bras en l'air."""
    bedroom(cv, t)
    actor(cv, t, PX, 1280, 260, 'angry', talk=speaker(t) == 'T', look=(-0.3, -0.4), arms='open', pulse=clamp(1 - lt / 0.3))
    clock(cv, 840, 1760, 120, t, '03:01')


def s_c3(cv, t, lt):
    """C3 « Et la fois où | t'as fait coucou à quelqu'un… qui faisait coucou à la personne derrière toi ? »"""
    def mem(cv, t, mt):
        banded_sky(cv, ['#3A4A6A', '#46587A', '#52668A', '#5E749A', '#6A82AA', '#7690BA'], -600, 2000, t)
        cv.drawRect(skia.Rect.MakeLTRB(-100, 1500, W + 100, H + 100), P('#3A3A4A'))
        figure(cv, 250, 1500, 130, '#E0B890')
        wav = 30 * math.sin(t * 12)
        cv.drawLine(285, 1330, 330 + wav, 1230, P(OUT, 255, stroke=20)); cv.drawLine(285, 1330, 330 + wav, 1230, P('#E0B890', 255, stroke=12))
        figure(cv, 900, 1560, 130, '#8FC8C0')
        froze = t > F3
        actor(cv, t, 560, 1250, 130, 'cringe' if froze else 'happy', look=(-1, 0), arms=None if froze else 'wave', tilt=8 if froze else 0, pulse=clamp(1 - abs(t - F3 - 0.1) / 0.25))
        if froze: qmark(cv, 700, 980, 140 * pop(t, F3, 0.3), 10, GOLD)
        flash_frame(cv, t, mt, 'IL Y A 3 ANS')
    memory(cv, t, M3, 'evil', mem)


def s_t3(cv, t, lt):
    """T3 « Arrête… » : il se cache sous la couette."""
    bedroom(cv, t); bed(cv, t, 1300)
    actor(cv, t, PX - 40, 1110, 170, 'cringe', talk=speaker(t) == 'T', tilt=-10)
    cov = skia.Path(); cov.moveTo(40, 1260); cov.cubicTo(250, 1250, 600, 1230, 1040, 1270); cov.lineTo(1040, 2100); cov.lineTo(40, 2100); cov.close()
    opath(cv, cov, '#4A5A9A', 10)
    for k in range(3): cv.drawLine(400 + k * 40, 1120, 420 + k * 40, 1170, P(OUT, 255, stroke=8))
    sh = 6 * math.sin(t * 40); cv.translate(sh, 0)


def s_c4(cv, t, lt):
    """C4 « Et en | CM2, quand t'as appelé la maîtresse maman ? »"""
    def mem(cv, t, mt):
        cv.drawRect(BIG, P('#E8DCC0'))
        opath(cv, rect(110, 380, 860, 420, 20), '#2E4A3A', 12); label(cv, PX, 620, '2 + 2 = 4', 90, CREAM)
        figure(cv, 900, 1180, 160, '#C86A8A')
        for k in range(5):
            x = 120 + k * 160; figure(cv, x, 1800, 80, ['#8FC8C0', '#E0B890', '#D89AAE', '#C8A8D8', '#A8C8E0'][k])
            if t > MA4 + 0.4: label(cv, x, 1660 - 10 * abs(math.sin(t * 10 + k)), 'HA', 40, INK)
        actor(cv, t, 360, 1300, 110, 'shock' if t > MA4 + 0.4 else 'happy', talk=MA4 <= t < MA4 + 0.4, look=(1, -0.3), arms='reach', pulse=clamp(1 - abs(t - MA4 - 0.45) / 0.25))
        u = pop(t, MA4, 0.3)
        if u > 0:
            cv.save(); cv.translate(420, 980); cv.scale(u, u); opath(cv, rect(-170, -70, 340, 140, 60), GOLD, 7); label(cv, 0, 24, 'MAMAN !', 70, INK); cv.restore()
        flash_frame(cv, t, mt, 'CM2')
    memory(cv, t, M4, 'evil', mem)


def s_t4(cv, t, lt):
    """T4 « Pourquoi tu me fais ça ?! » : gros plan qui tremble."""
    bedroom(cv, t)
    sh = 14 * math.sin(t * 50)
    actor(cv, t, PX + sh, 1250, 360, 'scream', talk=speaker(t) == 'T', look=(0, -0.6), pulse=clamp(1 - lt / 0.25))
    for k in range(10):
        g = k * math.pi / 5 + t; cv.drawLine(PX + math.cos(g) * 520, 1100 + math.sin(g) * 620, PX + math.cos(g) * 640, 1100 + math.sin(g) * 760, P(CREAM, 200, stroke=10))


def s_c5(cv, t, lt):
    """C5 « Bonne nuit ! » : le cerveau, ravi, coupe la lumière… et le fait s'affiche."""
    bedroom(cv, t, dark=1.0)
    brain_char(cv, PX, 1150, 300, t, 'happy', talk=speaker(t) == 'C', look=(0, 0.2))
    if t > OFF:
        a = clamp((t - OFF) / 0.3); cv.drawRect(BIG, P('#000000', int(200 * a)))
    if t > FACT:                                                 # fait + question
        a = clamp((t - FACT) / 0.4)
        opath(cv, rect(80, 820, 920, 420, 40), '#F4EEE2', 8) if a > 0 else None
        for i, l in enumerate(('La nuit, plus rien ne distrait', 'ton cerveau… alors il ressort', 'les souvenirs chargés', "d'émotion.")):
            label(cv, PX, 920 + i * 85, l, 56, INK, int(255 * a))
    if t > QUEST:
        u = pop(t, QUEST, 0.4); cv.save(); cv.translate(PX, 1480); cv.scale(u, u); cv.rotate(-3)
        opath(cv, rect(-460, -130, 920, 260, 40), GOLD, 9); label(cv, 0, -10, 'ET TOI, IL TE', 84, INK); label(cv, 0, 90, 'RESSORT QUOI ?', 84, INK); cv.restore()


SC_FNS = {'C1': s_c1, 'T1': s_t1, 'C2': s_c2, 'T2': s_t2, 'C3': s_c3, 'T3': s_t3, 'C4': s_c4, 'T4': s_t4, 'C5': s_c5}
DIRS_SEQ = [None, 'pan_r', 'pan_l', 'pan_r', 'pan_l', 'pan_d', 'pan_u', 'pan_r', 'pan_l']
SCENES = [(0.0 if i == 0 else (TL[i - 1][2] + s) / 2, SC_FNS[k], DIRS_SEQ[i]) for i, (k, s, e) in enumerate(TL)]
N.SCENES = SCENES; PO.SCENES = SCENES
N.TW = 0.2; TW = 0.2; PO.TW = 0.2
_ds = TA._ds; N.draw_scene = _ds


def hook_title(cv, t):
    a = 1.0 if t < 1.25 else max(0.0, 1 - (t - 1.25) / 0.25)
    s = 1 + 0.04 * math.sin(t * 5)
    cv.save(); cv.translate(W / 2, 330); cv.scale(s, s)
    label(cv, 0, -40, 'TOI VS TON CERVEAU', 64, CREAM, int(255 * a))
    f = skia.Font(FONT, 190); txt = '3H DU MATIN'; tw = f.measureText(txt)
    if tw > 980: f.setSize(190 * 980 / tw); tw = 980
    o = P(OUT, int(255 * a), stroke=f.getSize() * 0.17); o.setStrokeJoin(skia.Paint.kRound_Join)
    cv.drawString(txt, -tw / 2 + 4, 158, f, o); cv.drawString(txt, -tw / 2, 150, f, o); cv.drawString(txt, -tw / 2, 150, f, P(GOLD, int(255 * a)))
    cv.restore()


EVENTS = [(0.0, 'whoosh', 0.3)] + [(k * 1.0, 'click', 0.25) for k in range(4)]          # tic-tac de la nuit
for s0, _, kind in SCENES[1:]:
    if kind: EVENTS.append((s0 - TW + 0.03, 'whoosh', 0.4))
EVENTS += [(T['T1'][0] + 0.1, 'beep', 0.5), (T['T1'][0] + 0.6, 'beep', 0.5),
           (M2, 'rise', 0.5), (B2, 'pop', 0.6), (A2, 'pop', 0.8), (A2 + 0.5, 'boing', 0.6),
           (T['T2'][0], 'impact', 0.5), (M3, 'rise', 0.5), (F3, 'powerdown', 0.6), (F3 + 0.05, 'pop', 0.6),
           (T['T3'][0], 'blink', 0.5), (M4, 'rise', 0.5), (MA4, 'pop', 0.9), (MA4 + 0.4, 'sparkle', 0.5),
           (T['T4'][0], 'impact', 0.9), (OFF, 'click', 0.9), (FACT, 'ding', 0.5), (QUEST, 'pop', 0.8)]


def frame(fi):
    t = fi / FPS
    surf = skia.Surface(OW_, OH_); cv = surf.getCanvas(); cv.scale(SC, SC)
    cv.save(); cv.translate(PX, PY); cv.rotate(0.3 * math.sin(t * 0.35)); cv.scale(1.03, 1.03); cv.translate(-PX + 8 * math.sin(t * 0.4), -PY + 8 * math.cos(t * 0.33))
    PO.scene(cv, t); cv.restore()
    cv.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(W / 2, H / 2, 1250, [C('#000000', 0), C('#000000', 0), C('#000000', 70)], [0, 0.7, 1])))
    if t < 1.5: hook_title(cv, t)
    if t < TL[-1][2] + 0.4: draw_text(cv, t)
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
    sfx.mix(os.path.join(WORK, 'voice.wav'), EVENTS, os.path.join(WORK, 'mix.wav'), level=0.28)
    out = os.path.join(HERE, 's01_3h_4k.mp4'); hd = os.path.join(HERE, 's01_3h_1080p.mp4')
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
