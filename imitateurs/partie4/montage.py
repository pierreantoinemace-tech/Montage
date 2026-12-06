"""LES IMITATEURS — Partie 4 : le laboratoire. Tu n'as jamais été humain.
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
MONSTRE = p1.MONSTRE
ST.setdefault('labo', '#ECEFF2')
BLEU = '#7FD3FF'


def _fix(words):
    out = []
    for w in words:
        if w['t'] == '':
            if out:
                out[-1]['brk'] = True
            continue
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix={'VOIS': 'VOIES', 'RAPPEL,': 'RAPPEL'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 3.0, 2)


# ------------------------------------------------------------------ éléments
def six_yeux(c, info, gt, s=1.0, regard=True):
    """Tes vrais yeux : la peau mauve et six yeux jaunes (sans la bouche de monstre)."""
    if s <= 0:
        return
    x, hcy, r = info['head']
    cy = hcy + r * 0.12
    c.save()
    shape(c, oval(x, cy - r * 0.05, r * 0.82, r * 0.5), '#C9B8D9', 3)
    u = back_out(s)
    for row in range(2):
        for k in (-1, 0, 1):
            ex, ey = x + k * r * 0.3, cy - r * 0.27 + row * r * 0.3
            c.save(); c.translate(ex, ey); c.scale(u, u)
            shape(c, oval(0, 0, r * 0.12, r * 0.1), '#FFE14D', 3)
            c.drawCircle((math.sin(gt * 2 + k) * r * 0.03) if regard else 0, 0, r * 0.045, P('#B3261E'))
            c.restore()
    c.restore()


def sueur(c, info, gt):
    x, hcy, r = info['head']
    for k, (dx, ph) in enumerate(((-0.62, 0.0), (0.66, 0.4), (-0.35, 0.75), (0.45, 0.2))):
        u = (gt * 0.9 + ph) % 1
        y = hcy - r * 0.55 + u * r * 0.9
        px = x + dx * r
        p = skia.Path(); p.moveTo(px, y - r * 0.12); p.quadTo(px + r * 0.07, y, px, y + r * 0.04); p.quadTo(px - r * 0.07, y, px, y - r * 0.12)
        c.drawPath(p, P(BLEU, a=int(230 * (1 - u * 0.6)))); c.drawPath(p, P(LINE, 'stroke', 3))


def gant(c, x0, y0, x1, y1, w, prog):
    """Bras en blouse blanche + gant bleu qui part de (x0,y0) vers (x1,y1)."""
    ex, ey = lerp(x0, x1, prog), lerp(y0, y1, prog)
    D.limb(c, x0, y0, ex, ey, w, '#ECEFF2')
    shape(c, oval(ex, ey, w * 0.75, w * 0.75), '#5FA8D3', 5)
    a = math.atan2(y1 - y0, x1 - x0)
    for k in (-1, 0, 1):
        fa = a + k * 0.45
        fx, fy = ex + math.cos(fa) * w * 0.9, ey + math.sin(fa) * w * 0.9
        D.limb(c, ex, ey, fx, fy, w * 0.32, '#5FA8D3')


def blouse(c, x, fy, h, gt, look=0.0, emo='neutre', arms='bas', back=False):
    """Scientifique sans visage net : blouse, masque."""
    info = D.person(c, x, fy, h, 'labo', emo, arms, t=gt, look=look, back=back, blink=False)
    if not back:
        hx, hcy, r = info['head']
        shape(c, rrect(hx - r * 0.55, hcy + r * 0.3, r * 1.1, r * 0.5, r * 0.2), '#BFE3F2', 4)  # masque
    return info


def miroir(c, x0, y0, x1, y1, inside):
    r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
    c.save(); c.clipRect(r)
    inside(c)
    c.drawRect(r, P('#BFE3F2', a=45))
    for k in range(2):
        xx = x0 + 60 + k * 180
        c.drawPath(poly([(xx, y1), (xx + 60, y1), (xx + 300, y0), (xx + 240, y0)]), P('#FFFFFF', a=35))
    c.restore()
    shape(c, rrect(x0 - 20, y0 - 20, x1 - x0 + 40, y1 - y0 + 40, 24), None, 22, '#C9CED6')
    c.drawRect(r, P(LINE, 'stroke', 6))


def murs_blancs(c, gt, dark=0.0):
    c.drawRect(skia.Rect.MakeLTRB(-300, -300, W * 2 + 300, H + 300), P('#E6EAEE'))
    for k in range(-2, 30):  # carrelage
        c.drawLine(k * 120, 1350, k * 120 - 300 + (k * 120) * 0.0, H + 300, P('#C9CED6', 'stroke', 3))
    c.drawRect(skia.Rect.MakeLTRB(-300, 1350, W * 2 + 300, H + 300), P('#D3D8DE'))
    for y in (1450, 1600, 1800):
        c.drawLine(-300, y, W * 2 + 300, y, P('#B9BFC8', 'stroke', 3))
    for k in range(-2, 24):
        c.drawLine(k * 160, 1350, k * 160 + (k * 160 - 1080) * 0.6, H + 300, P('#B9BFC8', 'stroke', 3))
    c.drawLine(-300, 1350, W * 2 + 300, 1350, P(LINE, 'stroke', 6))
    for x in (270, 810, 1350, 1890):  # néons au plafond
        shape(c, rrect(x - 150, 60, 300, 36, 14), '#FFFFFF', 4)
        DC.glow(c, x, 90, 380, '#E6F0FF', 60)


def chambre_blanche(c, gt):
    """Pièce de 2160 de large : moitié gauche chambre d'ado, moitié droite chambre d'hôpital."""
    murs_blancs(c, gt)
    # --- côté ado
    shape(c, rrect(90, 360, 250, 340, 8), '#F2C14E', 6); text(c, 'ROCK', 215, 520, 70, LINE); text(c, 'STAR', 215, 610, 70, ST['accent'])
    shape(c, rrect(400, 420, 220, 300, 8), '#3D6FA8', 6); c.drawCircle(510, 540, 60, P('#FFD23F')); text(c, 'SPACE', 510, 680, 54, '#FFFFFF')
    shape(c, rrect(690, 380, 180, 240, 8), '#9C5D8F', 6); text(c, '★', 780, 530, 120, '#FFFFFF')
    for k in range(7):  # guirlande lumineuse
        c.drawCircle(120 + k * 120, 300 + (20 if k % 2 else 0), 12, P(['#FF5A3C', '#FFD23F', BLEU][k % 3]))
    shape(c, rrect(80, 1150, 600, 300, 24), '#E07A5F', 7)  # lit ado, couette
    for k in range(4):
        c.drawLine(120 + k * 150, 1160, 120 + k * 150, 1440, P('#C9553F', 'stroke', 14))
    shape(c, rrect(100, 1100, 200, 100, 40), '#FFFFFF', 5)
    shape(c, rrect(760, 1100, 260, 250, 10), '#B98A5A', 6)  # bureau
    c.drawLine(890, 1100, 890, 950, P(LINE, 'stroke', 8)); shape(c, oval(890, 940, 60, 30), '#F2C14E', 5)
    # --- frontière
    c.drawLine(1080, 300, 1080, 1350, P('#B9BFC8', 'stroke', 4))
    # --- côté hôpital
    shape(c, rrect(1200, 1120, 640, 230, 16), '#FFFFFF', 7)  # lit
    for k in range(9):  # barrières
        c.drawLine(1220 + k * 75, 1020, 1220 + k * 75, 1120, P('#9AA3AD', 'stroke', 8))
    c.drawLine(1200, 1020, 1840, 1020, P('#9AA3AD', 'stroke', 12))
    for x in (1240, 1800):
        c.drawLine(x, 1350, x, 1440, P(LINE, 'stroke', 10)); c.drawCircle(x, 1450, 18, P(LINE))
    c.drawLine(1960, 1440, 1960, 620, P('#9AA3AD', 'stroke', 10))  # perfusion
    shape(c, rrect(1900, 600, 120, 160, 30), '#BFE3F2', 5)
    shape(c, rrect(1880, 820, 250, 190, 12), '#2C3446', 7)  # moniteur
    c.save(); c.clipRect(skia.Rect.MakeXYWH(1895, 835, 220, 160))
    pts = []
    for k in range(60):
        xx = 1895 + k * 4
        ph = ((xx - gt * 220) % 110)
        yy = 920 - (60 if 50 < ph < 56 else (-25 if 56 <= ph < 62 else 0))
        pts.append((xx, yy))
    c.drawPath(poly(pts, False), P('#3FB950', 'stroke', 5))
    c.restore()
    shape(c, rrect(1300, 560, 380, 260, 10), '#9AA3AD', 6)  # vitre d'observation
    c.drawRect(skia.Rect.MakeXYWH(1315, 575, 350, 230), P('#1B2547'))
    for k in range(3):  # silhouettes qui observent
        shape(c, oval(1380 + k * 110, 700, 40, 40), '#ECEFF2', 3)
        shape(c, rrect(1340 + k * 110, 745, 80, 70, 20), '#ECEFF2', 3)


def lit_toi(c, gt, x=540, emo='peur', look=0.0, h=900):
    return D.person(c, x, 1700, h, 'toi', emo, 'bas', t=gt, look=look)


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    murs_blancs(c, gt)
    def refl(cc):
        cc.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), P('#D8DEE6'))
        info = D.person(cc, 540, 2200, 1350, 'toi', 'choc', 'bas', t=gt, blink=False)
        six_yeux(cc, info, gt, clamp(lt / 0.35 + 0.6))
        sueur(cc, info, gt)
    miroir(c, 180, 560, 900, 1640, refl)
    D.person(c, 540, 2750, 1150, 'toi', 'peur', 'bas', t=gt, back=True)
    S.darkness(c, 0.25, [('spot', (540, 1000), 700)])
    text(c, 'LE JOUR OÙ TU TE SOUVIENS', 540, 220, 80, '#FFFFFF', LINE, 12)
    text(c, 'DE QUI TU ES', 540, 380, 150, ST['key'], LINE, 18)


def s_pire(c, lt, gt):
    z = 1 + 0.12 * ease(lt / 2)
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
    murs_blancs(c, gt)
    info = D.person(c, 540, 2350, 1650, 'toi', 'choc', 'bas', t=gt, blink=False)
    sueur(c, info, gt)
    c.restore()
    if int(gt * 12) % 7 == 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#FFFFFF', a=70))
    if gt > wt('PIRE') - 0.1:
        text(c, 'LE PIRE JOUR', 540, 330, 140, ST['accent'], LINE, 16, scale=back_out((gt - wt('PIRE') + 0.1) / 0.2))


def grille_monstres(c, gt, approach=1.0, n=6):
    p3.portail(c, gt)
    kinds = ('facteur', 'voisine', 'pere', 'mere', 'soeur', 'facteur')
    for k in range(n):
        p3.coureur(c, 140 + k * 160, 1300 + (k % 2) * 50, 420 * approach, kinds[k], gt, k)


def s_rappel(c, lt, gt):
    grille_monstres(c, gt, 0.9)
    S.darkness(c, 0.35)
    p2.stamp(c, 'RAPPEL', 540, 300, lt / 0.2, '#FFFFFF', 130, -5)
    tm = wt('MONSTRES')
    if gt > tm - 0.1:
        text(c, 'LES MONSTRES', 540, 500, 120, MONSTRE, LINE, 14, scale=back_out((gt - tm + 0.1) / 0.2))
        x, y = 860, 470
        c.save(); c.translate(x, y - 160); c.scale(back_out((gt - tm) / 0.25), back_out((gt - tm) / 0.25))
        shape(c, oval(0, 0, 70, 70), '#3FB950', 6)
        c.drawPath(poly([(-30, 0), (-8, 24), (34, -26)], False), P('#FFFFFF', 'stroke', 14))
        c.restore()


def s_cours(c, lt, gt):
    grille_monstres(c, gt, 0.8 + 0.3 * ease(lt / 1.2))
    D.person(c, lerp(400, 560, ease(lt / 1.2)), 2250 - abs(math.sin(gt * 9)) * 30, 1000, 'toi', 'decide', 'peur', t=gt * 4, back=True)
    S.darkness(c, 0.3)


def s_flou(c, lt, gt):
    b = 4 + 14 * ease(lt / 0.9)
    paint = skia.Paint(ImageFilter=skia.ImageFilters.Blur(b, b))
    for k, (dx, a) in enumerate(((-30 - 30 * lt, 140), (30 + 30 * lt, 255))):
        c.saveLayer(None, paint if k else skia.Paint(ImageFilter=skia.ImageFilters.Blur(b * 1.5, b * 1.5)))
        c.translate(dx, 0)
        grille_monstres(c, gt, 1.1)
        D.person(c, 560, 2250, 1000, 'toi', 'decide', 'peur', t=gt * 4, back=True)
        c.restore()
        if k == 0:
            c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=0))
    c.drawRect(skia.Rect.MakeWH(W, H), P('#FFFFFF', a=int(40 + 30 * math.sin(gt * 20))))
    text(c, 'TOUT DEVIENT FLOU', 540, 330, 100, '#FFFFFF', LINE, 12)


def s_grille(c, lt, gt):
    grille_monstres(c, gt, 1.0)
    u = ease_out(lt / 0.5)
    for k in range(14):  # barreaux qui tombent devant toi
        x = 40 + k * 76
        y1 = lerp(-200, 1900, clamp(u * 1.4 - (k % 3) * 0.12))
        c.drawRect(skia.Rect.MakeLTRB(x - 14, -200, x + 14, y1), P('#3A3F48'))
        c.drawRect(skia.Rect.MakeLTRB(x - 14, -200, x + 14, y1), P(LINE, 'stroke', 4))
    if u > 0.6:
        c.drawRect(skia.Rect.MakeLTRB(-200, 1700, W + 200, 1760), P('#3A3F48')); c.drawRect(skia.Rect.MakeLTRB(-200, 1700, W + 200, 1760), P(LINE, 'stroke', 4))
    S.darkness(c, 0.3)
    if lt > 0.35:
        text(c, 'CLAC.', 540, 360, 160, '#FFFFFF', LINE, 16, scale=back_out((lt - 0.35) / 0.2))


def s_mains(c, lt, gt):
    murs = False
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#0E0F16'))
    info = D.person(c, 540, 2300, 1500, 'toi', 'choc', 'peur', t=gt * 3, blink=False)
    tm = wt('MAINS')
    for k, (x0, y0, x1, y1, d) in enumerate(((-150, 900, 330, 1200, 0.0), (1230, 1000, 760, 1250, 0.1),
                                              (-150, 1600, 360, 1500, 0.2), (1230, 1650, 720, 1520, 0.15),
                                              (200, -200, 430, 700, 0.25), (900, -200, 660, 720, 0.3))):
        prog = ease_out((gt - tm + 0.2 - d) / 0.35)
        if prog > 0:
            gant(c, x0, y0, x1, y1, 90, prog)
    S.darkness(c, 0.35, [('spot', (540, 1100), 700)])
    if gt > tm - 0.05:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#FF2A2A', a=int(40 * abs(math.sin(gt * 8)))))


def s_ascenseur(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#5C636E'))
    for k in range(-1, 8):  # parois métal
        c.drawLine(k * 160, -200, k * 160, H + 300, P('#4A505A', 'stroke', 6))
    shake = math.sin(gt * 40) * 4
    c.save(); c.translate(0, shake)
    blouse(c, 230, 2050, 1150, gt)
    D.person(c, 560, 2100, 1150, 'toi', 'peur', 'bas', t=gt, look=-1)
    blouse(c, 880, 2050, 1150, gt, look=-1)
    c.restore()
    shape(c, rrect(380, 120, 320, 170, 14), '#111111', 6)
    fl = -1 - int(clamp(lt / 1.5) * 5)
    text(c, f'{fl}', 540, 250, 130, '#FF3B30')
    text(c, '▼', 640, 250, 60, '#FF3B30', alpha=255 if int(gt * 4) % 2 else 80)
    S.darkness(c, 0.3, [('spot', (540, 200), 600)])
    if gt > wt('LABORATOIRE') - 0.1:
        text(c, 'LABORATOIRE', 540, 470, 110, ST['key'], LINE, 14, scale=back_out((gt - wt('LABORATOIRE') + 0.1) / 0.2))


def s_couloir(c, lt, gt):
    vx, vy = 540, 980
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#DCE2E8'))
    c.drawPath(poly([(-200, H + 300), (W + 200, H + 300), (vx + 120, vy + 170), (vx - 120, vy + 170)]), P('#BCC3CC'))
    c.drawPath(poly([(-200, -200), (W + 200, -200), (vx + 120, vy - 190), (vx - 120, vy - 190)]), P('#F2F4F6'))
    c.drawPath(poly([(-200, -200), (vx - 120, vy - 190), (vx - 120, vy + 170), (-200, H + 300)]), P('#CFD6DE'))
    c.drawPath(poly([(W + 200, -200), (vx + 120, vy - 190), (vx + 120, vy + 170), (W + 200, H + 300)]), P('#CFD6DE'))
    off = (lt * 0.6) % 1
    for k in range(6):  # néons qui défilent
        u = ((k + off) / 6) ** 2
        y = lerp(vy - 190, -200, u); w = lerp(30, 600, u)
        c.drawRect(skia.Rect.MakeLTRB(vx - w / 2, y - 6 - u * 30, vx + w / 2, y + 6), P('#FFFFFF'))
        DC.glow(c, vx, y, 80 + u * 300, '#E6F0FF', 40)
        for side in (-1, 1):  # portes latérales
            xx = lerp(vx + side * 120, vx + side * 760, u)
            c.drawLine(xx, lerp(vy - 150, -100, u), xx, lerp(vy + 150, H + 200, u), P('#9AA3AD', 'stroke', 4 + u * 10))
    shape(c, rrect(vx - 90, vy - 160, 180, 330, 6), '#FFFFFF', 5)
    DC.glow(c, vx, vy, 300 + 200 * ease(lt / 2), '#FFFFFF', 90)
    D.person(c, 540, 2350, 1100, 'toi', 'peur', 'bas', t=gt * 2, back=True)
    tb = wt('BLANCHE')
    if gt > tb - 0.1:
        text(c, 'UNE PIÈCE BLANCHE', 540, 330, 100, '#FFFFFF', LINE, 12, scale=back_out((gt - tb + 0.1) / 0.2))


def s_ado(c, lt, gt):
    c.save(); c.translate(-lerp(0, 120, ease(lt / 1.1)), 0)
    chambre_blanche(c, gt)
    c.restore()
    text(c, "CHAMBRE D'ADO", 540, 330, 110, ST['key'], LINE, 14, scale=back_out(lt / 0.2))


def s_hopital(c, lt, gt):
    c.save(); c.translate(-lerp(950, 1080, ease(lt / 1.2)), 0)
    chambre_blanche(c, gt)
    lit = D.person(c, 1520, 1500, 700, 'toi', 'peur', 'bas', t=gt, look=1)
    c.restore()
    text(c, "D'HÔPITAL", 540, 330, 130, ST['accent'], LINE, 14, scale=back_out(lt / 0.2))


def s_approche(c, lt, gt):
    c.save(); c.translate(-560, 0)
    chambre_blanche(c, gt)
    c.restore()
    D.person(c, 760, 2150, 1150, 'toi', 'peur', 'bas', t=gt, look=-1)
    x = lerp(-150, 330, ease(lt / 1.2))
    m = D.person(c, x, 2150, 1250, 'mere2', 'fier', 'tend', t=gt, look=1)
    shape(c, rrect(x - 190, 1150, 380, 900, 30), '#F4F6F8', 6)  # blouse de labo sur son manteau
    c.drawLine(x, 1180, x, 2000, P('#C9CED6', 'stroke', 5))
    shape(c, rrect(x + 50, 1300, 90, 60, 8), '#BFE3F2', 3)  # badge
    tc = wt('CARESSE')
    if gt > tc - 0.1:
        k = ease((gt - tc + 0.1) / 0.4)
        gant(c, x + 120, 1350, 640, 1060 + math.sin(gt * 3) * 15, 70, k)
    S.darkness(c, 0.15)


def s_chez_toi(c, lt, gt):
    z = 1 + 0.15 * ease(lt / 2.6)
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
    murs_blancs(c, gt)
    D.person(c, 540, 2350, 1650, 'mere2', 'fier', 'tend', t=gt, blink=False)
    shape(c, poly([(320, 1260), (760, 1260), (900, 2200), (180, 2200)]), '#F4F6F8', 6)
    c.restore()
    S.darkness(c, 0.2, [('spot', (540, 900), 800)])
    tc, tr = wt('ÇA'), wt('RENTRES')
    if gt > tc - 0.1:
        D.bubble(c, 70, 120, 940, 300, (700, 560), (gt - tc + 0.1) / 0.2)
        text(c, '« ÇA Y EST, MON CHÉRI.', 540, 250, 70, LINE)
        if gt > tr - 0.1:
            text(c, 'TU RENTRES ENFIN CHEZ TOI. »', 540, 345, 66, ST['accent'])


def s_etla(c, lt, gt):
    z = 1 + 0.25 * ease(lt / 0.9)
    c.save(); c.translate(540, 950); c.scale(z, z); c.translate(-540, -950)
    murs_blancs(c, gt)
    D.person(c, 540, 2400, 1700, 'toi', 'peur', 'bas', t=gt, blink=False)
    c.restore()
    S.darkness(c, 0.25 + 0.3 * ease(lt / 0.9))


def s_revient(c, lt, gt):
    z = 1.35 + 0.1 * ease(lt / 1)
    c.save(); c.translate(540, 950); c.scale(z, z); c.translate(-540, -950)
    murs_blancs(c, gt)
    info = D.person(c, 540, 2400, 1700, 'toi', 'choc', 'bas', t=gt, blink=False, bob=False)
    sueur(c, info, gt)
    c.restore()
    S.darkness(c, 0.45, [('spot', (540, 950), 650)])
    if lt < 0.25:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#FFFFFF', a=int(255 * (1 - lt / 0.25))))
    tr = wt('REVIENT')
    if gt > tr - 0.1:
        text(c, 'TOUT TE REVIENT.', 540, 330, 110, '#FFFFFF', LINE, 14, scale=back_out((gt - tr + 0.1) / 0.2))
    beat = abs(math.sin(gt * 4.2)) ** 8  # le cœur qui cogne pendant le silence
    c.drawRect(skia.Rect.MakeWH(W, H), P('#B3261E', a=int(70 * beat)))


def s_humain(c, lt, gt):
    murs_blancs(c, gt)
    def refl(cc):
        cc.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), P('#D8DEE6'))
        info = D.person(cc, 540, 2350, 1600, 'toi', 'choc', 'bas', t=gt, blink=False)
        six_yeux(cc, info, gt, clamp(lt / 0.3))
    miroir(c, 120, 520, 960, 1700, refl)
    S.darkness(c, 0.2)
    th = wt('HUMAIN')
    text(c, 'JAMAIS ÉTÉ', 540, 260, 100, '#FFFFFF', LINE, 12)
    if gt > th - 0.1:
        text(c, 'HUMAIN', 540, 420, 160, ST['accent'], LINE, 18, scale=back_out((gt - th + 0.1) / 0.2))
        p3_cross = clamp((gt - th) / 0.4)
        p2.croix(c, 540, 360, 1.3, p3_cross)


def bebe(c, x, y, s, gt, yeux=1.0):
    shape(c, rrect(x - 160 * s, y - 40 * s, 320 * s, 170 * s, 80 * s), '#BFE3F2', 6)  # couverture
    for k in range(3):
        c.drawLine(x - 120 * s + k * 120 * s, y - 30 * s, x - 120 * s + k * 120 * s, y + 120 * s, P('#9CC3D6', 'stroke', 8 * s))
    r = 110 * s
    shape(c, oval(x, y - 90 * s, r, r), '#F6F2EA', 6)
    info = dict(head=(x, y - 90 * s - r * 0.12, r))
    shape(c, oval(x, y - 90 * s + r * 0.5, r * 0.18, r * 0.1), '#E8668F', 3)
    six_yeux(c, info, gt, yeux)
    return info


def s_naissance(c, lt, gt):
    murs_blancs(c, gt)
    shape(c, rrect(150, 900, 780, 520, 60), '#DDE3EA', 7)  # couveuse
    bebe(c, 540, 1250, 1.6, gt, clamp(lt / 0.3 + 0.4))
    c.drawPath(rrect(170, 700, 740, 420, 200), P('#BFE3F2', a=90)); shape(c, rrect(170, 700, 740, 420, 200), None, 6)
    for x in (300, 780):
        c.drawCircle(x, 1000, 50, P('#9AA3AD')); c.drawCircle(x, 1000, 50, P(LINE, 'stroke', 5))
    shape(c, rrect(330, 1450, 420, 90, 10), '#F4F1E8', 5); text(c, 'SUJET N°6', 540, 1515, 64, LINE)
    S.darkness(c, 0.2)
    ts = wt('SIX')
    if gt > ts - 0.1:
        text(c, '6 YEUX', 540, 380, 180, MONSTRE, LINE, 18, scale=back_out((gt - ts + 0.1) / 0.2))


def s_vole(c, lt, gt):
    DC.salon(c, gt)
    shape(c, rrect(240, 1300, 600, 300, 40), '#B98A5A', 7)  # berceau
    for k in range(9):
        c.drawLine(270 + k * 68, 1150, 270 + k * 68, 1300, P('#8C6A3E', 'stroke', 10))
    c.drawLine(240, 1150, 840, 1150, P('#8C6A3E', 'stroke', 14))
    tv = wt('VOLÉ')
    up = ease((gt - tv + 0.3) / 0.6)
    bebe(c, 540, 1230 - up * 500, 1.0, gt)
    if gt > tv - 0.6:
        k = ease_out((gt - tv + 0.6) / 0.4)
        gant(c, 1250, 400, 680, 1080 - up * 500, 80, k)
        gant(c, -150, 500, 400, 1100 - up * 500, 80, k)
    S.darkness(c, 0.55, [('cone', (1100, -100), (540, 1200 - up * 500), 280)])
    if gt > tv - 0.1:
        text(c, 'VOLÉ', 540, 330, 180, ST['accent'], LINE, 18, scale=back_out((gt - tv + 0.1) / 0.2))


def s_cerveau(c, lt, gt):
    murs_blancs(c, gt)
    info = D.person(c, 540, 2350, 1500, 'toi', 'neutre', 'bas', t=gt, blink=False, bob=False)
    x, hcy, r = info['head']
    six_yeux(c, info, gt, 1.0, regard=False)
    for k in range(6):  # spirales dans les yeux
        ex, ey = x + (k % 3 - 1) * r * 0.3, hcy + r * 0.12 - r * 0.27 + (k // 3) * r * 0.3
        c.save(); c.translate(ex, ey); c.rotate(gt * 400)
        c.drawPath(poly([(math.cos(a / 3) * a * 0.9, math.sin(a / 3) * a * 0.9) for a in range(0, 30)], False), P(LINE, 'stroke', 3))
        c.restore()
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r * 1.08, hcy - r * 1.1, x + r * 1.08, hcy + r * 0.9), 180, 180)
    p.close(); shape(c, p, '#9AA3AD', 7)  # casque
    for k in range(5):
        a = math.radians(200 + k * 35)
        sx, sy = x + math.cos(a) * r, hcy - r * 0.1 + math.sin(a) * r
        w = skia.Path(); w.moveTo(sx, sy); w.cubicTo(sx + (k - 2) * 120, sy - 300, (k - 2) * 300 + 540, -100, (k - 2) * 250 + 540, -300)
        c.drawPath(w, P(['#E8452C', '#FFD23F', '#3FB950', BLEU, '#9C5D8F'][k], 'stroke', 14))
        shape(c, oval(sx, sy, 22, 22), '#5C636E', 4)
    if int(gt * 10) % 2:
        c.drawRect(skia.Rect.MakeWH(W, H), P(BLEU, a=35))
    tc = wt('CERVEAU')
    if gt > tc - 0.1:
        text(c, 'LAVÉ LE CERVEAU', 540, 330, 110, '#FFFFFF', LINE, 14, scale=back_out((gt - tc + 0.1) / 0.2))


def s_deux_yeux(c, lt, gt):
    DC.salon(c, gt)
    info = D.person(c, 540, 2350, 1650, 'mere', 'fier', 'bas', t=gt, blink=False)
    wx = lerp(1150, -100, ease((lt - 0.3) / 1.2))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-200, -200, wx, H + 300))
    p1.monstrify(c, info, gt, tongue=0.3)
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(wx - 10, -200, wx + 10, H + 300), P(BLEU))  # le filtre
    DC.glow(c, wx, 950, 300, BLEU, 70)
    S.darkness(c, 0.3, [('spot', (540, 950), 800)])
    td = wt('DEUX')
    text(c, 'CE QUE TU VOIS', 540, 260, 90, '#FFFFFF', LINE, 12)
    if gt > td - 0.1:
        text(c, '2 YEUX', 540, 420, 150, ST['key'], LINE, 16, scale=back_out((gt - td + 0.1) / 0.2))


def s_miroir2(c, lt, gt):
    murs_blancs(c, gt)
    def refl(cc):
        cc.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), P('#D8DEE6'))
        info = D.person(cc, 540, 2350, 1600, 'toi', 'fier', 'bas', t=gt, blink=False)
        if int(gt * 9) % 6 == 0:
            six_yeux(cc, info, gt, 1.0)
    miroir(c, 120, 520, 960, 1700, refl)
    D.person(c, 540, 2700, 1300, 'toi', 'fier', 'bas', t=gt, back=True)
    S.darkness(c, 0.2)
    tm = wt('MÊME')
    if gt > tm - 0.1:
        text(c, 'MÊME TOI.', 540, 330, 150, '#FFFFFF', LINE, 16, scale=back_out((gt - tm + 0.1) / 0.2))


def famille(c, gt, toi6=0.0):
    DC.salon(c, gt)
    out = []
    for x, k in ((200, 'pere'), (880, 'mere')):
        info = D.person(c, x, 1700, 800, k, 'fier', 'bas', t=gt + x, look=0)
        p1.monstrify(c, info, gt + x, tongue=0.2)
    s = D.person(c, 380, 1650, 620, 'soeur', 'fier', 'bas', t=gt + 2)
    p1.monstrify(c, s, gt + 2, tongue=0.0)
    me = D.person(c, 640, 1700, 760, 'toi', 'fier', 'bas', t=gt)
    six_yeux(c, me, gt, toi6)
    DC.table_diner(c, 1550)
    return me


def s_famille(c, lt, gt):
    famille(c, gt)
    S.darkness(c, 0.3, [('spot', (540, 1200), 800)])
    tf = wt('FAMILLE')
    if gt > tf - 0.1:
        text(c, 'UNE FAMILLE', 540, 260, 110, '#FFFFFF', LINE, 12, scale=back_out((gt - tf + 0.1) / 0.2))
        text(c, 'DE MONSTRES', 540, 410, 130, MONSTRE, LINE, 14, scale=back_out((gt - tf) / 0.2))


def s_mission(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#8C6A3E'))
    for k in range(12):
        c.drawLine(-200, k * 170, W + 200, k * 170 + 40, P('#7A5A32', 'stroke', 6))
    c.save(); c.translate(540, 1050); c.rotate(-4)
    shape(c, rrect(-380, -560, 760, 1100, 20), '#FFF8EA', 8)
    for k in range(11):
        c.drawLine(-330, -380 + k * 85, 330, -380 + k * 85, P('#9CC3D6', 'stroke', 3))
    c.drawLine(-260, -560, -260, 540, P('#E8452C', 'stroke', 4))
    text(c, 'MISSION :', 40, -420, 90, ST['accent'], align='center')
    lines = ['- MAMAN : 6 YEUX', '- PAPA : 6 YEUX', '- SŒUR : 6 YEUX', '- MOI : ???']
    for k, s in enumerate(lines):
        if lt > 0.3 + k * 0.4:
            text(c, s, -230, -230 + k * 170, 70, LINE, align='left', font='marker' if hasattr(D, 'FONTS') else 'anton')
    c.restore()
    shape(c, rrect(830, 1300, 60, 420, 20), '#FFD23F', 5)  # crayon
    te = wt('ESPIONNER')
    if gt > te - 0.1:
        p2.stamp(c, 'ESPIONNER', 540, 290, (gt - te + 0.1) / 0.2, ST['accent'], 130, -6)


def s_un_deux(c, lt, gt):
    te = wt("D'EUX")
    me = famille(c, gt, clamp((gt - te + 0.4) / 0.3))
    S.darkness(c, 0.3, [('spot', (640, 1200), 600)])
    if gt > te - 0.3:
        text(c, "L'UN D'EUX", 540, 330, 160, MONSTRE, LINE, 18, scale=back_out((gt - te + 0.3) / 0.2))


def s_matin(c, lt, gt):
    p1.chambre(c)
    shape(c, rrect(620, 300, 380, 420, 10), '#FFE6A6', 8)  # fenêtre au soleil levant
    c.drawCircle(810, 560, 80, P('#FFB347'))
    info = D.person(c, 400, 2050, 1100, 'toi', 'peur', 'bas', t=gt)
    if int(gt * 14) % 5 == 0:
        six_yeux(c, info, gt, 1.0)
    for k in range(6):  # bandes de glitch
        if (int(gt * 20) + k) % 4 == 0:
            y = (k * 331 + int(gt * 900)) % H
            c.drawRect(skia.Rect.MakeLTRB(0, y, W, y + 30), P(random.Random(k).choice([BLEU, '#FF3B30', '#FFFFFF']), a=90))
    tm = wt('MATIN')
    text(c, 'UN MATIN…', 540, 300, 130, '#FFFFFF', LINE, 14, scale=back_out((gt - tm + 0.1) / 0.2))


def s_visages(c, lt, gt):
    DC.salon(c, gt)
    info = D.person(c, 540, 2350, 1650, 'mere', 'fier', 'bas', t=gt, blink=False)
    ph = int(gt * 8) % 3
    c.save(); c.clipRect(skia.Rect.MakeLTRB(540, -200, W + 200, H + 300))
    c.translate(18 if ph == 1 else 0, 0)
    p1.monstrify(c, info, gt, tongue=0.3)
    c.restore()
    c.drawLine(540, 0, 540, H, P('#FFFFFF', 'stroke', 6))
    S.darkness(c, 0.25, [('spot', (540, 950), 800)])
    tv = wt('VISAGES')
    if gt > tv - 0.1:
        text(c, 'LES DEUX VISAGES', 540, 300, 100, '#FFFFFF', LINE, 12, scale=back_out((gt - tv + 0.1) / 0.2))


def s_fui(c, lt, gt):
    DC.rue(c, gt)
    D.person(c, lerp(150, 900, lt / 1.8), 1950 - abs(math.sin(gt * 9)) * 30, 800, 'toi', 'peur', 'peur', t=gt * 4)
    S.darkness(c, 0.2)
    tf = wt('FUI')
    if gt > tf - 0.1:
        text(c, 'TU AS FUI.', 540, 330, 140, ST['key'], LINE, 16, scale=back_out((gt - tf + 0.1) / 0.2))


def s_absence(c, lt, gt):
    DC.salon(c, gt)
    info = D.person(c, 860, 1700, 760, 'mere', 'fier', 'bas', t=gt, look=-1)
    p1.monstrify(c, info, gt, tongue=0.0)
    shape(c, rrect(440, 1150, 200, 400, 20), '#B98A5A', 7)  # ta chaise vide
    DC.table_diner(c, 1550)
    S.darkness(c, 0.35, [('spot', (540, 1300), 500)])
    text(c, '?', 540, 1050, 260, ST['accent'], LINE, 18, scale=back_out(lt / 0.25))


def s_copie(c, lt, gt):
    z = 1 + 0.15 * ease(lt / 1.6)
    info = p2.interieur_copie(c, gt, h=900, fy=1900, zoom=z)
    tc = wt('COPIE')
    if gt > tc - 0.1:
        p2.stamp(c, 'UNE COPIE', 540, 330, (gt - tc + 0.1) / 0.2, ST['accent'], 140, -6)


def barreaux(c, x0=-200, x1=W + 200):
    for x in range(int(x0) + 60, int(x1), 150):
        c.drawRect(skia.Rect.MakeLTRB(x - 18, -200, x + 18, H + 300), P('#2A2D36'))
        c.drawRect(skia.Rect.MakeLTRB(x - 18, -200, x + 18, H + 300), P(LINE, 'stroke', 4))


def s_pleure(c, lt, gt):
    DC.rue(c, gt)
    S.darkness(c, 0.5, [('spot', (540, 900), 700)])
    info = p3.coureur(c, 540, 2250, 1450, 'mere', gt * 0.4, 0)
    p3.larmes(c, info, gt)
    barreaux(c)
    tp = wt('PLEURAIT')
    if gt > tp - 0.1:
        text(c, 'LE MONSTRE QUI PLEURAIT', 540, 300, 80, '#FFFFFF', LINE, 12)


def s_vraie(c, lt, gt):
    z = 1.15 + 0.12 * ease(lt / 1.2)
    c.save(); c.translate(540, 950); c.scale(z, z); c.translate(-540, -950)
    DC.rue(c, gt)
    S.darkness(c, 0.55, [('spot', (540, 950), 700)])
    info = D.person(c, 540, 2350, 1650, 'mere', 'triste', 'tend', t=gt, blink=False)
    p1.monstrify(c, info, gt, tongue=0.0, teeth=False)
    p3.larmes(c, info, gt)
    c.restore()
    barreaux(c, 400, 900)
    tv = wt('VRAIE')
    if gt > tv - 0.1:
        text(c, 'TA VRAIE', 540, 270, 130, '#FFFFFF', LINE, 14, scale=back_out((gt - tv + 0.1) / 0.2))
        text(c, 'MÈRE', 540, 470, 220, ST['accent'], LINE, 20, scale=back_out((gt - tv) / 0.2))


def s_choix(c, lt, gt):
    murs_blancs(c, gt)
    info = D.person(c, 540, 1830, 1500, 'toi', 'decide', 'bas', t=gt, blink=False)
    tm = wt('MONTRES')
    six_yeux(c, info, gt, clamp((gt - tm) / 0.3) if gt > tm else (1.0 if int(gt * 7) % 9 == 0 else 0))
    S.darkness(c, 0.3, [('spot', (540, 550), 650)])
    S.choice_buttons(c, gt, wt('SEMBLANT') - 0.05, tm - 0.1, 'JE FAIS SEMBLANT', 'MES 6 YEUX', V.end + 0.2)


def _c(word, after=0, nth=1, d=0.08):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'left', False),
    (_c("C'EST"), s_pire, 'up', True),
    (_c('RAPPEL'), s_rappel, 'left', True),
    (_c('ALORS'), s_cours, 'up', True),
    (_c('MAIS'), s_flou, 'left', True),
    (_c('LA', 8), s_grille, 'down', True),
    (_c('ET', 9.5), s_mains, 'left', True),
    (_c('ON'), s_ascenseur, 'down', True),
    (_c('AU'), s_couloir, 'up', True),
    (_c('MOITIÉ'), s_ado, 'left', True),
    (_c('MOITIÉ', nth=2), s_hopital, 'left', True),
    (_c('TA', 17), s_approche, 'up', True),
    (_c('ET', 19.9), s_chez_toi, 'left', True),
    (_c('ET', 22.7), s_etla, 'up', True),
    (_c('TOUT', 23.5, d=0.15), s_revient, 'up', True),
    (_c('TU', 24.6), s_humain, 'left', True),
    (_c('DEPUIS'), s_naissance, 'up', True),
    (_c('QUAND'), s_vole, 'left', True),
    (_c('ET', 29.9), s_cerveau, 'up', True),
    (_c('POUR', 31), s_deux_yeux, 'left', True),
    (_c('MÊME'), s_miroir2, 'up', True),
    (_c('PUIS'), s_famille, 'left', True),
    (_c('AVEC', 36.5), s_mission, 'up', True),
    (_c('SANS'), s_un_deux, 'left', True),
    (_c('MAIS', 40.8), s_matin, 'up', True),
    (_c('TU', 43), s_visages, 'left', True),
    (_c('ALORS', 44.9), s_fui, 'right', True),
    (_c('ET', 46.7), s_absence, 'up', True),
    (_c('ILS', 48.8), s_copie, 'left', True),
    (_c('ET', 50.3), s_pleure, 'up', True),
    (_c("C'ÉTAIT"), s_vraie, 'up', True),
    (_c('TU', 54.1), s_choix, 'left', True),
]


class Final(p2.Sombre):
    def frame(self, c, t):
        super().frame(c, t)
        S.subscribe_cta(c, t, V.end + 0.4)


def build():
    ep = Final(HERE, V, PLAN, END, name='imitateurs_p4',
               key_y={'VRAIMENT', 'LABORATOIRE', 'BLANCHE', 'MÈRE', 'CHÉRI', 'CHEZ', 'TOI.', 'HUMAIN', 'BÉBÉ', 'CERVEAU',
                      'MIROIR', 'MISSION', 'ESPIONNER', 'MATIN', 'VISAGES', 'COPIE', 'SEMBLANT', 'OUBLIÉ', 'VRAIE', 'DEUX'},
               key_r={'PIRE', 'MONSTRES', 'MONSTRE', 'SIX', 'YEUX', 'GRILLE', 'MAINS', 'VOLÉ', 'FUI', 'PLEURAIT', "D'EUX", 'REVIENT'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (cu[14], cu[15]), (cu[31] - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(END)
    drone = (np.sin(2 * np.pi * 44 * t) + 0.5 * np.sin(2 * np.pi * 66.3 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t)) * 0.18
    glitch = sfx._bp(sfx.rng.standard_normal(int(0.4 * SR)), 1000, 6000) * (sfx.rng.random(int(0.4 * SR)) > 0.7) * 2
    tt = sfx._t(1.4)
    bip = np.sin(2 * np.pi * 1200 * tt) * ((tt % 0.7) < 0.08) * 0.15  # moniteur cardiaque
    ev = [(0.0, drone, 0.5), (0.0, 'impact', 0.8), (0.1, 'heartbeat', 0.5), (wt('PIRE') - 0.1, 'impact', 0.5),
          (cu[2] + 0.05, 'ding', 0.4), (wt('MONSTRES') - 0.05, 'pop', 0.5),
          (cu[4] + 0.05, glitch, 0.6), (cu[4] + 0.05, sfx.whoosh(0.8, 120, 600), 0.4),
          (cu[5] + 0.3, 'impact', 0.9), (cu[5] + 0.32, L['thud'](), 0.9),
          (wt('MAINS') - 0.15, L['growl'](0.6), 0.3), (wt('MAINS') - 0.1, L['thud'](), 0.7), (wt('MAINS'), L['thud'](), 0.6),
          (cu[7] + 0.1, L['wind'](1.4), 0.4)]
    for k in range(5):
        ev.append((cu[7] + 0.2 + k * 0.3, L['tick'](), 0.5))
    ev += [(cu[10] + 0.05, bip, 0.6), (cu[11] + 0.05, bip, 0.4),
           (cu[14] + 0.02, 'impact', 1.0), (cu[14] + 0.1, 'heartbeat', 0.9), (cu[14] + 0.9, 'heartbeat', 0.8),
           (wt('HUMAIN') - 0.1, 'impact', 0.6), (cu[16] + 0.05, bip, 0.5), (wt('VOLÉ') - 0.1, 'impact', 0.5),
           (cu[18] + 0.05, glitch, 0.6), (cu[19] + 0.3, sfx.whoosh(0.8, 200, 900), 0.4),
           (cu[20] + 0.1, glitch, 0.4), (wt('ESPIONNER') - 0.1, 'pop', 0.5),
           (wt("D'EUX") - 0.3, 'impact', 0.7), (cu[24] + 0.05, glitch, 0.6), (cu[25] + 0.05, glitch, 0.5),
           (wt('COPIE') - 0.1, 'impact', 0.5), (cu[29] + 0.05, 'heartbeat', 0.6),
           (wt('VRAIE') - 0.1, 'impact', 0.9), (wt('VRAIE'), 'heartbeat', 0.7),
           (wt('SEMBLANT') - 0.05, 'pop', 0.6), (wt('MONTRES') - 0.1, 'pop', 0.6),
           (V.end + 0.2, 'ding', 0.4), (V.end + 0.4, 'pop', 0.6), (V.end + 0.5, 'ting', 0.5)]
    return ev


def couvertures(ep, scale=2):
    from PIL import Image
    surf = skia.Surface(W * scale, H * scale); c = surf.getCanvas(); c.scale(scale, scale)
    s_hook(c, 0.6, 0.6)
    p2.grade(c, 0)
    S.pill(c, 'PARTIE 4', 110)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 60 * scale, W * scale, 1500 * scale)).save(os.path.join(HERE, 'couverture_3x4.png'))
    s2 = skia.Surface(1920 * scale, 1080 * scale); c2 = s2.getCanvas(); c2.scale(scale, scale)
    c2.drawRect(skia.Rect.MakeLTRB(0, 0, 1920, 1080), P('#141B38'))
    c2.save(); c2.translate(1280, 0); c2.scale(1080 / 1920 / scale, 1080 / 1920 / scale); c2.drawImage(img, 0, 0); c2.restore()
    c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
    text(c2, 'TU TE SOUVIENS', 120, 470, 130, '#FFFFFF', LINE, 16, align='left')
    text(c2, 'DE QUI TU ES', 120, 680, 190, ST['key'], LINE, 20, align='left')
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
