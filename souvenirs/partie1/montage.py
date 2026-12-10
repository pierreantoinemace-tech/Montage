"""LES SOUVENIRS — Épisode 1 (v2) : personnages uniques, vrais décors, plus de plans.
python3 montage.py apercu [t...] | rendu
"""
import math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
ROOT = os.path.dirname(SERIE)
sys.path.insert(0, SERIE)
sys.path.insert(0, os.path.join(ROOT, 'survie'))
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST
import persos as PS
import lieux as LX
from lieux import OR, halo, bille, bocal, flou

JAUNE = ST['key']
SAFE_CX, SAFE_W = 500, 800   # zone sûre TikTok : haut 160 px, bas 480 px (y > 1440), colonne d'icônes à droite (x > 940)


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
            w['t'] = 'TON'; out[i + 1]['t'] = 'ONCLE'; out[i + 2]['t'] = 'A'
        if w['t'] == 'SOUVENIR' and 25 < w['s'] < 27:
            w['t'] = 'SOUVENIRS'
        if w['t'] == 'VENDU' and w['s'] > 20:
            w['t'] = 'VENDUS'
    words[:] = out


V = S.Voix(HERE, fix={'RAYONS': 'RAYON', 'POLIE': 'POLI', 'CES': 'SES', "D'ELLES": "D'ELLE"}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 3.0, 2)


def titre(c, s, y, size, colr='#FFFFFF', t0=None, gt=0.0, rot=0):
    sc = back_out((gt - t0 + 0.1) / 0.2) if t0 is not None else 1.0
    if sc <= 0:
        return
    k = min(1.0, SAFE_W / max(1, D.measure(s, size)))
    flou(c, 10, lambda: text(c, s, SAFE_CX, y + 10, size * k, '#000000', '#000000', 14, rot=rot, scale=sc))
    text(c, s, SAFE_CX, y, size * k, colr, LINE, 14, rot=rot, scale=sc)


def cam(c, cx, cy, z, dx=0.0, dy=0.0):
    c.translate(cx + dx, cy + dy); c.scale(z, z); c.translate(-cx, -cy)


# ------------------------------------------------------------------ mini-souvenirs dans les billes
def m_plage(c, x, y, r, gt):
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y), P('#8FD3F4'))
    c.drawRect(skia.Rect.MakeLTRB(x - r, y, x + r, y + r * 0.4), P('#3D8FD1'))
    c.drawRect(skia.Rect.MakeLTRB(x - r, y + r * 0.4, x + r, y + r), P('#F2D9A0'))
    c.drawCircle(x + r * 0.4, y - r * 0.5, r * 0.2, P('#FFD23F'))


def m_maman(c, x, y, r, gt):
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), P('#FFE6A6'))
    c.drawRect(skia.Rect.MakeLTRB(x - r, y + r * 0.45, x + r, y + r), P('#8BC37A'))
    PS.perso(c, x - r * 0.25, y + r * 0.7, r * 1.4, 'maman', 'fier', t=gt, ombre=False)
    PS.perso(c, x + r * 0.4, y + r * 0.7, r * 0.85, 'enfant', 'fier', t=gt + 1, ombre=False)


def m_mariage(c, x, y, r, gt):
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), P('#F7E1EA'))
    PS.perso(c, x - r * 0.3, y + r * 0.8, r * 1.5, 'oncle', 'fier', t=gt, ombre=False)


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    c.save(); cam(c, 540, 1000, 1.0 + 0.04 * lt, -lt * 20)
    LX.boutique(c, gt)
    PS.perso(c, 760, 1680, 900, 'vendeuse', 'fier', mains=[(700, 1320), (840, 1330)], t=gt)
    LX.comptoir(c, 560, 1120, 1500, gt)
    info = PS.perso(c, 300, 2050, 1150, 'client', 'neutre', t=gt, casque=True)
    x, hcy, r = info['head']
    u = clamp((lt % 1.7) / 1.4)  # une bille sort du casque et file vers l'étagère
    bx, by = lerp(x + r * 1.65, 880, ease(u)), lerp(hcy - r * 1.8, 1050, ease(u)) - math.sin(u * math.pi) * 260
    bille(c, bx, by, 34, OR, gt, m_plage)
    c.restore()
    LX.finition(c)
    titre(c, 'DANS CE MONDE,', 230, 86)
    titre(c, 'ON VEND', 360, 130, JAUNE)
    titre(c, 'SES SOUVENIRS', 500, 120, JAUNE)


def s_prix(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#3E2E52'))
    c.save(); cam(c, 540, 900, 1.9, 300 - lt * 260, 0)
    for k, y in enumerate((620, 1000)):
        LX.etagere(c, y, -200, 1300, gt, 6, 1.0, seed=k * 6)
    c.restore()
    flou(c, 14, lambda: bocal(c, 120, 1900, 2.2, '#C9A2FF', gt, seed=3))  # premier plan flou
    LX.finition(c)
    th = wt('HEUREUX')
    if gt > th - 0.1:
        titre(c, '+ HEUREUX', 760, 110, '#FFFFFF', th, gt)
    tc = wt('CHER')
    if gt > tc - 0.1:
        titre(c, '= + CHER', 900, 120, JAUNE, tc, gt)


def s_casque(c, lt, gt):
    c.save(); cam(c, 540, 900, 1.25 + 0.06 * lt)
    LX.boutique(c, gt)
    put = ease(lt / 0.8)
    info = PS.perso(c, 380, 2100, 1250, 'client', 'gene', t=gt, casque=put > 0.95)
    x, hcy, r = info['head']
    if put <= 0.95:  # la vendeuse pose le casque
        PS.casque_souvenir(c, x, lerp(hcy - r * 1.6, hcy, put), r, gt)
    PS.perso(c, 800, 2150, 1250, 'vendeuse', 'fier', mains=[(x + r * 0.9, hcy - r * 0.6 - (1 - put) * r * 1.6), (720, 1650)], t=gt, look=-1)
    c.restore()
    LX.finition(c)
    tc = wt('CASQUE')
    if gt > tc - 0.1:
        titre(c, 'UN CASQUE…', 300, 120, '#FFFFFF', tc, gt)


def s_bille(c, lt, gt):
    c.save(); cam(c, 540, 1000, 1.1)
    LX.boutique(c, gt)
    info = PS.perso(c, 330, 2150, 1150, 'client', 'neutre', t=gt, casque=True, look=1)
    x, hcy, r = info['head']
    tb = wt('BILLE')
    sh = ease((gt - tb + 0.3) / 0.7)
    fly = ease((gt - wt('RANGÉE') + 0.2) / 0.8)
    bx = lerp(lerp(x + 330, 640, sh), 880, fly)
    by = lerp(lerp(hcy - 300, 1000, sh), 820, fly)
    rad = lerp(200, 40, sh)
    if sh < 1:
        for k in range(2):
            c.drawCircle(x + r * 0.9 + k * 70, hcy - r * 1.4 - k * 70, 14 + k * 10, P('#FFFFFF')); c.drawCircle(x + r * 0.9 + k * 70, hcy - r * 1.4 - k * 70, 14 + k * 10, P(LINE, 'stroke', 4))
        c.save(); c.translate(bx, by); s = back_out(clamp(lt / 0.3)); c.scale(s, s)
        clip = skia.Path(); clip.addCircle(0, 0, rad)
        c.drawCircle(0, 0, rad + 8, P(LINE)); c.save(); c.clipPath(clip, doAntiAlias=True); m_plage(c, 0, 0, rad, gt); c.restore()
        c.restore()
    else:
        bille(c, bx, by, 40, '#7FD3FF', gt, m_plage)
    PS.perso(c, 860, 2100, 1100, 'vendeuse', 'fier', mains=[(bx - 30, by + 30) if sh >= 1 else (760, 1600), (960, 1600)], t=gt, look=-1)
    c.restore()
    LX.finition(c)
    if gt > tb - 0.1:
        titre(c, 'UNE BILLE DE LUMIÈRE', 300, 90, JAUNE, tb, gt)


def s_oncle(c, lt, gt):
    c.save(); cam(c, 540, 1000, 1.05 + 0.05 * lt)
    LX.appart(c, gt)
    ts = wt('SOUVIENT')
    rit = gt < ts - 0.1
    PS.perso(c, 520, 2050, 1350, 'oncle', 'fier' if rit else 'gene', mains=[(700, 1180), (820, 1200)], t=gt, mouth=0.6 if rit and int(gt * 6) % 2 else None)
    c.save(); c.translate(760, 1050); c.rotate(-8)  # le cadre de mariage qu'il tient
    shape(c, rrect(-150, -190, 300, 330, 10), '#C9A06A', 8)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-125, -165, 125, 115)); m_mariage(c, 0, -20, 150, gt); c.restore()
    c.restore()
    c.restore()
    LX.finition(c)
    tm = wt('MARIAGE')
    if gt > tm - 0.1:
        c.save(); c.translate(540, 330); c.rotate(-8); s = back_out((gt - tm + 0.1) / 0.2); c.scale(s, s)
        c.drawPath(rrect(-260, -80, 520, 130, 16), P('#FFFFFF', a=230))
        c.drawPath(rrect(-260, -80, 520, 130, 16), P('#B3261E', 'stroke', 12))
        text(c, 'VENDU', 0, 25, 110, '#B3261E')
        c.restore()
    if not rit:
        titre(c, '?', 700, 220, ST['accent'], ts - 0.1, gt)


def s_distante(c, lt, gt):
    c.save(); cam(c, 540, 1100, 1.05 + 0.04 * lt)
    LX.appart(c, gt, nuit=True)
    PS.perso(c, 780, 1700, 1000, 'maman', 'neutre', mains=[(690, 1250), (880, 1250)], t=gt, look=0)
    c.save(); c.translate(785, 1220); c.rotate(-3)  # le journal qu'elle lit, sans te regarder
    shape(c, rrect(-200, -150, 400, 270, 6), '#F4F1E8', 5)
    for k in range(7):
        c.drawLine(-170, -110 + k * 35, 170 - (k % 3) * 40, -110 + k * 35, P('#888888', 'stroke', 5))
    text(c, 'LE JOURNAL', 0, -125, 34, LINE)
    c.restore()
    PS.perso(c, 270, 1760, 930, 'toi', 'triste', t=gt, look=1)
    LX.table(c, 1520, assiettes=(270, 780))
    c.restore()
    LX.finition(c)
    tv = wt('VOISINE')
    if gt > tv - 0.1:
        D.bubble(c, 520, 420, 470, 150, (760, 700), (gt - tv + 0.1) / 0.2)
        text(c, '« BONSOIR. »', 755, 520, 64, LINE)
    td = wt('DISTANTE')
    if gt > td - 0.1:
        titre(c, 'DISTANTE', 280, 140, '#FFFFFF', td, gt)


def s_enfance(c, lt, gt):
    c.save(); cam(c, 540, 1100, 1.0 + 0.05 * lt)
    LX.chambre_enfant(c, gt)
    PS.perso(c, 800, 1350, 520, 'enfant', 'triste', mains=[(640, 930), (960, 930)], t=gt, look=-1)  # bras ouverts dans son lit
    shape(c, rrect(560, 1250, 520, 170, 40), '#7FD3FF', 6)  # couette
    shape(c, rrect(-60, 330, 300, 1130, 8), '#FFE6A6', 8)  # porte ouverte sur le couloir éclairé
    halo(c, 100, 900, 600, '#FFE6A6', 110, add=True)
    PS.perso(c, 160, 1500, 1000, 'maman', 'neutre', mains=[(60, 1050), (230, 1080)], t=gt, look=1)
    tb = wt('BONNE')
    off = clamp((gt - wt('SOIR', 21)) / 0.3)
    if off > 0:
        c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#05081A', a=int(180 * off)))
    c.restore()
    p = skia.Paint(Color=skia.Color(255, 200, 140, 50)); p.setBlendMode(skia.BlendMode.kMultiply)  # souvenir : teinte sépia
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    LX.finition(c, vignette=200)
    for word, key, y in (('CÂLIN', 'CÂLIN', 260), ("JE T'AIME", "T'AIME", 400)):
        tw = wt(key)
        if gt > tw - 0.1:
            text(c, word, 540, y, 100, '#FFFFFF', LINE, 12)
            u = ease((gt - tw) / 0.25)
            c.drawLine(540 - 230, y - 70, lerp(540 - 230, 540 + 230, u), lerp(y - 70, y + 10, u), P(ST['accent'], 'stroke', 16))
    if gt > tb - 0.1:
        D.bubble(c, 60, 560, 520, 150, (180, 820), (gt - tb + 0.1) / 0.2)
        text(c, '« BONNE NUIT. »', 320, 660, 62, LINE)


def s_anniv(c, lt, gt):
    c.save(); cam(c, 540, 1200, 1.15)
    LX.appart(c, gt, nuit=True)
    c.drawRect(skia.Rect.MakeWH(W, H), P('#05081A', a=120))
    PS.perso(c, 360, 1800, 1000, 'toi', 'triste', mains=[(460, 1400), (520, 1420)], t=gt, look=1)
    LX.table(c, 1520, x0=200, x1=1080)
    shape(c, rrect(560, 1380, 300, 140, 30), '#FFFFFF', 6)  # gâteau
    shape(c, rrect(560, 1380, 300, 50, 25), '#FF8FB1', 4)
    for k in range(5):
        c.drawRect(skia.Rect.MakeXYWH(590 + k * 55, 1300, 14, 80), P('#7FD3FF'))
        c.drawPath(oval(597 + k * 55, 1290 + math.sin(gt * 9 + k) * 3, 9, 16), P('#FFD23F'))
    halo(c, 710, 1300, 380, '#FFB45C', 160, add=True)
    shape(c, rrect(900, 1180, 160, 340, 20), '#7A4E2E', 6)  # chaise vide
    c.restore()
    LX.finition(c, vignette=210)
    tv = wt('VINGT')
    if gt > tv - 0.1:
        titre(c, 'TES 20 ANS', 300, 130, JAUNE, tv, gt)


def s_tiroir(c, lt, gt):
    c.save(); cam(c, 540, 1300, 1.2 + 0.12 * ease(lt / 2.2))
    LX.mur(c, 1450, '#C9B8D9', 'fleurs')
    LX.parquet(c, 1450, '#8A6A4A')
    shape(c, rrect(650, 420, 340, 460, 12), '#C9A06A', 10)  # miroir
    c.drawRect(skia.Rect.MakeXYWH(670, 440, 300, 420), P('#DDEFF5'))
    op = ease((lt - 0.2) / 0.8)
    LX.commode(c, 240, 1050, op)
    if op > 0.6:  # le reçu dans le tiroir
        c.save(); c.translate(540, 1150 + op * 140 - (lt - 1.2 if lt > 1.2 else 0) * 260); c.rotate(-8)
        shape(c, rrect(-70, -90, 140, 180, 6), '#FFFFFF', 4)
        for k in range(5):
            c.drawLine(-45, -55 + k * 30, 45, -55 + k * 30, P('#888888', 'stroke', 4))
        c.restore()
    PS.perso(c, 200, 2200, 1200, 'toi', 'choc' if lt > 1.2 else 'neutre', mains=[(470, 1250), (560, 1250 - (60 if lt > 1.2 else 0))], t=gt, look=1)
    c.restore()
    LX.finition(c)
    tr = wt('REÇU')
    if gt > tr - 0.1:
        titre(c, 'UN REÇU', 300, 140, '#FFFFFF', tr, gt)


def s_recu(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#3A2E4A'))
    halo(c, 540, 900, 900, '#FFE6A6', 120)
    c.save(); c.translate(540, 950); c.rotate(-3); z = 1 + 0.06 * lt; c.scale(z, z)
    flou(c, 18, lambda: c.drawPath(rrect(-370, -620, 760, 1280, 12), P('#000000', a=120)))
    shape(c, rrect(-380, -640, 760, 1280, 12), '#FFFDF6', 8)
    text(c, 'MÉMORIA', 0, -540, 76, '#6A3E8C')
    text(c, 'ACHAT & VENTE DE SOUVENIRS', 0, -480, 30, '#888888')
    c.drawLine(-330, -440, 330, -440, P('#2E2A4A', 'stroke', 4))
    lines = [('SOUVENIRS VENDUS :', '#2E2A4A', 'SOUVENIRS', 60), ('1 ENFANT', ST['accent'], 'ENFANT', 80), ('8 ANS DE VIE', ST['accent'], 'HUIT', 80)]
    for k, (s_, colr, key, sz) in enumerate(lines):
        if gt > wt(key, 25) - 0.1:
            text(c, s_, 0, -330 + k * 130, sz, colr)
    c.drawLine(-330, 120, 330, 120, P('#2E2A4A', 'stroke', 2))
    if gt > wt('DATÉ') - 0.1:
        text(c, 'LE 14/03/2014', 0, 230, 56, '#2E2A4A')
        text(c, 'MOTIF : OPÉRATION', 0, 320, 46, '#2E2A4A')
        text(c, 'DU CŒUR (ENFANT)', 0, 390, 46, '#2E2A4A')
    tc = wt('CŒUR')
    if gt > tc - 0.1:
        c.save(); c.translate(150, 520); c.rotate(-12); s = back_out((gt - tc + 0.1) / 0.2); c.scale(s, s)
        c.drawPath(rrect(-170, -60, 340, 110, 12), P(ST['accent'], 'stroke', 8))
        text(c, 'PAYÉ', 0, 25, 80, ST['accent'])
        c.restore()
    c.restore()
    LX.finition(c)


def s_hopital(c, lt, gt):
    c.save(); cam(c, 540, 1100, 1.05 + 0.05 * lt)
    LX.hopital(c, gt)
    shape(c, rrect(520, 1180, 540, 230, 20), '#FFFFFF', 7)
    PS.perso(c, 790, 1420, 520, 'enfant', 'neutre', t=gt, blink=True)
    shape(c, rrect(520, 1270, 540, 160, 30), '#9FD0E8', 6)
    info = PS.perso(c, 300, 1900, 1150, 'maman', 'triste', mains=[(470, 1470), (560, 1330)], t=gt, look=1, casque=True)
    x, hcy, r = info['head']
    u = ease((lt - 0.2) / 1.2)  # ses souvenirs de toi quittent sa tête
    bx, by = lerp(x + r * 1.65, 880, u), lerp(hcy - r * 1.8, 330, u)
    bille(c, bx, by, lerp(30, 110, u), OR, gt, m_maman)
    c.restore()
    LX.finition(c, chaleur=0.2)
    ts = wt('SAUVÉ')
    if gt > ts - 0.1:
        titre(c, "ELLE T'A SAUVÉ…", 1150, 90, '#FFFFFF', ts, gt)
    to = wt("T'OUBLIANT")
    if gt > to - 0.1:
        titre(c, "EN T'OUBLIANT.", 1280, 100, JAUNE, to, gt)


def s_rue(c, lt, gt):
    LX.rue_nuit(c, gt, cam=lt * 40)
    run = ease_out(lt / 1.6)
    x = lerp(-100, 560, run)
    sw = math.sin(gt * 9) * 80
    PS.perso(c, x, 1920 - abs(math.sin(gt * 9)) * 30, 900, 'toi', 'decide', mains=[(x - 190, 1380 + sw * 0.8), (x + 190, 1380 - sw * 0.8)], t=gt * 3, back=True)
    LX.finition(c, chaleur=0.1, vignette=200)


def s_vitrine(c, lt, gt):
    c.save(); cam(c, 540, 1000, 1.6 + 0.08 * lt, 0, 100)
    LX.rue_nuit(c, gt)
    c.restore()
    halo(c, 500, 780, 600, OR, 150, add=True)
    bocal(c, 500, 900, 2.6, OR, gt, scene=m_maman, seed=7)
    shape(c, rrect(290, 980, 420, 170, 14), '#F7EEDC', 6)
    text(c, 'MAMAN — 8 ANS', 500, 1040, 48, LINE)
    tp = wt('PRIX')
    if gt > tp - 0.1:
        text(c, '480 000 €', 500, 1120, 72, '#B3261E', scale=back_out((gt - tp + 0.1) / 0.2))
    c.drawRect(skia.Rect.MakeWH(W, H), P('#BFE3F2', a=30))  # la vitre
    for k in range(3):
        c.drawPath(poly([(100 + k * 300, H), (220 + k * 300, H), (520 + k * 300, 0), (400 + k * 300, 0)]), P('#FFFFFF', a=18))
    c.saveLayerAlpha(None, 70)  # ton reflet dans la vitre
    PS.perso(c, 540, 2750, 1300, 'toi', 'triste', t=gt, ombre=False)
    c.restore()
    LX.finition(c, chaleur=0.4, vignette=200)
    tg = wt('GAGNERAS')
    if gt > tg - 0.1:
        titre(c, '= 10 ANS DE SALAIRE', 300, 86, '#FFFFFF', tg, gt)


def s_tes_souvenirs(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#2A1E3E'))
    halo(c, 540, 900, 900, OR, 90, add=True)
    c.save(); cam(c, 540, 1000, 1.0 + 0.08 * lt)
    info = PS.perso(c, 540, 2500, 1650, 'toi', 'triste', t=gt, ombre=False)
    x, hcy, r = info['head']
    for k in range(5):
        a = gt * 0.7 + k * 2 * math.pi / 5
        bx, by = x + math.cos(a) * r * 1.9, hcy - r * 0.1 + math.sin(a) * r * 0.85
        bille(c, bx, by, 72, OR, gt, m_maman if k % 2 == 0 else None, seed=k)
    c.restore()
    LX.finition(c)
    to = wt("D'ELLE")
    if gt > to - 0.1:
        titre(c, "TES SOUVENIRS D'ELLE", 260, 90, JAUNE, to, gt)


def s_choix(c, lt, gt):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, 540, H))
    c.translate(-250, 0)
    LX.appart(c, gt, nuit=True)
    PS.perso(c, 520, 2150, 1150, 'maman', 'fier', mains=[(430, 1400), (620, 1400)], t=gt)
    bille(c, 520, 420, 90, OR, gt, m_maman)
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(540, 0, W, H))
    c.translate(270, 0)
    c.drawRect(skia.Rect.MakeLTRB(0, -200, W, H + 300), P('#2A1E3E'))
    PS.perso(c, 540, 2150, 1150, 'toi', 'decide', t=gt)
    for k in range(3):
        a = gt + k * 2.1
        bille(c, 540 + math.cos(a) * 200, 520 + math.sin(a) * 80, 50, OR, gt, seed=k)
    c.restore()
    c.drawLine(540, 0, 540, H, P(LINE, 'stroke', 12))
    LX.finition(c)
    boutons_choix(c, gt, wt('RENDS') - 0.05, wt('GARDES') - 0.05, 'LUI RENDRE ?', 'GARDER ?', V.end + 0.2)


def _c(word, after=0, nth=1, d=0.08):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'left', False),
    (_c('PLUS'), s_prix, 'left', True),
    (_c('ON', 4.5), s_casque, 'up', True),
    (_c('BILLE', d=0.6), s_bille, 'left', True),
    (_c('TON', 9), s_oncle, 'left', True),
    (_c('TA', 13.5), s_distante, 'up', True),
    (_c('JAMAIS'), s_enfance, 'left', True),
    (_c('LE', 22.5), s_anniv, 'up', True),
    (_c('DANS', 23.8), s_tiroir, 'left', True),
    (_c('SOUVENIRS', 26), s_recu, 'up', True),
    (_c('ELLE', 31.3), s_hopital, 'left', True),
    (_c('SES', 33), s_rue, 'left', True),
    (_c('LE', 35), s_vitrine, 'up', True),
    (_c('TU', 37.5), s_tes_souvenirs, 'up', True),
    (_c('TU', 40.3), s_choix, 'left', True),
]


def boutons_choix(c, gt, t_a, t_b, a_txt, b_txt, t_end):
    pulse = lambda ph: 1 + 0.03 * math.sin(gt * 6 + ph)
    for (t0, y, colr, txt, ph) in ((t_a, 720, '#3FB950', a_txt, 0), (t_b, 1010, ST['accent'], b_txt, 2)):
        if gt > t0:
            sc = back_out((gt - t0) / 0.22) * pulse(ph)
            c.save(); c.translate(SAFE_CX, y); c.scale(sc, sc)
            shape(c, rrect(-360, -125, 720, 230, 56), colr, 10)
            f = 130 if D.measure(txt, 130) < 640 else 130 * 640 / D.measure(txt, 130)
            text(c, txt, 0, f * 0.4, f, '#FFFFFF', LINE, 14)
            c.restore()
    if gt > t_end:
        text(c, 'RÉPONDS EN COMMENTAIRE', SAFE_CX, 1215, 60, JAUNE, LINE, 10, scale=back_out((gt - t_end) / 0.25))


class Final(S.Episode):
    def captions(self, c, t):
        for a, b in self.no_cap:
            if a <= t < b:
                return
        for s0, e, ch in self.chunks:
            if s0 <= t < e:
                f = 96
                words = [w['t'] for w in ch]
                ws = [D.measure(x, f) for x in words]
                total = sum(ws) + 26 * (len(ws) - 1)
                sc = min(1.0, SAFE_W / total)
                pop = lerp(0.82, 1.0, back_out((t - s0) / 0.12))
                c.save(); c.translate(SAFE_CX, self.cap_y); c.scale(sc * pop, sc * pop)
                x = -total / 2
                for wd, ww, w in zip(words, ws, ch):
                    colr = ST['key'] if wd in self.key_y else ('#FF5A3C' if wd in self.key_r else '#FFFFFF')
                    text(c, wd, x, 0, f, colr, LINE, 20, align='left', alpha=255 if t >= w['s'] - 0.03 else 150)
                    x += ww + 26
                c.restore()
                return

    def frame(self, c, t):
        super().frame(c, t)
        if t > V.end + 0.4:  # bouton d'abonnement dans la zone sûre
            c.save(); c.translate(SAFE_CX - 540, 0)
            S.subscribe_cta(c, t, V.end + 0.4, y=1310)
            c.restore()


def build():
    ep = Final(HERE, V, PLAN, END, name='souvenirs_p1', cap_y=1280,
               key_y={'SOUVENIRS', 'HEUREUX', 'CHER', 'CASQUE', 'BILLE', 'LUMIÈRE', 'MARIAGE', 'MÈRE', 'VINGT', 'REÇU', 'SAUVÉ', 'VITRINE', 'PRIX', "D'ELLE", 'RENDS', 'GARDES'},
               key_r={'VENDRE', 'VENDU', 'VENDUS', 'DISTANTE', 'VOISINE', 'JAMAIS', 'CÂLIN', 'ENFANT', 'HUIT', 'CŒUR', "T'OUBLIANT", 'DIX'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (wt('SAUVÉ') - 0.1, cu[11]), (cu[14] - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(END)
    pad = (np.sin(2 * np.pi * 196 * t) + 0.6 * np.sin(2 * np.pi * 247 * t) + 0.4 * np.sin(2 * np.pi * 294 * t)) * 0.04 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.1 * t))
    pad[int(cu[7] * SR):] *= 0.5
    caisse = np.concatenate([np.sin(2 * np.pi * 2200 * sfx._t(0.12)) * np.exp(-sfx._t(0.12) * 20), np.sin(2 * np.pi * 3300 * sfx._t(0.3)) * np.exp(-sfx._t(0.3) * 10)]) * 0.5
    pluie = sfx._bp(sfx.rng.standard_normal(int(2.2 * SR)), 2000, 8000) * 0.3
    ev = [(0.0, pad, 0.6), (0.0, 'sparkle', 0.6), (0.6, 'pop', 0.4), (wt('CHER') - 0.05, caisse, 0.6),
          (cu[2] + 0.5, sfx.click(0.05), 0.8), (wt('BILLE') - 0.1, 'sparkle', 0.5), (wt('RANGÉE'), 'ting', 0.4),
          (wt('SOUVIENT') - 0.1, 'boing', 0.4), (wt('DISTANTE') - 0.1, 'ding', 0.2),
          (wt('CÂLIN') - 0.05, 'pop', 0.3), (wt("T'AIME") - 0.05, 'pop', 0.3), (wt('SOIR', 21), sfx.click(0.05), 0.7),
          (cu[8] + 0.3, 'scrub', 0.4), (wt('ENFANT', 25) - 0.1, 'impact', 0.6), (wt('CŒUR') - 0.1, 'heartbeat', 0.8),
          (wt("T'OUBLIANT") - 0.1, 'sparkle', 0.4), (cu[11], pluie, 0.6), (wt('PRIX') - 0.05, caisse, 0.6),
          (wt("D'ELLE") - 0.1, 'heartbeat', 0.6), (wt('RENDS'), 'pop', 0.6), (wt('GARDES'), 'pop', 0.6),
          (V.end + 0.2, 'ding', 0.4), (V.end + 0.4, 'pop', 0.6), (V.end + 0.5, 'ting', 0.5)]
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
        cols, rows = 8, (len(ts) + 7) // 8
        s = Image.new('RGB', (cols * 240, rows * 427), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((240, 427)), ((i % cols) * 240, (i // cols) * 427))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
