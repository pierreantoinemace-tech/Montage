"""ÇA EXISTE VRAIMENT #1 — le lac Natron. Palette vive (rouge, blanc de sel, turquoise, rose) pour la 1re image ; tampon final « ÇA EXISTE VRAIMENT »."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ('../../cerveau/01_nez', '../../cerveau/02_tache_aveugle', '../../cerveau/03_passe', '../../cerveau/04_porte', '../../cerveau'):
    sys.path.insert(0, os.path.join(HERE, d))
import nez as N
import tache as TA
import porte as PO
from nez import (W, H, SC, OW_, OH_, PX, PY, HERO, FONT, clamp, back, hero, banded_sky, hill, striped_sun, dots, BIG,
                 opath, rect, pop, CREAM, GOLD, sym, OUT, P, C, mix, rad, circle, ease, ease_out, skia, X)
from porte import label
from acteur import actor
import numpy as np, subprocess
from multiprocessing import Pool

WORK = os.path.join(HERE, '..', '..', 'cerveau', 'work', 'e1')
N.WORK = WORK; FPS = 30
N.KEYS = {'LAC', 'STATUES', 'NATRON', 'TANZANIE', 'SALÉE', 'ALCALINE', 'BRÛLE', 'SOIXANTE', 'DEGRÉS', 'POURRISSENT', 'SEL', 'FIGE',
          'TOUJOURS', 'PIERRE', 'ROUGE', 'MILLIARDS', 'POISON', 'FOU', 'MILLIONS', 'FLAMANTS', 'ROSES', 'PETITS', 'PRÉDATEUR'}
FIX = {'STATUT': 'STATUES', 'STATUTS': 'STATUES', 'FIGENT': 'FIGE', '60': 'SOIXANTE', 'LEUR': 'LEURS', 'PETIT': 'PETITS', 'MICRO-ORGANISMES': 'MICRO-ORGANISMES'}
WORDS = []
for w in N.load_words():
    if w[1] > 26.6: continue                                     # hallucination de fin de transcription
    if w[0] == 'EN' and WORDS and WORDS[-1][0] == 'FLAMMES': continue
    if w[0] == 'ROSE' and WORDS and WORDS[-1][0] == 'FLAMMES':
        WORDS[-1][0] = 'FLAMANTS'; w[0] = 'ROSES'
    w[0] = FIX.get(w[0], w[0]); w[3] = w[0] in N.KEYS; WORDS.append(w)
N.WORDS = WORDS
X.WORDS = [(w, s, k) for w, s, e, k, b in WORDS]


def _w(word, after=0.0):
    for w in WORDS:
        if w[0] == word and w[1] >= after: return w
    raise KeyError(word)


A = {}
A['carte'] = _w("C'EST")[1]; A['brule'] = _w('SON')[1]; A['temp'] = _w('ET', _w('PEAU')[1])[1]; A['oiseau'] = _w('LES', A['temp'] + 1)[1]
A['fige'] = _w('LE', A['oiseau'])[1]; A['statues'] = _w('COMME')[1]; A['micro'] = _w('ET', A['statues'])[1]; A['flamants'] = _w('MAIS')[1]
A['pred'] = _w('PARCE')[1]
BRULE = _w('BRÛLE')[1] + 0.2; TAP = _w('STATUES', A['statues'])[1]; POISON = _w('POISON')[1]; PRED = _w('PRÉDATEUR')[1]
STAMP = _w('SUIVRE')[2] + 0.15
N.DUR = DUR = round(STAMP + 4.3, 2)
N.CHUNKS = [c for c in N.make_chunks() if A['carte'] - 0.2 <= c[0] < STAMP]
TW = 0.14


def S0(k): return A[k] - TW


RED = ['#7A1A1E', '#A4262A', '#C83A30', '#DE5A36', '#EC7E44', '#F4A256']
SKY = ['#1E7A8C', '#2A92A0', '#46AAB0', '#6CC0BC', '#9AD4C4', '#C8E4CC']
SALT = '#F4F0E6'; PINKF = '#F27A9A'


def wt(word, after=0.0):
    for w in WORDS:
        if w[0] == word and w[1] >= after: return w[1]
    return after


# ---------------- éléments ----------------
def lake(cv, t, y0=1150, cols=RED):
    banded_sky(cv, SKY, -600, y0 + 20, t)
    hill(cv, y0 - 30, 40, 0.004, 0.5, '#6A5A7A', '#76668A', t, n=3)        # montagnes au loin
    cv.drawRect(skia.Rect.MakeLTRB(-600, y0, W + 600, H + 600), P(shader=N.lin(0, y0, 0, H, [C(c) for c in cols])))
    for k in range(14):                                          # reflets / croûte de sel
        y = y0 + 40 + k * 60 + 10 * math.sin(t + k)
        x0 = (k * 173 + t * 20) % (W + 400) - 200
        cv.drawLine(x0, y, x0 + 140 + 60 * (k % 3), y, P(SALT, 90, stroke=6))
    for k in range(10):                                          # vapeur
        u = (t * 0.15 + k / 10) % 1; x = (k * 137) % W
        cv.drawOval(skia.Rect.MakeLTRB(x - 60, y0 - 40 - u * 300, x + 60, y0 + 20 - u * 300), P('#FFFFFF', int(60 * (1 - u))))


def flamingo(cv, x, y, s, t, col=PINKF, stone=False, fly=False, ph=0.0, flip=1):
    """Flamant rose (debout ou en vol). stone=True : statue de sel."""
    cv.save(); cv.translate(x, y); cv.scale(flip, 1)
    body = col if not stone else '#E8E2D6'; dark = mix(body, '#000000', 0.25)
    if fly:
        flap = math.sin(t * 8 + ph)
        for lx in (0.0, 0.06): cv.drawLine(-0.4 * s, lx * s, -1.6 * s, 0.1 * s + lx * s, P(OUT, 255, stroke=0.05 * s + 4))
        for lx in (0.0, 0.06): cv.drawLine(-0.4 * s, lx * s, -1.6 * s, 0.1 * s + lx * s, P('#E0607A', 255, stroke=0.05 * s))
        nk = skia.Path(); nk.moveTo(0.35 * s, -0.02 * s); nk.lineTo(1.3 * s, -0.12 * s)
        cv.drawPath(nk, P(OUT, 255, stroke=0.1 * s + 7)); cv.drawPath(nk, P(body, 255, stroke=0.1 * s))
        opath(cv, skia.Path().addCircle(1.35 * s, -0.13 * s, 0.1 * s), body, 4)
        bk = skia.Path(); bk.moveTo(1.42 * s, -0.17 * s); bk.quadTo(1.7 * s, -0.12 * s, 1.62 * s, 0.05 * s); bk.lineTo(1.45 * s, -0.08 * s); bk.close()
        opath(cv, bk, '#2A1A2A', 3)
        opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(-0.55 * s, -0.17 * s, 0.5 * s, 0.17 * s)), body, 5)
        for side, sh in ((-1, 0.0), (1, 0.15)):
            tipx, tipy = 0.05 * s + sh * s, -1.05 * s * flap * side
            wg = skia.Path(); wg.moveTo(-0.25 * s, -0.02 * s); wg.quadTo(-0.1 * s, tipy * 0.6, tipx, tipy); wg.quadTo(0.35 * s, tipy * 0.5, 0.3 * s, 0.0); wg.close()
            opath(cv, wg, body if side > 0 else mix(body, '#000000', 0.15), 4)
            tp = skia.Path(); tp.moveTo(tipx, tipy); tp.lineTo(tipx - 0.18 * s, tipy * 0.75); tp.lineTo(tipx + 0.12 * s, tipy * 0.72); tp.close()
            opath(cv, tp, '#1A1020', 3)
    else:
        for lx in (-0.05, 0.08): cv.drawLine(lx * s, 0.2 * s, lx * s + 0.05 * s * (lx > 0), 1.6 * s, P(OUT, 255, stroke=0.05 * s))
        opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(-0.5 * s, -0.2 * s, 0.4 * s, 0.3 * s)), body, 5)
        nk = skia.Path(); nk.moveTo(0.3 * s, 0); nk.cubicTo(0.7 * s, -0.4 * s, 0.1 * s, -0.8 * s, 0.45 * s, -1.25 * s)
        cv.drawPath(nk, P(OUT, 255, stroke=0.11 * s + 7)); cv.drawPath(nk, P(body, 255, stroke=0.11 * s))
        opath(cv, skia.Path().addCircle(0.48 * s, -1.3 * s, 0.12 * s), body, 4)
        bk = skia.Path(); bk.moveTo(0.55 * s, -1.35 * s); bk.quadTo(0.8 * s, -1.3 * s, 0.75 * s, -1.1 * s); bk.lineTo(0.58 * s, -1.22 * s); bk.close()
        opath(cv, bk, OUT if not stone else '#BEB6A8', 3)
        if not stone: circle(cv, 0.5 * s, -1.33 * s, 0.025 * s, OUT)
        if stone:                                                # fissures + cristaux de sel
            for k in range(6): cv.drawLine(-0.4 * s + k * 0.13 * s, -0.1 * s, -0.35 * s + k * 0.13 * s, 0.2 * s, P('#B8B0A0', 255, stroke=3))
    cv.restore()


def crystals(cv, x, y, r, t, n=14, grow=1.0, seed=3):
    rnd = random.Random(seed)
    for k in range(n):
        g = rnd.uniform(0, 6.28); d = rnd.uniform(0, r); h = rnd.uniform(20, 60) * grow
        cx, cy = x + math.cos(g) * d, y + math.sin(g) * d * 0.5
        p = skia.Path(); p.moveTo(cx, cy - h); p.lineTo(cx + h * 0.3, cy); p.lineTo(cx, cy + h * 0.2); p.lineTo(cx - h * 0.3, cy); p.close()
        opath(cv, p, SALT, 3)


def big_title(cv, t, lines, y=330, a=1.0):
    s = 1 + 0.03 * math.sin(t * 5)
    cv.save(); cv.translate(W / 2, y); cv.scale(s, s)
    for i, (txt, col, size) in enumerate(lines):
        f = skia.Font(FONT, size); tw = f.measureText(txt)
        if tw > 980: f.setSize(size * 980 / tw); tw = 980
        yy = i * f.getSize() * 1.05
        o = P(OUT, int(255 * a), stroke=f.getSize() * 0.17); o.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawString(txt, -tw / 2 + 4, yy + 8, f, o); cv.drawString(txt, -tw / 2, yy, f, o); cv.drawString(txt, -tw / 2, yy, f, P(col, int(255 * a)))
    cv.restore()


# ---------------- scènes ----------------
def s_hook(cv, t, lt):
    """Frame 0 : lac rouge vif, statue de flamant blanche au premier plan."""
    lake(cv, t)
    z = 1.0 + 0.12 * ease(clamp(lt / 2.7))
    cv.save(); cv.translate(PX, 1500); cv.scale(z, z); cv.translate(-PX, -1500)
    crystals(cv, 560, 1620, 300, t, 20, 1.0)
    flamingo(cv, 520, 1560, 260, t, stone=True)
    cv.restore()


def s_carte(cv, t, lt):
    """« C'est le lac Natron, en Tanzanie » : un globe, l'Afrique, une épingle qui tombe."""
    cv.drawRect(BIG, P('#0E2A3A')); dots(cv, 7, 140, (-100, -100, W + 100, H), '#BFE6FF')
    cx, cy, r = PX, 1150, 420
    opath(cv, skia.Path().addCircle(cx, cy, r), '#2A7AAA', 10)
    cv.save(); cv.clipPath(skia.Path().addCircle(cx, cy, r), doAntiAlias=True)
    af = skia.Path(); pts = [(-0.35, -0.55), (0.05, -0.6), (0.25, -0.35), (0.45, -0.2), (0.35, 0.05), (0.2, 0.25), (0.12, 0.55), (-0.02, 0.62),
                             (-0.1, 0.3), (-0.18, 0.05), (-0.4, -0.05), (-0.55, -0.25), (-0.5, -0.45)]
    af.moveTo(cx + pts[0][0] * r, cy + pts[0][1] * r)
    for px_, py_ in pts[1:]: af.lineTo(cx + px_ * r, cy + py_ * r)
    af.close(); opath(cv, af, '#E0B060', 7)
    cv.restore()
    u = clamp((lt - 0.2) / 0.4); px_, py_ = cx + 0.24 * r, cy - 0.02 * r
    pin_y = py_ - 300 * (1 - ease_out(u))
    pin = skia.Path(); pin.moveTo(px_, pin_y); pin.cubicTo(px_ - 30, pin_y - 40, px_ - 50, pin_y - 70, px_ - 50, pin_y - 100)
    pin.cubicTo(px_ - 50, pin_y - 135, px_ + 50, pin_y - 135, px_ + 50, pin_y - 100); pin.cubicTo(px_ + 50, pin_y - 70, px_ + 30, pin_y - 40, px_, pin_y); pin.close()
    opath(cv, pin, '#E8304A', 6); circle(cv, px_, pin_y - 100, 18, CREAM)
    if lt > 0.8:
        a = int(255 * clamp((lt - 0.8) / 0.3))
        opath(cv, rect(PX - 270, 1640, 540, 120, 30), '#F4EEE2', 7); label(cv, PX, 1720, 'TANZANIE', 70, '#1A1426', a)
    actor(cv, t, 860, 1505, 100, 'happy', look=(-0.8, -0.8), arms='reach', legs=True)


def s_brule(cv, t, lt):
    """« si salée et si alcaline qu'elle brûle la peau » : le perso trempe un bâton dans l'eau… qui grésille et fond ; il recule d'un bond."""
    lake(cv, t, 1050)
    sh = skia.Path(); sh.moveTo(-100, 1380); sh.cubicTo(250, 1340, 420, 1420, 520, 1520); sh.lineTo(520, 2200); sh.lineTo(-100, 2200); sh.close()
    opath(cv, sh, '#E8DCC4', 8)
    J = BRULE - S0('brule')
    jump = ease_out(clamp((lt - J) / 0.3)); hx = 330 - 110 * jump
    actor(cv, t, hx, 1347 - 40 * math.sin(math.pi * jump), 150, 'shock' if lt > J else 'neutral', look=(1, 0.6) if lt < J else (0.8, 0.2),
          arms='reach' if lt < J else 'open', pulse=clamp(1 - abs(lt - J - 0.1) / 0.25), tilt=-12 * jump, legs=True, walk=1.0 if 0 < lt - J < 0.3 else 0.0)
    if lt < J:                                                 # le bâton, de la main jusque dans l'eau, qui fond par le bout
        melt = clamp((lt - 0.4) / max(0.3, J - 0.4))
        x0, y0 = hx + 1.75 * 150, 1300 + 0.45 * 150; x1, y1 = 720 - 60 * melt, 1560 - 40 * melt
        cv.drawLine(x0, y0, x1, y1, P(OUT, 255, stroke=26)); cv.drawLine(x0, y0, x1, y1, P('#9A6A3A', 255, stroke=16))
        if lt > 0.6:
            for k in range(8):                                   # grésillement + fumée
                u = (t * 1.6 + k / 8) % 1
                cv.drawCircle(x1 + 30 * math.sin(k * 2.1 + t * 5), y1 - u * 260, 12 + 30 * u, P('#FFFFFF', int(150 * (1 - u))))
            for k in range(6): circle(cv, x1 + 50 * math.cos(k + t * 9), y1 + 20 * math.sin(k * 1.7 + t * 9), 10, SALT, 220)
    else:
        cv.save(); cv.translate(700, 1620); cv.rotate(70); cv.drawLine(-60, 0, 60, 0, P(OUT, 255, stroke=26)); cv.drawLine(-60, 0, 60, 0, P('#9A6A3A', 255, stroke=16)); cv.restore()
        label(cv, hx + 180, 1050, 'AÏE !', 90, '#FFD23A')


def s_temp(cv, t, lt):
    """« jusqu'à soixante degrés » : un œuf cuit tout seul sur une pierre au bord du lac ; le perso dégouline de sueur et s'évente."""
    lake(cv, t, 1200)
    striped_sun(cv, 820, 380, 180 + 10 * math.sin(t * 4), t, ['#FFB03A', '#FFC85A', '#FFDC80', '#FFEEB0'])
    for k in range(7):                                           # air qui ondule de chaleur
        y = 700 + k * 90; p = skia.Path(); p.moveTo(-50, y)
        for x in range(-50, W + 60, 30): p.lineTo(x, y + 12 * math.sin(x * 0.02 + t * 6 + k))
        cv.drawPath(p, P('#FFFFFF', 50, stroke=6))
    sh = skia.Path(); sh.moveTo(-100, 1480); sh.cubicTo(300, 1430, 700, 1500, 1200, 1460); sh.lineTo(1200, 2200); sh.lineTo(-100, 2200); sh.close()
    opath(cv, sh, '#E8DCC4', 8)
    opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(600, 1560, 1000, 1720)), '#8A7A6A', 8)            # pierre brûlante
    cook = ease(clamp(lt / 1.4))
    eg = skia.Path()
    for k in range(9):
        g = k * 2 * math.pi / 9; r = 120 + 25 * math.sin(k * 2.7)
        (eg.moveTo if k == 0 else eg.lineTo)(800 + math.cos(g) * r * (0.6 + 0.4 * cook), 1610 + math.sin(g) * r * 0.45 * (0.6 + 0.4 * cook))
    eg.close(); opath(cv, eg, mix('#F8F0E0', '#FFFFFF', cook), 5); opath(cv, skia.Path().addCircle(800, 1600, 42), '#FFB020', 5)
    for k in range(6):
        u = (t * 1.3 + k / 6) % 1; cv.drawCircle(720 + k * 35, 1560 - u * 220, 10 + 20 * u, P('#FFFFFF', int(140 * (1 - u))))
    label(cv, 800, 1420, f'{int(25 + 35 * cook)} °C', 130, '#FFD23A')
    actor(cv, t, 300, 1347, 150, 'cringe', look=(1, 0.5), arms='wave', legs=True)
    for k in range(3):                                           # gouttes de sueur
        u = (t * 1.2 + k / 3) % 1; circle(cv, 200 + k * 90, 1100 + u * 250, 14, '#9FE0FF', int(255 * (1 - u)))


def s_oiseau(cv, t, lt):
    """« Les oiseaux qui y meurent ne pourrissent pas » : un flamant couché sur la rive."""
    lake(cv, t, 1000)
    shore = skia.Path(); shore.moveTo(-100, 1450); shore.cubicTo(300, 1380, 700, 1480, 1200, 1400); shore.lineTo(1200, 2200); shore.lineTo(-100, 2200); shore.close()
    opath(cv, shore, '#E8DCC4', 8)
    cv.save(); cv.translate(PX, 1560); cv.rotate(-80); flamingo(cv, 0, 0, 220, t, col=mix(PINKF, '#E8E2D6', 0.3)); cv.restore()
    actor(cv, t, 860, 1473, 110, 'sad', look=(-0.8, 0.4), legs=True)


def s_fige(cv, t, lt):
    """« Le sel les recouvre… et les fige pour toujours » : les cristaux poussent, le rose devient pierre."""
    cv.drawRect(BIG, P('#3A2E3E'))
    g = ease(clamp(lt / 2.2))
    cv.save(); cv.translate(PX - 40, 1450)
    flamingo(cv, 0, 0, 330, t, col=mix(PINKF, '#E8E2D6', g), stone=g > 0.85)
    cv.restore()
    crystals(cv, PX, 1650, 420, t, 30, g, seed=8)
    for k in range(int(12 * g)):
        rnd = random.Random(k); sym(cv, 'star4', rnd.uniform(150, 930), rnd.uniform(800, 1700), 22, t * 40, '#FFFFFF', t)


def s_statues(cv, t, lt):
    """« Comme des statues de pierre » : le perso marche entre les statues… et en tapote une : TOC."""
    lake(cv, t, 1050)
    shore = skia.Path(); shore.moveTo(-100, 1500); shore.cubicTo(300, 1450, 700, 1520, 1200, 1470); shore.lineTo(1200, 2200); shore.lineTo(-100, 2200); shore.close()
    opath(cv, shore, '#E8DCC4', 8)
    for k, (x, sc_) in enumerate(((150, 130), (430, 160), (900, 120))):
        flamingo(cv, x, 1480, sc_, t, stone=True, flip=-1 if k % 2 else 1)
    TP = TAP - S0('statues')
    x = 520 + 180 * ease_out(clamp(lt / max(0.3, TP)))
    tap = lt > TP
    actor(cv, t, x, 1347, 150, 'shock' if tap else 'neutral', look=(1, 0) if tap else (0.6, 0.2), arms='reach' if tap else None, pulse=clamp(1 - abs(lt - TP - 0.1) / 0.2), legs=True, walk=0.0 if tap else 1.0)
    if tap:
        u = pop(lt, TP + 0.05, 0.25); cv.save(); cv.translate(820, 1000); cv.scale(u, u); cv.rotate(-10); label(cv, 0, 0, 'TOC TOC', 80, '#FFD23A'); cv.restore()


def s_microbes(cv, t, lt):
    """« des milliards de micro-organismes… qui adorent ce poison » : au microscope, de petites bestioles rouges qui dansent."""
    cv.drawRect(BIG, P('#14101C'))
    cx, cy, r = PX, 1150, 470
    cv.save(); cv.clipPath(skia.Path().addCircle(cx, cy, r), doAntiAlias=True)
    cv.drawRect(BIG, P('#F0B090'))
    rnd = random.Random(9)
    for k in range(34):
        x = cx + rnd.uniform(-r, r) + 30 * math.sin(t * rnd.uniform(0.5, 1.5) + k); y = cy + rnd.uniform(-r, r) + 30 * math.cos(t * rnd.uniform(0.5, 1.5) + k)
        s = rnd.uniform(18, 46); col = rnd.choice(['#C8302E', '#E04A3A', '#B02040', '#E86A3A'])
        cv.save(); cv.translate(x, y); cv.rotate(t * 30 + k * 20)
        opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(-s, -s * 0.55, s, s * 0.55)), col, 4)
        if s > 30:
            for e in (-1, 1): circle(cv, s * 0.3, e * s * 0.18, s * 0.12, '#FFFFFF'); circle(cv, s * 0.33, e * s * 0.18, s * 0.06, OUT)
        cv.restore()
    cv.restore()
    cv.drawCircle(cx, cy, r, P(OUT, 255, stroke=40)); cv.drawCircle(cx, cy, r, P('#8A8AA0', 255, stroke=24))
    actor(cv, t, 870, 1505, 100, 'shock', look=(-0.7, -0.9), legs=True)
    PZ = POISON - S0('micro')
    if lt > PZ:
        u = pop(lt, PZ, 0.4); cv.save(); cv.translate(PX, 1760); cv.scale(u, u)
        opath(cv, rect(-200, -60, 400, 120, 30), '#1A1426', 6); label(cv, 0, 22, '☠ POISON'.replace('☠ ', ''), 64, '#7AE8A0'); cv.restore()


def s_flamants(cv, t, lt):
    """« des millions de flamants roses viennent y faire leurs petits » : le ciel devient rose, nuée de flamants, nids et poussins."""
    pink_sky = ['#E86A8A', '#F08AA0', '#F4A8B4', '#F8C4C4', '#FADCCC', '#FCECD8']
    banded_sky(cv, pink_sky, -600, 1180, t)
    striped_sun(cv, 760, 820, 200, t, ['#FFD0A0', '#FFDCB4', '#FFE8C8'])
    cv.drawRect(skia.Rect.MakeLTRB(-600, 1180, W + 600, H + 600), P(shader=N.lin(0, 1180, 0, H, [C(c) for c in RED])))
    rnd = random.Random(11); n = int(10 + 40 * ease(clamp(lt / 3.0)))
    for k in range(n):
        x = (rnd.uniform(-200, W + 200) + t * rnd.uniform(60, 140)) % (W + 400) - 200; y = rnd.uniform(300, 1050)
        flamingo(cv, x, y, rnd.uniform(45, 95), t, fly=True, ph=k)
    for k in range(5):                                           # nids de boue + poussins
        x = 140 + k * 200; y = 1520 + 40 * (k % 2)
        opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(x - 80, y - 30, x + 80, y + 30)), '#8A6A5A', 5)
        if lt > 2.0:
            u = pop(lt, 2.0 + k * 0.15, 0.3); cv.save(); cv.translate(x, y - 40); cv.scale(u, u)
            opath(cv, skia.Path().addCircle(0, 0, 34), '#D8D4CC', 4); circle(cv, 12, -6, 5, OUT); cv.restore()
    for k in range(3): flamingo(cv, 200 + k * 330, 1820, 130, t, flip=-1 if k % 2 else 1)
    if lt < 5: actor(cv, t, 540, 1410, 130, 'shock' if lt < 1.5 else 'happy', look=(0.2, -1.0), arms='open', tilt=4 * math.sin(t * 2), legs=True)


def s_predateur(cv, t, lt):
    """« Parce qu'ici… aucun prédateur n'ose les suivre » : une hyène s'arrête au bord de l'eau rouge… et fait demi-tour."""
    lake(cv, t, 1250)
    shore = skia.Path(); shore.moveTo(-100, 1300); shore.lineTo(380, 1300); shore.cubicTo(420, 1500, 300, 1800, 250, 2200); shore.lineTo(-100, 2200); shore.close()
    opath(cv, shore, '#C8A878', 8)
    PR = PRED - S0('pred')
    back_ = clamp((lt - PR) / 0.6); x = 230 + 120 * ease_out(clamp(lt / 1.0)) - 160 * back_
    cv.save(); cv.translate(x, 1420); cv.scale(-1 if back_ > 0.5 else 1, 1)
    fur = '#B08A5A'; dk = '#6A4A2A'
    for k, (lx, ln) in enumerate(((-110, 150), (-70, 150), (70, 190), (110, 190))):            # pattes (avant plus longues)
        cv.drawLine(lx, 0, lx + 6 * math.sin(t * 8 + k), ln, P(OUT, 255, stroke=26)); cv.drawLine(lx, 0, lx + 6 * math.sin(t * 8 + k), ln, P(fur, 255, stroke=16))
    body = skia.Path(); body.moveTo(-160, 10); body.cubicTo(-150, -70, 40, -130, 130, -60); body.cubicTo(170, -20, 140, 60, 60, 60); body.cubicTo(-40, 70, -150, 70, -160, 10); body.close()
    opath(cv, body, fur, 7)
    for k in range(7): circle(cv, -110 + k * 35, -10 + 18 * math.sin(k * 2.3), 10, dk)
    mane = skia.Path(); mane.moveTo(-40, -90); mane.quadTo(60, -140, 130, -70); mane.lineTo(110, -50); mane.quadTo(50, -100, -30, -70); mane.close(); opath(cv, mane, dk, 4)
    tail = skia.Path(); tail.moveTo(-155, 0); tail.quadTo(-210, 40, -200, 110); cv.drawPath(tail, P(OUT, 255, stroke=18)); cv.drawPath(tail, P(dk, 255, stroke=10))
    head = skia.Path(); head.moveTo(110, -90); head.cubicTo(170, -140, 240, -110, 260, -60); head.lineTo(250, -30); head.cubicTo(200, -20, 150, -20, 120, -40); head.close()
    opath(cv, head, fur, 7); circle(cv, 255, -52, 12, OUT); circle(cv, 190, -90, 9, '#FFE680'); circle(cv, 192, -90, 4, OUT)
    for ex in (140, 170): opath(cv, skia.Path().addCircle(ex, -135, 24), fur, 5)
    if back_ > 0.2: label(cv, 0, -230, '!', 120, '#E8304A')
    cv.restore()
    for k in range(4): flamingo(cv, 620 + k * 120, 1380 + 30 * (k % 2), 90, t, flip=-1)
    actor(cv, t, 800, 1442, 120, 'smug', look=(-1, 0), arms='wave' if lt > PR + 0.1 else None, legs=True)


from PIL import Image as _Img
_photo = np.array(_Img.open(os.path.join(HERE, 'vrai_lac_natron_NASA.jpg')).convert('RGBA'), np.uint8)
PHOTO = skia.Image.fromarray(_photo)


def s_final(cv, t, lt):
    """La vraie image (NASA) en plein écran, lent zoom, puis le tampon « ÇA EXISTE VRAIMENT »."""
    cv.drawRect(BIG, P('#000000'))
    z = 1.0 + 0.08 * lt; iw, ih = PHOTO.width(), PHOTO.height()
    sc = max(W / iw, H / ih) * z
    cv.save(); cv.translate(PX, PY); cv.scale(sc, sc); cv.translate(-iw / 2, -ih / 2)
    cv.drawImage(PHOTO, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)); cv.restore()
    a = int(255 * clamp(lt / 0.3))
    opath(cv, rect(PX - 330, 240, 660, 130, 30), '#1A1426', 6) if a > 200 else None
    label(cv, PX, 330, 'EN VRAI 👀'.replace(' 👀', ''), 96, GOLD, a)
    label(cv, PX, 1860, 'Image : NASA', 34, CREAM, a)
    u = clamp((lt - 1.1) / 0.25)
    if u > 0:
        sc2 = 1.8 - 0.8 * ease_out(u); aa = int(255 * min(1, u * 2))
        cv.save(); cv.translate(PX, 1250); cv.rotate(-8); cv.scale(sc2, sc2)
        cv.drawRoundRect(skia.Rect.MakeLTRB(-440, -150, 440, 150), 30, 30, P('#000000', int(aa * 0.35)))
        cv.drawRoundRect(skia.Rect.MakeLTRB(-440, -150, 440, 150), 30, 30, P('#E8304A', aa, stroke=22))
        cv.drawRoundRect(skia.Rect.MakeLTRB(-410, -120, 410, 120), 20, 20, P('#E8304A', aa, stroke=8))
        label(cv, 0, -10, 'ÇA EXISTE', 120, '#FF4A5A', aa); label(cv, 0, 95, 'VRAIMENT', 120, '#FF4A5A', aa)
        cv.restore()
    q = pop(lt, 2.0, 0.4)
    if q > 0:
        cv.save(); cv.translate(PX, 1620); cv.scale(q, q); cv.rotate(-2)
        opath(cv, rect(-460, -120, 920, 240, 40), GOLD, 9); label(cv, 0, -10, 'TU Y METTRAIS', 84, '#1A1426'); label(cv, 0, 85, 'UN PIED ?', 84, '#1A1426')
        cv.restore()


def bt(word, after, dflt): return wt(word, after) - 0.3 if wt(word, after) > after else dflt


SCENES = [(0.0, s_hook, None), (S0('carte'), s_carte, 'pan_r'), (S0('brule'), s_brule, 'pan_d'), (S0('temp'), s_temp, 'pan_u'),
          (S0('oiseau'), s_oiseau, 'pan_l'), (S0('fige'), s_fige, 'pan_d'), (S0('statues'), s_statues, 'pan_r'), (S0('micro'), s_microbes, 'pan_d'),
          (S0('flamants'), s_flamants, 'pan_u'), (S0('pred'), s_predateur, 'pan_l'), (STAMP, s_final, 'cut')]
N.SCENES = SCENES; PO.SCENES = SCENES
N.TW = TW; PO.TW = TW
_ds = TA._ds; N.draw_scene = _ds


EVENTS = [(0.0, 'impact', 0.5), (0.0, 'hum', 0.4), (0.3, 'sparkle', 0.4)]
for s0, _, kind in SCENES[1:]:
    if kind in N.DIRS: EVENTS.append((s0 - TW + 0.03, 'whoosh', 0.45))
EVENTS += [(s, 'pop', 0.18) for w, s, e, k, b in WORDS if k and s > 2.5]
EVENTS += [(A['carte'] + 0.2, 'click', 0.7), (A['carte'] + 0.6, 'pop', 0.6), (A['brule'] + 0.5, 'scrub', 0.7), (BRULE, 'impact', 0.6), (BRULE + 0.05, 'boing', 0.6),
           (A['temp'], 'scrub', 0.4), (A['temp'] + 0.1, 'rise', 0.5), (A['fige'] + 0.2, 'sparkle', 0.6), (A['fige'] + 1.0, 'sparkle', 0.6), (A['fige'] + 1.8, 'ding', 0.5),
           (TAP, 'click', 0.9), (TAP + 0.2, 'click', 0.9), (POISON, 'pop', 0.6), (A['flamants'], 'rise', 0.7), (PRED, 'whoosh', 0.4)]
EVENTS += [(A['flamants'] + 0.3 + k * 0.18, 'flip', 0.3) for k in range(20)]
EVENTS += [(STAMP, 'rise', 0.6), (STAMP + 0.05, 'sparkle', 0.6), (STAMP + 1.1, 'impact', 1.0), (STAMP + 1.15, 'ding', 0.7), (STAMP + 2.0, 'pop', 0.9)]


def frame(fi):
    t = fi / FPS
    surf = skia.Surface(OW_, OH_); cv = surf.getCanvas(); cv.scale(SC, SC)
    cv.save(); cv.translate(PX, PY); cv.rotate(0.3 * math.sin(t * 0.35)); cv.scale(1.03, 1.03); cv.translate(-PX + 8 * math.sin(t * 0.4), -PY + 8 * math.cos(t * 0.33))
    PO.scene(cv, t); cv.restore()
    cv.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(W / 2, H / 2, 1250, [C('#000000', 0), C('#000000', 0), C('#000000', 50)], [0, 0.7, 1])))
    if t < A['carte'] - 0.05:
        big_title(cv, t, (('CE LAC TRANSFORME', CREAM, 110), ('LES ANIMAUX', GOLD, 150), ('EN STATUES', GOLD, 150)), y=330,
                  a=1.0 if t < A['carte'] - 0.3 else max(0.0, 1 - (t - A['carte'] + 0.3) / 0.25))
    if t < STAMP: N.draw_text(cv, t)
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
    out = os.path.join(HERE, 'natron_4k.mp4'); hd = os.path.join(HERE, 'natron_1080p.mp4')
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
