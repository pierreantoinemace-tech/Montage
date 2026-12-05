"""LES IMITATEURS — Partie 3 : le camp où tout le monde sourit pareil.
python3 montage.py apercu [t...] | rendu | couvertures
"""
import importlib.util, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
SURVIE = os.path.join(os.path.dirname(SERIE), 'survie')
sys.path.insert(0, SURVIE)
sys.path.insert(0, SERIE)
import skia
import serie as S
import dessin as D
import decors as DC
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SERIE, rel))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


p1 = _load('imi1', 'partie1/montage.py')
p2 = _load('imi2', 'partie2/montage.py')
MONSTRE = p1.MONSTRE


def _fix(words):
    out = []
    for w in words:
        if w['t'] == '':
            if out:
                out[-1]['brk'] = True
            continue
        if w['t'] == 'AUX' and w['s'] > 37:
            w['t'] = 'AU'
        if w['t'] == 'MONSTRES' and w['s'] > 37:
            w['t'] = 'MONSTRE'
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix={'RAPPELLE': 'RAPPEL', 'PATTES': 'PÂTES', 'COURTS': 'COURENT', 'PLEURENT': 'PLEURE'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 3.0, 2)


# ------------------------------------------------------------------ éléments
def sourire_fige(c, info):
    """Le même sourire trop large pour tout le monde."""
    x, hcy, r = info['head']
    my = hcy + r * 0.62
    p = skia.Path(); p.moveTo(x - r * 0.5, my - r * 0.1); p.quadTo(x, my + r * 0.42, x + r * 0.5, my - r * 0.1); p.quadTo(x, my + r * 0.1, x - r * 0.5, my - r * 0.1)
    shape(c, p, '#FFFFFF', 4)
    for k in range(1, 6):
        xx = x - r * 0.5 + k * r * 0.166
        c.drawLine(xx, my - r * 0.02, xx, my + r * 0.12, P(LINE, 'stroke', 2))


def larmes(c, info, gt):
    x, hcy, r = info['head']
    cy = hcy + r * 0.12
    for k in (-1, 0, 1):
        ex = x + k * r * 0.3
        for j in range(2):
            y = cy - r * 0.2 + ((gt * 260 + j * 90 + k * 40) % 220)
            c.drawCircle(ex, y, r * 0.09, P('#7FD3FF')); c.drawCircle(ex, y, r * 0.09, P(LINE, 'stroke', 3))


def camp_fond(c, gt, nuit=True):
    DC.ciel_nuit(c, bottom=1250, seed=31)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1150, W + 200, H + 300), P('#2E4A32'))
    for k in range(7):  # mobil-homes alignés, tous identiques
        x = -60 + k * 180
        shape(c, rrect(x, 900, 160, 260, 10), '#D9D4C8', 5)
        shape(c, rrect(x + 30, 960, 100, 70, 6), '#F2D27A', 4)
        shape(c, rrect(x + 55, 1060, 50, 100, 4), '#8C5A3C', 3)
    for k in range(-1, 9):  # guirlandes
        x0 = k * 140
        p = skia.Path(); p.moveTo(x0, 760); p.quadTo(x0 + 70, 820, x0 + 140, 760)
        c.drawPath(p, P('#222222', 'stroke', 3))
        for j in range(3):
            c.drawCircle(x0 + 35 + j * 35, 790 + (8 if j == 1 else 0), 10, P(['#FF5A3C', '#FFD23F', '#7FD3FF'][(k + j) % 3]))
    for x in (60, 1020):  # projecteurs
        c.drawLine(x, 1250, x, 520, P('#111111', 'stroke', 14))
        shape(c, rrect(x - 40, 490, 80, 40, 6), '#DDDDDD', 4)
        DC.glow(c, x, 520, 420, '#E6F0FF', 50)
    shape(c, rrect(360, 640, 360, 80, 8), '#F4F1E8', 5)
    text(c, 'BIENVENUE', 540, 700, 60, '#3D6FA8')


def barbecue(c, x, y, gt):
    shape(c, rrect(x - 110, y - 40, 220, 70, 20), '#222222', 5)
    for k in range(4):
        shape(c, rrect(x - 80 + k * 42, y - 52, 34, 16, 8), '#A0522D', 2)
    c.drawLine(x - 80, y + 30, x - 100, y + 150, P(LINE, 'stroke', 8)); c.drawLine(x + 80, y + 30, x + 100, y + 150, P(LINE, 'stroke', 8))
    for k in range(4):
        u = ((gt * 0.6 + k / 4) % 1)
        c.drawCircle(x + math.sin(gt + k) * 30, y - 80 - u * 400, 30 + u * 40, P('#BBBBBB', a=int(120 * (1 - u))))


def foule_souriante(c, gt, frozen=False, n=5, y=1750, h=520, xs=None):
    kinds = ('pere', 'voisine', 'facteur', 'mere', 'soeur', 'pere')
    infos = []
    for k in range(n):
        x = xs[k] if xs else lerp(120, 960, k / (n - 1))
        info = D.person(c, x, y + (k % 2) * 40, h, kinds[k % len(kinds)], 'fier', 'bas' if k % 2 else 'tend',
                        t=0.0 if frozen else gt + k, blink=False, bob=not frozen, look=0)
        sourire_fige(c, info)
        infos.append(info)
    return infos


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    camp_fond(c, gt)
    barbecue(c, 540, 1330, gt)
    foule_souriante(c, gt, n=4, y=1820, h=600, xs=(110, 320, 760, 970))
    S.darkness(c, 0.25)
    text(c, 'ICI, TOUT LE MONDE', 540, 230, 100, '#FFFFFF', LINE, 14)
    text(c, 'SOURIT PAREIL', 540, 380, 150, ST['key'], LINE, 18)


def s_emmene(c, lt, gt):
    camp_fond(c, gt)
    D.person(c, lerp(430, 470, lt), 2000, 900, 'mere2', 'neutre', 'tend', back=True, t=gt)
    D.person(c, lerp(700, 690, lt), 2050, 840, 'toi', 'neutre', 'bas', back=True, t=gt)
    shape(c, oval(560, 1450, 40, 40), ST['skin'], 4)  # la main sur ton épaule
    S.darkness(c, 0.3)
    if gt > wt('MÈRE') - 0.1:
        text(c, 'TA MÈRE', 540, 330, 130, '#FFFFFF', LINE, 14)


def s_rappel(c, lt, gt):
    p2.s_rappel(c, lt, gt)


def s_deux_meres(c, lt, gt):
    a, b = p2.deux_meres(c, gt, flick=False)
    tp = wt('PREMIÈRE')
    if gt > tp - 0.1:
        x, hcy, r = a['head']
        u = back_out((gt - tp + 0.1) / 0.25)
        c.save(); c.translate(x, hcy - r * 1.7); c.scale(u, u)
        shape(c, oval(0, 0, 80, 80), '#3FB950', 6)
        c.drawPath(poly([(-35, 0), (-10, 28), (40, -30)], False), P('#FFFFFF', 'stroke', 16))
        c.restore()


def s_preuve(c, lt, gt):
    z = 1 + 0.1 * ease(lt / 3)
    c.save(); c.translate(540, 1300); c.scale(z, z); c.translate(-540, -1300)
    DC.salon(c, gt)
    info = D.person(c, 540, 2000, 1200, 'mere', 'fier', 'tend', t=gt)
    p1.monstrify(c, info, gt, tongue=0.4)
    DC.table_diner(c, 1600, assiettes=(300, 780))
    c.restore()
    p = skia.Paint(Color=skia.Color(150, 105, 55, 255)); p.setBlendMode(skia.BlendMode.kColor)
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    p2.stamp(c, 'JOUR 1', 540, 300, lt / 0.2, '#FFFFFF', 130, -5)
    tp = wt('PÂTES')
    if gt > tp - 0.1:
        text(c, 'LES PÂTES', 540, 480, 110, ST['key'], LINE, 14, scale=back_out((gt - tp + 0.1) / 0.2))


def s_voiture(c, lt, gt):
    DC.rue(c, gt)
    DC.voiture(c, 560, 1650, 1.6, '#4C5A70')
    D.person(c, lerp(150, 330, ease(lt / 0.9)), 1900, 600, 'toi', 'peur', 'peur', t=gt * 4)
    text(c, 'VITE !', 540, 360, 160, ST['key'], LINE, 16, rot=-6)


def coureur(c, x, y, h, kind, gt, k):
    bob = abs(math.sin(gt * 9 + k)) * h * 0.06
    info = D.person(c, x, y - bob, h, kind, 'fier', 'peur', t=gt * 3 + k, blink=False)
    p1.monstrify(c, info, gt + k, tongue=0.5)
    return info


def s_horde(c, lt, gt):
    # vue par la lunette arrière
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#0E0F16'))
    win = skia.Rect.MakeLTRB(60, 380, 1020, 1300)
    c.save(); c.clipRect(win)
    DC.ciel_nuit(c, bottom=820, seed=44)
    c.drawRect(skia.Rect.MakeLTRB(-200, 820, W + 200, 1400), P('#2A2838'))
    for k in range(6):  # pointillés de la route qui fuient
        y = 820 + ((k * 90 + gt * 500) % 540)
        c.drawRect(skia.Rect.MakeXYWH(520, y, 40, 30 + (y - 820) * 0.2), P('#CFCAB8', a=180))
    approach = 0.6 + 0.4 * ease(lt / 2.8)
    kinds = ('facteur', 'voisine', 'pere', 'mere', 'soeur', 'facteur', 'voisine')
    for k in range(7):
        x = 140 + k * 135
        coureur(c, x, 1180 + (k % 2) * 60, 260 * approach * (1 + (k % 3) * 0.1), kinds[k], gt, k)
    c.restore()
    shape(c, rrect(60, 380, 960, 920, 60), None, 30, '#1A1C24')
    for x in (300, 780):  # appuie-têtes
        shape(c, rrect(x - 110, 1250, 220, 260, 60), '#3A3D48', 6)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1450, W + 200, H + 300), P('#2A2D36'))
    text(c, 'ILS NOUS SUIVENT', 540, 250, 100, '#FFFFFF', LINE, 12)


def s_pleure(c, lt, gt):
    DC.rue(c, gt)
    S.darkness(c, 0.5, [('spot', (540, 900), 700)])
    info = coureur(c, 540, 2350, 1600, 'mere', gt, 0)
    larmes(c, info, gt)


def interieur_voiture(c, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#14161E'))
    ws = skia.Rect.MakeLTRB(-40, 200, 1120, 900)
    c.save(); c.clipRect(ws)
    DC.ciel_nuit(c, bottom=700, seed=52)
    c.drawRect(skia.Rect.MakeLTRB(-200, 700, W + 200, 1000), P('#2A2838'))
    for k in range(4):
        x = ((k * 400 - gt * 900) % 1600) - 300
        c.drawLine(x, 700, x, 380, P('#111111', 'stroke', 10)); c.drawCircle(x, 375, 14, P('#FFE9A6'))
        DC.glow(c, x, 375, 200, a=50)
    c.restore()
    c.drawRect(ws, P(LINE, 'stroke', 16))
    shape(c, rrect(-60, 1450, 1200, 600, 40), '#1E2028', 8)  # tableau de bord


def s_regard(c, lt, gt):
    interieur_voiture(c, gt)
    D.person(c, 330, 2200, 1300, 'mere2', 'neutre', 'tend', t=gt, look=0)
    shape(c, oval(330, 1600, 210, 210), None, 26, '#2B2B30')  # volant
    D.person(c, 860, 2350, 1250, 'toi', 'peur', 'bas', t=gt, look=-1)
    lum = 0.5 + 0.5 * abs(math.sin(gt * 3.4))
    S.darkness(c, 0.25 + 0.3 * lum)


def s_contrariee(c, lt, gt):
    interieur_voiture(c, gt)
    z = 1 + 0.15 * ease(lt / 1.6)
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    D.person(c, 540, 2450, 1750, 'mere2', 'decide', 'bas', t=gt, blink=False)
    c.restore()
    lum = 0.5 + 0.5 * abs(math.sin(gt * 3.4))
    S.darkness(c, 0.2 + 0.3 * lum)


def portail(c, gt):
    DC.ciel_nuit(c, bottom=1300, seed=61)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1250, W + 200, H + 300), P('#2A2838'))
    for x in range(-60, 1200, 60):  # grillage
        c.drawLine(x, 600, x + 120, 1250, P('#8A8F98', 'stroke', 3))
        c.drawLine(x + 120, 600, x, 1250, P('#8A8F98', 'stroke', 3))
    c.drawLine(-200, 600, W + 200, 600, P('#8A8F98', 'stroke', 10))
    for k in range(30):  # barbelés
        x = k * 40
        c.drawLine(x, 580, x + 20, 600, P('#8A8F98', 'stroke', 4)); c.drawLine(x + 20, 580, x, 600, P('#8A8F98', 'stroke', 4))
    shape(c, rrect(720, 820, 260, 430, 8), '#3A4552', 6)  # guérite
    shape(c, rrect(750, 860, 200, 140, 6), '#F2D27A', 4)
    DC.glow(c, 850, 930, 300, a=60)
    shape(c, rrect(300, 470, 480, 110, 8), '#F4F1E8', 6)
    text(c, 'BIENVENUE', 540, 550, 80, '#3D6FA8')
    for x in (180, 900):
        c.drawLine(x, 1250, x, 420, P('#111111', 'stroke', 14))
        shape(c, rrect(x - 40, 390, 80, 40, 6), '#DDDDDD', 4)
        DC.glow(c, x, 420, 380, '#E6F0FF', 50)


def s_camp(c, lt, gt):
    portail(c, gt)
    DC.voiture(c, lerp(-300, 360, ease_out(lt / 1.2)), 1600, 1.3, '#4C5A70')
    S.darkness(c, 0.35)


def s_gardien(c, lt, gt):
    portail(c, gt)
    DC.voiture(c, 360, 1600, 1.3, '#4C5A70')
    info = D.person(c, 760, 1900, 820, 'vigile', 'neutre', 'tend', t=gt, look=-1, blink=False)
    sourire_fige(c, info)
    S.darkness(c, 0.4, [('spot', (700, 1300), 500)])
    tc = wt("C'EST", 25)
    if gt > tc - 0.1:
        text(c, '« c\'est lui ? »', 760, 950, 64, '#BBBBBB', alpha=200)
    to = wt('OUI')
    if gt > to - 0.05:
        text(c, '« Oui. »', 320, 1250, 90, '#FFFFFF', LINE, 10, scale=back_out((gt - to + 0.05) / 0.2))


def s_interieur(c, lt, gt):
    camp_fond(c, gt)
    barbecue(c, 780, 1380, gt)
    for k in range(3):  # enfants qui jouent
        x = 200 + k * 160 + math.sin(gt * 3 + k) * 40
        D.person(c, x, 1750 - abs(math.sin(gt * 5 + k)) * 40, 380, 'soeur' if k % 2 else 'toi', 'fier', 'peur', t=gt * 2 + k)
    bx, by = 420 + math.sin(gt * 2) * 200, 1300 - abs(math.sin(gt * 4)) * 250
    shape(c, oval(bx, by, 40, 40), '#E8452C', 5)
    S.darkness(c, 0.2)


def s_pareil(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#14161E'))
    kinds = ('pere', 'voisine', 'facteur', 'mere')
    for i, k in enumerate(kinds):
        x0, y0 = (i % 2) * 540, 280 + (i // 2) * 700
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x0 + 10, y0, 520, 680))
        camp_fond(c, gt)
        info = D.person(c, x0 + 270, y0 + 1350, 1100, k, 'fier', 'bas', t=0, blink=False, bob=False)
        sourire_fige(c, info)
        c.restore()
        c.drawRect(skia.Rect.MakeXYWH(x0 + 10, y0, 520, 680), P(LINE, 'stroke', 8))
    text(c, 'EXACTEMENT PAREIL', 540, 210, 100, '#FFFFFF', LINE, 12)


def s_fige(c, lt, gt):
    tf = wt('ARRÊTENT') - 0.1
    frozen = gt > tf
    camp_fond(c, gt)
    barbecue(c, 860, 1380, gt if not frozen else tf)
    foule_souriante(c, gt if not frozen else tf, frozen=frozen, n=5, y=1650, h=480)
    D.person(c, lerp(300, 620, ease(lt / 2.0)), 2050, 700, 'toi', 'peur', 'bas', t=gt, back=True)
    if frozen:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=60))
        text(c, 'SILENCE.', 540, 360, 120, '#FFFFFF', LINE, 14)
    S.darkness(c, 0.25)


def s_choix(c, lt, gt):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, 540, H))
    camp_fond(c, gt)
    info = D.person(c, 270, 2150, 1050, 'pere', 'fier', 'bas', t=0, blink=False, bob=False)
    sourire_fige(c, info)
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(540, 0, W, H))
    DC.rue(c, gt)
    info = D.person(c, 810, 2150, 1050, 'mere', 'fier', 'bas', t=gt, blink=False)
    p1.monstrify(c, info, gt, tongue=0.2)
    larmes(c, info, gt)
    c.restore()
    c.drawLine(540, 0, 540, H, P(LINE, 'stroke', 12))
    ta = wt('ALORS')
    if gt > ta - 0.05:
        text(c, 'TU CROIS QUI ?', 540, 330, 130, '#FFFFFF', LINE, 16, scale=back_out((gt - ta + 0.05) / 0.2))
    S.choice_buttons(c, gt, wt('TROP'), wt('PLEURE', 37) - 0.15, 'LE CAMP ?', 'LE MONSTRE ?', V.end + 0.2)


PLAN = [
    (0.0, s_hook, 'left', False),
    (2.7, s_emmene, 'up', True),
    (4.15, s_rappel, 'up', True),
    (7.58, s_deux_meres, 'left', True),
    (9.6, s_preuve, 'left', True),
    (12.75, s_voiture, 'left', True),
    (13.8, s_horde, 'up', True),
    (16.75, s_pleure, 'up', True),
    (17.78, s_regard, 'left', True),
    (19.32, s_contrariee, 'up', True),
    (20.88, s_camp, 'left', True),
    (22.95, s_gardien, 'left', True),
    (26.5, s_interieur, 'up', True),
    (30.75, s_pareil, 'up', True),
    (33.0, s_fige, 'left', True),
    (35.1, s_choix, 'left', True),
]


class Final(p2.Sombre):
    def frame(self, c, t):
        super().frame(c, t)
        S.subscribe_cta(c, t, V.end + 0.4)


def build():
    ep = Final(HERE, V, PLAN, END, name='imitateurs_p3',
                   key_y={'CAMP', 'MÈRE', 'VOIX', 'VISAGE', 'PREMIÈRE', 'PÂTES', 'VOITURE', 'GARDIEN', 'NORMAL', 'BARBECUE',
                          'ENFANTS', 'GRILLAGE', 'SOURIENT', 'CONFIANCE', 'PAREIL', 'MÈRES', 'FAUSSE'},
                   key_r={'MONSTRES', 'SIX', 'YEUX', 'PLEURE', 'CONTRARIÉE', 'BOUGER', 'MONSTRE'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (wt("C'EST", 25) - 0.1, cu[12]), (cu[15] - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(END)
    drone = (np.sin(2 * np.pi * 46 * t) + 0.5 * np.sin(2 * np.pi * 69.7 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * t)) * 0.18
    glitch = sfx._bp(sfx.rng.standard_normal(int(0.4 * SR)), 1000, 6000) * (sfx.rng.random(int(0.4 * SR)) > 0.7) * 2
    tt = sfx._t(1.6)
    boite = np.sin(2 * np.pi * (520 + 40 * np.sin(2 * np.pi * 3 * tt)) * tt) * 0.12 * sfx._env(len(tt), 0.1, 0.3)  # musique de fête lointaine
    ev = [(0.0, drone, 0.5), (0.0, 'impact', 0.8), (0.05, boite, 0.5), (cu[2], glitch, 0.5),
          (wt('PREMIÈRE') - 0.1, 'ding', 0.4), (cu[4] + 0.05, 'scrub', 0.5), (wt('PÂTES') - 0.1, 'pop', 0.4),
          (cu[5] + 0.05, L['thud'](), 0.8), (cu[5] + 0.4, L['thud'](), 0.6)]
    for k in range(10):
        ev.append((cu[6] + 0.1 + k * 0.28, L['thud'](), 0.4))
    ev += [(cu[6] + 0.2, L['growl'](1.6), 0.5), (cu[7] + 0.05, 'heartbeat', 0.6),
           (cu[9] + 0.1, 'heartbeat', 0.5), (cu[10] + 0.1, sfx.whoosh(0.8, 120, 600), 0.5),
           (wt('GARDIEN') - 0.1, L['tick'](), 0.6), (wt('OUI') - 0.05, 'impact', 0.5),
           (cu[12] + 0.05, boite, 0.6), (cu[12] + 1.7, boite, 0.5), (cu[13] + 0.05, glitch, 0.6),
           (wt('ARRÊTENT') - 0.1, 'impact', 0.9), (wt('ARRÊTENT'), 'heartbeat', 0.8),
           (wt('TROP'), 'pop', 0.6), (wt('PLEURE', 37) - 0.15, 'pop', 0.6), (V.end + 0.2, 'ding', 0.4), (V.end + 0.4, 'pop', 0.6), (V.end + 0.5, 'ting', 0.5)]
    return ev


def couvertures(ep):
    from PIL import Image
    surf = skia.Surface(W, H); c = surf.getCanvas()
    s_hook(c, 0.3, 0.3)
    p2.grade(c, 0)
    S.pill(c, 'PARTIE 3', 110)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 60, 1080, 1500)).save(os.path.join(HERE, 'couverture_3x4.png'))
    s2 = skia.Surface(1920, 1080); c2 = s2.getCanvas()
    c2.drawRect(skia.Rect.MakeLTRB(0, 0, 1920, 1080), P('#141B38'))
    c2.save(); c2.translate(1280, 0); c2.scale(1080 / 1920, 1080 / 1920); c2.drawImage(img, 0, 0); c2.restore()
    c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
    text(c2, 'ICI, TOUT LE MONDE', 120, 470, 130, '#FFFFFF', LINE, 16, align='left')
    text(c2, 'SOURIT PAREIL', 120, 680, 190, ST['key'], LINE, 20, align='left')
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
        s = Image.new('RGB', (6 * 240, 3 * 427), 'white')
        for i, t in enumerate(ts[:18]):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((240, 427)), ((i % 6) * 240, (i // 6) * 427))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
    elif cmd == 'couvertures':
        couvertures(ep)
