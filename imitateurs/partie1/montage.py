"""LES IMITATEURS — Partie 1 : des monstres imitent la voix des humains, tu es le seul à voir leur vrai visage.
python3 montage.py apercu [t...] | rendu | couvertures
"""
import math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SURVIE = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'survie')
sys.path.insert(0, SURVIE)
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST

def _fix(words):
    for i, w in enumerate(words):
        if w['t'] == '' and i > 0:
            words[i - 1]['brk'] = True
    words[:] = [w for w in words if w['t']]


V = S.Voix(HERE, fix={'PATTES': 'PÂTES', 'SCROLL': 'SCROLLE', "M'ÉTAIT": "N'ÉTAIT"}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 2.3, 2)
MONSTRE = '#7A3FA0'


# ------------------------------------------------------------------ monstres
def monstrify(c, info, gt, tongue=0.0, eyes=1.0, teeth=True):
    """Le vrai visage : six yeux jaunes, sourire à dents pointues, langue de deux mètres."""
    x, hcy, r = info['head']
    cy = hcy + r * 0.12
    shape(c, oval(x, cy - r * 0.05, r * 0.82, r * 0.6), '#C9B8D9', 3)  # peau qui « glitche »
    if eyes > 0:
        s = back_out(eyes)
        for row in range(2):
            for k in (-1, 0, 1):
                ex, ey = x + k * r * 0.3, cy - r * 0.32 + row * r * 0.3
                c.save(); c.translate(ex, ey); c.scale(s, s)
                shape(c, oval(0, 0, r * 0.12, r * 0.1), '#FFE14D', 3)
                c.drawCircle(math.sin(gt * 2 + k) * r * 0.03, 0, r * 0.045, P('#B3261E'))
                c.restore()
    my = cy + r * 0.45
    mouth = poly([(x - r * 0.5, my - r * 0.05), (x + r * 0.5, my - r * 0.05), (x + r * 0.3, my + r * 0.18), (x - r * 0.3, my + r * 0.18)])
    shape(c, mouth, '#2A0F1E', 4)
    if teeth:
        for k in range(7):
            tx = x - r * 0.42 + k * r * 0.14
            c.drawPath(poly([(tx, my - r * 0.04), (tx + r * 0.1, my - r * 0.04), (tx + r * 0.05, my + r * 0.07)]), P('#FFFFFF'))
    if tongue > 0:
        L = r * 4.2 * ease_out(tongue)
        p = skia.Path(); p.moveTo(x, my + r * 0.1)
        p.cubicTo(x + L * 0.3, my + r * 0.8 + math.sin(gt * 6) * r * 0.3, x + L * 0.6, my - r * 0.6, x + L, my + math.sin(gt * 4) * r * 0.4)
        c.drawPath(p, P(LINE, 'stroke', r * 0.26)); c.drawPath(p, P('#E8668F', 'stroke', r * 0.18))


def extra_arms(c, x, fy, h, gt, n=10):
    sh_y = fy - h + h * 0.15 * 2.05
    for k in range(n):
        a = -math.pi * 0.9 + k * (math.pi * 0.8) / (n - 1) + (math.pi if k % 2 else 0) * 0
        side = -1 if k < n / 2 else 1
        a = math.radians((-160 + k * 14) if side < 0 else (-20 - (k - n / 2) * 14)) + math.sin(gt * 5 + k) * 0.12
        ex, ey = x + math.cos(a) * h * 0.42, sh_y + math.sin(a) * h * 0.32 + h * 0.05
        D.limb(c, x + side * h * 0.12, sh_y + 20, ex, ey, h * 0.06, ST['facteur'])
        shape(c, oval(ex, ey, h * 0.035, h * 0.035), '#C9B8D9', 3)
        if k % 3 == 0:
            shape(c, rrect(ex - h * 0.04, ey - h * 0.07, h * 0.08, h * 0.055, 4), '#FFFFFF', 3)


# ------------------------------------------------------------------ décors
def maison(c):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#F3E3C3'))
    for k in range(-4, 20):
        c.drawLine(k * 90, 0, k * 90, 1350, P('#E9D2A8', 'stroke', 30))
    shape(c, rrect(620, 380, 340, 380, 12), '#BFE3F2', 8)  # fenêtre
    c.drawLine(790, 380, 790, 760, P(LINE, 'stroke', 8)); c.drawLine(620, 570, 960, 570, P(LINE, 'stroke', 8))
    shape(c, rrect(120, 420, 260, 200, 10), '#C9A24A', 6)  # cadre photo de famille
    shape(c, rrect(140, 440, 220, 160, 6), '#EADBC0', 3)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1350, W + 200, H + 300), P('#B58B5A'))
    for k in range(-4, 20):
        c.drawLine(k * 140, 1350, k * 140 - 200, H + 300, P('#A07A4C', 'stroke', 5))
    c.drawLine(-200, 1350, W + 200, 1350, P(LINE, 'stroke', LINE and 6))


def table(c, y=1450, plates=True):
    shape(c, rrect(-40, y, 1160, 90, 12), '#FFFFFF', 7)
    for k in range(-6, 14):
        c.drawLine(k * 80, y + 5, k * 80 + 40, y + 85, P('#E8452C', 'stroke', 10, a=120))
    c.drawRect(skia.Rect.MakeLTRB(-40, y + 90, 1120, H + 300), P('#8C6A3E'))
    if plates:
        for x in (200, 540, 880):
            shape(c, oval(x, y + 10, 120, 34), '#FFFFFF', 5)
            for k in range(6):
                c.drawPath(oval(x - 40 + k * 16, y - 2 + (k % 2) * 6, 30, 10), P('#F2C14E'))


def rue(c):
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1300), 'jour')
    for k, (x, w, h, colr) in enumerate(((-40, 300, 520, '#E9D9B6'), (270, 260, 640, '#D9A88A'), (540, 280, 560, '#C9D6C0'), (830, 300, 600, '#E8C9A0'))):
        shape(c, rrect(x, 1300 - h, w, h, 6), colr, 6)
        for j in range(2):
            for i in range(2):
                shape(c, rrect(x + 40 + i * (w / 2 - 20), 1300 - h + 60 + j * 180, w / 2 - 70, 120, 6), '#BFE3F2', 4)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1300, W + 200, H + 300), P('#9AA0A8'))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1300, W + 200, 1360), P('#C9CED4'))
    c.drawLine(-200, 1300, W + 200, 1300, P(LINE, 'stroke', 6))
    c.drawLine(-200, 1360, W + 200, 1360, P(LINE, 'stroke', 4))


def chambre(c):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#3D4B7A'))
    shape(c, rrect(120, 380, 260, 360, 8), '#F2C14E', 6)  # poster
    text(c, 'ZOMBIE', 250, 540, 60, LINE)
    text(c, 'FAN', 250, 620, 60, ST['accent'])
    c.drawRect(skia.Rect.MakeLTRB(-200, 1400, W + 200, H + 300), P('#6B5A7A'))
    c.drawLine(-200, 1400, W + 200, 1400, P(LINE, 'stroke', 6))
    shape(c, rrect(560, 1150, 520, 330, 20), '#5E8C61', 6)  # lit
    shape(c, rrect(580, 1120, 160, 90, 30), '#FFFFFF', 4)


def bubble_txt(c, txt, x, y, w, h, tail, prog, size=90, colr=None, fill='#FFFFFF'):
    if prog <= 0:
        return
    D.bubble(c, x, y, w, h, tail, prog, fill)
    text(c, txt, x + w / 2, y + h / 2 + size * 0.35, size, colr or LINE)


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    maison(c)
    info = D.person(c, 540, 2350, 1650, 'mere', 'fier', 'tend', t=gt, blink=False)
    monstrify(c, info, gt, tongue=0.6 + 0.4 * math.sin(gt * 3))
    bubble_txt(c, 'COUCOU MON CHÉRI !', 360, 700, 660, 170, (560, 900), 1.0, 66)
    text(c, 'ILS IMITENT', 540, 230, 150, '#FFFFFF', LINE, 18)
    text(c, 'NOS VOIX', 540, 400, 170, MONSTRE, LINE, 20)


def s_split(c, lt, gt):
    for side, (x0, x1) in enumerate(((0, 540), (540, W))):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, 0, x1, H))
        maison(c)
        cx = (x0 + x1) / 2
        info = D.person(c, cx, 2000, 1050, 'mere', 'fier', 'bas', t=gt)
        if side == 1:
            monstrify(c, info, gt, tongue=0.5)
        c.restore()
    c.drawLine(540, 0, 540, H, P(LINE, 'stroke', 14))
    text(c, 'CE QU\'ILS VOIENT', 270, 300, 74, '#FFFFFF', LINE, 10)
    text(c, 'CE QUE TU VOIS', 810, 300, 74, MONSTRE, LINE, 10)
    D.label(c, 'TOI', 810, 860, (gt - wt('SEUL')) / 0.25, size=70)


def s_escalier(c, lt, gt):
    maison(c)
    for k in range(8):
        shape(c, rrect(lerp(80, 620, k / 8), 1350 - k * 110, 520, 110, 4), '#A07A4C', 5)
    u = ease(lt / 1.2)
    D.person(c, lerp(900, 420, u), lerp(560, 1200, u), 420, 'toi', 'neutre', 'bas', t=gt * 3)
    ta = wt('TABLE')
    bubble_txt(c, 'À TABLE !', 140, 180, 600, 200, (300, 460), (gt - ta + 0.1) / 0.2, 120)


def s_pere(c, lt, gt):
    maison(c)
    info = D.person(c, 540, 2250, 1250, 'pere', 'neutre', 'tend', t=gt)
    shape(c, rrect(250, 1180, 580, 420, 10), '#F4F4F0', 6)  # journal
    for k in range(6):
        c.drawLine(290, 1250 + k * 50, 790 if k % 2 else 620, 1250 + k * 50, P('#888888', 'stroke', 10))
    text(c, 'LE JOURNAL', 540, 1230, 50, LINE)
    table(c, 1600, plates=False)


def s_soeur(c, lt, gt):
    maison(c)
    D.person(c, 540, 2250, 1250, 'soeur', 'neutre', 'bas', t=gt, look=0.8)
    shape(c, rrect(560, 1250, 170, 300, 26), '#1A1A1A', 6)
    c.drawRect(skia.Rect.MakeXYWH(575, 1270, 140, 250), P('#FF2D55' if int(gt * 3) % 2 else '#25F4EE'))
    table(c, 1600, plates=False)


def s_sert(c, lt, gt):
    maison(c)
    D.person(c, 540, 2100, 1100, 'mere', 'neutre', 'tend', t=gt, back=True)
    table(c, 1500)
    shape(c, rrect(680, 1180, 200, 180, 40), '#9AA0A8', 6)  # casserole
    for k in range(5):
        c.drawPath(oval(720 + k * 25, 1180, 26, 10), P('#F2C14E'))


def s_revele(c, lt, gt):
    z = 1 + 0.12 * ease_out(lt / 2.5)
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
    maison(c)
    info = D.person(c, 540, 2350, 1650, 'mere', 'neutre', 'bas', t=gt, blink=False)
    ts, tl = wt('SIX'), wt('LANGUE')
    if gt > ts - 0.15:
        monstrify(c, info, gt, tongue=clamp((gt - tl + 0.1) / 0.5), eyes=clamp((gt - ts + 0.15) / 0.3))
    c.restore()
    if gt > ts - 0.1:
        c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P(MONSTRE, a=40))


def s_sourire(c, lt, gt):
    maison(c)
    info = D.person(c, 540, 2350, 1650, 'mere', 'fier', 'tend', t=gt, blink=False)
    monstrify(c, info, gt, tongue=1.0)
    tr = wt('REPRENDS')
    bubble_txt(c, 'TU REPRENDS DES PÂTES,', 70, 200, 940, 300, (520, 560), (gt - tr + 0.2) / 0.2, 70)
    if gt > tr:
        text(c, 'MON CHÉRI ?', 540, 450, 70, MONSTRE)


def s_meme(c, lt, gt):
    maison(c)
    info = D.person(c, 540, 2700, 2100, 'mere', 'fier', 'bas', t=gt, blink=False)
    monstrify(c, info, gt, tongue=0.4)
    for k in range(18):  # onde de voix
        hh = 40 + 120 * abs(math.sin(gt * 9 + k * 0.7))
        c.drawLine(140 + k * 45, 430 - hh / 2, 140 + k * 45, 430 + hh / 2, P('#FFFFFF', 'stroke', 18))
    text(c, 'MÊME VOIX', 540, 300, 110, '#FFFFFF', LINE, 12)
    if gt > wt('TABLIER') - 0.1:
        text(c, 'MÊME TABLIER', 540, 1700, 110, '#FFFFFF', LINE, 12, scale=back_out((gt - wt('TABLIER') + 0.1) / 0.2))


def s_personne(c, lt, gt):
    maison(c)
    im = D.person(c, 540, 1700, 600, 'mere', 'fier', 'bas', t=gt)
    monstrify(c, im, gt, tongue=0.8)
    D.person(c, 220, 1900, 620, 'pere', 'fier', 'bas', t=gt)
    D.person(c, 860, 1900, 580, 'soeur', 'fier', 'bas', t=gt, look=-1)
    table(c, 1500)
    text(c, 'MIAM !', 220, 1150, 70, '#FFFFFF', LINE, 8, rot=-8)
    text(c, 'TROP BON', 860, 1180, 60, '#FFFFFF', LINE, 8, rot=8)


def s_truc(c, lt, gt):
    maison(c)
    info = D.person(c, 540, 2350, 1650, 'toi', 'gene', 'bas', t=gt)
    x, hcy, r = info['head']
    sy = hcy - r * 0.2 + (lt * 140) % 80
    shape(c, poly([(x - r * 0.95, sy - 40), (x - r * 0.95 - 22, sy + 8), (x - r * 0.95 + 22, sy + 8)]), '#9CD3F0', 4)
    c.drawCircle(x - r * 0.95, sy + 8, 22, P('#9CD3F0'))
    bubble_txt(c, "J'AI OUBLIÉ UN TRUC…", 100, 230, 880, 220, (520, 600), (gt - wt('DIS') + 0.1) / 0.2, 80)


def s_sort(c, lt, gt):
    maison(c)
    shape(c, rrect(700, 700, 300, 650, 10), '#8C5A3C', 7)  # porte d'entrée
    c.drawCircle(740, 1050, 16, P('#F2C14E'))
    x = lerp(200, 820, ease(lt / 1.2))
    D.person(c, x, 1800, 560, 'toi', 'fier', 'bas', t=gt * 4, look=1)
    for k in range(3):
        nx, ny = x + 120 + k * 60, 1080 - ((lt * 200 + k * 60) % 180)
        c.drawCircle(nx, ny, 16, P(LINE)); c.drawLine(nx + 14, ny, nx + 14, ny - 60, P(LINE, 'stroke', 6))
    text(c, 'TRANQUILLE…', 540, 380, 120, '#FFFFFF', LINE, 14, rot=-4)


def s_facteur(c, lt, gt):
    rue(c)
    extra_arms(c, 540, 1850, 1000, gt)
    info = D.person(c, 540, 1850, 1000, 'facteur', 'fier', 'tend', t=gt)
    monstrify(c, info, gt, tongue=0.3)
    td = wt('DOUZE')
    if gt > td - 0.1:
        text(c, '12 BRAS', 540, 330, 160, '#FFFFFF', LINE, 18, scale=back_out((gt - td + 0.1) / 0.2))


def s_abribus(c, lt, gt):
    rue(c)
    shape(c, rrect(140, 700, 800, 40, 8), '#555B60', 6)  # toit de l'abribus
    for x in (170, 900):
        c.drawLine(x, 740, x, 1300, P(LINE, 'stroke', 16)); c.drawLine(x, 740, x, 1300, P('#9AA0A8', 'stroke', 10))
    c.drawRect(skia.Rect.MakeLTRB(180, 760, 890, 1290), P('#BFE3F2', a=90))
    shape(c, rrect(700, 1000, 160, 260, 8), '#FFFFFF', 4)
    text(c, 'BUS 12', 780, 1080, 40, LINE)
    x = lerp(260, 620, ease(lt / 1.6))
    c.save(); c.rotate(180, x, 740)
    info = D.person(c, x, 740, 520, 'voisine', 'fier', 'bas', t=gt * 3)
    monstrify(c, info, gt, tongue=0.4)
    c.restore()
    text(c, 'LA VOISINE', 540, 420, 110, '#FFFFFF', LINE, 12)


def s_bonjour(c, lt, gt):
    rue(c)
    for i, (x, k, h) in enumerate(((150, 'facteur', 560), (400, 'voisine', 520), (930, 'pere', 600), (700, 'mere', 540))):
        info = D.person(c, x, 1700 + (i % 2) * 120, h, k, 'fier', 'tend', t=gt + i)
        monstrify(c, info, gt + i, tongue=0.3)
        if lt > 0.2 + i * 0.2:
            text(c, 'BONJOUR !', x, 1700 + (i % 2) * 120 - h - 40, 56, '#FFFFFF', LINE, 8, rot=(-6 if i % 2 else 6))
    D.person(c, 540, 2100, 640, 'toi', 'peur', 'bas', t=gt)


def s_fonce(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#3D4B7A'))
    for k in range(30):
        y = (k * 97 + gt * 1500) % 2200 - 100
        c.drawLine(-100, y, W + 100, y, P('#FFFFFF', 'stroke', 6, a=70))
    D.person(c, 540, 1700 + abs(math.sin(gt * 14)) * -40, 900, 'toi', 'peur', 'peur', t=gt * 4)
    text(c, 'VITE !', 540, 380, 180, ST['key'], LINE, 18, rot=-6)


def s_porte(c, lt, gt):
    chambre(c)
    td = wt('PORTE')
    sh = math.sin(gt * 60) * 14 * math.exp(-(gt - td) * 6) if gt > td else 0
    c.save(); c.translate(sh, 0)
    shape(c, rrect(60, 520, 380, 880, 8), '#8C5A3C', 8)
    c.drawCircle(400, 960, 18, P('#F2C14E'))
    c.restore()
    D.person(c, 330, 1850, 760, 'toi', 'peur', 'bas', t=gt * 3)
    if gt > td:
        text(c, 'BLAM !', 640, 500, 170, '#FFFFFF', LINE, 18, rot=8, scale=back_out((gt - td) / 0.2))


def s_choix(c, lt, gt):
    chambre(c)
    shape(c, rrect(60, 520, 380, 880, 8), '#8C5A3C', 8)
    D.person(c, 540, 2050, 560, 'toi', 'peur', 'bas', t=gt)
    S.choice_buttons(c, gt, wt('BARRICADES'), wt('CHERCHER'), 'JE ME BARRICADE ?', 'VRAIE MÈRE ?', V.end + 0.2)
    if gt > wt('TU', 31.5):
        text(c, 'TU FAIS QUOI ?', 540, 450, 140, '#FFFFFF', LINE, 16, scale=back_out((gt - wt('TU', 31.5)) / 0.2))


PLAN = [
    (0.0, s_hook, 'left', False),
    (3.1, s_split, 'left', True),
    (5.25, lambda c, lt, gt: S.jour_card(c, lt, 1), 'up', True),
    (6.85, s_escalier, 'up', True),
    (8.17, s_pere, 'left', True),
    (9.35, s_soeur, 'left', True),
    (10.88, s_sert, 'left', True),
    (12.18, s_revele, 'up', True),
    (15.57, s_sourire, 'left', True),
    (17.85, s_meme, 'up', True),
    (19.5, s_personne, 'left', True),
    (20.74, s_truc, 'up', True),
    (22.05, s_sort, 'left', True),
    (23.24, s_facteur, 'up', True),
    (25.28, s_abribus, 'left', True),
    (27.17, s_bonjour, 'left', True),
    (29.45, s_fonce, 'up', False),
    (30.78, s_porte, 'left', True),
    (31.8, s_choix, 'up', True),
]


def build():
    ep = S.Episode(HERE, V, PLAN, END, name='imitateurs_p1',
                   key_y={'MONSTRES', 'VOIX', 'VISAGE', 'MÈRE', 'TABLE', 'PÈRE', 'JOURNAL', 'SŒUR', 'TIKTOK', 'PÂTES', 'SIX',
                          'YEUX', 'LANGUE', 'TABLIER', 'TRUC', 'TRANQUILLE', 'FACTEUR', 'DOUZE', 'VOISINE', 'PLAFOND', 'BONJOUR,',
                          'BONJOUR', 'CHAMBRE', 'PORTE', 'BARRICADES', 'VRAIE', 'SEUL', 'HUMAINS'},
                   key_r={'PERSONNE', 'MÈTRES', 'RIEN'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (cu[2] - 0.1, cu[3]), (wt('REPRENDS') - 0.2, cu[9]), (wt('DIS') - 0.1, cu[12]),
                 (cu[18] - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(1.0)
    slurp = np.sin(2 * np.pi * (300 + 500 * t) * t) * 0.3 * sfx._env(len(t), 0.02, 0.3) * (np.sin(2 * np.pi * 18 * t) > 0)
    glitch = sfx._bp(sfx.rng.standard_normal(int(0.4 * SR)), 1000, 6000) * (sfx.rng.random(int(0.4 * SR)) > 0.7) * 2
    ev = [(0.0, 'impact', 0.9), (0.05, slurp, 0.6), (cu[1], glitch, 0.6), (wt('SEUL') - 0.1, 'pop', 0.5),
          (cu[2], 'flip', 0.8), (cu[2] + 0.05, 'impact', 0.6), (wt('TABLE') - 0.1, 'pop', 0.5)]
    for k in range(4):
        ev.append((cu[3] + 0.1 + k * 0.28, sfx.pop(500, 300, 0.05), 0.4))
    ev += [(cu[4] + 0.1, sfx._bp(sfx.rng.standard_normal(int(0.3 * SR)), 1500, 5000) * 0.5, 0.5),
           (cu[5] + 0.1, sfx.beep(1800, 0.05), 0.5), (cu[5] + 0.4, sfx.beep(2100, 0.05), 0.5),
           (wt('SIX') - 0.15, glitch, 0.8), (wt('SIX') - 0.1, 'impact', 0.8), (wt('LANGUE') - 0.1, slurp, 0.8),
           (wt('REPRENDS') - 0.2, 'pop', 0.4), (cu[9] + 0.05, 'hum', 0.4), (cu[10] + 0.1, 'sparkle', 0.3),
           (wt('DIS') - 0.1, sfx.pop(300, 120, 0.15), 0.6)]
    for k in range(3):
        ev.append((cu[12] + 0.15 + k * 0.3, sfx.beep(900 + k * 200, 0.12), 0.4))
    ev += [(wt('DOUZE') - 0.1, 'impact', 0.6), (cu[13] + 0.1, slurp, 0.4), (cu[14] + 0.1, glitch, 0.5)]
    for k in range(4):
        ev.append((cu[15] + 0.25 + k * 0.2, 'pop', 0.4))
    ev += [(cu[15] + 0.2, 'heartbeat', 0.6), (cu[16], sfx.whoosh(1.0, 300, 3000), 0.6),
           (wt('PORTE'), L['thud'](), 1.0), (wt('PORTE'), 'impact', 0.6),
           (wt('BARRICADES'), 'pop', 0.7), (wt('CHERCHER'), 'pop', 0.7), (V.end + 0.2, 'ding', 0.5)]
    return ev


def couvertures(ep):
    from PIL import Image
    surf = skia.Surface(W, H); c = surf.getCanvas()
    s_hook(c, 0.4, 0.4)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 80, 1080, 1520)).save(os.path.join(HERE, 'couverture_3x4.png'))
    s2 = skia.Surface(1920, 1080); c2 = s2.getCanvas()
    c2.drawRect(skia.Rect.MakeLTRB(0, 0, 1920, 1080), P('#2A1A3A'))
    c2.save(); c2.translate(1280, 0); c2.scale(1080 / 1920, 1080 / 1920); c2.drawImage(img, 0, 0); c2.restore()
    c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
    shape(c2, rrect(120, 160, 330, 90, 45), ST['accent'], 5)
    text(c2, 'PARTIE 1', 285, 225, 62, '#FFFFFF')
    text(c2, 'ILS IMITENT', 120, 500, 190, '#FFFFFF', LINE, 18, align='left')
    text(c2, 'NOS VOIX', 120, 720, 220, MONSTRE, LINE, 22, align='left')
    s2.makeImageSnapshot().save(os.path.join(HERE, 'couverture_16x9.png'), skia.kPNG)


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        n = len(PLAN)
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < n else END - 0.6 for i in range(n)]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        ep.apercu(ts)
        from PIL import Image
        s = Image.new('RGB', (7 * 240, 3 * 427), 'white')
        for i, t in enumerate(ts[:21]):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((240, 427)), ((i % 7) * 240, (i // 7) * 427))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
    elif cmd == 'couvertures':
        couvertures(ep)
