"""LES IMITATEURS — Partie 2 : les deux mères. Ambiance plus sombre (étalonnage froid + vignette sur toute la vidéo).
python3 montage.py apercu [t...] | rendu | couvertures
"""
import importlib.util, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SURVIE = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'survie')
sys.path.insert(0, SURVIE)
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST

_spec = importlib.util.spec_from_file_location('imi1', os.path.join(os.path.dirname(HERE), 'partie1', 'montage.py'))
p1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(p1)
MONSTRE = p1.MONSTRE


def _fix(words):
    out = []
    for w in words:
        if w['t'] == 'EST' and 18 < w['s'] < 18.6:
            w['t'] = 'ET'
        if w['t'] == 'TA' and 26.2 < w['s'] < 26.6:
            w['t'] = "T'AS"
        if w['t'] == 'LES' and 31.5 < w['s'] < 31.9:
            w['t'] = "L'ÉCOUTE"
        if w['t'] == 'COÛTE':
            out[-1]['e'] = w['e']; out[-1]['brk'] = True
            continue
        if w['t'] == 'À' and 35.4 < w['s'] < 35.7:
            continue
        if w['t'] == '':
            if out:
                out[-1]['brk'] = True
            continue
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix={'RAPPELLES': 'RAPPEL', 'IGNITENT': 'IMITENT', 'VIENT': 'VIENS', 'NORMAL': 'NORMALE',
                      'MAIGRIE': 'MAIGRI', 'CHÉRIE': 'CHÉRI', 'PATTES': 'PÂTES'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 2.3, 2)


# ------------------------------------------------------------------ étalonnage sombre
def grade(c, t):
    p = skia.Paint(Color=skia.Color(70, 80, 110, 115))
    p.setBlendMode(skia.BlendMode.kSaturation)
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    c.drawRect(skia.Rect.MakeWH(W, H), P('#0A1430', a=55))
    vg = skia.Paint(AntiAlias=True)
    vg.setShader(skia.GradientShader.MakeRadial((540, 900), 1250, [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 10, 190)], [0.45, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), vg)


class Sombre(S.Episode):
    def frame(self, c, t):
        i = self.shot_index(t)
        TR = self.tr
        nxt = i + 1 if i + 1 < len(self.plan) and t > self.cuts[i + 1] - TR / 2 else None
        prv = i - 1 if i > 0 and t < self.cuts[i] + TR / 2 else None
        if nxt is not None or prv is not None:
            a, b = (i, nxt) if nxt is not None else (prv, i)
            p = ease((t - (self.cuts[b] - TR / 2)) / TR)
            vx, vy = {'left': (-W, 0), 'right': (W, 0), 'up': (0, -H), 'down': (0, H)}[self.plan[b][2]]
            self.draw_shot(c, a, t, vx * p, vy * p)
            self.draw_shot(c, b, t, -vx * (1 - p), -vy * (1 - p))
        else:
            self.draw_shot(c, i, t, 0, 0)
        grade(c, t)
        self.captions(c, t)


# ------------------------------------------------------------------ décors
def nuit_rue(c, gt):
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1300), 'nuit')
    for k, (x, w, h, colr) in enumerate(((-40, 300, 520, '#4B4766'), (270, 260, 640, '#3E3A58'), (540, 280, 560, '#46425E'), (830, 300, 600, '#3A3650'))):
        shape(c, rrect(x, 1300 - h, w, h, 6), colr, 6)
        for j in range(2):
            for i in range(2):
                lit = (k + i + j) % 3 == 0
                shape(c, rrect(x + 40 + i * (w / 2 - 20), 1300 - h + 60 + j * 180, w / 2 - 70, 120, 6), '#F2D27A' if lit else '#1A1E33', 4)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1300, W + 200, H + 300), P('#2A2838'))
    c.drawLine(-200, 1300, W + 200, 1300, P(LINE, 'stroke', 6))
    for x in (160, 900):  # lampadaires
        c.drawLine(x, 1300, x, 700, P('#111111', 'stroke', 16))
        c.drawCircle(x, 690, 26, P('#FFE9A6'))
        c.drawCircle(x, 690, 160, P('#FFE9A6', a=35))


def maison_nuit(c):
    p1.maison(c)
    S.darkness(c, 0.55, [('spot', (540, 1100), 900)])


def cinema(c, gt):
    nuit_rue(c, gt)
    shape(c, rrect(120, 560, 840, 760, 8), '#5A2A2A', 8)
    shape(c, rrect(80, 460, 920, 150, 10), '#2B1B1B', 8)
    letters = 'CINÉMA'
    for k, ch in enumerate(letters):
        on = not (k == 2 and int(gt * 7) % 3 == 0)
        text(c, ch, 230 + k * 125, 580, 110, '#FFD23F' if on else '#5A4A1A', LINE, 6)
    shape(c, rrect(380, 880, 320, 440, 8), '#1A1010', 6)


def stamp(c, txt, x, y, prog, colr=None, size=120, rot=-8):
    if prog <= 0:
        return
    u = back_out(prog)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(u, u)
    w = D.measure(txt, size)
    shape(c, rrect(-w / 2 - 30, -size * 0.85, w + 60, size * 1.15, 14), None, 12, colr or ST['accent'])
    text(c, txt, 0, size * 0.1, size, colr or ST['accent'])
    c.restore()


def croix(c, x, y, s, prog):
    if prog <= 0:
        return
    u = ease(prog / 0.4)
    c.drawLine(x - 160 * s, y - 160 * s, lerp(x - 160 * s, x + 160 * s, u), lerp(y - 160 * s, y + 160 * s, u), P(ST['accent'], 'stroke', 34 * s))
    if prog > 0.4:
        u2 = ease((prog - 0.4) / 0.4)
        c.drawLine(x + 160 * s, y - 160 * s, lerp(x + 160 * s, x - 160 * s, u2), lerp(y - 160 * s, y + 160 * s, u2), P(ST['accent'], 'stroke', 34 * s))


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    maison_nuit(c)
    info = D.person(c, 540, 2350, 1650, 'mere', 'fier', 'bas', t=gt, blink=False)
    p1.monstrify(c, info, gt, tongue=0.5 + 0.3 * math.sin(gt * 3))
    text(c, 'TA MÈRE', 540, 230, 150, '#FFFFFF', LINE, 18)
    text(c, 'A ÉTÉ REMPLACÉE', 540, 380, 120, MONSTRE, LINE, 16)


def s_depart(c, lt, gt):
    nuit_rue(c, gt)
    shape(c, rrect(620, 800, 360, 500, 8), '#4B4766', 6)  # ta maison
    shape(c, rrect(700, 880, 200, 160, 6), '#F2D27A', 5)
    info = {'head': (800, 950, 55)}
    c.drawCircle(800, 960, 50, P('#2A1A3A'))
    for k in (-1, 0, 1):
        c.drawCircle(800 + k * 16, 950, 6, P('#FFE14D')); c.drawCircle(800 + k * 16, 968, 6, P('#FFE14D'))
    D.person(c, lerp(380, 300, ease(lt / 1.8)), 1850, 760, 'toi', 'decide', 'lampe', t=gt * 2, prop='lampe', back=False, look=1)
    if gt > wt('VRAIE') - 0.1:
        text(c, 'LA VRAIE ?', 380, 400, 140, '#FFFFFF', LINE, 16, scale=back_out((gt - wt('VRAIE') + 0.1) / 0.2))


def s_rappel(c, lt, gt):
    p1.s_split(c, lt, gt)
    c.save(); c.translate(540, 180); c.rotate(-4)
    shape(c, rrect(-250, -70, 500, 120, 14), ST['key'], 6)
    text(c, 'RAPPEL', 0, 38, 100, LINE)
    c.restore()


def lieu(c, gt, kind, lt):
    nuit_rue(c, gt) if kind != 'parc' else None
    if kind == 'parc':
        D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1300), 'nuit')
        c.drawRect(skia.Rect.MakeLTRB(-200, 1300, W + 200, H + 300), P('#1E3A28'))
        for x in (180, 520, 880):
            c.drawLine(x, 1300, x, 900, P('#3A2418', 'stroke', 40))
            c.drawCircle(x, 820, 190, P('#2C5A3A')); c.drawCircle(x, 820, 190, P(LINE, 'stroke', 6))
        shape(c, rrect(380, 1420, 320, 40, 8), '#6B4E2E', 5)
        lab = 'LE PARC'
    elif kind == 'gare':
        shape(c, rrect(100, 600, 880, 700, 8), '#4E5866', 8)
        shape(c, oval(540, 760, 120, 120), '#E9E4DA', 6)
        c.drawLine(540, 760, 540, 690, P(LINE, 'stroke', 10)); c.drawLine(540, 760, 590, 760, P(LINE, 'stroke', 10))
        lab = 'LA GARE'
    else:
        shape(c, rrect(240, 300, 600, 1000, 6), '#33405A', 8)
        for j in range(6):
            for i in range(3):
                shape(c, rrect(290 + i * 180, 360 + j * 150, 140, 100, 4), '#1A1E33', 3)
        lab = 'SON BOULOT'
    D.person(c, 540, 1850, 520, 'toi', 'peur', 'lampe', t=gt, prop='lampe')
    S.darkness(c, 0.55, [('cone', (300, 1500), (700, 1100), 220)])
    text(c, lab, 540, 330, 120, '#FFFFFF', LINE, 14)
    croix(c, 540, 1050, 1.6, (lt - 0.25) / 0.45)


def s_jour2(c, lt, gt):
    nuit_rue(c, gt)
    D.person(c, 540, 1850, 620, 'toi', 'decide', 'lampe', t=gt * 2, prop='lampe', look=math.sin(gt * 2))
    S.darkness(c, 0.5, [('cone', (300, 1500), (800, 1200), 240)])
    stamp(c, 'JOUR 2', 540, 420, lt / 0.2, '#FFFFFF', 150, -5)


def s_parc(c, lt, gt):
    lieu(c, gt, 'parc', lt)


def s_gare(c, lt, gt):
    lieu(c, gt, 'gare', lt)


def s_boulot(c, lt, gt):
    lieu(c, gt, 'bureau', lt)


def s_rien(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#0E0F16'))
    text(c, 'RIEN.', 540, 1050, 260, '#FFFFFF', LINE, 20, scale=lerp(1.15, 1.0, ease_out(lt / 0.3)))


def s_jour4(c, lt, gt):
    z = 1 + 0.15 * ease(lt / 3.5)
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    maison_nuit(c)
    shape(c, rrect(-40, 300, 260, 1100, 6), '#5A3E2E', 8)  # chambranle
    tf = wt('FIGES')
    info = D.person(c, 360, 2050, 1100, 'toi', 'choc' if gt > tf - 0.1 else 'peur', 'bas', t=gt if gt < tf else tf, blink=False,
                    bob=gt < tf)
    c.restore()
    stamp(c, 'JOUR 4', 540, 330, lt / 0.2, '#FFFFFF', 140, -5)
    if gt > tf - 0.05:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=90))


def s_table(c, lt, gt):
    z = 1 + 0.12 * ease(lt / 1.9)
    c.save(); c.translate(540, 1300); c.scale(z, z); c.translate(-540, -1300)
    maison_nuit(c)
    D.person(c, 540, 1750, 640, 'toi', 'neutre', 'bas', t=gt, back=True)
    p1.table(c, 1550)
    c.restore()
    S.darkness(c, 0.4, [('spot', (540, 1200), 650)])


def s_copie(c, lt, gt):
    z = 1 + 0.18 * ease(lt / 2.2)
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
    maison_nuit(c)
    info = D.person(c, 540, 2400, 1700, 'toi', 'fier', 'bas', t=gt, blink=False)
    ts = wt('SIX')
    if gt > ts - 0.12:
        p1.monstrify(c, info, gt, tongue=0.0, eyes=clamp((gt - ts + 0.12) / 0.3))
    p1.table(c, 1720)
    c.restore()
    if gt > ts - 0.1:
        c.drawRect(skia.Rect.MakeWH(W, H), P(MONSTRE, a=50))
    if gt > wt('SOURIRE') - 0.1:
        text(c, 'TON SOURIRE', 540, 300, 100, '#FFFFFF', LINE, 12, alpha=255 if gt < wt('VOIX', 17.5) - 0.1 else 120)
    if gt > wt('VOIX', 17.5) - 0.1:
        text(c, 'TA VOIX', 540, 430, 100, '#FFFFFF', LINE, 12, alpha=255 if gt < ts - 0.1 else 120)
    if gt > ts - 0.1:
        text(c, 'SIX YEUX', 540, 580, 140, MONSTRE, LINE, 16, scale=back_out((gt - ts + 0.1) / 0.2))


def s_sms(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#0E0F16'))
    vib = math.sin(gt * 90) * 10 if lt < 0.8 else 0
    c.save(); c.translate(vib, 0)
    shape(c, rrect(250, 300, 580, 1200, 70), '#1A1A1A', 10)
    c.drawRect(skia.Rect.MakeXYWH(280, 380, 520, 1040), P('#1E2433'))
    text(c, 'MAMAN', 540, 470, 60, '#FFFFFF')
    tc = wt('CINÉMA')
    if gt > tc - 0.3:
        D.bubble(c, 310, 560, 460, 180, (360, 760), (gt - tc + 0.3) / 0.2, '#3A86FF')
        text(c, 'VIEUX CINÉMA.', 540, 670, 60, '#FFFFFF')
    tv = wt('VIENS')
    if gt > tv - 0.1:
        D.bubble(c, 310, 800, 460, 160, (360, 990), (gt - tv + 0.1) / 0.2, '#3A86FF')
        text(c, 'VIENS VITE.', 540, 900, 64, '#FFFFFF')
    c.restore()
    if lt < 0.8:
        text(c, 'BZZZ', 860, 300, 90, '#FFFFFF', LINE, 10, rot=10)


def s_cours(c, lt, gt):
    nuit_rue(c, gt)
    for k in range(30):
        y = (k * 97 + gt * 1800) % 2200 - 100
        c.drawLine(-100, y, W + 100, y, P('#FFFFFF', 'stroke', 5, a=50))
    D.person(c, 540, 1800 - abs(math.sin(gt * 14)) * 40, 880, 'toi', 'peur', 'peur', t=gt * 4)


def mere_reelle(c, gt, x=540, fy=2350, h=1650, emo='triste'):
    return D.person(c, x, fy, h, 'mere2', emo, 'bas', t=gt, blink=False)


def s_retrouve(c, lt, gt):
    cinema(c, gt)
    D.person(c, 540, 1800, 620, 'mere2', 'triste', 'tend', t=gt)
    S.darkness(c, 0.5, [('spot', (540, 1450), 520)])
    if gt > wt('DEUX', 24) - 0.1:
        text(c, 'DEUX YEUX.', 540, 330, 120, '#FFFFFF', LINE, 14)


def s_mere1(c, lt, gt):
    cinema(c, gt)
    mere_reelle(c, gt)
    S.darkness(c, 0.45, [('spot', (540, 1100), 750)])
    tc = wt('CHÉRI')
    bp = (gt - tc + 0.15) / 0.2
    if bp > 0:
        D.bubble(c, 70, 140, 940, 420, (520, 700), bp)
        text(c, 'MON CHÉRI… T\'AS MAIGRI.', 540, 300, 72, LINE)
        if gt > wt('FAIT', 26.5) - 0.1:
            text(c, 'ÇA FAIT DES JOURS', 540, 410, 72, LINE)
            text(c, 'QUE JE TE CHERCHE.', 540, 500, 72, LINE)


def s_derriere(c, lt, gt):
    z = 1 + 0.08 * ease(lt / 2.6)
    c.save(); c.translate(540, 1200); c.scale(z, z); c.translate(-540, -1200)
    cinema(c, gt)
    td = wt('DEUXIÈME')
    u = ease((gt - td + 0.3) / 0.8)
    D.person(c, 760, 1700, 560, 'mere2', 'neutre', 'bas', t=gt, blink=False)
    D.person(c, 380, 1880, 680, 'mere2', 'triste', 'tend', t=gt)
    c.restore()
    S.darkness(c, lerp(0.85, 0.5, u), [('spot', (380, 1500), 450), ('spot', (760, 1350), 380 * u + 10)])


def s_mere2(c, lt, gt):
    cinema(c, gt)
    mere_reelle(c, gt, emo='decide')
    S.darkness(c, 0.45, [('spot', (540, 1100), 750)])
    tc = wt('CHÉRI', 30.5)
    bp = (gt - tc + 0.15) / 0.2
    if bp > 0:
        D.bubble(c, 70, 140, 940, 420, (520, 700), bp)
        text(c, "CHÉRI, NE L'ÉCOUTE PAS !", 540, 300, 72, ST['accent'])
        if gt > wt('RENTRE') - 0.1:
            text(c, 'RENTRE À LA MAISON,', 540, 410, 72, LINE)
        if gt > wt('GARDÉ') - 0.2:
            text(c, "JE T'AI GARDÉ DES PÂTES.", 540, 500, 72, LINE)


def deux_meres(c, gt, flick=True):
    cinema(c, gt)
    a = D.person(c, 300, 1850, 700, 'mere2', 'triste', 'bas', t=gt, blink=False)
    b = D.person(c, 780, 1850, 700, 'mere2', 'triste', 'bas', t=gt + 0.7, blink=False)
    k = 0.55 + (0.25 if flick and int(gt * 9) % 5 == 0 else 0)
    S.darkness(c, k, [('spot', (300, 1450), 420), ('spot', (780, 1450), 420)])
    return a, b


def s_ment(c, lt, gt):
    deux_meres(c, gt)
    text(c, '?', 540, 1250, 300, ST['accent'], LINE, 20, scale=back_out(lt / 0.2))


def s_choix(c, lt, gt):
    a, b = deux_meres(c, gt, flick=False)
    for (inf, n) in ((a, '1'), (b, '2')):
        x, hcy, r = inf['head']
        shape(c, oval(x, hcy - r * 1.6, 60, 60), '#FFFFFF', 6)
        text(c, n, x, hcy - r * 1.6 + 32, 90, LINE)
    tu = wt('TU', 35)
    if gt > tu - 0.05:
        text(c, 'TU CROIS LAQUELLE ?', 540, 330, 105, '#FFFFFF', LINE, 14, scale=back_out((gt - tu + 0.05) / 0.2))
    S.choice_buttons(c, gt, wt('PREMIÈRE'), wt('DEUXIÈME', 35.8), 'LA 1RE ?', 'LA 2E ?', V.end + 0.2)


PLAN = [
    (0.0, s_hook, 'left', False),
    (1.9, s_depart, 'left', True),
    (3.83, s_rappel, 'up', True),
    (7.43, s_jour2, 'left', True),
    (8.98, s_parc, 'left', True),
    (9.6, s_gare, 'left', True),
    (10.27, s_boulot, 'left', True),
    (10.9, s_rien, 'up', True),
    (11.35, s_jour4, 'up', True),
    (15.12, s_table, 'up', True),
    (16.98, s_copie, 'up', True),
    (19.22, s_sms, 'left', True),
    (22.02, s_cours, 'left', True),
    (23.68, s_retrouve, 'left', True),
    (25.48, s_mere1, 'up', True),
    (28.26, s_derriere, 'left', False),
    (31.1, s_mere2, 'right', True),
    (34.17, s_ment, 'up', True),
    (35.15, s_choix, 'left', True),
]


def build():
    ep = Sombre(HERE, V, PLAN, END, name='imitateurs_p2',
                key_y={'MÈRE', 'VRAIE', 'MONSTRES', 'VOIX', 'VISAGE', 'VILLE', 'PARC', 'GARE', 'BOULOT', 'MAISON', 'TOI',
                       'SOURIRE', 'TÉLÉPHONE', 'CINÉMA', 'VITE', 'POSSIBLE', 'NORMALE', 'DEUXIÈME', 'PREMIÈRE', 'SEUL'},
                key_r={'MONSTRE', 'REMPLACÉE', 'RIEN', 'FIGES', 'SIX', 'YEUX', 'MENT'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (cu[7] - 0.05, cu[8]), (wt('CHÉRI') - 0.15, cu[15]), (wt('CHÉRI', 30.5) - 0.15, cu[17]), (cu[18] - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(END)
    drone = (np.sin(2 * np.pi * 48 * t) + 0.5 * np.sin(2 * np.pi * 72.3 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.15 * t)) * 0.18
    glitch = sfx._bp(sfx.rng.standard_normal(int(0.4 * SR)), 1000, 6000) * (sfx.rng.random(int(0.4 * SR)) > 0.7) * 2
    ev = [(0.0, drone, 0.5), (0.0, 'impact', 0.9), (0.05, glitch, 0.5), (cu[2], glitch, 0.5),
          (wt('VRAIE') - 0.1, 'pop', 0.4), (cu[3] + 0.05, 'impact', 0.6)]
    for k in (4, 5, 6):
        ev.append((cu[k] + 0.3, L['thud'](), 0.6))
    ev += [(cu[7], 'impact', 0.7), (cu[8] + 0.05, 'impact', 0.6)]
    for k in range(5):
        ev.append((cu[8] + 0.4 + k * 0.25, sfx.pop(420, 300, 0.05), 0.35))
    ev += [(wt('FIGES') - 0.05, 'heartbeat', 0.9), (wt('FIGES') + 0.9, 'heartbeat', 0.9), (cu[9] + 0.5, 'heartbeat', 0.8),
           (wt('SIX') - 0.12, glitch, 0.9), (wt('SIX') - 0.1, 'impact', 0.9),
           (cu[11] + 0.05, sfx._bp(sfx.rng.standard_normal(int(0.8 * SR)), 80, 200) * 3, 0.8),
           (wt('CINÉMA') - 0.3, 'pop', 0.4), (wt('VIENS') - 0.1, 'pop', 0.4)]
    for k in range(7):
        ev.append((cu[12] + 0.05 + k * 0.22, L['thud'](), 0.5))
    ev += [(cu[13] + 0.1, 'heartbeat', 0.6), (wt('CHÉRI') - 0.15, 'pop', 0.3),
           (wt('DEUXIÈME') - 0.3, 'rise', 0.6), (wt('DEUXIÈME') + 0.2, 'impact', 0.7), (wt('CHÉRI', 30.5) - 0.15, 'pop', 0.3),
           (cu[17] + 0.05, 'heartbeat', 0.8), (wt('PREMIÈRE'), 'pop', 0.6), (wt('DEUXIÈME', 35.8), 'pop', 0.6), (V.end + 0.2, 'ding', 0.4)]
    return ev


def couvertures(ep):
    from PIL import Image
    surf = skia.Surface(W, H); c = surf.getCanvas()
    deux_meres(c, 0.3, flick=False)
    grade(c, 0)
    S.pill(c, 'PARTIE 2', 150)
    text(c, 'UNE DES DEUX', 540, 380, 140, '#FFFFFF', LINE, 16)
    text(c, 'EST UN MONSTRE', 540, 540, 120, MONSTRE, LINE, 16)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 80, 1080, 1520)).save(os.path.join(HERE, 'couverture_3x4.png'))
    s2 = skia.Surface(1920, 1080); c2 = s2.getCanvas()
    c2.drawRect(skia.Rect.MakeLTRB(0, 0, 1920, 1080), P('#141B38'))
    c2.save(); c2.translate(1280, 0); c2.scale(1080 / 1920, 1080 / 1920); c2.drawImage(img, 0, 0); c2.restore()
    c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
    text(c2, 'UNE DES DEUX', 120, 480, 170, '#FFFFFF', LINE, 18, align='left')
    text(c2, 'EST UN MONSTRE', 120, 680, 150, MONSTRE, LINE, 18, align='left')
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
