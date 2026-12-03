"""SURVIE — Partie 3 : Gérard a simulé sa mort.
python3 montage.py apercu [t...] | rendu | couvertures
"""
import importlib.util, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST

_spec = importlib.util.spec_from_file_location('p2m', os.path.join(os.path.dirname(HERE), 'partie2', 'montage.py'))
p2 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(p2)

V = S.Voix(HERE)
wt = V.wt
END = round(V.end + 2.4, 2)


def sepia(c, a=1.0):
    p = skia.Paint(Color=skia.Color(150, 105, 55, int(255 * a)))
    p.setBlendMode(skia.BlendMode.kColor)
    c.drawRect(skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), p)
    vg = skia.Paint(AntiAlias=True)
    vg.setShader(skia.GradientShader.MakeRadial((540, 960), 1250, [skia.Color(0, 0, 0, 0), skia.Color(40, 20, 0, 170)], [0.55, 1.0]))
    c.drawRect(skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), vg)


def scratches(c, gt):
    rnd = random.Random(int(gt * 12))
    for k in range(3):
        x = rnd.uniform(0, W)
        c.drawLine(x, 0, x + rnd.uniform(-20, 20), H, P('#FFF3D6', 'stroke', 3, a=90))


def label_x(c, word, x, y, prog, cross_prog):
    if prog <= 0:
        return
    s = back_out(prog)
    c.save(); c.translate(x, y); c.rotate(-8); c.scale(s, s)
    w = D.measure(word, 150)
    shape(c, rrect(-w / 2 - 30, -150, w + 60, 190, 20), '#FFFFFF', 8)
    text(c, word, 0, 0, 150, LINE)
    if cross_prog > 0:
        u = ease(cross_prog / 0.5)
        c.drawLine(-w / 2 - 40, -140, lerp(-w / 2 - 40, w / 2 + 40, u), lerp(-140, 30, u), P(ST['accent'], 'stroke', 26))
        if cross_prog > 0.5:
            u2 = ease((cross_prog - 0.5) / 0.5)
            c.drawLine(w / 2 + 40, -140, lerp(w / 2 + 40, -w / 2 - 40, u2), lerp(-140, 30, u2), P(ST['accent'], 'stroke', 26))
    c.restore()


# ------------------------------------------------------------------ plans
def s_rappel(c, lt, gt):
    c.save(); z = 1 + 0.05 * lt; c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    p2.exterieur_nuit(c, lt, gt)
    c.restore()
    S.pill(c, 'PARTIE 3', 190)
    text(c, 'JOUR 10', 540, 520, 270, '#FFFFFF', LINE, 26, scale=lerp(1.2, 1.0, ease_out(lt / 0.18)))
    s = 'APOCALYPSE ZOMBIE · COINCÉ DANS UN CARREFOUR'
    f = min(52, 900 / D.measure(s, 1)); w = D.measure(s, f)
    shape(c, rrect(540 - w / 2 - 24, 568, w + 48, f * 1.45, 16), '#15161C', 5)
    text(c, s, 540, 568 + f * 1.1, f, ST['key'])


def s_envoie(c, lt, gt):
    p2.store_zoom(c, gt, 1.1, light=0.0)
    info_t = D.person(c, 330, 1800, 560, 'toi', 'gene', 'tend', t=gt)
    D.person(c, 110, 1780, 600, 'vigile', 'peur', 'lampe', t=gt, prop='lampe')
    push = ease_out((gt - wt('ENVOYÉ')) / 0.4)
    D.person(c, lerp(640, 760, push), 1760, 500, 'mamie', 'decide', 'hanches', t=gt, look=1)
    S.darkness(c, 0.55, [('spot', (500, 1300), 700)])
    D.label(c, 'TOI', 330, info_t['top'] - 15, (gt - wt('ENVOYÉ')) / 0.25, size=70)


def s_noir(c, lt, gt):
    p2.store_zoom(c, gt, 1.0, light=0.0)
    u = ease(lt / 1.3)
    h = lerp(900, 380, u)
    D.person(c, 540, lerp(2300, 1640, u), h, 'mamie', back=True, t=gt * 2)
    S.darkness(c, 0.82, [('cone', (300, 2100), (540, lerp(1500, 1300, u)), 260)])


def s_pantoufle(c, lt, gt):
    p2.store_zoom(c, gt, 1.3, 900, light=0.0)
    ta = wt('ARMÉE')
    up = gt > ta - 0.05
    D.person(c, 540, 2200, 1250, 'mamie', 'decide', 'brandit' if up else 'hanches', t=gt, prop='pantoufle' if up else None)
    S.darkness(c, 0.6, [('spot', (540, 1000), 700)])
    if up:
        u = (gt - ta) / 0.35
        if 0 < u < 1:
            for k in range(8):
                a = k * math.pi / 4
                c.drawLine(840 + math.cos(a) * 60 * (1 + u), 520 + math.sin(a) * 60 * (1 + u),
                           840 + math.cos(a) * 120 * (1 + u), 520 + math.sin(a) * 120 * (1 + u), P('#FFFFFF', 'stroke', 9, a=255 * (1 - u)))


def s_dix_minutes(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#1C1B26'))
    u = clamp((gt - wt('10', 5)) / 0.45)
    mins = 12 + int(round(u * 10))
    p2.clock(c, 540, 900, 1.6, f'03:{mins:02d}')


def s_rien(c, lt, gt):
    p2.store_zoom(c, gt, 1.1, light=0.0)
    infos = [D.person(c, 330, 1800, 600, 'vigile', 'peur', 'bas', t=gt), D.person(c, 720, 1800, 560, 'toi', 'peur', 'bas', t=gt)]
    S.darkness(c, 0.88)
    for i, inf in enumerate(infos):
        S.eyes_in_dark(c, inf, gt + i)


def s_cri(c, lt, gt):
    tc, td = wt('CRI'), wt('DISPUTE')
    sh = (math.sin(gt * 70) * 14 * math.exp(-(gt - tc) * 5)) if gt > tc else 0
    c.save(); c.translate(sh, 0)
    p2.rayon_fromage(c, gt)
    S.darkness(c, 0.88, [('spot', (540, 1000), 380)])
    c.restore()
    if gt > tc - 0.05:
        text(c, 'AAAAH !', 540, 760, 200, '#FFFFFF', LINE, 20, rot=-6, scale=back_out((gt - tc + 0.05) / 0.2))
    if gt > td - 0.05:
        for i, (sym, x, y, r) in enumerate((('#@!', 260, 1100, -12), ('%&$!', 800, 1180, 10), ('?!#', 540, 1300, -4))):
            k = (gt - td + 0.05 - i * 0.12) / 0.2
            if k > 0:
                D.bubble(c, x - 170, y - 110, 340, 170, (x, y + 150), k, '#FFFFFF')
                text(c, sym, x, y + 25, 90, ST['accent'], rot=r)


def s_revient(c, lt, gt):
    p2.store_zoom(c, gt, 1.08)
    u = ease_out((lt - 0.05) / 0.9)
    x = lerp(1400, 420, u)
    mam = D.person(c, x, 1780, 540, 'mamie', 'decide', 'tend', t=gt * 2, look=1)
    hx, hy = mam['hands'][1]
    # Gérard tiré par l'oreille, penché
    gx = hx + 150
    c.save(); c.rotate(-14, gx, 1780)
    D.person(c, gx, 1780, 600, 'gerard', 'peur', 'peur', t=gt * 2)
    c.restore()
    shape(c, oval(hx, hy, 30, 30), ST['skin'], 4)
    if lt > 0.9 and lt < 1.9:
        text(c, 'AÏE AÏE AÏE', 760, 900, 90, '#FFFFFF', LINE, 12, rot=8, scale=back_out((lt - 0.9) / 0.2))


def s_pas_mort(c, lt, gt):
    p2.store_zoom(c, gt, 1.3, 900)
    D.person(c, 540, 2250, 1250, 'gerard', 'gene', 'bas', t=gt, look=-0.5)
    tz, tm = wt('ZOMBIE'), wt('MORT')
    label_x(c, 'ZOMBIE', 330, 520, (gt - tz + 0.25) / 0.2, gt - tz)
    label_x(c, 'MORT', 780, 760, (gt - tm + 0.25) / 0.2, gt - tm)


def s_2019(c, lt, gt):
    c.save(); z = 1 + 0.05 * lt; c.translate(540, 1300); c.scale(z, z); c.translate(-540, -1300)
    p2.s_cimetiere(c, 0.0, gt)
    c.restore()
    sepia(c)
    scratches(c, gt)
    text(c, '2019', 540, 500, 300, '#FFF3D6', LINE, 22, scale=back_out(lt / 0.2))


def s_simule(c, lt, gt):
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1300), 'jour')
    c.drawRect(skia.Rect.MakeLTRB(-200, 1250, W + 200, H + 300), P('#4E7A44'))
    tomb = skia.Path(); tomb.moveTo(120, 1500); tomb.lineTo(120, 1050); tomb.quadTo(330, 860, 540, 1050); tomb.lineTo(540, 1500); tomb.close()
    shape(c, tomb, '#9AA0A8', 8)
    text(c, 'GÉRARD', 330, 1200, 90, '#2F333A')
    text(c, '1941 – 2019', 330, 1280, 50, '#2F333A')
    D.person(c, 330, 1800, 500, 'mamie', 'triste', 'bas', t=gt)
    for k in range(3):  # larmes
        y = 1430 + ((lt * 300 + k * 60) % 140)
        c.drawCircle(300 + (k % 2) * 60, y - 120, 9, P('#9CD3F0'))
    # Gérard s'en va sur la pointe des pieds avec sa valise
    gx = lerp(700, 1000, ease(lt / 2.2))
    D.person(c, gx, 1700 - abs(math.sin(lt * 9)) * 14, 520, 'gerard', 'gene', 'bas', t=gt, look=-1)
    shape(c, rrect(gx + 70, 1520, 150, 110, 12), '#7A4E32')
    shape(c, rrect(gx + 120, 1495, 50, 30, 8), None, 5)
    text(c, 'CHUT…', gx, 1060, 80, '#FFFFFF', LINE, 10)
    sepia(c)
    scratches(c, gt)


def reserve_bg(c):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#8C7F6E'))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1450, W + 200, H + 300), P('#5E554A'))
    for x0 in (-40, 760):
        for k in range(4):
            y = 400 + k * 260
            c.drawLine(x0, y + 230, x0 + 360, y + 230, P(LINE, 'stroke', 10))
            for j in range(3):
                shape(c, rrect(x0 + 20 + j * 110, y + 90, 100, 140, 6), '#C9A26A', 4)
                c.drawLine(x0 + 20 + j * 110, y + 150, x0 + 120 + j * 110, y + 150, P('#A07E4A', 'stroke', 5))
    shape(c, rrect(340, 260, 400, 110, 12), '#E9E4DA', 6)
    text(c, 'RÉSERVE', 540, 345, 90, LINE)


def s_reserve(c, lt, gt):
    reserve_bg(c)
    shape(c, rrect(250, 1480, 600, 140, 30), '#E9D6C3')  # matelas
    shape(c, rrect(270, 1440, 160, 80, 30), '#FFFFFF', 4)  # oreiller
    c.drawCircle(860, 1150, 120, P('#FFF6B0', a=60))
    shape(c, rrect(840, 1210, 40, 260, 8), '#555555', 4)
    shape(c, poly([(790, 1220), (930, 1220), (900, 1130), (820, 1130)]), '#F2C14E', 4)
    D.person(c, 540, 1560, 480, 'gerard', 'fier', 'brandit', t=gt, prop='baguette')
    for (x, y) in ((360, 1650), (700, 1660), (800, 1640)):
        D.cheese(c, x, y, 50, 0)
    text(c, 'MAISON DE GÉRARD', 540, 1000, 70, ST['key'], LINE, 10, rot=-4)


def s_frappait(c, lt, gt):
    reserve_bg(c)
    tf = wt('FRAPPAIT')
    knocks = [tf - 0.02, tf + 0.25, tf + 0.52]
    shape(c, rrect(280, 560, 520, 890, 8), '#6C7A89', 8)
    shape(c, rrect(320, 1000, 440, 50, 20), '#B0B8C2', 5)
    p2.clock(c, 540, 470, 0.55, '03:12')
    hit = any(0 < gt - k < 0.1 for k in knocks)
    info = D.person(c, 540, 1950, 900, 'gerard', 'neutre', 'tend' if not hit else 'brandit', back=True, t=gt)
    for i, k in enumerate(knocks):
        if gt > k and gt - k < 0.45:
            u = (gt - k) / 0.45
            text(c, 'TOC', 540 + (-280 if i % 2 == 0 else 280), 780 + i * 110, 120, '#FFFFFF', LINE, 14,
                 rot=(-12 if i % 2 == 0 else 12), scale=back_out(u * 3), alpha=255 * clamp(2 - 2 * u))
    S.darkness(c, 0.55, [('spot', (540, 1000), 650)])


def s_furieuse(c, lt, gt):
    tl = wt('LÈVE')
    sh = math.sin(gt * 50) * 8 if gt > tl else 0
    c.save(); c.translate(sh, 0)
    p2.store_zoom(c, gt, 1.3, 900)
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P(ST['accent'], a=60 if gt > tl else 0))
    up = gt > tl - 0.05
    D.person(c, 540, 2200, 1250, 'mamie', 'decide', 'brandit' if up else 'hanches', t=gt, prop='pantoufle' if up else None)
    if up:
        for k in range(4):  # traits de colère
            a = -math.pi / 2 + (k - 1.5) * 0.4
            c.drawLine(540 + math.cos(a) * 330, 700 + math.sin(a) * 330, 540 + math.cos(a) * 430, 700 + math.sin(a) * 430, P(ST['accent'], 'stroke', 14))
    c.restore()


def s_cache(c, lt, gt):
    p2.store_zoom(c, gt, 1.12)
    tc = wt('COURT')
    u = ease_out((gt - tc) / 0.55)
    gx = lerp(-300, 470, u)
    crouch = u > 0.98
    if crouch:
        D.person(c, 470, 1700, 520, 'gerard', 'peur', 'peur', t=gt * 3)
    D.person(c, 560, 1820, 620, 'toi', 'peur', 'bas', t=gt)
    if not crouch:
        D.person(c, gx, 1800 - abs(math.sin(gt * 14)) * 30, 600, 'gerard', 'peur', 'peur', t=gt * 3)
    else:
        text(c, '!', 300, 1050, 180, ST['key'], LINE, 14)


def s_bulle(c, lt, gt):
    p2.store_zoom(c, gt, 1.35, 1000)
    D.person(c, 330, 2250, 1100, 'gerard', 'peur', 'peur', t=gt * 3)
    D.person(c, 760, 2350, 1250, 'toi', 'gene', 'bas', t=gt)
    tz = wt('LES', 25)
    bp = (gt - (tz - 0.15)) / 0.2
    if bp > 0:
        D.bubble(c, 70, 160, 940, 520, (380, 900), bp)
        x0 = 540
        if gt > tz:
            text(c, 'LES ZOMBIES, ÇA VA.', x0, 330, 100, LINE, scale=back_out((gt - tz) / 0.15))
        tm = wt('MAIS', 26)
        if gt > tm:
            text(c, 'MAIS ELLE…', x0, 470, 100, LINE, scale=back_out((gt - tm) / 0.15))
        tk = wt('CACHE-MOI', 27)
        if gt > tk:
            text(c, 'CACHE-MOI.', x0, 610, 110, ST['accent'], scale=back_out((gt - tk) / 0.15))


def s_choix(c, lt, gt):
    p2.store_zoom(c, gt, 1.0, light=1.0)
    D.person(c, 470, 1990, 360, 'gerard', 'peur', 'peur', t=gt * 3)
    D.person(c, 560, 2050, 430, 'toi', 'gene', 'bas', t=gt)
    D.person(c, 880, 2030, 400, 'mamie', 'decide', 'brandit', t=gt, prop='pantoufle')
    S.darkness(c, 0.45)
    tu = wt('TU', 27.5)
    if gt > tu:
        text(c, 'TU CACHES GÉRARD…', 540, 470, 120, '#FFFFFF', LINE, 16, scale=back_out((gt - tu) / 0.2))
    S.choice_buttons(c, gt, wt('CACHES', 27.5) + 0.1, wt('LIVRES', 29), 'JE LE CACHE ?', 'JE LE LIVRE ?', V.end + 0.2)


PLAN = [
    (0.0, s_rappel, 'left', False),
    (1.75, s_envoie, 'left', True),
    (3.12, s_noir, 'up', True),
    (4.27, s_pantoufle, 'left', True),
    (5.95, s_dix_minutes, 'up', True),
    (6.97, s_rien, 'left', True),
    (7.62, s_cri, 'up', True),
    (9.6, s_revient, 'left', True),
    (11.92, s_pas_mort, 'up', True),
    (14.39, s_2019, 'up', True),
    (15.28, s_simule, 'left', True),
    (17.55, s_reserve, 'left', True),
    (19.89, s_frappait, 'right', True),
    (21.64, s_furieuse, 'up', True),
    (23.22, s_cache, 'left', True),
    (25.25, s_bulle, 'up', True),
    (28.24, s_choix, 'left', True),
]


def build():
    ep = S.Episode(HERE, V, PLAN, END, name='survie_p3',
                   key_y={'3H12', 'MAMIE', 'PANTOUFLE', 'GÉRARD', '2019', 'GINETTE', 'RÉSERVE', 'NUIT', 'TOI', 'NOIR',
                          'DISPUTE', "L'OREILLE", 'SIMULÉ', 'CACHÉ', 'FRAPPAIT', 'RIEN', 'MINUTES'},
                   key_r={'CRI', 'ZOMBIE', 'MORT', 'ZOMBIES'})
    cu = ep.cuts
    ep.no_cap = [(0, 0.62), (cu[15] - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts
    ev = [(0.0, 'impact', 1.0), (0.05, L['growl'](1.4), 0.4),
          (wt('ENVOYÉ'), sfx.whoosh(0.4, 300, 1500), 0.5), (wt('ENVOYÉ'), 'pop', 0.5)]
    for k in range(5):
        ev.append((cu[2] + 0.1 + k * 0.24, sfx.pop(500, 300, 0.05), 0.4))  # pas
    ev += [(wt('ARMÉE'), 'sparkle', 0.6), (wt('ARMÉE'), 'ting', 0.5)]
    for k in range(10):
        ev.append((wt('10', 5) + k * 0.045, L['tick'](), 0.9))
    ev += [(cu[5] + 0.05, L['crickets'](0.7), 0.8)]
    t = sfx._t(0.7)
    f = 900 + 400 * (t / 0.7) + 60 * np.sin(2 * np.pi * 9 * t)
    scream = np.sin(2 * np.pi * np.cumsum(f) / sfx.SR) * sfx._env(len(t), 0.02, 0.25) * 0.35 + sfx._bp(sfx.rng.standard_normal(len(t)), 1500, 4000) * 0.4
    ev += [(wt('CRI'), scream, 0.9)]
    rnd = random.Random(2)
    for k in range(9):  # dispute en charabia
        ev.append((wt('DISPUTE') + k * 0.09, sfx.pop(rnd.uniform(500, 1400), rnd.uniform(200, 600), 0.07), 0.6))
    ev += [(cu[7] + 0.1, sfx.whoosh(0.6, 200, 1200), 0.5), (cu[7] + 1.0, sfx.pop(1600, 900, 0.1), 0.5), (cu[7] + 1.2, sfx.pop(1600, 900, 0.1), 0.5),
           (wt('ZOMBIE') + 0.1, 'impact', 0.6), (wt('MORT') + 0.1, 'impact', 0.7),
           (cu[9], 'scrub', 0.7), (cu[9] + 0.1, 'ding', 0.4), (cu[11] + 0.1, 'hum', 0.5)]
    tf = wt('FRAPPAIT')
    for k in (tf - 0.02, tf + 0.25, tf + 0.52):
        ev.append((k, L['knock'](), 1.0))
    ev += [(wt('LÈVE') - 0.1, sfx.whoosh(0.4, 300, 2500), 0.6), (wt('LÈVE'), 'impact', 0.6),
           (wt('COURT'), sfx.whoosh(0.55, 500, 3000), 0.6), (wt('COURT') + 0.55, 'boing', 0.5),
           (wt('LES', 25) - 0.15, 'pop', 0.4),
           (wt('CACHES', 27.5) + 0.1, 'pop', 0.7), (wt('LIVRES', 29), 'pop', 0.7), (V.end + 0.2, 'ding', 0.5)]
    return ev


import numpy as np


def couvertures(ep):
    from PIL import Image
    surf = skia.Surface(W, H); c = surf.getCanvas()
    p2.store_zoom(c, 0.5, 1.3, 900)
    D.person(c, 540, 2250, 1250, 'gerard', 'gene', 'bas', t=0.5)
    S.pill(c, 'PARTIE 3', 190)
    label_x(c, 'MORT', 540, 470, 1.0, 1.0)
    text(c, 'GÉRARD', 540, 1430, 150, ST['key'], LINE, 20)
    text(c, 'A TOUT SIMULÉ', 540, 1580, 120, '#FFFFFF', LINE, 18)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 100, 1080, 1540)).save(os.path.join(HERE, 'couverture_3x4.png'))
    s2 = skia.Surface(1920, 1080); c2 = s2.getCanvas()
    D.sky(c2, skia.Rect.MakeLTRB(0, 0, 1920, 1080), 'nuit')
    c2.save(); c2.translate(1280, 0); c2.scale(1080 / 1920, 1080 / 1920); c2.drawImage(img, 0, 0); c2.restore()
    c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
    shape(c2, rrect(120, 160, 330, 90, 45), ST['accent'], 5)
    text(c2, 'PARTIE 3', 285, 225, 62, '#FFFFFF')
    text(c2, 'GÉRARD', 120, 500, 230, ST['key'], LINE, 22, align='left')
    text(c2, 'A TOUT SIMULÉ', 120, 680, 130, '#FFFFFF', LINE, 16, align='left')
    s2.makeImageSnapshot().save(os.path.join(HERE, 'couverture_16x9.png'), skia.kPNG)


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < len(PLAN) else END - 0.5 for i in range(len(PLAN))]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        ep.apercu(ts)
    elif cmd == 'rendu':
        ep.rendu(events(ep))
    elif cmd == 'couvertures':
        couvertures(ep)
