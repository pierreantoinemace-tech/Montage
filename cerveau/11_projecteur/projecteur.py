"""« Personne ne pense à toi autant que tu crois » — style « Tes yeux » / « souvenirs » : DA sombre, perso expressif en buste, hook unique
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

WORK = os.path.join(HERE, '..', 'work', '11')
N.WORK = WORK; FPS = 30
N.KEYS = {'PERSONNE', 'PENSE', 'MEILLEURE', 'NOUVELLE', 'BOUTON', 'PRESQUE', 'SALLE', 'SEUL', 'VIDÉO', 'DANSER', 'SOIRÉE', 'MAIN',
          'JUGER', 'VRAI', 'CHACUN', 'JUGE', 'PROJECTEUR', "N'EXISTE", 'ÉTEINS-LE', 'FAIS-LE', 'SEMAINE', 'OUBLIÉ', 'FAIT', 'VU'}
FIX = {'ALLEZ': 'ALLER', 'POSTEZ': 'POSTER', 'DANSEZ': 'DANSER', 'LEVEZ': 'LEVER', "T'OSE": "T'OSES", 'DIRAIS': 'DIRAI'}
WORDS = []
for w in N.load_words():
    w[0] = FIX.get(w[0], w[0]); w[3] = w[0] in N.KEYS; WORDS.append(w)
N.WORDS = WORDS
X.WORDS = [(w, s, k) for w, s, e, k, b in WORDS]


def _w(word, after=0.0):
    for w in WORDS:
        if w[0] == word and w[1] >= after: return w
    raise KeyError(word)


A = {'bouton': _w('LE')[1], 'salle': _w('ALLER')[1], 'video': _w('POSTER')[1], 'danse': _w('DANSER')[1], 'main': _w('LEVER')[1],
     'juger': _w('TU', 14)[1], 'chacun': _w('MAIS', 16)[1], 'proj': _w('TU', 20)[1], 'ose': _w('CE', 24)[1], 'fin': _w('ET', 30)[1]}
MEILLEURE = _w('MEILLEURE')[1]; PERS2 = _w('PERSONNE', 6)[1]; PRESQUE = _w('PRESQUE')[1]; ETEINS = _w('ÉTEINS-LE')[1]
FAIS = _w('FAIS-LE')[1]; SEMAINE = _w('DANS', 26)[1]; TOI = _w('TOI', 28)[1]; VU = _w('VU', 31)[1]; RIEN = _w('RIEN')[1]
N.DUR = DUR = round(_w('RIEN')[2] + 2.0, 2)
N.CHUNKS = [c for c in N.make_chunks() if c[0] >= A['bouton'] - 0.2]
TW = 0.14


def S0(k): return A[k] - TW


def bust_y(s): return 1930 - 2.05 * s


def beam(cv, x, top, bottom, w0, w1, a=60, col='#FFF4C8'):
    p = skia.Path(); p.moveTo(x - w0, top); p.lineTo(x + w0, top); p.lineTo(x + w1, bottom); p.lineTo(x - w1, bottom); p.close()
    cv.drawPath(p, P(col, a))
    cv.drawOval(skia.Rect.MakeLTRB(x - w1, bottom - 50, x + w1, bottom + 50), P(col, int(a * 1.4)))


def eyes_crowd(cv, t, n, alpha=255, seed=3, area=(0, 300, W, 1900)):
    rnd = random.Random(seed)
    for k in range(n):
        x = rnd.uniform(area[0] + 40, area[2] - 40); y = rnd.uniform(area[1], area[3]); r = rnd.uniform(26, 48)
        if abs(x - PX) < 260 and y > 900: continue
        bl = ((t * 0.7 + k * 0.37) % 3.0) < 0.12
        cv.saveLayerAlpha(None, alpha)
        if bl: cv.drawLine(x - r, y, x + r, y, P('#F4ECFF', 255, stroke=6))
        else:
            e = skia.Path(); e.moveTo(x - r, y); e.quadTo(x, y - r * 1.1, x + r, y); e.quadTo(x, y + r * 1.1, x - r, y); e.close()
            cv.drawPath(e, P('#F4ECFF')); circle(cv, x + (PX - x) * 0.04, y + 4, r * 0.4, '#E8304A'); circle(cv, x + (PX - x) * 0.04, y + 4, r * 0.18, OUT)
        cv.restore()


def card(cv, x, y, lines, u, col=GOLD, rot=-3):
    if u <= 0: return
    cv.save(); cv.translate(x, y); cv.scale(u, u); cv.rotate(rot)
    wmax = max(skia.Font(FONT, s).measureText(t) for t, s in lines)
    h = sum(s * 1.1 for t, s in lines) + 60
    opath(cv, rect(-wmax / 2 - 50, -h / 2, wmax + 100, h, 40), col, 9)
    yy = -h / 2 + 30
    for t, s in lines: yy += s * 0.95; label(cv, 0, yy, t, s, INK)
    cv.restore()


# ---------------- plans ----------------
def s_hook(cv, t, lt):
    """Image 0 : le perso sous un projecteur, des dizaines d'yeux le fixent dans le noir… qui disparaissent sur « la meilleure nouvelle »."""
    cv.drawRect(BIG, P('#08060E'))
    beam(cv, PX, -100, 1700, 80, 330, 55)
    a = 255 if t < MEILLEURE else int(255 * (1 - clamp((t - MEILLEURE) / 0.6)))
    if a > 0: eyes_crowd(cv, t, 46, a)
    actor(cv, t, PX, bust_y(220), 220, 'cringe' if t < MEILLEURE else 'shock', look=(0.6 * math.sin(t * 5), -0.3))


def s_bouton(cv, t, lt):
    """« Le bouton sur ton front ? Personne ne l'a vu. Enfin… presque personne. »"""
    banded_sky(cv, BGS[0], -600, 2000, t); dots(cv, 111, 120, (-100, -100, W + 100, H), '#B8A8D0')
    cy = bust_y(300)
    actor(cv, t, PX, cy, 300, 'cringe' if t < PERS2 else 'neutral', look=(0, -0.9))
    bx, by = PX + 110, cy - 0.35 * 300
    circle(cv, bx, by, 26 + 3 * math.sin(t * 8), '#E8506A'); circle(cv, bx - 6, by - 7, 8, '#FFB0C0')
    if t < PERS2:
        cv.drawLine(bx + 240, by - 200, bx + 50, by - 30, P(OUT, 255, stroke=16)); cv.drawLine(bx + 240, by - 200, bx + 50, by - 30, P(GOLD, 255, stroke=8))
    else:                                                        # des passants pressés… qui ne regardent pas
        for k in range(5):
            x = (k * 260 + t * 300) % (W + 400) - 200
            figure(cv, x, 1880, 120, ['#5A4A6A', '#4A5A6A', '#6A4A5A'][k % 3])
            opath(cv, rect(x + 20, 1660, 34, 56, 6), '#9BEFFF', 3)
    if t > PRESQUE:                                              # … sauf un petit curieux aux jumelles
        u = pop(t, PRESQUE, 0.3)
        cy2 = bust_y(110) + 60
        cv.save(); cv.translate(910, cy2 + 400 * (1 - min(1, u)))
        actor(cv, t, 0, 0, 110, 'smug', pal=OTHER, seed=9, look=(-0.8, 0))
        for k in (-1, 1): opath(cv, rect(k * 34 - 30, -30, 60, 50, 18), '#2A2230', 5)
        cv.restore()


def situation(cv, t, lt, kind):
    """Les situations où l'on a peur d'être jugé : salle, vidéo, soirée, cours."""
    if kind == 'salle':
        cv.drawRect(BIG, P('#1E1A2A'))
        for k in range(4): opath(cv, rect(60 + k * 260, 700, 200, 500, 12), '#2E2A3E', 6)
        y = 1080 - 60 * abs(math.sin(lt * 3))
        cv.drawLine(PX - 300, y, PX + 300, y, P(OUT, 255, stroke=26)); cv.drawLine(PX - 300, y, PX + 300, y, P('#8A8AA0', 255, stroke=16))
        for k in (-1, 1): opath(cv, rect(PX + k * 300 - 40, y - 90, 80, 180, 16), '#3A3A4A', 6)
        actor(cv, t, PX, bust_y(200), 200, 'cringe', look=(0.7 * math.sin(t * 2), -0.2))
        txt = 'TOUT SEUL'
    elif kind == 'video':
        banded_sky(cv, BGS[3], -600, 2000, t)
        opath(cv, rect(PX - 230, 520, 460, 820, 50), '#14101C', 10)
        cv.drawRect(skia.Rect.MakeLTRB(PX - 200, 560, PX + 200, 1300), P('#2A2240'))
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(PX - 200, 560, PX + 200, 1300), doAntiAlias=True)
        actor(cv, t, PX, 900, 150, 'happy', look=(0, 0)); cv.restore()
        u = pop(lt, 0.5, 0.3); cv.save(); cv.translate(PX, 1230); cv.scale(u, u); opath(cv, rect(-150, -45, 300, 90, 45), '#E8304A', 6); label(cv, 0, 20, 'PUBLIER', 50, CREAM); cv.restore()
        actor(cv, t, 860, bust_y(150), 150, 'cringe', look=(-0.8, -0.8))
        txt = 'TA 1RE VIDÉO'
    elif kind == 'danse':
        cv.drawRect(BIG, P('#1A0E2A'))
        for k in range(14):
            g = k * math.pi / 7 + t; cv.drawLine(PX, 300, PX + math.cos(g) * 1400, 300 + math.sin(g) * 1400, P(['#E8506A', '#5AB8F0', '#FFD23A'][k % 3], 60, stroke=40))
        opath(cv, skia.Path().addCircle(PX, 300, 80), '#C8C8D8', 6)
        for k in range(6): figure(cv, 100 + k * 180, 1880, 110, '#3A3050')
        actor(cv, t, PX, bust_y(200) - 30 * abs(math.sin(t * 6)), 200, 'happy', arms='open', tilt=12 * math.sin(t * 6))
        txt = 'EN SOIRÉE'
    else:
        cv.drawRect(BIG, P('#E8DCC0'))
        opath(cv, rect(110, 380, 860, 380, 20), '#2E4A3A', 12); label(cv, PX, 600, '? = 42', 90, CREAM)
        for k in range(5): figure(cv, 120 + k * 210, 1880, 90, ['#8FC8C0', '#E0B890', '#D89AAE', '#C8A8D8', '#A8C8E0'][k])
        actor(cv, t, PX, bust_y(190), 190, 'cringe', arms='reach', look=(0.5, -0.8))
        txt = 'EN COURS'
    u = pop(lt, 0.15, 0.3)
    if u > 0: card(cv, PX, 1480 if kind != 'video' else 1450, ((txt, 70),), u, CREAM, -4)


def s_juger(cv, t, lt):
    """« Tu crois que tout le monde va te juger ? » : un jury imaginaire brandit des notes."""
    banded_sky(cv, BGS[2], -600, 2000, t)
    actor(cv, t, PX, bust_y(210), 210, 'cringe', look=(0, -0.6))
    notes = ['2/10', '1/10', '3/10', '0/10']
    for k in range(4):
        x = 140 + k * 266; u = pop(lt, 0.2 + k * 0.15, 0.3)
        if u <= 0: continue
        cv.save(); cv.translate(x, 1100); cv.scale(u, u)
        figure(cv, 0, 220, 90, '#4A4060')
        opath(cv, rect(-80, -60, 160, 110, 10), '#F4EEE2', 5); label(cv, 0, 20, notes[k], 54, '#E8304A'); cv.restore()


def s_chacun(cv, t, lt):
    """« chacun est bien trop occupé à se demander si on le juge, lui » : chacun a SON projecteur et son angoisse."""
    cv.drawRect(BIG, P('#0C0814'))
    for k, x in enumerate((180, 540, 900)):
        beam(cv, x, -100, 1700, 40, 170, 45)
        actor(cv, t, x, bust_y(140), 140, ['cringe', 'sad', 'shock'][k], pal=[OTHER, HERO, dict(skin='#E8C890', hair='#3A2A1A', robe='#2A5A3A')][k],
              seed=k + 3, look=(0.6 * math.sin(t * 3 + k), -0.4))
        qmark(cv, x + 90, 1030 + 10 * math.sin(t * 3 + k), 90, 10, GOLD)


def s_proj(cv, t, lt):
    """« Tu vis sous un projecteur qui n'existe pas. Alors éteins-le. » : il tire sur la ficelle, la lumière s'éteint… puis tout devient doux."""
    off = t > ETEINS + 0.25
    cv.drawRect(BIG, P('#08060E' if not off else '#2A2048'))
    if off:
        banded_sky(cv, ['#1E1838', '#2A2048', '#3A2A58', '#4C3466', '#5E4072', '#704C7C'], -600, 2000, t)
        dots(cv, 113, 140, (-100, -100, W + 100, H), '#D8C8E0')
    else:
        beam(cv, PX, -100, 1700, 80, 330, 70)
    cv.drawLine(760, -50, 760, 980 if not off else 1040, P(OUT, 255, stroke=10)); cv.drawLine(760, -50, 760, 980 if not off else 1040, P('#C8C0A0', 255, stroke=5))
    opath(cv, skia.Path().addCircle(760, 1000 if not off else 1060, 26), GOLD, 5)
    actor(cv, t, PX - 60, bust_y(220), 220, 'neutral' if t < ETEINS else ('happy' if off else 'shock'), look=(0.8, -0.8),
          arms='reach' if ETEINS - 0.3 < t < ETEINS + 0.6 else None, pulse=clamp(1 - abs(t - ETEINS - 0.25) / 0.2))
    if ETEINS + 0.2 < t < ETEINS + 0.45: cv.drawRect(BIG, P('#000000', 220))


def s_ose(cv, t, lt):
    """« Ce truc que t'oses pas faire… fais-le. Dans une semaine, tout le monde aura oublié. Mais toi… tu l'auras fait. »"""
    banded_sky(cv, ['#1E1838', '#2A2048', '#3A2A58', '#4C3466', '#5E4072', '#704C7C'], -600, 2000, t)
    dots(cv, 115, 120, (-100, -100, W + 100, H), '#D8C8E0')
    if t < FAIS:                                                 # devant le gros bouton « OSER », il hésite
        opath(cv, rect(560, 900, 420, 130, 30), '#3A3050', 8)
        opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(600, 830, 940, 960)), '#E8304A', 8)
        label(cv, 770, 915, 'OSER', 70, CREAM)
        actor(cv, t, 330, bust_y(210), 210, 'cringe', look=(0.9, -0.3), arms='reach' if (t * 2) % 1 < 0.5 else None)
    elif t < SEMAINE:                                            # il saute ! confettis
        jump = clamp((t - FAIS) / 0.6)
        actor(cv, t, PX, bust_y(220) - 200 * math.sin(math.pi * jump), 220, 'happy', arms='open', pulse=clamp(1 - (t - FAIS) / 0.25))
        rnd = random.Random(5)
        for k in range(40):
            u = clamp((t - FAIS) / 1.0); x = PX + rnd.uniform(-1, 1) * 600 * u; y = 900 + rnd.uniform(-1, 1) * 600 * u + 400 * u * u
            cv.save(); cv.translate(x, y); cv.rotate(t * 300 + k * 40)
            cv.drawRect(skia.Rect.MakeLTRB(-12, -6, 12, 6), P(['#E8506A', '#5AB8F0', '#FFD23A', '#7AE8A0'][k % 4])); cv.restore()
    elif t < TOI:                                                # une semaine passe : les pages du calendrier s'envolent
        actor(cv, t, PX, bust_y(200), 200, 'happy')
        rnd = random.Random(7)
        for k in range(7):
            u = clamp((t - SEMAINE - k * 0.2) / 0.8)
            if u <= 0: continue
            cv.save(); cv.translate(200 + k * 110 + 300 * u, 700 - 500 * u); cv.rotate(u * 200)
            opath(cv, rect(-60, -70, 120, 140, 10), '#EFE6D8', 5); label(cv, 0, 30, str(k + 1), 70, INK); cv.restore()
        card(cv, PX, 1350, (('+7 JOURS', 80), ('TOUT LE MONDE A OUBLIÉ', 44)), pop(t, SEMAINE + 0.3, 0.3), CREAM)
    else:                                                        # lui, il l'a fait : médaille
        actor(cv, t, PX, bust_y(230), 230, 'smug', look=(0, -0.2))
        u = pop(t, TOI + 0.2, 0.35)
        if u > 0:
            cv.save(); cv.translate(PX, 1800); cv.scale(u, u)
            cv.drawLine(-50, -110, 0, -40, P('#E8304A', 255, stroke=26)); cv.drawLine(50, -110, 0, -40, P('#5AB8F0', 255, stroke=26))
            opath(cv, skia.Path().addCircle(0, 30, 90), GOLD, 8); label(cv, 0, 60, '✓'.replace('✓', 'FAIT'), 52, INK); cv.restore()


def s_fin(cv, t, lt):
    """« Et moi ? J'ai tout vu. Mais je dirai rien. » : le petit curieux aux jumelles revient, clin d'œil, bouche cousue."""
    cv.drawRect(BIG, P('#140E22')); dots(cv, 117, 120, (-100, -100, W + 100, H), '#9A8AB8')
    actor(cv, t, PX, bust_y(300), 300, 'smug' if t < RIEN else 'happy', pal=OTHER, seed=9, look=(0, 0.3), eyes='lidded' if t > VU else None)
    if t < VU + 0.3:
        for k in (-1, 1): opath(cv, rect(PX + k * 90 - 70, bust_y(300) - 70, 140, 120, 40), '#2A2230', 7)
    if t > RIEN:                                                 # bouche cousue
        y = bust_y(300) + 0.61 * 300
        cv.drawLine(PX - 70, y, PX + 70, y, P(OUT, 255, stroke=12))
        for k in range(5): cv.drawLine(PX - 56 + k * 28, y - 18, PX - 56 + k * 28, y + 18, P(OUT, 255, stroke=6))


SCENES = [(0.0, s_hook, None), (S0('bouton'), s_bouton, 'pan_r'), (S0('salle'), lambda cv, t, lt: situation(cv, t, lt, 'salle'), 'pan_l'),
          (S0('video'), lambda cv, t, lt: situation(cv, t, lt, 'video'), 'pan_l'), (S0('danse'), lambda cv, t, lt: situation(cv, t, lt, 'danse'), 'pan_l'),
          (S0('main'), lambda cv, t, lt: situation(cv, t, lt, 'main'), 'pan_l'), (S0('juger'), s_juger, 'pan_d'), (S0('chacun'), s_chacun, 'pan_r'),
          (S0('proj'), s_proj, 'pan_u'), (S0('ose'), s_ose, 'pan_r'), (S0('fin'), s_fin, 'pan_d')]
N.SCENES = SCENES; PO.SCENES = SCENES
N.TW = TW; PO.TW = TW
N.draw_scene = TA._ds


def hook_title(cv, t):
    a = 1.0 if t < A['bouton'] - 0.35 else max(0.0, 1 - (t - A['bouton'] + 0.35) / 0.25)
    s = 1 + 0.04 * math.sin(t * 5)
    cv.save(); cv.translate(W / 2, 300); cv.scale(s, s)
    for i, (txt, col, size) in enumerate((('PERSONNE NE PENSE', CREAM, 104), ('À TOI', GOLD, 180))):
        f = skia.Font(FONT, size); tw = f.measureText(txt)
        if tw > 990: f.setSize(size * 990 / tw); tw = 990
        y = i * 180
        o = P(OUT, int(255 * a), stroke=f.getSize() * 0.17); o.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawString(txt, -tw / 2 + 4, y + 8, f, o); cv.drawString(txt, -tw / 2, y, f, o); cv.drawString(txt, -tw / 2, y, f, P(col, int(255 * a)))
    cv.restore()


EVENTS = [(0.0, 'impact', 0.5), (0.0, 'hum', 0.5), (MEILLEURE, 'sparkle', 0.6), (MEILLEURE + 0.1, 'powerdown', 0.4)]
for s0, _, kind in SCENES[1:]:
    if kind in N.DIRS: EVENTS.append((s0 - TW + 0.03, 'whoosh', 0.4))
EVENTS += [(s, 'pop', 0.2) for w, s, e, k, b in WORDS if k and s > A['bouton']]
EVENTS += [(A['bouton'] + 0.3, 'boing', 0.5), (PRESQUE, 'pop', 0.8), (A['salle'] + 0.2, 'impact', 0.3), (A['video'] + 0.5, 'click', 0.7),
           (A['danse'] + 0.1, 'sparkle', 0.5), (A['juger'] + 0.2, 'click', 0.5), (A['juger'] + 0.35, 'click', 0.5), (A['juger'] + 0.5, 'click', 0.5),
           (A['juger'] + 0.65, 'click', 0.5), (ETEINS + 0.2, 'click', 1.0), (ETEINS + 0.3, 'powerdown', 0.6), (ETEINS + 0.5, 'ding', 0.5),
           (FAIS, 'rise', 0.6), (FAIS + 0.1, 'sparkle', 0.9), (SEMAINE + 0.1, 'flip', 0.4), (SEMAINE + 0.3, 'flip', 0.4), (SEMAINE + 0.5, 'flip', 0.4),
           (TOI + 0.2, 'ding', 0.8), (RIEN, 'scrub', 0.5), (RIEN + 0.1, 'pop', 0.7)]


def frame(fi):
    t = fi / FPS
    surf = skia.Surface(OW_, OH_); cv = surf.getCanvas(); cv.scale(SC, SC)
    cv.save(); cv.translate(PX, PY); cv.rotate(0.3 * math.sin(t * 0.35)); cv.scale(1.03, 1.03); cv.translate(-PX + 8 * math.sin(t * 0.4), -PY + 8 * math.cos(t * 0.33))
    PO.scene(cv, t); cv.restore()
    cv.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(W / 2, H / 2, 1250, [C('#000000', 0), C('#000000', 0), C('#000000', 70)], [0, 0.7, 1])))
    if t < A['bouton']: hook_title(cv, t)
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
    out = os.path.join(HERE, 'projecteur_4k.mp4'); hd = os.path.join(HERE, 'projecteur_1080p.mp4')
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
