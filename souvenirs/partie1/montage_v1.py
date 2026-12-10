"""LES SOUVENIRS — Épisode 1 : elle t'a sauvé en t'oubliant. Animation de base (têtes rondes).
python3 montage.py apercu [t...] | rendu | couvertures
"""
import importlib.util, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'survie'))
sys.path.insert(0, os.path.join(ROOT, 'imitateurs'))
import skia
import serie as S
import dessin as D
import decors as DC
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST

_spec = importlib.util.spec_from_file_location('imi1', os.path.join(ROOT, 'imitateurs', 'partie1', 'montage.py'))
p1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(p1)
OR = '#FFC94A'
JAUNE = ST['key']


def _fix(words):
    out = []
    for w in words:
        if w['t'] == '':
            if out:
                out[-1]['brk'] = True
            continue
        out.append(w)
    for i, w in enumerate(out):
        if w['t'] == 'PENDANT':
            w['t'] = 'TON'
            out[i + 1]['t'] = 'ONCLE'
            out[i + 2]['t'] = 'A'
        if w['t'] == 'SOUVENIR' and 25 < w['s'] < 27:
            w['t'] = 'SOUVENIRS'
    words[:] = out


V = S.Voix(HERE, fix={'RAYONS': 'RAYON', 'POLIE': 'POLI', 'CES': 'SES', "D'ELLES": "D'ELLE", 'VENDU': 'VENDUS'}, fix_fn=_fix)
for w in V.words:  # « il a vendu son mariage » : garder VENDU au singulier
    if w['t'] == 'VENDUS' and w['s'] < 20:
        w['t'] = 'VENDU'
wt = V.wt
END = round(V.end + 3.0, 2)


# ------------------------------------------------------------------ éléments
def col(h, a=255):
    h = h.lstrip('#'); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def halo(c, x, y, r, colr, a=120):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col(colr, int(a)), col(colr, 0)]))
    c.drawCircle(x, y, r, p)


def bille(c, x, y, r, colr, gt, scene=None, seed=0):
    """Une bille de souvenir : sphère lumineuse avec un petit souvenir qui tourne dedans."""
    halo(c, x, y, r * 2.2, colr, 110)
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x - r * 0.3, y - r * 0.35), r * 1.4, [col('#FFFFFF'), col(colr), col(colr, 200)], [0.0, 0.5, 1.0]))
    c.drawCircle(x, y, r, p)
    c.save(); clip = skia.Path(); clip.addCircle(x, y, r * 0.85); c.clipPath(clip, doAntiAlias=True)
    if scene:
        scene(c, x, y, r, gt)
    else:
        rnd = random.Random(seed)
        for k in range(3):  # volutes
            a = gt * (0.8 + k * 0.3) + rnd.random() * 6
            c.drawCircle(x + math.cos(a) * r * 0.35, y + math.sin(a) * r * 0.35, r * 0.25, P('#FFFFFF', a=90))
    c.restore()
    c.drawCircle(x, y, r, P(LINE, 'stroke', max(2, r * 0.07)))
    c.drawPath(oval(x - r * 0.35, y - r * 0.45, r * 0.25, r * 0.15), P('#FFFFFF', a=200))


def mini_famille(c, x, y, r, gt):
    """Souvenir : une maman qui tient un enfant (tout petits personnages dans la bille)."""
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), P('#FFE6A6'))
    c.drawRect(skia.Rect.MakeLTRB(x - r, y + r * 0.35, x + r, y + r), P('#8BC37A'))
    D.person(c, x - r * 0.2, y + r * 0.6, r * 1.1, 'mere', 'fier', 'tend', t=gt)
    D.person(c, x + r * 0.35, y + r * 0.6, r * 0.6, 'toi', 'fier', 'peur', t=gt + 1)


def mini_plage(c, x, y, r, gt):
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y), P('#8FD3F4'))
    c.drawRect(skia.Rect.MakeLTRB(x - r, y, x + r, y + r * 0.4), P('#3D8FD1'))
    c.drawRect(skia.Rect.MakeLTRB(x - r, y + r * 0.4, x + r, y + r), P('#F2D9A0'))
    c.drawCircle(x + r * 0.4, y - r * 0.5, r * 0.2, P('#FFD23F'))


def mini_mariage(c, x, y, r, gt):
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), P('#F7E1EA'))
    D.person(c, x - r * 0.3, y + r * 0.7, r * 1.2, 'gerard', 'fier', 'bas', t=gt)
    D.person(c, x + r * 0.35, y + r * 0.7, r * 1.15, 'mamie', 'fier', 'bas', t=gt + 1)


def etagere_billes(c, gt, y0=380, rows=4, prix=True, seed=3):
    rnd = random.Random(seed)
    cols_ = ['#FFC94A', '#7FD3FF', '#FF8FB1', '#9BE38A', '#C9A2FF']
    labels = ['1ER BAISER', 'VACANCES 2009', 'NAISSANCE', 'BAC', 'NOËL 98', 'PREMIER VÉLO', 'MARIAGE', 'LUNDI MATIN']
    prices = ['3 000 €', '450 €', '90 000 €', '800 €', '1 200 €', '600 €', '25 000 €', '2 €']
    for r_ in range(rows):
        y = y0 + r_ * 330
        c.drawRect(skia.Rect.MakeLTRB(-100, y + 90, W + 100, y + 120), P('#8C5A3C'))
        c.drawRect(skia.Rect.MakeLTRB(-100, y + 90, W + 100, y + 120), P(LINE, 'stroke', 5))
        for k in range(5):
            x = 110 + k * 215
            i = (r_ * 5 + k) % len(labels)
            bille(c, x, y + 30 + math.sin(gt * 2 + k + r_) * 4, 55, cols_[(r_ + k) % 5], gt, seed=r_ * 10 + k)
            if prix:
                shape(c, rrect(x - 85, y + 128, 170, 70, 10), '#FFFFFF', 4)
                text(c, labels[i], x, y + 157, 22, LINE)
                text(c, prices[i], x, y + 188, 28, ST['accent'] if prices[i] == '2 €' else LINE)


def boutique(c, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#2E2A4A'))
    for k in range(-2, 14):
        c.drawLine(k * 100, -200, k * 100, H + 300, P('#36315A', 'stroke', 40))
    halo(c, 540, 600, 900, '#FFC94A', 60)
    etagere_billes(c, gt)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1650, W + 200, H + 300), P('#5A3E2B'))
    c.drawLine(-200, 1650, W + 200, 1650, P(LINE, 'stroke', 8))


def casque(c, info, gt, on=1.0):
    x, hcy, r = info['head']
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r * 1.08, hcy - r * 1.15, x + r * 1.08, hcy + r * 0.8), 180, 180); p.close()
    shape(c, p, '#B9C2CF', 6)
    for k in range(5):
        c.drawCircle(x - r * 0.6 + k * r * 0.3, hcy - r * 0.55, r * 0.07, P('#7FD3FF' if (int(gt * 6) + k) % 2 else '#2E6FA8'))
    c.drawLine(x + r * 0.9, hcy - r * 0.6, x + r * 2.2, hcy - r * 1.6, P(LINE, 'stroke', 10))
    return x, hcy, r


def bulle_pensee(c, x, y, r, gt, scene, prog=1.0, colr='#FFFFFF'):
    if prog <= 0:
        return
    s = back_out(prog)
    for k, (dx, dy, rr) in enumerate(((0.0, 0.0, 0.12), (0.25, -0.35, 0.2))):
        c.drawCircle(x + dx * r * 2 * s, y + r * 1.4 + dy * r * 2 * s, r * rr * s, P(colr)); c.drawCircle(x + dx * r * 2 * s, y + r * 1.4 + dy * r * 2 * s, r * rr * s, P(LINE, 'stroke', 4))
    c.save(); c.translate(x, y); c.scale(s, s)
    clip = skia.Path(); clip.addCircle(0, 0, r)
    c.drawCircle(0, 0, r + 6, P(LINE))
    c.save(); c.clipPath(clip, doAntiAlias=True)
    scene(c, 0, 0, r, gt)
    c.restore()
    c.restore()


def cuisine(c, gt):
    DC.salon(c, gt, nuit=False)


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    boutique(c, gt)
    info = D.person(c, 540, 2000, 900, 'facteur', 'fier', 'bas', t=gt)
    casque(c, info, gt)
    x, hcy, r = info['head']
    u = clamp((lt % 1.6) / 1.6)  # une bille sort du casque et file vers l'étagère
    bx, by = lerp(x + r * 2.2, 950, ease(u)), lerp(hcy - r * 1.6, 1000, ease(u)) - math.sin(u * math.pi) * 200
    bille(c, bx, by, 45, '#FFC94A', gt, seed=99)
    text(c, 'DANS CE MONDE,', 540, 200, 90, '#FFFFFF', LINE, 12)
    text(c, 'ON VEND', 540, 330, 130, JAUNE, LINE, 14)
    text(c, 'SES SOUVENIRS', 540, 470, 120, JAUNE, LINE, 14)


def s_prix(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#2E2A4A'))
    z = 1.5 + 0.1 * lt
    c.save(); c.translate(540, 700); c.scale(z, z); c.translate(-430, -600)
    etagere_billes(c, gt, y0=380, rows=2)
    c.restore()
    th = wt('HEUREUX')
    if gt > th - 0.1:
        text(c, '+ HEUREUX', 540, 1080, 120, '#FFFFFF', LINE, 14, scale=back_out((gt - th + 0.1) / 0.2))
    tc = wt('CHER')
    if gt > tc - 0.1:
        text(c, '= + CHER', 540, 1230, 120, JAUNE, LINE, 14, scale=back_out((gt - tc + 0.1) / 0.2))
        for k in range(6):  # pièces qui tombent
            y = ((gt - tc) * 900 + k * 230) % 2100 - 100
            c.drawCircle(120 + k * 170, y, 34, P('#FFD23F')); c.drawCircle(120 + k * 170, y, 34, P(LINE, 'stroke', 5))
            text(c, '€', 120 + k * 170, y + 18, 44, '#8C5A10')


def s_casque(c, lt, gt):
    boutique(c, gt)
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#000000', a=80))
    info = D.person(c, 400, 2300, 1400, 'soeur', 'neutre', 'bas', t=gt, look=1)
    x, hcy, r = casque(c, info, gt)
    tb = wt('BILLE')
    shrink = ease((gt - tb + 0.2) / 0.6)
    bx, by = lerp(x + 330, 820, shrink), lerp(hcy - 200, 1250, shrink)
    rad = lerp(190, 60, shrink)
    if shrink < 1:
        bulle_pensee(c, bx, by, rad, gt, mini_plage, clamp(lt / 0.3), '#FFFFFF')
    else:
        bille(c, 820, 1250 + math.sin(gt * 3) * 6, 60, '#7FD3FF', gt, mini_plage)
    if gt > tb - 0.1:
        text(c, 'BILLE DE LUMIÈRE', 540, 300, 100, '#FFFFFF', LINE, 12, scale=back_out((gt - tb + 0.1) / 0.2))


def s_oncle(c, lt, gt):
    cuisine(c, gt)
    shape(c, rrect(560, 380, 380, 460, 12), '#C9A06A', 10)  # cadre photo de mariage
    c.save(); c.clipRect(skia.Rect.MakeLTRB(590, 410, 910, 810))
    mini_mariage(c, 750, 620, 190, gt)
    c.restore()
    tr = wt('RIEN')
    emo = 'fier' if gt < tr + 0.6 else 'gene'
    info = D.person(c, 330, 2000, 1100, 'gerard', emo, 'hanches' if gt < tr + 0.6 else 'bas', t=gt, look=1)
    ts = wt('SOUVIENT')
    if gt > ts - 0.2:
        text(c, '?', 760, 360, 200, ST['accent'], LINE, 14, scale=back_out((gt - ts + 0.2) / 0.2))
        text(c, '?', 470, 830, 140, ST['accent'], LINE, 12, scale=back_out((gt - ts) / 0.2))
    tm = wt('MARIAGE')
    if gt > tm - 0.1:
        text(c, 'SON MARIAGE', 540, 200, 90, '#FFFFFF', LINE, 12)
        text(c, 'VENDU', 540, 320, 110, ST['accent'], LINE, 12, rot=-6, scale=back_out((gt - tm) / 0.2))


def s_distante(c, lt, gt):
    cuisine(c, gt)
    DC.table_diner(c, 1550, assiettes=(300, 780))
    D.person(c, 780, 1600, 820, 'mere', 'neutre', 'bas', t=gt, look=0)
    D.person(c, 300, 1650, 640, 'toi', 'triste', 'bas', t=gt, look=1)
    shape(c, rrect(560, 1250, 400, 60, 10), '#FFFFFF', 4)  # elle lit son journal, sans te regarder
    tv = wt('VOISINE')
    if gt > tv - 0.1:
        text(c, '« BONJOUR. »', 780, 760, 70, '#FFFFFF', LINE, 10, scale=back_out((gt - tv + 0.1) / 0.2))
    td = wt('DISTANTE')
    if gt > td - 0.1:
        text(c, 'DISTANTE', 540, 300, 140, '#FFFFFF', LINE, 14, scale=back_out((gt - td + 0.1) / 0.2))


def s_bonne_nuit(c, lt, gt):
    p1.chambre(c)
    shape(c, rrect(110, 370, 280, 380, 8), '#7FD3FF', 6)  # poster (étoiles)
    for k in range(5):
        c.drawCircle(170 + k * 45, 470 + (k % 2) * 60, 12, P('#FFFFFF'))
    c.drawRect(skia.Rect.MakeWH(W, H), P('#0A0E2A', a=120))
    shape(c, rrect(-100, 380, 260, 1080, 10), '#FFE6A6', 8)  # porte entrouverte, lumière du couloir
    halo(c, 40, 900, 500, '#FFE6A6', 90)
    D.person(c, 200, 1500, 800, 'mere', 'neutre', 'bas', t=gt, look=1)
    D.person(c, 760, 1350, 420, 'toi', 'triste', 'bas', t=gt, look=-1)
    shape(c, rrect(560, 1240, 520, 120, 30), '#5E8C61', 6)  # couverture
    tc = wt('CÂLIN')
    for k, (word, key, x, y, colr) in enumerate((('CÂLIN', 'CÂLIN', 330, 300, '#FFFFFF'), ("JE T'AIME", "T'AIME", 760, 420, '#FFFFFF'))):
        tw = wt(key)
        if gt > tw - 0.1:
            text(c, word, x, y, 90, colr, LINE, 12)
            c.drawLine(x - 160, y - 70, x + 160, y + 10, P(ST['accent'], 'stroke', 14))
    tb = wt('BONNE')
    if gt > tb - 0.1:
        D.bubble(c, 60, 560, 520, 160, (130, 900), (gt - tb + 0.1) / 0.2)
        text(c, '« BONNE NUIT. »', 320, 665, 64, LINE)


def s_reçu(c, lt, gt):
    cuisine(c, gt)
    c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=90))
    shape(c, rrect(120, 1200, 840, 500, 20), '#8C5A3C', 8)  # commode
    u = ease(lt / 0.8)
    shape(c, rrect(180, 1260 + u * 160, 720, 200, 14), '#A87048', 8)  # tiroir qui s'ouvre
    for k in range(5):  # bougies du gâteau d'anniversaire derrière
        c.drawRect(skia.Rect.MakeXYWH(700 + k * 40, 1020, 14, 70), P('#FF8FB1'))
        c.drawPath(oval(707 + k * 40, 1010 + math.sin(gt * 9 + k) * 3, 8, 14), P('#FFD23F'))
    shape(c, rrect(660, 1090, 260, 100, 30), '#FFFFFF', 6)
    text(c, '20', 790, 1165, 70, ST['accent'])
    info = D.person(c, 330, 1950, 900, 'toi', 'choc' if lt > 1.0 else 'neutre', 'tend', t=gt, look=1)
    if lt > 0.8:
        c.save(); c.translate(560, 1180); c.rotate(-8); s = back_out((lt - 0.8) / 0.3); c.scale(s, s)
        shape(c, rrect(-90, -120, 180, 240, 6), '#FFFFFF', 4)
        for k in range(5):
            c.drawLine(-60, -70 + k * 35, 60, -70 + k * 35, P('#888888', 'stroke', 4))
        c.restore()
    tv = wt('VINGT')
    if gt > tv - 0.1:
        text(c, 'TES 20 ANS', 540, 300, 130, '#FFFFFF', LINE, 14)


def s_ticket(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#3A2E4A'))
    halo(c, 540, 900, 900, '#FFE6A6', 100)
    c.save(); c.translate(540, 950); c.rotate(-3); z = 1 + 0.06 * lt; c.scale(z, z)
    shape(c, rrect(-380, -640, 760, 1280, 12), '#FFFFFF', 8)
    for k in range(20):  # bord dentelé
        c.drawPath(poly([(-380 + k * 38, 640), (-361 + k * 38, 670), (-342 + k * 38, 640)]), P('#FFFFFF'))
    text(c, 'MÉMORIA', 0, -540, 70, '#2E2A4A')
    text(c, 'RACHAT DE SOUVENIRS', 0, -480, 34, '#888888')
    c.drawLine(-330, -440, 330, -440, P('#2E2A4A', 'stroke', 4))
    lines = [("SOUVENIRS VENDUS :", '#2E2A4A', 'SOUVENIRS'), ('1 ENFANT', ST['accent'], 'ENFANT'), ('8 ANS DE VIE', ST['accent'], 'HUIT')]
    for k, (s_, colr, key) in enumerate(lines):
        if gt > wt(key) - 0.1:
            text(c, s_, 0, -330 + k * 130, 76 if k else 60, colr)
    c.drawLine(-330, 120, 330, 120, P('#2E2A4A', 'stroke', 2))
    if gt > wt('DATÉ') - 0.1:
        text(c, 'LE 14/03/2014', 0, 230, 56, '#2E2A4A')
        text(c, 'MOTIF : OPÉRATION', 0, 320, 46, '#2E2A4A')
        text(c, 'DU CŒUR (ENFANT)', 0, 390, 46, '#2E2A4A')
        c.save(); c.translate(160, 520); c.rotate(-12)
        c.drawPath(rrect(-170, -60, 340, 110, 12), P(ST['accent'], 'stroke', 8))
        text(c, 'PAYÉ', 0, 25, 80, ST['accent'])
        c.restore()
    c.restore()


def s_sauve(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#E8F1F5'))  # chambre d'hôpital
    shape(c, rrect(560, 1220, 500, 200, 20), '#FFFFFF', 7)
    D.person(c, 800, 1400, 420, 'toi', 'triste', 'bas', t=gt)
    shape(c, rrect(560, 1290, 500, 140, 30), '#7FD3FF', 6)
    info = D.person(c, 330, 1800, 1000, 'mere', 'triste', 'bas', t=gt, look=1)
    casque(c, info, gt)
    x, hcy, r = info['head']
    u = ease((lt - 0.4) / 1.2)  # la bille dorée (ses souvenirs de toi) quitte sa tête
    bx, by = lerp(x + r * 2.2, 900, u), lerp(hcy - r * 1.6, 300, u)
    bille(c, bx, by, lerp(40, 110, u), OR, gt, mini_famille)
    p = skia.Paint(Color=skia.Color(150, 200, 255, 40)); c.drawRect(skia.Rect.MakeWH(W, H), p)
    ts = wt('SAUVÉ')
    if gt > ts - 0.1:
        text(c, 'ELLE T\'A SAUVÉ…', 540, 240, 90, '#FFFFFF', LINE, 12, scale=back_out((gt - ts + 0.1) / 0.2))
    to = wt("T'OUBLIANT")
    if gt > to - 0.1:
        text(c, 'EN T\'OUBLIANT.', 540, 370, 100, JAUNE, LINE, 12, scale=back_out((gt - to + 0.1) / 0.2))


def s_vitrine(c, lt, gt):
    DC.rue(c, gt)
    c.drawRect(skia.Rect.MakeWH(W, H), P('#0A0E2A', a=90))
    shape(c, rrect(120, 420, 840, 900, 20), '#2E2A4A', 12)  # vitrine
    halo(c, 540, 850, 600, OR, 120)
    bille(c, 540, 820, 170, OR, gt, mini_famille)
    shape(c, rrect(330, 1040, 420, 150, 14), '#FFFFFF', 6)
    text(c, 'MAMAN — 8 ANS', 540, 1095, 46, LINE)
    tp = wt('PRIX')
    if gt > tp - 0.1:
        text(c, '480 000 €', 540, 1170, 66, ST['accent'], scale=back_out((gt - tp + 0.1) / 0.2))
    c.drawRect(skia.Rect.MakeLTRB(120, 420, 960, 1320), P('#BFE3F2', a=40))
    D.person(c, 540, 2750, 1300, 'toi', 'triste', 'bas', t=gt, back=True)
    tg = wt('GAGNERAS')
    if gt > tg - 0.1:
        text(c, '= 10 ANS DE SALAIRE', 540, 300, 80, '#FFFFFF', LINE, 12, scale=back_out((gt - tg + 0.1) / 0.2))


def s_tes_souvenirs(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#2E2A4A'))
    halo(c, 540, 800, 900, OR, 80)
    info = D.person(c, 540, 2400, 1500, 'toi', 'triste', 'bas', t=gt)
    x, hcy, r = info['head']
    for k in range(5):  # tes souvenirs d'elle qui tournent autour de ta tête
        a = gt * 0.8 + k * 2 * math.pi / 5
        bx, by = x + math.cos(a) * r * 1.8, hcy - r * 0.2 + math.sin(a) * r * 0.9
        bille(c, bx, by, 60, OR, gt, mini_famille if k % 2 == 0 else None, seed=k)
    to = wt("D'ELLE")
    if gt > to - 0.1:
        text(c, "TES SOUVENIRS D'ELLE", 540, 260, 90, JAUNE, LINE, 12, scale=back_out((gt - to + 0.1) / 0.2))


def s_choix(c, lt, gt):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, 540, H))
    cuisine(c, gt)
    m = D.person(c, 270, 2150, 1050, 'mere', 'fier', 'tend', t=gt)
    bille(c, 270, 380, 80, OR, gt, mini_famille)
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(540, 0, W, H))
    c.drawRect(skia.Rect.MakeLTRB(540, -200, W + 200, H + 300), P('#2E2A4A'))
    D.person(c, 810, 2150, 1050, 'toi', 'decide', 'bas', t=gt)
    for k in range(3):
        a = gt + k * 2.1
        bille(c, 810 + math.cos(a) * 200, 520 + math.sin(a) * 80, 50, OR, gt, seed=k)
    c.restore()
    c.drawLine(540, 0, 540, H, P(LINE, 'stroke', 12))
    S.choice_buttons(c, gt, wt('RENDS') - 0.05, wt('GARDES') - 0.05, 'LUI RENDRE ?', 'GARDER ?', V.end + 0.2)


def _c(word, after=0, nth=1, d=0.08):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'left', False),
    (_c('PLUS'), s_prix, 'up', True),
    (_c('ON', 4.5), s_casque, 'left', True),
    (_c('TON', 9), s_oncle, 'left', True),
    (_c('TA', 13.5), s_distante, 'up', True),
    (_c('JAMAIS'), s_bonne_nuit, 'left', True),
    (_c('LE', 22.5), s_reçu, 'up', True),
    (_c('SOUVENIRS', 26), s_ticket, 'up', True),
    (_c('ELLE', 31.3), s_sauve, 'left', True),
    (_c('SES', 33), s_vitrine, 'left', True),
    (_c('TU', 37.5), s_tes_souvenirs, 'up', True),
    (_c('TU', 40.3), s_choix, 'left', True),
]


class Final(S.Episode):
    def frame(self, c, t):
        super().frame(c, t)
        S.subscribe_cta(c, t, V.end + 0.4)


def build():
    ep = Final(HERE, V, PLAN, END, name='souvenirs_p1',
               key_y={'SOUVENIRS', 'HEUREUX', 'CHER', 'CASQUE', 'BILLE', 'LUMIÈRE', 'MARIAGE', 'MÈRE', 'VINGT', 'REÇU', 'SAUVÉ', 'VITRINE', 'PRIX', "D'ELLE", 'RENDS', 'GARDES'},
               key_r={'VENDRE', 'VENDU', 'VENDUS', 'DISTANTE', 'VOISINE', 'JAMAIS', 'CÂLIN', 'ENFANT', 'HUIT', 'CŒUR', "T'OUBLIANT", 'DIX'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (cu[11] - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(END)
    pad = (np.sin(2 * np.pi * 196 * t) + 0.6 * np.sin(2 * np.pi * 247 * t) + 0.4 * np.sin(2 * np.pi * 294 * t)) * 0.04 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.1 * t))
    pad[int(cu[6] * SR):] *= 0.5
    caisse = np.concatenate([np.sin(2 * np.pi * 2200 * sfx._t(0.12)) * np.exp(-sfx._t(0.12) * 20), np.sin(2 * np.pi * 3300 * sfx._t(0.3)) * np.exp(-sfx._t(0.3) * 10)]) * 0.5
    ev = [(0.0, pad, 0.6), (0.0, 'sparkle', 0.6), (0.6, 'pop', 0.4), (wt('CHER') - 0.05, caisse, 0.6),
          (wt('BILLE') - 0.1, 'sparkle', 0.5), (wt('SOUVIENT') - 0.1, 'boing', 0.4), (wt('DISTANTE') - 0.1, 'ding', 0.2),
          (wt('CÂLIN') - 0.05, 'pop', 0.3), (wt("T'AIME") - 0.05, 'pop', 0.3), (cu[6] + 0.3, 'scrub', 0.4),
          (wt('ENFANT') - 0.1, 'impact', 0.6), (wt('CŒUR') - 0.1, 'heartbeat', 0.8), (wt("T'OUBLIANT") - 0.1, 'sparkle', 0.4),
          (wt('PRIX') - 0.05, caisse, 0.6), (wt("D'ELLE") - 0.1, 'heartbeat', 0.6),
          (wt('RENDS'), 'pop', 0.6), (wt('GARDES'), 'pop', 0.6), (V.end + 0.2, 'ding', 0.4), (V.end + 0.4, 'pop', 0.6), (V.end + 0.5, 'ting', 0.5)]
    return ev


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        n = len(PLAN)
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < n else END - 0.6 for i in range(n)]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        ep.apercu(ts)
        from PIL import Image
        cols, rows = 6, (len(ts) + 5) // 6
        s = Image.new('RGB', (cols * 240, rows * 427), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((240, 427)), ((i % cols) * 240, (i // cols) * 427))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
