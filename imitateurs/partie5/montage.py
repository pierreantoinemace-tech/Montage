"""LES IMITATEURS — Partie 5 (FIN) : les imitateurs, c'était eux.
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
p3 = _load('imi3', 'partie3/montage.py')
p4 = _load('imi4', 'partie4/montage.py')
MONSTRE = p1.MONSTRE
BLEU = p4.BLEU
VERT = '#5BE08A'


def _fix(words):
    out = []
    for w in words:
        if w['t'] == '':
            if out:
                out[-1]['brk'] = True
            continue
        if w['t'] == "L'ARNE" and out and out[-1]['t'] == 'À':
            out[-1]['t'] = 'ALARME'; out[-1]['e'] = w['e']; out[-1]['brk'] = True
            continue
        if w['t'] == 'SERT' and w['s'] < 30:
            w['t'] = 'SERRE'
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix={'HEUREUR': 'ERREUR', 'PATTES': 'PÂTES', 'VRAIS': 'VRAIES'}, fix_fn=_fix)
wt = V.wt
T_AB = wt('ABONNE-TOI')
END = round(V.end + 3.2, 2)


def pop(gt, t0, d=0.2):
    return back_out((gt - t0 + 0.1) / d)


# ------------------------------------------------------------------ éléments
def cuve(c, x, y, w, h, kind, gt, k=0, sourire=True, glow=True):
    """Cuve de verre, liquide vert, une copie qui flotte dedans (yeux fermés, même sourire)."""
    r = skia.Rect.MakeXYWH(x - w / 2, y - h, w, h)
    if glow:
        DC.glow(c, x, y - h / 2, w * 1.1, VERT, 45)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(r, w * 0.3, w * 0.3))
    c.drawRect(r, P('#1E5A3A'))
    fl = math.sin(gt * 1.3 + k) * h * 0.02
    info = D.person(c, x, y - h * 0.04 + fl, h * 0.92, kind, 'neutre', 'bas', t=0, blink=True, bob=False)
    if sourire:
        p3.sourire_fige(c, info)
    c.drawRect(r, P(VERT, a=90))
    for j in range(6):  # bulles
        u = ((gt * 0.5 + j / 6 + k * 0.13) % 1)
        c.drawCircle(x - w * 0.3 + (j * 37 % 60) / 60 * w * 0.6, y - u * h, w * 0.03 + j % 3 * 2, P('#CFFFE0', a=int(200 * (1 - u))))
    c.drawPath(poly([(x - w * 0.35, y), (x - w * 0.22, y), (x - w * 0.05, y - h), (x - w * 0.18, y - h)]), P('#FFFFFF', a=40))
    c.restore()
    shape(c, rrect(x - w / 2, y - h, w, h, w * 0.3), None, 8, '#9AA3AD')
    shape(c, rrect(x - w * 0.56, y - 10, w * 1.12, h * 0.08, 10), '#5C636E', 5)
    shape(c, rrect(x - w * 0.56, y - h - h * 0.06, w * 1.12, h * 0.08, 10), '#5C636E', 5)
    return info


def labo_sombre(c, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#10161A'))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1500, W + 200, H + 300), P('#1A2126'))
    for k in range(-2, 12):
        c.drawLine(k * 120, 1500, k * 120 + (k * 120 - 540) * 0.8, H + 300, P('#232C33', 'stroke', 3))


def gyrophare(c, gt, x=540, y=150):
    a = gt * 6
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x + math.cos(a) * 600, y + 500), 900, [skia.Color(255, 40, 40, 150), skia.Color(255, 40, 40, 0)]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    shape(c, oval(x, y, 70, 50), '#FF3B30', 6)


def son(c, x, y, gt, colr='#FFFFFF', n=3, side=1):
    for k in range(n):
        r = 60 + k * 50 + ((gt * 120) % 50)
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), -40 if side > 0 else 140, 80)
        c.drawPath(p, P(colr, 'stroke', 12, a=int(255 * (1 - k / n))))


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    z = 1 + 0.08 * ease(lt / 1.6)
    c.save(); c.translate(540, 1300); c.scale(z, z); c.translate(-540, -1300)
    p3.camp_fond(c, gt)
    p3.foule_souriante(c, gt, frozen=True, n=4, y=1880, h=640, xs=(120, 360, 720, 960))
    c.restore()
    S.darkness(c, 0.3)
    text(c, 'ON AVAIT PEUR', 460, 230, 100, '#FFFFFF', LINE, 14)
    text(c, 'DES MAUVAIS', 540, 390, 150, ST['key'], LINE, 18)
    text(c, 'MONSTRES', 540, 550, 150, MONSTRE, LINE, 18)


def s_mauvais(c, lt, gt):
    DC.rue(c, gt)
    S.darkness(c, 0.5, [('spot', (540, 900), 700)])
    info = D.person(c, 540, 2350, 1650, 'mere', 'triste', 'bas', t=gt, blink=False)
    p1.monstrify(c, info, gt, tongue=0.0, teeth=False)
    p3.larmes(c, info, gt)
    p4.barreaux(c)
    tm = wt('MAUVAIS')
    if gt > tm - 0.1:
        text(c, 'LES MAUVAIS ?', 540, 330, 130, ST['key'], LINE, 16, scale=pop(gt, tm))


def s_rappel(c, lt, gt):
    p4.murs_blancs(c, gt)
    info = D.person(c, 540, 2350, 1650, 'toi', 'decide', 'bas', t=gt, blink=False)
    p4.six_yeux(c, info, gt, clamp(lt / 0.3))
    S.darkness(c, 0.25, [('spot', (540, 900), 800)])
    p2.stamp(c, 'RAPPEL', 540, 300, lt / 0.2, '#FFFFFF', 130, -5)
    ts = wt('SIX')
    if gt > ts - 0.1:
        text(c, 'MES 6 YEUX', 540, 500, 120, MONSTRE, LINE, 14, scale=pop(gt, ts))


def chambre_rouge(c, gt, off=560):
    c.save(); c.translate(-off, 0)
    p4.chambre_blanche(c, gt)
    c.restore()


def s_alarme(c, lt, gt):
    sh = math.sin(gt * 50) * 8
    c.save(); c.translate(sh, 0)
    chambre_rouge(c, gt)
    info = D.person(c, 540, 2100, 1100, 'toi', 'decide', 'bas', t=gt, blink=False)
    p4.six_yeux(c, info, gt)
    c.restore()
    gyrophare(c, gt)
    ta = wt('ALARME')
    if gt > ta - 0.1:
        text(c, 'ALARME !', 540, 400, 170, '#FF3B30', LINE, 18, scale=pop(gt, ta), rot=-4)


def s_recule(c, lt, gt):
    chambre_rouge(c, gt, 300)
    x = lerp(560, 760, ease(lt / 1.5))
    m = D.person(c, x, 2250, 1400, 'mere2', 'peur', 'peur', t=gt * 2, blink=False)
    shape(c, poly([(x - 200, 1230), (x + 200, 1230), (x + 300, 2150), (x - 300, 2150)]), '#F4F6F8', 6)  # blouse
    hx, hcy, r = m['head']
    c.drawCircle(hx, hcy, r, P('#FFFFFF', a=70))  # toute pâle
    gyrophare(c, gt)
    tc = wt('CALME-TOI')
    if gt > tc - 0.1:
        D.bubble(c, 60, 130, 960, 300, (700, 560), (gt - tc + 0.1) / 0.2)
        text(c, '« CALME-TOI…', 540, 265, 80, LINE)
        if gt > wt('CHÉRI') - 0.1:
            text(c, 'MON CHÉRI… »', 540, 365, 80, ST['accent'])


def s_erreur(c, lt, gt):
    z = 1.1 + 0.15 * ease(lt / 0.7)
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
    chambre_rouge(c, gt)
    info = D.person(c, 540, 2350, 1650, 'toi', 'fier', 'bas', t=gt, blink=False)
    p4.six_yeux(c, info, gt, regard=False)
    c.restore()
    gyrophare(c, gt)
    text(c, 'ERREUR.', 540, 330, 190, '#FFFFFF', LINE, 18, scale=back_out(lt / 0.2))


def s_imitent(c, lt, gt):
    DC.rue(c, gt)
    S.darkness(c, 0.35)
    for k, x in enumerate((200, 880)):
        info = D.person(c, x, 1900, 760, ('facteur', 'voisine')[k], 'fier', 'bas', t=gt + k, blink=False)
        p1.monstrify(c, info, gt + k)
        son(c, x + (110 if k == 0 else -110), info['head'][1] + 60, gt, MONSTRE, side=1 if k == 0 else -1)
    ta = wt('AUSSI')
    info = D.person(c, 540, 2300, 1000, 'toi', 'fier', 'bas', t=gt, blink=False)
    if gt > ta - 0.3:
        p4.six_yeux(c, info, gt)
        son(c, 680, info['head'][1] + 80, gt, ST['key'])
    text(c, 'ILS IMITENT LES VOIX', 540, 300, 90, '#FFFFFF', LINE, 12)
    if gt > ta - 0.1:
        text(c, 'TOI AUSSI.', 540, 450, 140, ST['key'], LINE, 16, scale=pop(gt, ta))


def micro(c, x, y, s=1.0):
    c.drawLine(x, y, x, y + 400 * s, P('#2A2D36', 'stroke', 22 * s))
    shape(c, rrect(x - 70 * s, y - 160 * s, 140 * s, 200 * s, 70 * s), '#5C636E', 7)
    for k in range(4):
        c.drawLine(x - 50 * s, y - 120 * s + k * 40 * s, x + 50 * s, y - 120 * s + k * 40 * s, P('#2A2D36', 'stroke', 6 * s))


def console(c, gt):
    labo_sombre(c, gt)
    shape(c, rrect(-60, 1450, 1200, 600, 30), '#2C3446', 8)
    for k in range(12):
        colr = ['#FF3B30', '#3FB950', '#FFD23F'][k % 3]
        on = (int(gt * 6) + k) % 3 > 0
        c.drawCircle(120 + k * 75, 1560, 20, P(colr if on else '#333A44'))
    for k in range(3):  # écrans de surveillance
        shape(c, rrect(70 + k * 330, 420, 300, 230, 10), '#111111', 6)
        c.save(); c.clipRect(skia.Rect.MakeXYWH(80 + k * 330, 430, 280, 210))
        c.drawRect(skia.Rect.MakeXYWH(80 + k * 330, 430, 280, 210), P('#1E3A28'))
        for j in range(4):
            c.drawLine(100 + k * 330 + j * 70, 430, 100 + k * 330 + j * 70, 640, P('#8A8F98', 'stroke', 8))
        info = D.person(c, 220 + k * 330, 640, 160, 'mere', 'fier', 'bas', t=gt + k)
        c.restore()
        text(c, f'GRILLE {k + 1}', 220 + k * 330, 700, 44, '#FF3B30')


def s_micro(c, lt, gt):
    console(c, gt)
    micro(c, 540, 1150, 1.4)
    tp = wt('PRENDS')
    gant_p = ease_out((gt - tp + 0.2) / 0.4)
    if gant_p > 0:
        D.limb(c, 1250, 1500, lerp(1250, 640, gant_p), lerp(1500, 1000, gant_p), 110, ST['toi'])
        shape(c, oval(lerp(1250, 640, gant_p), lerp(1500, 1000, gant_p), 80, 80), '#C9B8D9', 6)
    text(c, 'SON MICRO', 540, 330, 130, ST['key'], LINE, 14, scale=pop(gt, tp))


def s_sa_voix(c, lt, gt):
    console(c, gt)
    info = D.person(c, 680, 2300, 1300, 'toi', 'fier', 'bas', t=gt, blink=False)
    p4.six_yeux(c, info, gt)
    micro(c, 380, 1250, 1.2)
    to = wt('OUVREZ')
    if gt > to - 0.15:
        D.bubble(c, 60, 120, 960, 330, (450, 1000), (gt - to + 0.15) / 0.2, fill='#3E5C6B')
        text(c, '« OUVREZ TOUTES', 540, 265, 90, '#FFFFFF')
        text(c, 'LES GRILLES. »', 540, 375, 90, ST['key'])
        # petite tête de la fausse mère dans la bulle : c'est SA voix
        shape(c, oval(140, 200, 50, 50), ST['skin'], 4); c.drawCircle(125, 195, 6, P(LINE)); c.drawCircle(155, 195, 6, P(LINE))
    else:
        tv = wt('VOIX', 15.5)
        if gt > tv - 0.1:
            text(c, 'AVEC SA VOIX', 540, 330, 120, '#FFFFFF', LINE, 14, scale=pop(gt, tv))


def s_marche(c, lt, gt):
    p3.portail(c, gt)
    kinds = ('facteur', 'voisine', 'pere', 'mere', 'soeur', 'facteur')
    for k in range(6):
        p3.coureur(c, 140 + k * 160, 1300 + (k % 2) * 50, 420, kinds[k], gt, k)
    u = ease((lt - 0.1) / 0.8)
    for k in range(14):  # les barreaux remontent
        x = 40 + k * 76
        y1 = lerp(1900, -250, clamp(u * 1.3 - (k % 3) * 0.1))
        c.drawRect(skia.Rect.MakeLTRB(x - 14, -200, x + 14, y1), P('#3A3F48'))
        c.drawRect(skia.Rect.MakeLTRB(x - 14, -200, x + 14, y1), P(LINE, 'stroke', 4))
    S.darkness(c, 0.3)
    tm = wt('MARCHE')
    if gt > tm - 0.1:
        text(c, 'ÇA MARCHE !', 540, 360, 150, VERT, LINE, 16, scale=pop(gt, tm), rot=-4)


def s_mdp(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#0E0F16'))
    shape(c, rrect(80, 520, 920, 760, 30), '#1B2547', 10)
    text(c, 'ACCÈS SÉCURITÉ', 540, 660, 70, '#FFFFFF')
    shape(c, rrect(160, 740, 760, 120, 14), '#FFFFFF', 5)
    pw = 'motdepasse123'
    n = int(clamp(lt / 0.8) * len(pw))
    text(c, pw[:n] + ('|' if int(gt * 4) % 2 else ''), 190, 825, 70, LINE, align='left')
    shape(c, rrect(160, 900, 760, 120, 14), '#2C3446', 5)
    text(c, 'RECONNAISSANCE VOCALE : OK', 540, 980, 50, VERT)
    if lt > 0.9:
        shape(c, rrect(160, 1080, 760, 140, 20), '#3FB950', 6)
        text(c, 'ACCÈS AUTORISÉ', 540, 1175, 80, '#FFFFFF', scale=back_out((lt - 0.9) / 0.2))
    text(c, 'SÉRIEUX ?', 540, 330, 140, ST['key'], LINE, 16, rot=-5, scale=back_out(lt / 0.2))


def s_deferlent(c, lt, gt):
    vx, vy = 540, 980
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#DCE2E8'))
    c.drawPath(poly([(-200, H + 300), (W + 200, H + 300), (vx + 120, vy + 170), (vx - 120, vy + 170)]), P('#BCC3CC'))
    c.drawPath(poly([(-200, -200), (vx - 120, vy - 190), (vx - 120, vy + 170), (-200, H + 300)]), P('#CFD6DE'))
    c.drawPath(poly([(W + 200, -200), (vx + 120, vy - 190), (vx + 120, vy + 170), (W + 200, H + 300)]), P('#CFD6DE'))
    kinds = ('facteur', 'voisine', 'pere', 'mere', 'soeur')
    for k in range(9):
        u = ((lt * 0.5 + k / 9) % 1)
        s = lerp(0.15, 1.3, u ** 2)
        x = vx + (k % 3 - 1) * 260 * s
        p3.coureur(c, x, lerp(vy + 150, H + 400, u ** 2), 900 * s, kinds[k % 5], gt, k)
    gyrophare(c, gt)
    text(c, 'ILS DÉFERLENT', 540, 330, 120, '#FFFFFF', LINE, 14, scale=back_out(lt / 0.2))


def s_calin(c, lt, gt):
    z = 1 + 0.1 * ease(lt / 3)
    c.save(); c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    chambre_rouge(c, gt)
    m = D.person(c, 600, 2200, 1500, 'mere', 'triste', 'tend', t=gt, blink=False)
    p1.monstrify(c, m, gt, tongue=0.0, teeth=False)
    p3.larmes(c, m, gt)
    me = D.person(c, 420, 2700, 1100, 'toi', 'triste', 'tend', t=gt, blink=False)
    p4.six_yeux(c, me, gt, regard=False)
    p3.larmes(c, me, gt + 0.5)
    c.restore()
    S.darkness(c, 0.25, [('spot', (520, 1100), 800)])
    ts = wt('SIX', 26)
    if gt > ts - 0.1:
        text(c, 'TA VRAIE MÈRE', 540, 300, 120, '#FFFFFF', LINE, 14)


def s_cuves(c, lt, gt):
    labo_sombre(c, gt)
    off = lerp(0, -220, ease(lt / 2.5))
    kinds = ('facteur', 'voisine', 'pere', 'soeur')
    for k in range(5):
        cuve(c, 120 + k * 300 + off, 1650, 240, 900, kinds[k % 4], gt, k)
    D.person(c, 540, 2500, 900, 'toi', 'peur', 'bas', t=gt, back=True)
    S.darkness(c, 0.3, [('spot', (540, 1200), 900)])
    tc = wt('CUVES')
    if gt > tc - 0.1:
        text(c, 'DES CUVES', 540, 330, 140, VERT, LINE, 16, scale=pop(gt, tc))


def s_centaines(c, lt, gt):
    labo_sombre(c, gt)
    kinds = ('facteur', 'voisine', 'pere', 'soeur', 'mere')
    for row in range(4):
        s = 0.35 + row * 0.2
        y = 700 + row * 330
        for k in range(int(9 - row * 1.5)):
            x = 540 + (k - (8 - row * 1.5) / 2) * 260 * s
            cuve(c, x, y + 330 * s, 220 * s, 700 * s, kinds[(k + row) % 5], gt, k + row, glow=row > 1)
    S.darkness(c, 0.2)
    text(c, 'DES CENTAINES', 540, 330, 130, '#FFFFFF', LINE, 14, scale=back_out(lt / 0.2))


def s_dedans(c, lt, gt):
    labo_sombre(c, gt)
    z = 1 + 0.15 * ease(lt / 1.4)
    c.save(); c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    cuve(c, 540, 1900, 700, 1650, 'facteur', gt, 0, sourire=False)
    c.restore()
    tg = wt('GENS')
    if gt > tg - 0.1:
        text(c, 'DES GENS.', 540, 260, 140, '#FFFFFF', LINE, 16, scale=pop(gt, tg))


def s_voisine(c, lt, gt):
    labo_sombre(c, gt)
    cuve(c, 300, 1900, 520, 1350, 'facteur', gt, 0, sourire=False)
    cuve(c, 800, 1900, 520, 1350, 'voisine', gt, 1, sourire=False)
    text(c, 'LE FACTEUR', 300, 380, 80, '#FFFFFF', LINE, 10)
    tv = wt('VOISINE')
    if gt > tv - 0.1:
        text(c, 'LA VOISINE', 800, 380, 80, '#FFFFFF', LINE, 10, scale=pop(gt, tv))


def s_camp(c, lt, gt):
    labo_sombre(c, gt)
    kinds = ('pere', 'voisine', 'facteur', 'mere')
    for k in range(4):
        cuve(c, 150 + k * 260, 1750, 230, 1000, kinds[k], gt, k)
    S.darkness(c, 0.2)
    text(c, 'TOUT LE CAMP', 540, 300, 110, '#FFFFFF', LINE, 14)
    ts = wt('SOURIRE')
    if gt > ts - 0.1:
        text(c, 'MÊME SOURIRE', 540, 450, 120, ST['key'], LINE, 14, scale=pop(gt, ts))


def s_copies(c, lt, gt):
    labo_sombre(c, gt)
    kinds = ('pere', 'voisine', 'facteur', 'mere')
    for k in range(4):
        cuve(c, 150 + k * 260, 1750, 230, 1000, kinds[k], gt, k)
        shape(c, rrect(150 + k * 260 - 90, 1780, 180, 70, 8), '#F4F1E8', 4)
        text(c, f'N°{(k + 3) * 117}', 150 + k * 260, 1835, 44, LINE)
    p2.stamp(c, 'COPIES', 540, 1100, lt / 0.2, ST['accent'], 200, -8)


def s_imitateurs(c, lt, gt):
    DC.rue(c, gt)
    S.darkness(c, 0.35)
    kinds = ('facteur', 'voisine', 'pere', 'mere', 'soeur')
    for k in range(5):
        info = D.person(c, 120 + k * 210, 1850 + (k % 2) * 40, 700, kinds[k], 'triste', 'bas', t=gt + k, blink=False)
        p1.monstrify(c, info, gt + k, teeth=False)
    text(c, 'LES IMITATEURS', 540, 280, 120, '#FFFFFF', LINE, 14)
    tj = wt('JAMAIS', 38)
    if gt > tj - 0.1:
        text(c, 'CE N\'ÉTAIT PAS EUX', 540, 440, 100, VERT, LINE, 12, scale=pop(gt, tj))


def s_eux(c, lt, gt):
    z = 1 + 0.12 * ease(lt / 1)
    c.save(); c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    p4.murs_blancs(c, gt)
    for k, x in enumerate((220, 540, 860)):
        info = p4.blouse(c, x, 2050, 1150, gt + k)
        hx, hcy, r = info['head']
        c.drawRect(skia.Rect.MakeLTRB(hx - r, hcy + r * 0.25, hx + r, hcy + r), P('#F6F2EA'))  # ils retirent le masque…
        p3.sourire_fige(c, info)  # … même sourire que le camp
    c.restore()
    S.darkness(c, 0.3)
    c.drawRect(skia.Rect.MakeWH(W, H), P('#FF2A2A', a=int(30 + 20 * math.sin(gt * 8))))
    te = wt('EUX', 40)
    text(c, "C'ÉTAIT EUX.", 540, 330, 170, ST['accent'], LINE, 18, scale=pop(gt, te))


def s_pates(c, lt, gt):
    DC.salon(c, gt)
    m = D.person(c, 760, 1750, 900, 'mere', 'fier', 'tend', t=gt)
    p1.monstrify(c, m, gt, tongue=0.0, teeth=False)
    me = D.person(c, 330, 1750, 800, 'toi', 'fier', 'bas', t=gt)
    p4.six_yeux(c, me, gt)
    DC.table_diner(c, 1550, assiettes=(330, 760))
    for k in range(3):  # pâtes fumantes
        c.drawPath(poly([(330 + (k - 1) * 30 + math.sin(gt * 3 + k * 9 + j) * 10, 1500 - j * 40) for j in range(8)], False), P('#FFFFFF', 'stroke', 5, a=110))
    for k in range(6):
        c.drawCircle(300 + k * 12, 1530 - (k % 2) * 8, 18, P('#F2C14E'))
    p = skia.Paint(Color=skia.Color(255, 170, 80, 40)); c.drawRect(skia.Rect.MakeWH(W, H), p)  # lumière chaude
    tp = wt('PÂTES')
    if gt > tp - 0.1:
        text(c, 'DES PÂTES.', 540, 300, 140, ST['key'], LINE, 16, scale=pop(gt, tp))
    tv = wt('VRAIES')
    if gt > tv - 0.1:
        text(c, 'DES VRAIES.', 540, 460, 120, '#FFFFFF', LINE, 14, scale=pop(gt, tv))


def s_toi(c, lt, gt):
    z = 1 + 0.18 * ease(lt / 3.4)
    c.save(); c.translate(540, 1300); c.scale(z, z); c.translate(-540, -1300)
    DC.rue(c, gt)
    kinds = ('pere', 'voisine', 'facteur', 'soeur')
    tg = wt('ORIGINAUX') - 0.1
    for k, x in enumerate((160, 420, 680, 930)):
        info = D.person(c, x, 1900 + (k % 2) * 40, 720, kinds[k], 'fier', 'bas', t=gt + k, blink=False, look=0)
        if k == 2 and gt > tg:
            p3.sourire_fige(c, info)  # l'un d'eux sourit exactement pareil…
    c.restore()
    S.darkness(c, 0.35)
    text(c, "T'ES SÛR ?", 540, 330, 170, '#FFFFFF', LINE, 18, scale=back_out(lt / 0.2))
    if gt > tg:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#FF2A2A', a=int(40 * abs(math.sin(gt * 6)))))


def s_fin(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#0B0D18'))
    DC.ciel_nuit(c, bottom=1300, seed=77)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1120, W + 200, H + 300), P('#1A2126'))
    m = D.person(c, 680, 1130, 620, 'mere', 'fier', 'bas', t=gt + 1, blink=False)
    p1.monstrify(c, m, gt, tongue=0.0, teeth=False)
    info = D.person(c, 400, 1130, 540, 'toi', 'fier', 'bas', t=gt, blink=False)
    p4.six_yeux(c, info, gt)
    text(c, 'FIN', 540, 330, 260, '#FFFFFF', LINE, 22, scale=back_out(lt / 0.25))
    text(c, 'LES IMITATEURS', 540, 470, 90, MONSTRE, LINE, 12)


def _c(word, after=0, nth=1, d=0.08):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'left', False),
    (_c('ON'), s_mauvais, 'up', True),
    (_c('RAPPEL'), s_rappel, 'left', True),
    (_c('ET', 5), s_alarme, 'up', True),
    (_c('TA', 6.5), s_recule, 'left', True),
    (_c('ERREUR'), s_erreur, 'up', True),
    (_c('PARCE'), s_imitent, 'left', True),
    (_c('ALORS'), s_micro, 'up', True),
    (_c('AVEC', 15.5), s_sa_voix, 'left', True),
    (_c('ET', 18.7), s_marche, 'up', True),
    (_c('FRANCHEMENT'), s_mdp, 'left', True),
    (_c('LES', 22.5), s_deferlent, 'up', True),
    (_c('ET', 24.3), s_calin, 'left', True),
    (_c('MAIS', 27.9), s_cuves, 'up', True),
    (_c('DES', 30.5), s_centaines, 'left', True),
    (_c('ET', 31.4), s_dedans, 'up', True),
    (_c('LA', 33.6), s_voisine, 'left', True),
    (_c('TOUT', 34.4), s_camp, 'left', True),
    (_c('DES', 36.9), s_copies, 'up', True),
    (_c('LES', 37.7), s_imitateurs, 'left', True),
    (_c("C'ÉTAIT", 40.2), s_eux, 'up', True),
    (_c('CE', 41.2), s_pates, 'left', True),
    (_c('ET', 44.6), s_toi, 'up', True),
    (_c('ABONNE-TOI'), s_fin, 'up', True),
]


class Final(p2.Sombre):
    def frame(self, c, t):
        super().frame(c, t)
        S.subscribe_cta(c, t, T_AB - 0.1, y=1250)


def build():
    ep = Final(HERE, V, PLAN, END, name='imitateurs_p5',
               key_y={'MAUVAIS', 'VOIX', 'MICRO', 'GRILLES', 'MARCHE', 'PASSE', 'VRAIE', 'MÈRE', 'CUVES', 'CENTAINES',
                      'GENS', 'SOURIRE', 'PÂTES', 'VRAIES', 'ORIGINAUX', 'AUSSI', 'MÊME'},
               key_r={'MONSTRES', 'SIX', 'YEUX', 'ALARME', 'FAUSSE', 'ERREUR', 'COPIES', 'IMITATEURS', 'EUX', 'PLEURENT'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (cu[23] - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(END)
    drone = (np.sin(2 * np.pi * 44 * t) + 0.5 * np.sin(2 * np.pi * 66.3 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t)) * 0.16
    drone[int(cu[21] * SR):] *= 0.25  # on respire pendant les pâtes
    tt = sfx._t(1.6)
    sirene = np.sin(2 * np.pi * (700 + 250 * np.sin(2 * np.pi * 2.2 * tt)) * tt) * 0.12 * sfx._env(len(tt), 0.05, 0.3)
    glou = sfx._lp(sfx.rng.standard_normal(int(1.2 * SR)), 500) * (np.sin(2 * np.pi * 5 * sfx._t(1.2)) > 0.6) * 1.5
    glitch = sfx._bp(sfx.rng.standard_normal(int(0.4 * SR)), 1000, 6000) * (sfx.rng.random(int(0.4 * SR)) > 0.7) * 2
    ev = [(0.0, drone, 0.5), (0.0, 'impact', 0.8), (wt('MAUVAIS') - 0.1, 'heartbeat', 0.5),
          (cu[2] + 0.05, 'ding', 0.4), (cu[3] + 0.05, sirene, 0.6), (cu[3] + 1.6, sirene, 0.4), (wt('ERREUR') - 0.05, 'impact', 0.7),
          (wt('AUSSI') - 0.1, 'pop', 0.5), (wt('PRENDS') - 0.1, L['tick'](), 0.6), (wt('OUVREZ') - 0.1, glitch, 0.4),
          (cu[9] + 0.15, sfx.whoosh(0.8, 120, 600), 0.6), (wt('MARCHE') - 0.1, 'ding', 0.5)]
    for k in range(6):
        ev.append((cu[10] + 0.1 + k * 0.1, L['tick'](), 0.4))
    ev += [(cu[10] + 0.95, 'ting', 0.5)]
    for k in range(8):
        ev.append((cu[11] + 0.1 + k * 0.22, L['thud'](), 0.5))
    ev += [(cu[11] + 0.1, L['growl'](1.4), 0.4), (cu[13] + 0.05, glou, 0.5), (cu[14] + 0.05, glou, 0.4), (cu[15] + 0.05, glou, 0.5),
           (cu[18] + 0.05, 'impact', 0.8), (wt('EUX', 40) - 0.1, 'impact', 0.9), (wt('EUX', 40), 'heartbeat', 0.7),
           (wt('VRAIES') - 0.1, 'pop', 0.5), (wt('ORIGINAUX') - 0.1, glitch, 0.5), (wt('ORIGINAUX'), 'heartbeat', 0.6),
           (T_AB - 0.1, 'pop', 0.6), (T_AB + 0.1, 'ting', 0.5)]
    return ev


def couvertures(ep, scale=2):
    from PIL import Image
    surf = skia.Surface(W * scale, H * scale); c = surf.getCanvas(); c.scale(scale, scale)
    s_hook(c, 0.6, 0.6)
    p2.grade(c, 0)
    S.pill(c, 'PARTIE 5 · FIN', 110)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 60 * scale, W * scale, 1500 * scale)).save(os.path.join(HERE, 'couverture_3x4.png'))
    s2 = skia.Surface(1920 * scale, 1080 * scale); c2 = s2.getCanvas(); c2.scale(scale, scale)
    c2.drawRect(skia.Rect.MakeLTRB(0, 0, 1920, 1080), P('#141B38'))
    c2.save(); c2.translate(1280, 0); c2.scale(1080 / 1920 / scale, 1080 / 1920 / scale); c2.drawImage(img, 0, 0); c2.restore()
    c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
    text(c2, 'ON AVAIT PEUR DES', 120, 470, 120, '#FFFFFF', LINE, 16, align='left')
    text(c2, 'MAUVAIS MONSTRES', 120, 680, 160, ST['key'], LINE, 20, align='left')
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
        cols, rows = 8, (len(ts) + 7) // 8
        s = Image.new('RGB', (cols * 240, rows * 427), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((240, 427)), ((i % cols) * 240, (i // cols) * 427))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
    elif cmd == 'couvertures':
        couvertures(ep)
