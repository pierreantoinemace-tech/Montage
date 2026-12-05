"""Décors détaillés de la série LES IMITATEURS (réutilisables). Coordonnées 1080x1920."""
import math, os, random, sys
SURVIE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'survie')
sys.path.insert(0, SURVIE)
import skia
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, LINE, ST


def glow(c, x, y, r, colr='#FFE9A6', a=60):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [D.col(colr, a), D.col(colr, 0)]))
    c.drawCircle(x, y, r, p)


# ------------------------------------------------------------------ intérieur
def salon(c, gt, nuit=True):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#EAD9B8'))
    for k in range(-4, 20):  # papier peint à motifs
        x = k * 90
        c.drawLine(x, 0, x, 1350, P('#E0C99E', 'stroke', 28))
        for j in range(8):
            c.drawCircle(x + 45, 80 + j * 165, 7, P('#D6B98A'))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1150, W + 200, 1350), P('#C9A97A'))  # soubassement
    c.drawLine(-200, 1150, W + 200, 1150, P('#8C6A3E', 'stroke', 12))
    # fenêtre avec rideaux
    shape(c, rrect(610, 330, 360, 420, 10), '#1B2547' if nuit else '#BFE3F2', 8)
    if nuit:
        c.drawCircle(880, 420, 34, P('#FFF3C4'))
        for k in range(8):
            c.drawCircle(650 + k * 40, 380 + (k * 37) % 120, 3, P('#FFFFFF'))
    c.drawLine(790, 330, 790, 750, P(LINE, 'stroke', 8)); c.drawLine(610, 540, 970, 540, P(LINE, 'stroke', 8))
    for (x0, x1) in ((560, 650), (930, 1020)):
        cur = skia.Path(); cur.moveTo(x0, 300); cur.lineTo(x1, 300); cur.quadTo(x1 - 10, 600, x1 + 10, 800); cur.lineTo(x0 - 10, 800); cur.quadTo(x0 + 10, 600, x0, 300); cur.close()
        shape(c, cur, '#B3261E', 5)
    c.drawLine(540, 300, 1040, 300, P('#6B4E2E', 'stroke', 10))
    # cadres photo de famille
    for k, (x, y, w, h) in enumerate(((90, 330, 200, 150), (320, 300, 140, 180), (110, 520, 150, 120))):
        shape(c, rrect(x, y, w, h, 6), '#C9A24A', 6)
        c.drawRect(skia.Rect.MakeXYWH(x + 14, y + 14, w - 28, h - 28), P('#EADBC0'))
        for j in range(2 if k != 1 else 1):
            c.drawCircle(x + w / 2 + (j - 0.5) * 40 * (k != 1), y + h / 2, 18, P(ST['skin'])); c.drawCircle(x + w / 2 + (j - 0.5) * 40 * (k != 1), y + h / 2, 18, P(LINE, 'stroke', 3))
    # horloge murale
    shape(c, oval(420, 600, 70, 70), '#FFFFFF', 6)
    a = gt * 2
    c.drawLine(420, 600, 420 + math.cos(a) * 50, 600 + math.sin(a) * 50, P(LINE, 'stroke', 5))
    c.drawLine(420, 600, 420 + 30, 600 - 10, P(LINE, 'stroke', 7))
    # buffet + lampe
    shape(c, rrect(40, 900, 380, 260, 10), '#8C5A3C', 7)
    for k in range(2):
        shape(c, rrect(60 + k * 180, 960, 160, 170, 6), '#7A4E32', 4)
        c.drawCircle(200 + k * 180 - 120 + 100, 1045, 8, P('#F2C14E'))
    c.drawLine(330, 900, 330, 780, P(LINE, 'stroke', 8))
    shape(c, poly([(270, 790), (390, 790), (360, 720), (300, 720)]), '#F2D27A', 5)
    glow(c, 330, 780, 260)
    shape(c, rrect(90, 860, 70, 45, 6), '#3D6FA8', 4)  # vase
    for k in range(3):
        c.drawLine(125, 860, 105 + k * 20, 800, P('#5E8C61', 'stroke', 6))
    # plante
    shape(c, rrect(930, 1060, 120, 110, 12), '#C0582E', 5)
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * 0.35
        c.drawPath(oval(990 + math.cos(a) * 70, 1000 + math.sin(a) * 60, 26, 60), P('#3E7A4A'))
    # sol + tapis
    c.drawRect(skia.Rect.MakeLTRB(-200, 1350, W + 200, H + 300), P('#B58B5A'))
    for k in range(-4, 20):
        c.drawLine(k * 140, 1350, k * 140 - 200, H + 300, P('#A07A4C', 'stroke', 5))
    c.drawLine(-200, 1350, W + 200, 1350, P(LINE, 'stroke', 6))
    shape(c, oval(540, 1700, 520, 150), '#7A2E3A', 6)
    c.drawPath(oval(540, 1700, 430, 110), P('#E8C16A', 'stroke', 8))
    # suspension
    c.drawLine(540, -10, 540, 140, P(LINE, 'stroke', 5))
    shape(c, poly([(470, 200), (610, 200), (580, 140), (500, 140)]), '#3A4552', 5)
    glow(c, 540, 220, 380, a=70)


def table_diner(c, y=1450, assiettes=(200, 540, 880)):
    shape(c, rrect(-40, y, 1160, 90, 12), '#FFFFFF', 7)
    for k in range(-6, 14):
        c.drawLine(k * 80, y + 5, k * 80 + 40, y + 85, P('#E8452C', 'stroke', 10, a=110))
    c.drawRect(skia.Rect.MakeLTRB(-40, y + 90, 1120, H + 300), P('#8C6A3E'))
    for x in assiettes:
        shape(c, oval(x, y + 10, 120, 34), '#FFFFFF', 5)
        for k in range(6):
            c.drawPath(oval(x - 40 + k * 16, y - 2 + (k % 2) * 6, 30, 10), P('#F2C14E'))
        c.drawLine(x + 140, y - 20, x + 150, y + 30, P('#AAAAAA', 'stroke', 6))
    shape(c, rrect(600, y - 110, 50, 120, 10), '#9CC3D6', 4)  # carafe
    shape(c, rrect(380, y - 70, 40, 80, 6), '#B3261E', 3)  # bouteille de sauce


# ------------------------------------------------------------------ extérieur
def ciel_nuit(c, top=-200, bottom=1300, seed=3):
    D.sky(c, skia.Rect.MakeLTRB(-200, top, W + 200, bottom), 'nuit')
    rnd = random.Random(seed)
    for k in range(70):
        c.drawCircle(rnd.uniform(0, W), rnd.uniform(0, 700), rnd.uniform(1.5, 3.5), P('#FFFFFF', a=rnd.randint(110, 255)))
    glow(c, 860, 230, 200, '#FFF3C4', 50)
    shape(c, oval(860, 230, 70, 70), '#FFF3C4', 4)
    c.drawCircle(885, 215, 60, P('#141B38'))


def voiture(c, x, y, s, colr='#3D6FA8'):
    shape(c, rrect(x - 200 * s, y - 90 * s, 400 * s, 90 * s, 30 * s), colr, 6)
    shape(c, poly([(x - 120 * s, y - 90 * s), (x - 70 * s, y - 160 * s), (x + 90 * s, y - 160 * s), (x + 140 * s, y - 90 * s)]), colr, 6)
    shape(c, poly([(x - 95 * s, y - 95 * s), (x - 60 * s, y - 145 * s), (x + 5 * s, y - 145 * s), (x + 5 * s, y - 95 * s)]), '#1A2540', 4)
    shape(c, poly([(x + 20 * s, y - 95 * s), (x + 20 * s, y - 145 * s), (x + 85 * s, y - 145 * s), (x + 115 * s, y - 95 * s)]), '#1A2540', 4)
    for wx in (x - 120 * s, x + 120 * s):
        shape(c, oval(wx, y, 42 * s, 42 * s), '#1A1A1A', 5)
        c.drawCircle(wx, y, 16 * s, P('#888888'))
    c.drawCircle(x + 190 * s, y - 60 * s, 10 * s, P('#FFE9A6'))


def poubelle(c, x, y, s=1.0):
    shape(c, rrect(x - 50 * s, y - 140 * s, 100 * s, 140 * s, 10 * s), '#3E7A4A', 5)
    shape(c, rrect(x - 58 * s, y - 160 * s, 116 * s, 26 * s, 8 * s), '#2C5A3A', 5)


def chat(c, x, y, gt):
    shape(c, oval(x, y, 40, 26), '#111111', 0)
    c.drawCircle(x + 34, y - 26, 22, P('#111111'))
    c.drawPath(poly([(x + 18, y - 40), (x + 24, y - 64), (x + 34, y - 44)]), P('#111111'))
    c.drawPath(poly([(x + 36, y - 44), (x + 46, y - 64), (x + 52, y - 40)]), P('#111111'))
    p = skia.Path(); p.moveTo(x - 38, y); p.quadTo(x - 80, y - 10 + math.sin(gt * 3) * 20, x - 70, y - 60)
    c.drawPath(p, P('#111111', 'stroke', 10))
    if (gt % 3.0) > 0.15:
        c.drawCircle(x + 27, y - 28, 5, P('#C8FF5A')); c.drawCircle(x + 42, y - 28, 5, P('#C8FF5A'))


def rue(c, gt, seed=3):
    ciel_nuit(c, seed=seed)
    bat = ((-40, 300, 560, '#4B4766', 'PHARMACIE'), (270, 260, 680, '#3E3A58', None), (540, 280, 600, '#46425E', 'TABAC'), (830, 300, 640, '#3A3650', None))
    for k, (x, w, h, colr, enseigne) in enumerate(bat):
        shape(c, rrect(x, 1300 - h, w, h, 6), colr, 6)
        shape(c, rrect(x - 6, 1300 - h - 20, w + 12, 30, 4), '#2A2638', 4)  # corniche
        for j in range(2):
            for i in range(2):
                lit = (k + i + j) % 3 == 0
                wx, wy = x + 40 + i * (w / 2 - 20), 1300 - h + 60 + j * 170
                shape(c, rrect(wx, wy, w / 2 - 70, 120, 6), '#F2D27A' if lit else '#1A1E33', 4)
                if lit:
                    glow(c, wx + (w / 2 - 70) / 2, wy + 60, 120, a=40)
                c.drawRect(skia.Rect.MakeXYWH(wx - 6, wy + 120, w / 2 - 58, 10), P('#2A2638'))
        if enseigne == 'PHARMACIE':  # croix verte qui clignote
            on = int(gt * 2) % 2 == 0
            cx, cy = x + w / 2, 1300 - 150
            for (dx, dy, ww, hh) in ((-18, -50, 36, 100), (-50, -18, 100, 36)):
                c.drawRect(skia.Rect.MakeXYWH(cx + dx, cy + dy, ww, hh), P('#2EE06B' if on else '#1E6B3A'))
            if on:
                glow(c, cx, cy, 180, '#2EE06B', 60)
        if enseigne == 'TABAC':
            cx, cy = x + w / 2, 1300 - 160
            shape(c, poly([(cx, cy - 60), (cx + 40, cy), (cx, cy + 60), (cx - 40, cy)]), '#C0283A', 5)
            text(c, 'TABAC', cx, cy + 12, 30, '#FFFFFF')
        if k == 1:  # affiches
            shape(c, rrect(x + 30, 1300 - 330, 90, 130, 4), '#E8452C', 3)
            shape(c, rrect(x + 140, 1300 - 320, 90, 120, 4), '#F2C14E', 3)
            text(c, '?', x + 75, 1300 - 240, 70, '#FFFFFF')
    # trottoir, caniveau, route
    c.drawRect(skia.Rect.MakeLTRB(-200, 1300, W + 200, 1400), P('#5A5868'))
    for k in range(-2, 14):
        c.drawLine(k * 110, 1300, k * 110, 1400, P('#4A4858', 'stroke', 4))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1400, W + 200, H + 300), P('#2A2838'))
    for k in range(-2, 8):
        c.drawRect(skia.Rect.MakeXYWH(k * 260, 1680, 140, 18), P('#CFCAB8', a=150))
    c.drawLine(-200, 1300, W + 200, 1300, P(LINE, 'stroke', 6))
    c.drawLine(-200, 1400, W + 200, 1400, P(LINE, 'stroke', 5))
    shape(c, oval(760, 1560, 70, 18), '#3A3848', 4)  # plaque d'égout
    for x in (120, 960):  # lampadaires
        c.drawLine(x, 1400, x, 760, P('#111111', 'stroke', 16))
        c.drawLine(x, 770, x + (40 if x < 500 else -40), 740, P('#111111', 'stroke', 12))
        c.drawCircle(x + (40 if x < 500 else -40), 750, 24, P('#FFE9A6'))
        glow(c, x + (40 if x < 500 else -40), 750, 330, a=55)
    poubelle(c, 300, 1390)
    voiture(c, 760, 1500, 0.8, '#7A2E3A')
    chat(c, 450, 735, gt)


def maison_dehors(c, gt, lit=True):
    ciel_nuit(c, bottom=1500, seed=8)
    shape(c, rrect(-60, 420, 1200, 1300, 6), '#6E6A80', 8)  # façade
    for k in range(18):
        c.drawLine(-60, 450 + k * 70, 1140, 450 + k * 70, P('#5E5A70', 'stroke', 4))
    shape(c, poly([(-100, 440), (540, 180), (1180, 440)]), '#3A2E3E', 8)  # toit
    c.drawLine(1000, 440, 1000, 1700, P('#3A3848', 'stroke', 18))  # gouttière
    return None


def fenetre(c, x0, y0, x1, y1, inside, gt, frame='#E9E4DA', bars=True, rebord=True):
    """Fenêtre vue de l'extérieur : on dessine `inside(c)` clippé dans le cadre, puis vitre, croisillon, rebord."""
    r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
    c.save(); c.clipRect(r)
    inside(c)
    c.drawRect(r, P('#9CC3D6', a=40))
    for k in range(3):
        xx = x0 + 60 + k * (x1 - x0) / 3
        c.drawPath(poly([(xx, y1), (xx + 50, y1), (xx + 260, y0), (xx + 210, y0)]), P('#FFFFFF', a=28))
    c.restore()
    c.drawRect(r, P(frame, 'stroke', 26))
    c.drawRect(r, P(LINE, 'stroke', 6))
    if bars:
        c.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, P(frame, 'stroke', 18))
        c.drawLine(x0, (y0 + y1) / 2, x1, (y0 + y1) / 2, P(frame, 'stroke', 18))
    if not rebord:
        return
    shape(c, rrect(x0 - 40, y1 + 10, (x1 - x0) + 80, 40, 6), '#BDB6A8', 6)  # rebord
    for k in range(4):  # jardinière
        c.drawCircle(x0 + 40 + k * (x1 - x0) / 4, y1 + 10, 26, P('#3E7A4A'))
        c.drawCircle(x0 + 40 + k * (x1 - x0) / 4, y1 - 4, 10, P('#E8452C'))


def buisson(c, x, y, s=1.0):
    for k in range(5):
        c.drawCircle(x + (k - 2) * 60 * s, y - abs(k - 2) * -10 * s, 80 * s, P('#2C5A3A'))
        c.drawCircle(x + (k - 2) * 60 * s, y - abs(k - 2) * -10 * s, 80 * s, P(LINE, 'stroke', 5))


# ------------------------------------------------------------------ lieux
def parc(c, gt):
    ciel_nuit(c, seed=11)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1250, W + 200, H + 300), P('#1E3A28'))
    for k in range(40):
        rnd = random.Random(k)
        c.drawLine(rnd.uniform(0, W), 1300 + rnd.uniform(0, 600), rnd.uniform(0, W), 1300 + rnd.uniform(0, 600), P('#2C5A3A', 'stroke', 3))
    p = skia.Path(); p.moveTo(380, H + 100); p.quadTo(520, 1500, 540, 1250); p.lineTo(600, 1250); p.quadTo(640, 1500, 760, H + 100); p.close()
    c.drawPath(p, P('#8C7A5A'))
    for (x, y, s) in ((120, 1250, 1.2), (930, 1260, 1.1), (330, 1230, 0.7), (760, 1230, 0.75)):
        c.drawLine(x, y, x, y - 350 * s, P('#3A2418', 'stroke', 44 * s))
        for (dx, dy, r) in ((0, -420, 150), (-80, -360, 110), (80, -360, 110)):
            c.drawCircle(x + dx * s, y + dy * s, r * s, P('#2C5A3A')); c.drawCircle(x + dx * s, y + dy * s, r * s, P(LINE, 'stroke', 5))
    # balançoires
    c.drawLine(820, 1250, 860, 950, P('#555B60', 'stroke', 12)); c.drawLine(1060, 1250, 1020, 950, P('#555B60', 'stroke', 12))
    c.drawLine(850, 950, 1030, 950, P('#555B60', 'stroke', 12))
    sw = math.sin(gt * 1.5) * 25
    c.drawLine(940, 950, 940 + sw, 1150, P('#888888', 'stroke', 4)); c.drawLine(980, 950, 980 + sw, 1150, P('#888888', 'stroke', 4))
    shape(c, rrect(925 + sw, 1145, 70, 16, 4), '#B3261E', 3)
    shape(c, rrect(150, 1460, 280, 36, 8), '#6B4E2E', 5)  # banc
    shape(c, rrect(150, 1400, 280, 28, 8), '#6B4E2E', 5)
    for x in (175, 405):
        c.drawLine(x, 1496, x, 1560, P(LINE, 'stroke', 10))
    c.drawLine(540, 1250, 540, 900, P('#111111', 'stroke', 12))
    c.drawCircle(540, 890, 22, P('#FFE9A6')); glow(c, 540, 890, 300, a=50)


def gare(c, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#2E3442'))
    for k in range(7):  # verrière
        c.drawLine(k * 180 - 40, 0, 540, 520, P('#3E4658', 'stroke', 14))
    c.drawRect(skia.Rect.MakeLTRB(-200, 520, W + 200, 560), P('#1E2330'))
    shape(c, oval(540, 300, 110, 110), '#E9E4DA', 8)  # horloge
    for k in range(12):
        a = k * math.pi / 6
        c.drawLine(540 + math.cos(a) * 85, 300 + math.sin(a) * 85, 540 + math.cos(a) * 100, 300 + math.sin(a) * 100, P(LINE, 'stroke', 5))
    c.drawLine(540, 300, 540, 225, P(LINE, 'stroke', 9)); c.drawLine(540, 300, 595, 330, P(LINE, 'stroke', 9))
    shape(c, rrect(60, 620, 960, 330, 12), '#111111', 6)  # tableau des départs
    text(c, 'DÉPARTS', 160, 690, 50, '#FFD23F', align='left')
    for k, (h, dest) in enumerate((('22:14', 'LYON'), ('22:31', 'LILLE'), ('22:47', 'MARSEILLE'), ('23:05', 'SUPPRIMÉ'))):
        text(c, h, 160, 760 + k * 50, 42, '#FFD23F', align='left')
        text(c, dest, 330, 760 + k * 50, 42, '#E8452C' if dest == 'SUPPRIMÉ' else '#FFD23F', align='left')
    shape(c, rrect(-60, 1000, 1200, 330, 30), '#B3261E', 8)  # train
    for k in range(6):
        shape(c, rrect(10 + k * 180, 1050, 130, 110, 14), '#1A2540', 5)
    c.drawRect(skia.Rect.MakeLTRB(-60, 1200, 1140, 1230), P('#FFFFFF', a=170))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1330, W + 200, H + 300), P('#5A5868'))  # quai
    c.drawRect(skia.Rect.MakeLTRB(-200, 1330, W + 200, 1360), P('#F2C14E'))
    shape(c, rrect(760, 1500, 260, 40, 8), '#555B60', 5)
    for x in (780, 1000):
        c.drawLine(x, 1540, x, 1600, P(LINE, 'stroke', 10))


def bureau(c, gt):
    ciel_nuit(c, seed=21)
    shape(c, rrect(160, 150, 760, 1250, 6), '#2B3A55', 8)
    for j in range(9):
        for i in range(5):
            lit = (i * 7 + j * 3) % 11 == 0
            shape(c, rrect(200 + i * 145, 200 + j * 120, 120, 90, 3), '#F2D27A' if lit else '#16203A', 3)
    shape(c, rrect(300, 1150, 480, 70, 8), '#1E2330', 5)
    text(c, 'BUREAUX', 540, 1205, 54, '#9CC3D6')
    shape(c, rrect(420, 1230, 240, 170, 6), '#9CC3D6', 6)
    c.drawLine(540, 1230, 540, 1400, P(LINE, 'stroke', 6))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1400, W + 200, H + 300), P('#3A3848'))
    c.drawLine(-200, 1400, W + 200, 1400, P(LINE, 'stroke', 6))
    for x in (230, 850):
        shape(c, rrect(x - 90, 1330, 180, 70, 8), '#6B4E2E', 4)
        for k in range(3):
            c.drawCircle(x - 50 + k * 50, 1320, 34, P('#3E7A4A'))
    for k in range(3):  # vélos
        bx = 700 + k * 90
        c.drawCircle(bx, 1500, 30, P(LINE, 'stroke', 5)); c.drawCircle(bx + 60, 1500, 30, P(LINE, 'stroke', 5))
        c.drawLine(bx, 1500, bx + 30, 1460, P(LINE, 'stroke', 5)); c.drawLine(bx + 30, 1460, bx + 60, 1500, P(LINE, 'stroke', 5))


def cinema_salle(c, gt, screen=True):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#1A0F14'))
    for x0, x1 in ((-60, 120), (960, 1140)):  # murs capitonnés
        for k in range(12):
            shape(c, rrect(x0, k * 140, x1 - x0, 130, 14), '#4A1E2A', 3)
    # écran + rideaux
    flick = 0.85 + 0.15 * math.sin(gt * 23) * math.sin(gt * 7)
    scr = skia.Rect.MakeLTRB(150, 170, 930, 640)
    c.drawRect(scr, P(skia.Color(int(170 * flick), int(190 * flick), int(225 * flick))))
    rnd = random.Random(int(gt * 12))
    for k in range(14):
        y = rnd.uniform(180, 630)
        c.drawLine(160, y, 920, y + rnd.uniform(-4, 4), P('#FFFFFF', 'stroke', 2, a=rnd.randint(40, 140)))
    c.drawRect(scr, P(LINE, 'stroke', 8))
    for (x0, x1) in ((100, 200), (880, 980)):
        cur = skia.Path(); cur.moveTo(x0, 120); cur.lineTo(x1, 120); cur.quadTo(x1 - 20, 400, x1 + 10, 700); cur.lineTo(x0 - 10, 700); cur.quadTo(x0 + 20, 400, x0, 120); cur.close()
        shape(c, cur, '#8E1B2B', 5)
        for k in range(4):
            c.drawLine(x0 + 20 + k * 22, 130, x0 + 15 + k * 22, 690, P('#6E1020', 'stroke', 5))
    shape(c, rrect(80, 100, 920, 40, 8), '#6E1020', 5)
    # faisceau du projecteur (vient de derrière nous)
    beam = poly([(500, 2100), (580, 2100), (930, 640), (150, 640)])
    bp = skia.Paint(AntiAlias=True)
    bp.setShader(skia.GradientShader.MakeLinear([(540, 2100), (540, 640)], [D.col('#DCE6FF', 10), D.col('#DCE6FF', 55)]))
    c.drawPath(beam, bp)
    for k in range(10):  # poussière dans le faisceau
        x = 300 + (k * 97 + gt * 30) % 500
        y = 800 + (k * 173) % 900
        c.drawCircle(x, y, 3, P('#FFFFFF', a=120))
    glow(c, 540, 400, 700, '#AFC4FF', 25)
    # rangées de fauteuils
    for r in range(6):
        y = 900 + r * 190
        s = 0.55 + r * 0.12
        n = int(9 - r)
        for k in range(n):
            x = lerp(160, 920, (k + 0.5) / n)
            if abs(x - 540) < 70 * s:
                continue
            shape(c, rrect(x - 50 * s, y - 70 * s, 100 * s, 120 * s, 20 * s), '#8E1B2B', 4)
            shape(c, rrect(x - 55 * s, y + 30 * s, 110 * s, 30 * s, 10 * s), '#6E1020', 3)
    # allée avec veilleuses
    for k in range(8):
        y = 900 + k * 150
        c.drawCircle(540 - 60, y, 6, P('#FFB84A')); c.drawCircle(540 + 60, y, 6, P('#FFB84A'))
    # SORTIE
    for x in (60, 1020):
        shape(c, rrect(x - 70, 780, 140, 60, 6), '#1F8F4A', 4)
        text(c, 'SORTIE', x, 822, 32, '#FFFFFF')
        glow(c, x, 810, 120, '#2EE06B', 50)
    # pop-corn renversé
    shape(c, poly([(640, 1820), (720, 1820), (735, 1720), (625, 1720)]), '#FFFFFF', 4)
    for k in range(4):
        c.drawRect(skia.Rect.MakeXYWH(630 + k * 26, 1722, 12, 96), P('#E8452C'))
    for k in range(9):
        c.drawCircle(700 + k * 30, 1840 + (k % 3) * 12, 12, P('#FFF3C4'))


def telephone(c, gt, x=540, y=900, s=1.0, contact='MAMAN', heure='21:47'):
    shape(c, rrect(x - 300 * s, y - 620 * s, 600 * s, 1240 * s, 80 * s), '#1A1A1A', 10)
    scr = skia.Rect.MakeLTRB(x - 270 * s, y - 590 * s, x + 270 * s, y + 590 * s)
    c.drawRRect(skia.RRect.MakeRectXY(scr, 60 * s, 60 * s), P('#12182A'))
    text(c, heure, x - 210 * s, y - 540 * s, 34 * s, '#FFFFFF', align='left')
    for k in range(3):
        c.drawRect(skia.Rect.MakeXYWH(x + 140 * s + k * 14 * s, y - 552 * s - k * 6 * s, 9 * s, 14 * s + k * 6 * s), P('#FFFFFF'))
    shape(c, rrect(x + 200 * s, y - 562 * s, 46 * s, 22 * s, 5 * s), '#2EE06B', 3)
    c.drawRect(skia.Rect.MakeLTRB(scr.left(), y - 500 * s, scr.right(), y - 360 * s), P('#1E2640'))
    shape(c, oval(x - 180 * s, y - 430 * s, 44 * s, 44 * s), '#E07A5F', 3)
    text(c, 'M', x - 180 * s, y - 415 * s, 44 * s, '#FFFFFF')
    text(c, contact, x - 110 * s, y - 418 * s, 52 * s, '#FFFFFF', align='left')
    c.drawCircle(x - 110 * s + D.measure(contact, 52 * s) + 26 * s, y - 432 * s, 9 * s, P('#2EE06B'))
    return scr
