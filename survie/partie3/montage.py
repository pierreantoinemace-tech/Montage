"""SURVIE — Partie 3 : l'un de nous cache une morsure (suite directe de la P2 ; ressorts US : morsure cachée,
radio de l'armée, compte à rebours). python3 montage.py apercu [t...] | rendu | couvertures
"""
import importlib.util, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST

_spec = importlib.util.spec_from_file_location('p2m', os.path.join(os.path.dirname(HERE), 'partie2', 'montage.py'))
p2 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(p2)

V = S.Voix(HERE, fix={'GANG': 'GANT', 'TOQUIS': 'TALKIE', 'TOUT': 'TOUTE', 'DE…': 'DE…'})
wt = V.wt
END = round(V.end + 2.3, 2)


# ------------------------------------------------------------------ éléments
def countdown(c, gt, y=150, s=1.0):
    rest = 12 * 3600 - int(gt)
    txt = f'{rest // 3600:02d}:{rest % 3600 // 60:02d}:{rest % 60:02d}'
    shape(c, rrect(540 - 300 * s, y - 75 * s, 600 * s, 150 * s, 24 * s), '#15161C', 6)
    text(c, txt, 540, y + 45 * s, 125 * s, '#FF3B30')
    text(c, "AVANT L'ÉVACUATION", 540, y + 120 * s, 42 * s, '#FFFFFF', LINE, 8)


def lineup_bg(c):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#5D6B7A'))
    for k, cm in enumerate(range(200, 120, -10)):
        y = 1000 + k * 95
        c.drawLine(-100, y, W + 100, y, P('#E9EEF2', 'stroke', 5, a=170))
        text(c, str(cm), 40, y - 12, 40, '#E9EEF2', align='left', alpha=200)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1760, W + 200, H + 300), P('#3A4552'))
    c.drawLine(-100, 1760, W + 100, 1760, P(LINE, 'stroke', 6))


LINEUP = ((230, 'vigile', 600), (540, 'toi', 560), (850, 'mamie', 520))


def lineup(c, gt, spot=None, marks=True, glove=False, emo=None):
    lineup_bg(c)
    infos = []
    for i, (x, kind, h) in enumerate(LINEUP):
        e = emo or ('peur' if kind != 'mamie' else 'decide')
        infos.append(D.person(c, x, 1750, h, kind, e, 'bas', t=gt + i, look=math.sin(gt * 2 + i) * 0.8,
                              prop='gant' if (glove and kind == 'mamie') else None))
    lights = [('spot', (x, 1400), 330) for (x, _, _) in LINEUP] if spot is None else [('spot', (LINEUP[spot][0], 1350), 380)]
    S.darkness(c, 0.55, lights)
    if marks:
        for i, inf in enumerate(infos):
            if spot is None or spot == i:
                text(c, '?', inf['head'][0], inf['top'] - 30, 150, ST['key'], LINE, 14)
    return infos


def bite_mark(c, cx, cy, s, prog=1.0, denture=False):
    n = 7
    for row in (-1, 1):
        for k in range(n):
            if k / n > prog:
                break
            a = math.pi * (0.15 + 0.7 * k / (n - 1))
            x = cx + math.cos(a) * 90 * s
            y = cy + row * (55 * s - (1 - math.sin(a)) * 60 * s)
            if denture:
                shape(c, rrect(x - 13 * s, y - 16 * s, 26 * s, 32 * s, 8 * s), '#B3261E', 3)
            else:
                c.drawPath(oval(x, y, 12 * s, 16 * s), P('#B3261E'))


def big_hand(c, cx, cy, s, glove=0.0):
    skin = ST['skin']
    for k in range(4):
        shape(c, rrect(cx - 150 * s + k * 78 * s, cy - 360 * s + abs(k - 1.5) * 25 * s, 66 * s, 260 * s, 33 * s), skin)
    shape(c, rrect(cx - 175 * s, cy - 150 * s, 330 * s, 360 * s, 90 * s), skin)
    shape(c, rrect(cx - 250 * s, cy - 120 * s, 110 * s, 220 * s, 55 * s), skin)
    shape(c, rrect(cx - 150 * s, cy + 170 * s, 270 * s, 300 * s, 40 * s), '#B48AC4')  # manche
    if glove > 0:
        off = (1 - glove) * 0 - (1 - glove) * 0
        dy = (1 - glove) * 900 * -1
        c.save(); c.translate(0, -dy * 0 - (1 - glove) * -0)
        c.restore()


def mitt_big(c, cx, cy, s):
    mit = skia.Path(); mit.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - 200 * s, cy - 360 * s, 400 * s, 560 * s), 190 * s, 190 * s))
    mit = skia.Op(mit, oval(cx - 230 * s, cy - 60 * s, 90 * s, 150 * s), skia.PathOp.kUnion_PathOp)
    shape(c, mit, '#D9443A', 8)
    c.save(); c.clipPath(mit, doAntiAlias=True)
    for i in range(-10, 11):
        c.drawLine(cx + i * 45 * s, cy - 400 * s, cx + i * 45 * s, cy + 300 * s, P('#FFFFFF', 'stroke', 10 * s, a=110))
        c.drawLine(cx - 300 * s, cy + i * 45 * s, cx + 300 * s, cy + i * 45 * s, P('#FFFFFF', 'stroke', 10 * s, a=110))
    c.restore()
    shape(c, rrect(cx - 210 * s, cy + 160 * s, 420 * s, 90 * s, 20 * s), '#FFFFFF', 6)


def marker_circle(c, cx, cy, r, prog):
    if prog <= 0:
        return
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), -90, 360 * clamp(prog))
    c.drawPath(p, P('#FF3B30', 'stroke', 16))


def helico(c, x, y, s, gt):
    shape(c, oval(x, y, 190 * s, 90 * s), '#4E5B3A', 6)
    shape(c, rrect(x + 150 * s, y - 25 * s, 260 * s, 40 * s, 20 * s), '#4E5B3A', 5)
    shape(c, rrect(x + 390 * s, y - 70 * s, 30 * s, 110 * s, 12 * s), '#4E5B3A', 4)
    shape(c, oval(x - 80 * s, y - 15 * s, 80 * s, 50 * s), '#BFE3F2', 5)
    c.drawLine(x, y - 90 * s, x, y - 130 * s, P(LINE, 'stroke', 12 * s))
    L = 330 * s * abs(math.cos(gt * 25))
    c.drawLine(x - L, y - 130 * s, x + L, y - 130 * s, P(LINE, 'stroke', 14 * s))
    for k in (-1, 1):
        c.drawLine(x - 130 * s, y + 120 * s, x + 130 * s, y + 120 * s, P(LINE, 'stroke', 10 * s))
        c.drawLine(x + k * 70 * s, y + 80 * s, x + k * 70 * s, y + 120 * s, P(LINE, 'stroke', 8 * s))
    text(c, 'ARMÉE', x + 60 * s, y + 55 * s, 56 * s, '#E9E4DA')


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    lineup(c, gt)
    countdown(c, gt)
    s = 1.0
    text(c, "L'UN DE NOUS", 540, 520, 150, '#FFFFFF', LINE, 18, scale=s)
    text(c, 'CACHE UNE', 540, 680, 150, '#FFFFFF', LINE, 18, scale=s)
    text(c, 'MORSURE', 540, 870, 200, ST['accent'], LINE, 22, scale=s)


def s_suspects(c, lt, gt):
    spot = min(2, int(lt / 0.75))
    c.save(); z = 1.25; c.translate(LINEUP[spot][0], 1300); c.scale(z, z); c.translate(-LINEUP[spot][0], -1300)
    lineup(c, gt, spot=spot)
    c.restore()
    countdown(c, gt)
    tm = wt('MORSURE')
    if gt > tm:
        u = back_out((gt - tm) / 0.25)
        c.save(); c.translate(540, 760); c.scale(u * 2.2, u * 2.2)
        bite_mark(c, 0, 0, 1.0)
        c.restore()


def s_rappel(c, lt, gt):
    zp = 1.0 + (0.12 * ease_out((gt - wt('APOCALYPSE')) / 0.2) if gt > wt('APOCALYPSE') else 0)
    c.save(); c.translate(540, 1300); c.scale(zp, zp); c.translate(-540, -1300)
    p2.exterieur_nuit(c, lt, gt)
    c.restore()
    c.save(); c.translate(540, 300); c.rotate(-5)
    shape(c, rrect(-280, -80, 560, 140, 14), ST['key'], 6)
    text(c, 'RAPPEL', 0, 45, 120, LINE)
    c.restore()


def s_voix_fromage(c, lt, gt):
    p2.rayon_fromage(c, gt)
    S.darkness(c, 0.75, [('spot', (540, 1000), 500)])
    tm = wt('MARI')
    if gt > tm - 0.1:
        u = back_out((gt - tm + 0.1) / 0.25)
        c.save(); c.translate(300, 520); c.rotate(-6); c.scale(u, u)
        p2.photo(c, 0, 0, 0.7)
        text(c, '† 2019', 0, 250, 60, '#FFFFFF', LINE, 8)
        c.restore()
    tf = wt('FROMAGE')
    if gt > tf - 0.1:
        for side in (-1, 1):
            c.drawCircle(560 + side * 40, 880, 16, P('#F4F0C8'))
            c.drawCircle(560 + side * 40, 880, 6, P('#FF3B30'))
        for k in range(3):
            u = ((lt * 1.5) + k / 3) % 1
            r = 80 + u * 300
            c.drawCircle(560, 880, r, P('#FFFFFF', 'stroke', 8, a=200 * (1 - u)))


def s_envoie(c, lt, gt):
    p2.store_zoom(c, gt, 1.0, light=0.0)
    u = ease(lt / 1.4)
    D.person(c, 540, lerp(2250, 1640, u), lerp(900, 380, u), 'mamie', back=True, t=gt * 2)
    S.darkness(c, 0.8, [('cone', (300, 2100), (540, lerp(1500, 1300, u)), 260)])


def s_dix_minutes(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#1C1B26'))
    u = clamp((gt - wt('DIX')) / 0.5)
    p2.clock(c, 540, 900, 1.6, f'03:{12 + int(round(u * 10)):02d}')


def s_revient(c, lt, gt):
    p2.store_zoom(c, gt, 1.05, light=1.0)
    u = ease_out(lt / 0.7)
    D.person(c, 540, lerp(1500, 1800, u), lerp(380, 640, u), 'mamie', 'neutre', 'bas', t=gt * 2, prop='gant', look=0)
    S.darkness(c, 0.35)


def s_personne(c, lt, gt):
    tb = wt('BIZARRE')
    z = 1.3 + (0.25 * ease_out((gt - tb) / 0.15) if gt > tb else 0)
    c.save(); c.translate(540, 900); c.scale(z / 1.3, z / 1.3); c.translate(-540, -900)
    p2.store_zoom(c, gt, 1.3, 900)
    D.person(c, 540, 2200, 1250, 'mamie', 'neutre', 'bas', t=gt, prop='gant', look=math.sin(gt * 9) if gt > tb else 0)
    c.restore()
    ty = wt("Y'AVAIT")
    bp = (gt - ty + 0.1) / 0.2
    if bp > 0:
        D.bubble(c, 120, 230, 840, 260, (520, 640), bp)
        text(c, "Y'AVAIT PERSONNE.", 540, 400, 100, LINE)
    if gt > tb:
        text(c, '?!', 900, 1150, 220, ST['accent'], LINE, 16, rot=10, scale=back_out((gt - tb) / 0.2))


def s_gant(c, lt, gt):
    p2.store_zoom(c, gt, 1.6, 1000)
    mitt_big(c, 540, 1000, 1.25)
    marker_circle(c, 540, 950, 430, (gt - wt('GANT') + 0.1) / 0.35)
    ts = wt('SEULE')
    if gt > ts - 0.1:
        text(c, 'UNE SEULE MAIN ?', 540, 420, 110, '#FFFFFF', LINE, 14, rot=-4, scale=back_out((gt - ts + 0.1) / 0.2))


def s_talkie(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#3A4552'))
    jit = math.sin(gt * 80) * 6
    c.save(); c.translate(jit, 0)
    shape(c, rrect(340, 700, 400, 820, 50), '#2B2B30', 8)
    c.drawLine(640, 700, 660, 380, P(LINE, 'stroke', 30)); c.drawLine(640, 700, 660, 380, P('#444444', 'stroke', 18))
    shape(c, rrect(390, 780, 300, 170, 20), '#9ED67A', 6)
    for k in range(8):
        c.drawLine(400 + k * 36, 1050, 400 + k * 36, 1350, P('#111111', 'stroke', 14))
    for k in range(10):
        y = 800 + random.Random(int(gt * 20) + k).uniform(0, 130)
        c.drawLine(400, y, 680, y, P('#2F5E1A', 'stroke', 4))
    c.restore()
    for k in range(4):
        u = ((lt * 2) + k / 4) % 1
        r = 120 + u * 420
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(660 - r, 380 - r, 660 + r, 380 + r), -70, 140)
        c.drawPath(p, P('#FFFFFF', 'stroke', 10, a=220 * (1 - u)))
    text(c, 'KRRSHH…', 540, 1700, 120, '#FFFFFF', LINE, 14, rot=-5)


def s_armee(c, lt, gt):
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1450), 'jour')
    c.drawRect(skia.Rect.MakeLTRB(-200, 1450, W + 200, H + 300), P('#6A6270'))
    for i in range(-6, 8):
        c.drawLine(540 + i * 120, 1450, 540 + i * 300, H + 100, P('#E9E4DA', 'stroke', 8, a=200))
    shape(c, oval(540, 1700, 260, 80), '#E9E4DA', 6)
    text(c, 'H', 540, 1745, 110, LINE)
    hy = lerp(500, 980, ease_out(lt / 2.0))
    helico(c, 470, hy, 1.15, gt)
    tv = wt('ÉVACUATION')
    if gt > tv - 0.1:
        c.save(); c.translate(540, 360); c.scale(back_out((gt - tv + 0.1) / 0.2), back_out((gt - tv + 0.1) / 0.2))
        shape(c, rrect(-450, -110, 900, 220, 20), '#2E3B22', 8)
        text(c, 'ÉVACUATION', 0, -5, 100, '#E9E4DA')
        th = wt('HUIT')
        if gt > th:
            text(c, 'DEMAIN · 8 H', 0, 85, 80, ST['key'])
        c.restore()


def s_mordus(c, lt, gt):
    p2.store_zoom(c, gt, 1.08)
    jump = abs(math.sin(gt * 9)) * 60
    D.person(c, 230, 1800 - jump, 560, 'vigile', 'fier', 'peur', t=gt)
    D.person(c, 470, 1810 - jump * 0.8, 540, 'toi', 'fier', 'peur', t=gt)
    tr = wt('RESTENT')
    D.person(c, 800, 1800, 520, 'mamie', 'choc' if gt > tr - 0.1 else 'neutre', 'bas', t=gt, prop='gant')
    tm = wt('MORDUES')
    if gt > tm - 0.1:
        u = back_out((gt - tm + 0.1) / 0.2)
        c.save(); c.translate(540, 560); c.rotate(-8); c.scale(u, u)
        shape(c, rrect(-430, -140, 860, 280, 24), None, 16, ST['accent'])
        text(c, 'MORDUS', 0, -10, 130, ST['accent'])
        text(c, 'RESTENT ICI', 0, 100, 90, ST['accent'])
        c.restore()


def s_nuit_gant(c, lt, gt):
    p2.store_zoom(c, gt, 1.3, 900, light=0.0)
    off = ease((gt - wt('ENLEVER')) / 0.5)
    info = D.person(c, 540, 2200, 1250, 'mamie', 'decide', 'brandit', t=gt, prop=None)
    hx, hy = info['hands'][1]
    c.save(); c.translate(off * 260, -off * 200); c.rotate(-10 + off * 40, hx, hy)
    mitt_big(c, hx, hy + 30, 0.42)
    c.restore()
    S.darkness(c, 0.75, [('cone', (100, 2100), (hx, hy), 230)])


def s_morsure(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#2A2F3A'))
    big_hand(c, 540, 1000, 1.6)
    td = wt('DENTIER')
    bite_mark(c, 560, 1060, 2.1, prog=clamp((gt - wt('MORSURE', 29)) / 0.4), denture=gt > td - 0.05)
    S.darkness(c, 0.4, [('spot', (540, 1000), 700)])
    if gt > td - 0.05:
        u = back_out((gt - td + 0.05) / 0.2)
        text(c, 'DENTIER ?!', 540, 420, 160, ST['key'], LINE, 18, rot=-6, scale=u)


def gerard_dentier(c, cx, cy, r, gt):
    p2.gerard(c, cx, cy, r, mouth=0.5)
    my = cy + r * 0.55
    shape(c, rrect(cx - r * 0.2, my - r * 0.06, r * 0.4, r * 0.14, r * 0.04), '#FFFFFF', 3)
    for k in range(1, 4):
        c.drawLine(cx - r * 0.2 + k * r * 0.1, my - r * 0.06, cx - r * 0.2 + k * r * 0.1, my + r * 0.08, P(LINE, 'stroke', 2))
    k = 0.5 + 0.5 * math.sin(gt * 10)
    sx, sy = cx + r * 0.32, my - r * 0.12
    c.drawLine(sx - 40 * k, sy, sx + 40 * k, sy, P('#FFFFFF', 'stroke', 8))
    c.drawLine(sx, sy - 40 * k, sx, sy + 40 * k, P('#FFFFFF', 'stroke', 8))


def s_gerard(c, lt, gt):
    p2.rayon_fromage(c, gt)
    S.darkness(c, 0.5)
    c.save(); c.translate(540, 900); c.rotate(4); c.scale(1.6, 1.6)
    shape(c, rrect(-230, -290, 460, 580, 20), '#C9A24A', 8)
    shape(c, rrect(-190, -250, 380, 500, 12), '#EADBC0', 5)
    gerard_dentier(c, 0, 20, 150, gt)
    c.restore()


def s_regard(c, lt, gt):
    p2.store_zoom(c, gt, 1.6, 800, light=0.0)
    z = 1 + 0.06 * lt
    c.save(); c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    D.person(c, 540, 2900, 2200, 'mamie', 'decide', 'bas', t=gt, look=0, blink=False)
    c.restore()
    S.darkness(c, 0.55, [('spot', (540, 1000), 800)])
    td = wt('DIS')
    bp = (gt - td + 0.1) / 0.2
    if bp > 0:
        D.bubble(c, 160, 160, 760, 240, (520, 560), bp)
        text(c, 'DIS RIEN.', 540, 320, 130, ST['accent'])


def s_choix(c, lt, gt):
    lineup(c, gt, marks=False, glove=True)
    countdown(c, gt)
    t1 = wt('PRÉVIENS')
    S.choice_buttons(c, gt, t1, wt('GARDES'), 'JE PRÉVIENS ?', 'SECRET ?', V.end + 0.2)


PLAN = [
    (0.0, s_hook, 'left', False),
    (1.63, s_suspects, 'left', True),
    (4.13, s_rappel, 'up', True),
    (7.41, s_voix_fromage, 'left', True),
    (11.03, s_envoie, 'left', True),
    (12.62, s_dix_minutes, 'up', True),
    (13.74, s_revient, 'left', True),
    (15.21, s_personne, 'left', True),
    (16.89, s_gant, 'up', True),
    (19.22, lambda c, lt, gt: S.jour_card(c, lt, 11), 'up', True),
    (20.04, s_talkie, 'up', True),
    (21.62, s_armee, 'up', True),
    (24.95, s_mordus, 'left', True),
    (26.94, s_nuit_gant, 'left', False),
    (29.34, s_morsure, 'up', True),
    (32.29, s_gerard, 'left', True),
    (33.66, s_regard, 'up', True),
    (36.14, s_choix, 'left', True),
]


def build():
    ep = S.Episode(HERE, V, PLAN, END, name='survie_p3',
                   key_y={'ARMÉE', 'HEURES', 'CARREFOUR', 'ZOMBIE', 'MARI', 'MAMIE', 'FROMAGE', 'GANT', 'CUISINE', 'SEULE',
                          'TALKIE', 'ÉVACUATION', 'PARKING', 'GÉRARD', 'DENTIER', 'SECRET', "L'ARMÉE", "L'ARMÉE,", 'DOUZE',
                          'PERSONNE', 'BIZARRE', 'YEUX'},
                   key_r={'MORSURE', 'MORDUES', 'DÉCÉDÉ', 'RIEN'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1]), (cu[7] - 0.1, cu[8] - 0.1), (cu[9] - 0.1, cu[10]), (wt('DIS') - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts
    ev = [(0.0, 'impact', 1.0)]
    for k in range(0, int(END)):
        if k < cu[2] or k > cu[-2] - 0.5:
            ev.append((k + 0.02, L['tick'](), 0.7))
    for k in range(3):
        ev.append((cu[1] + k * 0.75, L['thud'](), 0.6))
    ev += [(wt('MORSURE'), 'impact', 0.8), (cu[2], sfx.whoosh(0.4, 400, 3000), 0.6), (wt('APOCALYPSE'), 'impact', 0.4),
           (wt('MARI') - 0.1, 'pop', 0.5), (wt('FROMAGE') - 0.1, L['growl'](0.8), 0.4)]
    for k in range(5):
        ev.append((cu[4] + 0.1 + k * 0.26, sfx.pop(500, 300, 0.05), 0.4))
    for k in range(10):
        ev.append((wt('DIX') + k * 0.05, L['tick'](), 0.9))
    ev += [(wt("Y'AVAIT") - 0.1, 'pop', 0.5), (wt('BIZARRE'), 'scrub', 0.7), (wt('GANT') - 0.1, 'unroll', 0.5),
           (wt('SEULE'), 'pop', 0.6), (cu[9], 'flip', 0.8), (cu[9] + 0.05, 'impact', 0.7),
           (cu[10] + 0.05, sfx._bp(sfx.rng.standard_normal(int(1.3 * sfx.SR)), 700, 3500) * 0.45, 0.8)]
    t = sfx._t(3.2)
    chop = np.sin(2 * np.pi * 70 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 11 * t))) * 0.5 * sfx._env(len(t), 0.3, 0.5)
    ev += [(cu[11], chop, 0.6), (wt('ÉVACUATION') - 0.1, 'pop', 0.5),
           (cu[12] + 0.05, 'sparkle', 0.5), (wt('MORDUES') - 0.1, 'impact', 0.8), (wt('RESTENT'), sfx.pop(300, 120, 0.15), 0.6),
           (cu[13] + 0.05, 'hum', 0.5), (wt('ENLEVER'), sfx.whoosh(0.4, 300, 2000), 0.5),
           (wt('MORSURE', 29), 'impact', 0.6), (wt('DENTIER') - 0.05, 'boing', 0.7), (wt('DENTIER') + 0.15, 'ding', 0.4),
           (cu[15] + 0.1, 'ting', 0.7), (cu[16] + 0.1, 'heartbeat', 0.7), (wt('DIS') - 0.1, 'impact', 0.6),
           (wt('PRÉVIENS'), 'pop', 0.7), (wt('GARDES'), 'pop', 0.7), (V.end + 0.2, 'ding', 0.5)]
    return ev


def couvertures(ep):
    from PIL import Image
    surf = skia.Surface(W, H); c = surf.getCanvas()
    lineup(c, 0.4)
    countdown(c, 0.0)
    S.pill(c, 'PARTIE 3', 330)
    text(c, "L'UN DE NOUS", 540, 560, 150, '#FFFFFF', LINE, 18)
    text(c, 'CACHE UNE', 540, 720, 150, '#FFFFFF', LINE, 18)
    text(c, 'MORSURE', 540, 910, 200, ST['accent'], LINE, 22)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 60, 1080, 1500)).save(os.path.join(HERE, 'couverture_3x4.png'))
    s2 = skia.Surface(1920, 1080); c2 = s2.getCanvas()
    c2.drawRect(skia.Rect.MakeLTRB(0, 0, 1920, 1080), P('#3A4552'))
    c2.save(); c2.translate(1280, 0); c2.scale(1080 / 1920, 1080 / 1920); c2.drawImage(img, 0, 0); c2.restore()
    c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
    shape(c2, rrect(120, 160, 330, 90, 45), ST['accent'], 5)
    text(c2, 'PARTIE 3', 285, 225, 62, '#FFFFFF')
    text(c2, "L'UN DE NOUS", 120, 470, 150, '#FFFFFF', LINE, 16, align='left')
    text(c2, 'CACHE UNE', 120, 630, 150, '#FFFFFF', LINE, 16, align='left')
    text(c2, 'MORSURE', 120, 830, 200, ST['accent'], LINE, 20, align='left')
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
