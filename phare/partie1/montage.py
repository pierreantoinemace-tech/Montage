"""LE PHARE — Épisode 1 : la lumière vient de lâcher.
python3 montage.py apercu [t...] | rendu | couvertures
"""
import math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
sys.path.insert(0, SERIE)
sys.path.insert(0, os.path.join(os.path.dirname(SERIE), 'survie'))
import skia
import serie as S
import dessin as D
import sil as L
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE
from sil import NOIR, OR, halo, blurred, silhouette, phare, ciel, mer, vgrad, mixc


def _fix(words):
    out = []
    for w in words:
        if w['t'] == '':
            if out:
                out[-1]['brk'] = True
            continue
        if w['t'] == 'FLASH' and w['s'] < 18.0:
            w['t'] = 'FLASHS'
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix={'42': '40', "L'IVIDE": 'LIVIDE', 'FIÈVRES': 'FIÈVRE', 'CLOUÉS': 'CLOUÉ', "S'ÉTAIT": "S'EST", 'TEINTE': 'ÉTEINTE'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 3.0, 2)
JAUNE = '#FFD23F'


def titre(c, s, y, size, colr='#FFFFFF', t0=None, gt=0.0, glow=None):
    sc = back_out((gt - t0 + 0.1) / 0.2) if t0 is not None else 1.0
    if glow:
        blurred(c, 14, lambda: text(c, s, 540, y, size, glow, glow, 16, scale=sc))
    text(c, s, 540, y, size, colr, LINE, 12, scale=sc)


# ------------------------------------------------------------------ décors intérieurs
def chambre(c, gt, flamme=1.0):
    vgrad(c, skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), ['#1A0E08', '#2A1608', '#120A06'])
    fl = 0.85 + 0.15 * math.sin(gt * 13) * math.sin(gt * 7.3)
    halo(c, 760, 1180, 900 * fl * flamme, '#FF9A3C', 170 * flamme)
    # fenêtre ronde (hublot) sur la nuit
    c.drawCircle(300, 560, 190, P('#151A3A'))
    halo(c, 300, 560, 180, '#5B6BB0', 60)
    c.drawCircle(300, 560, 190, P(NOIR, 'stroke', 30))
    c.drawLine(110, 560, 490, 560, P(NOIR, 'stroke', 14)); c.drawLine(300, 370, 300, 750, P(NOIR, 'stroke', 14))
    # bougie
    c.drawRect(skia.Rect.MakeLTRB(740, 1130, 780, 1260), P(NOIR))
    c.drawPath(oval(760, 1105 + math.sin(gt * 9) * 3, 14 * flamme, 30 * flamme), P('#FFE6A6'))
    c.drawRect(skia.Rect.MakeLTRB(620, 1260, 1000, 1290), P(NOIR))  # table de chevet
    c.drawRect(skia.Rect.MakeLTRB(650, 1290, 680, 1700), P(NOIR)); c.drawRect(skia.Rect.MakeLTRB(940, 1290, 970, 1700), P(NOIR))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1700, W + 200, H + 300), P(NOIR))


def lit(c, x=120, y=1450):
    c.drawPath(rrect(x - 260, y, 700, 120, 30), P(NOIR))
    c.drawRect(skia.Rect.MakeLTRB(x - 280, y - 260, x - 240, y + 250), P(NOIR))
    c.drawRect(skia.Rect.MakeLTRB(x + 420, y - 80, x + 450, y + 250), P(NOIR))


def escalier(c, gt, rot=0.0):
    vgrad(c, skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), ['#5A4A78', '#2E2346', '#0A0716'])
    halo(c, 540, -100, 1100, '#FFF3C4', 120)
    for k in range(-6, 14):  # marches en colimaçon vues de côté
        a = k * 0.55 + rot
        y = 1900 - k * 150 + (rot * 270)
        x = 540 + math.sin(a) * 330
        d = math.cos(a)
        w = 230 + 90 * abs(d)
        c.drawPath(poly([(540, y), (x + w / 2 * (1 if d > 0 else -1), y - 20), (x + w / 2 * (1 if d > 0 else -1), y + 18), (540, y + 30)]),
                   P(NOIR if d > -0.2 else '#1A1228'))
    c.drawRect(skia.Rect.MakeLTRB(510, -200, 570, H + 300), P(NOIR))  # axe central
    for x in (40, 1040):
        c.drawRect(skia.Rect.MakeLTRB(x - 60, -200, x + 60, H + 300), P(NOIR))


def lanterne(c, gt, lamp):
    vgrad(c, skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), ['#05040C', '#0D0A1C'])
    halo(c, 540, 820, 900 * (0.3 + lamp), '#FFF3C4', 230 * lamp)
    for k in range(9):  # lentille de Fresnel
        r = 120 + k * 40
        c.drawPath(rrect(540 - r, 820 - r * 1.25, r * 2, r * 2.5, r), P('#FFF3C4' if lamp > 0.3 else '#2A2440', 'stroke', 6, a=int(80 + 140 * lamp)))
    c.drawCircle(540, 820, 90, P(mixc('#2A2440', '#FFFFFF', lamp)))
    for x in (60, 1020):
        c.drawRect(skia.Rect.MakeLTRB(x - 50, -200, x + 50, H + 300), P(NOIR))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1350, W + 200, H + 300), P(NOIR))
    for k in range(-1, 8):
        c.drawLine(k * 160, 1350, k * 160 + 40, 1500, P('#000000', 'stroke', 6))


def lampe_flash(gt):
    """Ampoule mourante : flashs irréguliers."""
    rnd = random.Random(int(gt * 7))  # clignotement plus lent et plus doux
    return 0.8 if rnd.random() > 0.5 else rnd.uniform(0.3, 0.5)


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    ciel(c, 'couchant', 1300, sx=760)
    mer(c, gt, 1300, sx=760)
    z = 1 + 0.05 * lt
    c.save(); c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    phare(c, 250, 1480, 780, gt, beam=gt * 1.6 + 0.6)
    c.restore()
    titre(c, 'LA LUMIÈRE NE DOIT', 230, 84)
    titre(c, 'JAMAIS', 380, 150, JAUNE)
    titre(c, "S'ÉTEINDRE", 530, 150, JAUNE)


def s_lache(c, lt, gt):
    tl = wt('LÂCHER')
    off = clamp((gt - tl + 0.05) / 0.12)
    lamp = (lampe_flash(gt) if gt < tl - 0.05 else 0.0) * (1 - off)
    ciel(c, 'crepuscule', 1500, soleil=False)
    mer(c, gt, 1500, 'crepuscule')
    phare(c, 540, 2450, 2300, gt, beam=None, lamp=lamp)
    if gt > tl - 0.05:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(110 * off)))
        titre(c, 'NOIR.', 330, 190, '#FFFFFF', tl, gt)


def s_bateaux(c, lt, gt):
    ciel(c, 'couchant', 1250, sx=540)
    mer(c, gt, 1250)
    c.drawPath(poly([(-200, 1500), (700, 1450), (900, 1520), (1300, 1500), (1300, H + 300), (-200, H + 300)]), P(NOIR))  # falaise
    silhouette(c, 640, 1500, 680, 'pere', 'pointe', t=gt, face=1, rim=OR)
    silhouette(c, 860, 1505, 430, 'toi', 'debout', t=gt, face=-1, rim=OR)
    p = skia.Paint(Color=skia.Color(255, 220, 160, 40)); c.drawRect(skia.Rect.MakeWH(W, H), p)  # souvenir doré
    tb = wt('BATEAUX')
    if gt > tb - 0.1:
        titre(c, '« POUR LES BATEAUX »', 330, 100, '#FFFFFF', tb, gt)


def s_1994(c, lt, gt):
    ciel(c, 'couchant', 1250, sx=540)
    mer(c, gt, 1250)
    for k in range(5):  # mouettes
        x = (k * 230 + gt * 60) % 1300 - 100
        y = 700 + k * 50
        p = skia.Path(); p.moveTo(x - 30, y); p.quadTo(x - 15, y - 15, x, y); p.quadTo(x + 15, y - 15, x + 30, y)
        c.drawPath(p, P(NOIR, 'stroke', 5))
    titre(c, '0 BATEAU', 330, 170, '#FFFFFF')
    td = wt('DEPUIS')
    if gt > td - 0.1:
        titre(c, 'DEPUIS 1994', 500, 120, '#FFB45C', td, gt)


def s_fievre(c, lt, gt):
    chambre(c, gt)
    lit(c, 300, 1450)
    silhouette(c, 520, 1460, 1000, 'pere', 'couche', t=gt)
    c.drawPath(rrect(-20, 1330, 620, 130, 50), P(NOIR))  # couverture
    t4 = wt('40')
    if gt > t4 - 0.1:
        titre(c, '40°', 400, 260, '#FF5A3C', t4, gt, glow='#FF2A00')


def tour(c, cam_x, cam_y, gt):
    """Intérieur de la tour (coordonnées monde) : mur, meurtrières au soleil couchant, escalier, rampe."""
    vgrad(c, skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), ['#5A3E6E', '#3A2850', '#1A1228'])
    c.save(); c.translate(-cam_x * 0.5, -cam_y * 0.5)  # le mur défile moins vite (profondeur)
    for k in range(-12, 12):
        wx, wy = k * 380, -k * 240 - 300
        r = skia.Rect.MakeXYWH(wx, wy, 60, 200)
        c.drawRoundRect(r, 30, 30, P('#FFB45C'))
        halo(c, wx + 30, wy + 100, 260, '#FF9A3C', 90)
        c.drawPath(poly([(wx, wy), (wx + 60, wy), (wx + 420, wy + 900), (wx + 200, wy + 900)]), P('#FFB45C', a=22))  # rai de lumière
    c.restore()


def escalier_monde(c, k0, k1, SW, SH):
    for j in range(k0, k1):
        x, y = j * SW, -j * SH
        c.drawPath(poly([(x, y), (x + SW, y), (x + SW, y + 40), (x + SW - 30, y + SH + 200), (x - 60, y + 200)]), P('#2C2140'))
        c.drawRect(skia.Rect.MakeLTRB(x, y - 4, x + SW, y + 6), P('#FFB45C', a=120))  # nez de marche éclairé
        c.drawLine(x + SW * 0.5, y, x + SW * 0.5, y - 330, P(NOIR, 'stroke', 10))  # barreaux
    c.drawLine(k0 * SW + SW * 0.5, -k0 * SH - 330, k1 * SW + SW * 0.5, -k1 * SH - 330, P(NOIR, 'stroke', 18))  # rampe


def grimpe(c, lt, gt, p, face):
    """p = avancement en marches (décimal). Pieds posés sur les marches, corps qui monte marche après marche."""
    SW, SH, h = 170, 105, 760
    k = math.floor(p); u = p - k
    sup = (k * SW + SW * 0.55, -k * SH)
    a0 = ((k - 1) * SW + SW * 0.55, -(k - 1) * SH); a1 = ((k + 1) * SW + SW * 0.55, -(k + 1) * SH)
    uu = ease(u)
    swing = (lerp(a0[0], a1[0], uu), lerp(a0[1], a1[1], uu) - math.sin(math.pi * u) * 70)
    bx = (k + uu) * SW + SW * 0.45
    by = -(k + uu) * SH - 30 + math.sin(math.pi * u) * -12
    cam_x, cam_y = bx - 480, by - 1520
    tour(c, cam_x, cam_y, gt)
    c.save(); c.translate(-cam_x, -cam_y)
    escalier_monde(c, k - 8, k + 9, SW, SH)
    rail = lambda x: -((x - SW * 0.5) / SW) * SH - 330
    hx = bx + face * 70
    silhouette(c, bx, by, h, 'toi', 'debout', t=gt, face=face, rim='#FFB45C',
               feet=[sup, swing] if k % 2 else [swing, sup],
               hands=[(hx, rail(hx) + 8), (bx - face * 40 + math.sin(gt * 6) * 25, by - h * 0.4)])
    c.restore()


def s_monte(c, lt, gt):
    grimpe(c, lt, gt, 2.0 + lt * 1.9, 1)
    titre(c, 'TOUT EN HAUT', 330, 120, '#FFFFFF')


def s_ampoule(c, lt, gt):
    lamp = max(0.25, lampe_flash(gt))
    lanterne(c, gt, lamp)
    silhouette(c, 860, 1900, 900, 'toi', 'debout', t=gt, face=-1, rim='#FFF3C4' if lamp > 0.5 else None)
    tf = wt('FLASHS')
    if gt > tf - 0.1:
        titre(c, 'PAR FLASHS', 330, 140, JAUNE, tf, gt)


def mer_flash(c, gt, t_flash, n, near, seed):
    """Nuit noire ; au flash, la mer apparaît avec les silhouettes debout dans l'eau."""
    f = (0.22 + 0.5 * clamp(1 - (gt - t_flash) / 1.4) ** 1.4) if gt >= t_flash - 0.02 else 0.0
    vgrad(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1150), [mixc('#020208', '#8FA6C8', f), mixc('#04040C', '#DCE6F5', f)])
    vgrad(c, skia.Rect.MakeLTRB(-200, 1150, W + 200, H + 300), [mixc('#020208', '#5E7397', f), mixc('#000000', '#1A2236', f)])
    rnd = random.Random(seed)
    pos = []
    for k in range(n):
        x = 540 + (rnd.uniform(-1, 1) * 480 if n > 1 else 0)
        d = rnd.uniform(0.7, 1.0) * near
        pos.append((x, d))
    sea = mixc('#020208', '#5E7397', f)
    for x, d in sorted(pos, key=lambda p: p[1]):
        h = lerp(120, 1500, d)
        fy = lerp(1180, 2300, d)
        wl = fy - h * 0.36  # ligne de flottaison : on ne voit que le haut du corps
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-200, -400, W + 200, wl))
        silhouette(c, x, fy, h, 'ombre', 'debout', t=0, colr=NOIR, yeux=0.6 if d > 0.5 else 0.0)
        c.restore()
        for k in range(2):  # remous autour de la taille
            rr = h * (0.2 + k * 0.1)
            c.drawPath(oval(x, wl, rr, rr * 0.12), P(mixc('#000000', '#AFC2DD', f * 0.8), 'stroke', 3 + d * 4, a=200 - k * 80))
    c.drawPath(poly([(-200, H + 300), (-200, 1700), (300, 1650), (420, 1750), (420, H + 300)]), P(NOIR))  # rambarde de la galerie
    c.drawLine(-200, 1560, W + 200, 1560, P(NOIR, 'stroke', 18))
    for x in range(0, W + 100, 120):
        c.drawLine(x, 1560, x, H + 300, P(NOIR, 'stroke', 12))


def s_flash1(c, lt, gt):
    tf = wt('FLASH', 18)
    mer_flash(c, gt, tf, 1, 0.25, 1)
    td = wt('DEBOUT')
    if gt > td - 0.1:
        titre(c, "QUELQU'UN.", 330, 150, '#FFFFFF', td, gt)


def s_flash2(c, lt, gt):
    tf = wt('FLASH', 21)
    mer_flash(c, gt, tf, 10, 0.35, 2)
    td = wt('DIX')
    if gt > td - 0.1:
        titre(c, 'DIX.', 330, 200, '#FFFFFF', td, gt)


def s_flash3(c, lt, gt):
    tf = wt('FLASH', 23.5)
    mer_flash(c, gt, tf, 10, 0.75, 3)
    tp = wt('PRÈS')
    if gt > tp - 0.1:
        titre(c, 'PLUS PRÈS.', 330, 170, '#FF5A3C', tp, gt)


def s_descend(c, lt, gt):
    grimpe(c, lt, gt, 30.0 - lt * 4.2, -1)
    c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(50 * abs(math.sin(gt * 10)))))


def s_redresse(c, lt, gt):
    """Ton père s'assoit au bord du lit, pose les pieds au sol et se lève."""
    chambre(c, gt)
    lit(c, 120, 1450)
    c.drawPath(rrect(-200, 1330, 560, 150, 60), P(NOIR))  # couverture rejetée
    u = ease((lt - 0.2) / 1.1)
    x = lerp(400, 470, u)
    h = 1000
    floor = 1700
    hip_assis, hip_debout = 1440, floor - h * 0.46
    hip = lerp(hip_assis, hip_debout, u)
    fy = hip + h * 0.46
    feet = [(lerp(560, 450, u), floor), (lerp(620, 520, u), floor)]
    hands = [(lerp(330, 560, u), lerp(1440, 1180, u)), (lerp(300, 380, u), lerp(1450, fy - h * 0.42, u))]  # appui sur le lit puis bras tendu
    silhouette(c, x, fy, h, 'pere', 'debout', t=gt, face=1, rim='#FF9A3C', feet=feet, hands=hands)
    tl = wt('LIVIDE')
    if gt > tl - 0.1:
        titre(c, 'LIVIDE.', 330, 160, '#FFFFFF', tl, gt)

def s_secours(c, lt, gt):
    vgrad(c, skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), ['#05040A', '#0B0814'])
    # escalier vers le sous-sol et la lampe rouge au fond
    for k in range(9):
        y = 900 + k * 120
        w = 300 + k * 90
        c.drawRect(skia.Rect.MakeLTRB(540 - w / 2, y, 540 + w / 2, y + 30), P('#14101E'))
    blink = 0.5 + 0.5 * math.sin(gt * 6)
    halo(c, 540, 820, 380, '#FF3B30', 140 * blink)
    c.drawPath(rrect(490, 770, 100, 100, 20), P('#FF3B30', a=int(180 + 70 * blink)))
    pth = skia.Path(); pth.addRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300))
    pth.addRect(skia.Rect.MakeLTRB(300, 560, 780, 1950)); pth.setFillType(skia.PathFillType.kEvenOdd)
    c.drawPath(pth, P(NOIR))  # encadrement de porte
    tv = wt('VITE')
    titre(c, 'LA LAMPE DE SECOURS', 300, 90, '#FFFFFF')
    if gt > tv - 0.1:
        titre(c, 'VITE.', 450, 160, '#FF5A3C', tv, gt)


def s_main(c, lt, gt):
    z = 1 + 0.1 * ease(lt / 2.6)
    c.save(); c.translate(540, 1200); c.scale(z, z); c.translate(-540, -1200)
    chambre(c, gt)
    lit(c, 200, 1450)
    reach = ease((lt - 0.15) / 0.7)
    tremble = math.sin(gt * 23) * 4 * reach
    main_toi = (690, 1290)
    mx = lerp(420, main_toi[0] - 25, reach) + tremble
    my = lerp(1400, main_toi[1] + 5, reach)
    lean = 30 * reach
    silhouette(c, 380 + lean, 1880, 1050, 'pere', 'assis_lit', t=gt, face=1, rim='#FF9A3C',
               hands=[(mx, my), (300, 1420)])
    c.drawPath(rrect(-60, 1380, 640, 160, 60), P(NOIR))  # couverture
    silhouette(c, 860, 2080, 1050, 'toi', 'debout', t=gt, face=-1, rim='#FF9A3C',
               hands=[(main_toi[0] + tremble * 0.5, main_toi[1]), (930, 1560)])
    if reach > 0.95:  # les doigts qui se referment
        c.drawPath(oval(main_toi[0] - 10, main_toi[1], 48, 36), P(NOIR))
        for k in range(3):
            c.drawLine(main_toi[0] - 40, main_toi[1] - 20 + k * 18, main_toi[0] + 30, main_toi[1] - 26 + k * 18, P(NOIR, 'stroke', 14))
    c.restore()
    if lt > 1.2:  # il te regarde, la flamme vacille
        c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(60 * clamp((lt - 1.2) / 0.8))))


def s_mere(c, lt, gt):
    z = 1.08 - 0.08 * ease(lt / 3.5)  # lent travelling arrière
    c.save(); c.translate(540, 1300); c.scale(z, z); c.translate(-540, -1300)
    ciel(c, 'crepuscule', 1350, sx=700)
    mer(c, gt, 1350, 'crepuscule', sx=700)
    rise = ease(lt / 3.0)
    for k, x in enumerate((140, 300, 820, 960, 1060)):  # ils sortent de l'eau derrière elle
        hh = 260 + (k % 2) * 60
        yy = 1420 + (1 - rise) * hh * 0.9
        silhouette(c, x, yy, hh, 'ombre', 'debout', t=0, yeux=0.5 * rise)
        c.drawRect(skia.Rect.MakeLTRB(x - hh * 0.3, 1400, x + hh * 0.3, 1440), P('#14102A'))
    c.drawPath(poly([(160, 1760), (300, 1590), (560, 1540), (730, 1620), (880, 1780), (900, H + 300), (140, H + 300)]), P(NOIR))  # rocher
    for k in range(3):  # écume qui éclate contre le rocher
        u = ((gt * 0.7 + k / 3) % 1)
        for s in (-1, 1):
            x0 = 520 + s * (260 + u * 220)
            c.drawCircle(x0, 1660 - math.sin(u * math.pi) * 160, 16 + u * 30, P('#E9E4F5', a=int(180 * (1 - u))))
    turn = ease((lt - 0.8) / 1.4)
    reach = ease((lt - 1.6) / 1.2)
    x0, fy0, hh = 520, 1560, 660
    silhouette(c, x0, fy0, hh, 'mere', 'debout', t=gt * 1.3, face=-turn, vent=0.9, rim='#E9875A',
               hands=[(lerp(x0 + 40, x0 - 260, reach), lerp(fy0 - hh * 0.42, fy0 - hh * 0.72, reach)), (x0 + 50, fy0 - hh * 0.38)])
    c.restore()
    tm = wt('MÈRE')
    if gt > tm - 0.1:
        titre(c, 'TA MÈRE.', 330, 170, '#FFFFFF', tm, gt, glow='#E9875A')


def s_choix(c, lt, gt):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, 540, H))
    c.translate(-270, 0); s_secours(c, lt, -10)
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(540, 0, W, H))
    c.translate(270, 0); chambre(c, gt); lit(c, 200, 1450)
    silhouette(c, 420, 1460, 1000, 'pere', 'assis_lit', t=gt, face=1, rim='#FF9A3C')
    c.drawPath(rrect(-40, 1330, 700, 140, 50), P(NOIR))
    c.restore()
    c.drawLine(540, 0, 540, H, P('#FFFFFF', 'stroke', 6, a=120))
    S.choice_buttons(c, gt, wt('DESCENDS', 39) - 0.05, wt('RESTES') - 0.05, 'LE SOUS-SOL ?', 'MON PÈRE ?', V.end + 0.2)


def _c(word, after=0, nth=1, d=0.08):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'cut', False),
    (_c('CE'), s_lache, 'wipe', True),
    (_c('IL'), s_bateaux, 'fade', True),
    (_c('IL', 8), s_1994, 'left', True),
    (_c('TON', 11), s_fievre, 'wipe', True),
    (_c('ALORS'), s_monte, 'up', True),
    (_c("L'AMPOULE"), s_ampoule, 'up', True),
    (_c('FLASH', 18, d=0.02), s_flash1, 'flash', False),
    (_c('FLASH', 21, d=0.02), s_flash2, 'flash', False),
    (_c('FLASH', 23.5, d=0.02), s_flash3, 'flash', False),
    (_c('TU', 26), s_descend, 'down', True),
    (_c('TON', 27), s_redresse, 'wipe', True),
    (_c('LA', 29.5), s_secours, 'left', True),
    (_c('PUIS'), s_main, 'fade', True),
    (_c('LA', 35), s_mere, 'fade', True),
    (_c('TU', 38.5), s_choix, 'wipe', True),
]


class Final(L.Ombres):
    def frame(self, c, t):
        super().frame(c, t)
        S.subscribe_cta(c, t, V.end + 0.4)


def build():
    ep = Final(HERE, V, PLAN, END, name='phare_p1',
               key_y={'LUMIÈRE', 'PHARE', 'JAMAIS', 'BATEAUX', 'BATEAU', '1994', 'HAUT', "L'AMPOULE", 'FLASHS', 'LAMPE', 'SECOURS', 'SOUS-SOL', 'PÈRE', 'MAIN'},
               key_r={"S'ÉTEINDRE", 'LÂCHER', 'FIÈVRE', '40', 'FLASH', 'DEBOUT', 'DIX', 'PRÈS', 'LIVIDE', 'VITE', 'MÈRE', 'PRIS', 'ÉTEINTE'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (cu[15] - 0.1, END + 1)]
    return ep


def events(ep):
    Lb = S.sfx_lib(); sfx = Lb['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(END)
    vagues = sfx._lp(sfx.rng.standard_normal(len(t)), 400) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.18 * t)) * 2.2
    drone = (np.sin(2 * np.pi * 49 * t) + 0.4 * np.sin(2 * np.pi * 73.5 * t)) * 0.16
    gres = sfx._bp(sfx.rng.standard_normal(int(1.5 * SR)), 2000, 7000) * (sfx.rng.random(int(1.5 * SR)) > 0.85) * 1.5
    ev = [(0.0, vagues, 0.5), (0.0, drone, 0.5), (0.0, 'impact', 0.6), (wt('LÂCHER') - 0.05, 'powerdown', 0.9),
          (cu[3] + 0.1, 'ding', 0.2), (wt('40') - 0.1, 'impact', 0.4), (cu[6] + 0.05, gres, 0.25)]
    for k in range(6):
        ev.append((cu[5] + 0.1 + k * 0.22, Lb['tick'](), 0.4))  # pas dans l'escalier
    for k in (7, 8, 9):
        ev += [(cu[k], 'impact', 0.9), (cu[k] + 0.02, sfx.click(0.05), 1.0)]
    ev += [(cu[9] + 0.3, 'heartbeat', 0.8)]
    for k in range(7):
        ev.append((cu[10] + 0.05 + k * 0.14, Lb['tick'](), 0.5))
    ev += [(wt('LIVIDE') - 0.1, 'heartbeat', 0.7), (wt('VITE') - 0.1, 'impact', 0.5), (wt('MÈRE') - 0.1, 'impact', 0.8),
           (wt('MÈRE'), 'heartbeat', 0.6), (wt('DESCENDS', 39), 'pop', 0.6), (wt('RESTES'), 'pop', 0.6),
           (V.end + 0.2, 'ding', 0.4), (V.end + 0.4, 'pop', 0.6), (V.end + 0.5, 'ting', 0.5)]
    return ev


def couvertures(ep, scale=2):
    from PIL import Image
    surf = skia.Surface(W * scale, H * scale); c = surf.getCanvas(); c.scale(scale, scale)
    ciel(c, 'couchant', 1300, sx=760); mer(c, 0.5, 1300, sx=760)
    phare(c, 360, 1420, 1100, 0.5, beam=1.4)
    for k, x in enumerate((640, 760, 880, 990)):
        silhouette(c, x, 1330 + k * 25, 120 + k * 30, 'ombre', 'debout')
    L.finition(c, 0.5, grain=False)
    S.pill(c, 'ÉPISODE 1', 110)
    text(c, 'LA LUMIÈRE NE DOIT', 540, 260, 84, '#FFFFFF', LINE, 12)
    text(c, 'JAMAIS', 540, 410, 150, JAUNE, LINE, 14)
    text(c, "S'ÉTEINDRE", 540, 560, 150, JAUNE, LINE, 14)
    img = surf.makeImageSnapshot(); img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 240 * scale, W * scale, 1680 * scale)).save(os.path.join(HERE, 'couverture_3x4.png'))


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
