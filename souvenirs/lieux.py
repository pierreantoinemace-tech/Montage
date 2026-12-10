"""Décors détaillés de la série LES SOUVENIRS + finition image (lumière, profondeur, étalonnage)."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'survie'))
import skia
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, LINE
from persos import col, teinte

OR = '#FFC94A'


def halo(c, x, y, r, colr, a=120, add=False):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col(colr, int(a)), col(colr, 0)]))
    if add:
        p.setBlendMode(skia.BlendMode.kScreen)
    c.drawCircle(x, y, r, p)


def vgrad(c, rect, cols, pos=None):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, rect.top()), (0, rect.bottom())], [col(x) for x in cols], pos))
    c.drawRect(rect, p)


def flou(c, s, fn):
    c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(s, s)))
    fn(); c.restore()


def parquet(c, y0, coul='#9A6A44'):
    vgrad(c, skia.Rect.MakeLTRB(-300, y0, W + 300, H + 400), [teinte(coul, 0.05), teinte(coul, -0.2)])
    for k in range(-12, 24):  # lames en perspective
        c.drawLine(540 + (k - 6) * 40, y0, 540 + (k - 6) * 200, H + 400, P(teinte(coul, -0.3), 'stroke', 3, a=150))
    for k in range(6):
        y = y0 + (k + 1) ** 1.7 * 25
        c.drawLine(-300, y, W + 300, y, P(teinte(coul, -0.3), 'stroke', 2, a=90))
    c.drawLine(-300, y0, W + 300, y0, P(LINE, 'stroke', 6))


def mur(c, y1, coul, motif=None):
    vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, y1), [teinte(coul, 0.08), teinte(coul, -0.08)])
    if motif == 'rayures':
        for k in range(-3, 16):
            c.drawRect(skia.Rect.MakeLTRB(k * 90, -300, k * 90 + 40, y1), P(teinte(coul, -0.05), a=160))
    elif motif == 'fleurs':
        for k in range(-2, 13):
            for j in range(10):
                x, y = k * 100 + (50 if j % 2 else 0), 60 + j * 130
                for a in range(4):
                    c.drawCircle(x + math.cos(a * math.pi / 2) * 9, y + math.sin(a * math.pi / 2) * 9, 7, P(teinte(coul, -0.07)))
    c.drawRect(skia.Rect.MakeLTRB(-300, y1 - 60, W + 300, y1), P(teinte(coul, -0.25)))  # plinthe
    c.drawLine(-300, y1 - 60, W + 300, y1 - 60, P(LINE, 'stroke', 4))


def ampoule(c, x, y, gt, fil=250, coul='#FFE6A6'):
    c.drawLine(x, y - fil, x, y - 30, P(LINE, 'stroke', 4))
    halo(c, x, y, 260, coul, 110, add=True)
    shape(c, rrect(x - 16, y - 40, 32, 22, 4), '#6B5A40', 3)
    shape(c, oval(x, y, 26, 32), '#FFF3C4', 3)
    c.drawLine(x - 8, y - 8, x + 8, y - 8, P('#E0A82E', 'stroke', 3))


# ------------------------------------------------------------------ billes / bocaux de souvenirs
def bocal(c, x, y, s, coul, gt, label=None, prix=None, seed=0, scene=None):
    rnd = random.Random(seed)
    halo(c, x, y - 40 * s, 140 * s, coul, 90, add=True)
    shape(c, rrect(x - 55 * s, y - 120 * s, 110 * s, 130 * s, 26 * s), '#DDEFF5', 4)
    c.drawPath(rrect(x - 55 * s, y - 120 * s, 110 * s, 130 * s, 26 * s), P('#FFFFFF', a=60))
    b = (x, y - 52 * s + math.sin(gt * 2 + seed) * 4 * s, 34 * s)
    bille(c, *b, coul, gt, scene, seed)
    shape(c, rrect(x - 40 * s, y - 140 * s, 80 * s, 26 * s, 8 * s), '#8C6A3E', 3)  # couvercle
    c.drawLine(x - 40 * s, y - 100 * s, x - 40 * s, y - 20 * s, P('#FFFFFF', 'stroke', 5 * s, a=120))
    if label:
        shape(c, rrect(x - 62 * s, y + 18 * s, 124 * s, 58 * s, 6 * s), '#F7EEDC', 3)
        text(c, label, x, y + 40 * s, 16 * s, LINE)
        if prix:
            text(c, prix, x, y + 66 * s, 22 * s, '#B3261E' if prix.startswith('2 ') else LINE)


def bille(c, x, y, r, coul, gt, scene=None, seed=0):
    halo(c, x, y, r * 2.4, coul, 120, add=True)
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x - r * 0.3, y - r * 0.35), r * 1.4, [col('#FFFFFF'), col(coul), col(teinte(coul, -0.25))], [0.0, 0.5, 1.0]))
    c.drawCircle(x, y, r, p)
    c.save(); clip = skia.Path(); clip.addCircle(x, y, r * 0.86); c.clipPath(clip, doAntiAlias=True)
    if scene:
        scene(c, x, y, r, gt)
    else:
        rnd = random.Random(seed)
        for k in range(3):
            a = gt * (0.8 + k * 0.3) + rnd.random() * 6
            c.drawCircle(x + math.cos(a) * r * 0.35, y + math.sin(a) * r * 0.35, r * 0.25, P('#FFFFFF', a=90))
    c.restore()
    c.drawCircle(x, y, r, P(LINE, 'stroke', max(2, r * 0.06)))
    c.drawPath(oval(x - r * 0.35, y - r * 0.5, r * 0.22, r * 0.12), P('#FFFFFF', a=210))


ETIQ = [('1ER BAISER', '3 000 €'), ('VACANCES 2009', '450 €'), ('NAISSANCE', '90 000 €'), ('LE BAC', '800 €'), ('NOËL 98', '1 200 €'),
        ('PREMIER VÉLO', '600 €'), ('MARIAGE', '25 000 €'), ('LUNDI MATIN', '2 €'), ('PREMIER CHIEN', '4 000 €'), ('FOU RIRE', '350 €')]
TEINTES = ['#FFC94A', '#7FD3FF', '#FF8FB1', '#9BE38A', '#C9A2FF']


def etagere(c, y, x0, x1, gt, n, s=1.0, seed=0, labels=True):
    shape(c, rrect(x0, y, x1 - x0, 26, 6), '#7A4E2E', 5)
    c.drawRect(skia.Rect.MakeLTRB(x0, y + 26, x1, y + 40), P('#000000', a=50))
    for k in range(n):
        x = x0 + (k + 0.5) * (x1 - x0) / n
        i = (seed + k) % len(ETIQ)
        bocal(c, x, y, s, TEINTES[(seed + k) % 5], gt, ETIQ[i][0] if labels else None, ETIQ[i][1] if labels else None, seed=seed + k)


def boutique(c, gt, cam=0.0):
    """Intérieur de la boutique MÉMORIA : boiseries, étagères de bocaux, comptoir, caisse en laiton, ampoules."""
    c.save(); c.translate(-cam, 0)
    mur(c, 1500, '#3E2E52', 'rayures')
    for x in (-60, 1140):  # boiseries
        shape(c, rrect(x - 70, 200, 140, 1300, 10), '#5A3A26', 5)
    shape(c, rrect(260, 120, 560, 130, 20), '#2A1E36', 6)  # enseigne néon
    halo(c, 540, 185, 400, '#FF8FB1', 90, add=True)
    text(c, 'MÉMORIA', 540, 220, 96, '#FFD6E5', '#FF5A9A', 6)
    for k, y in enumerate((520, 820, 1120)):
        etagere(c, y, 40, 1040, gt, 5, 1.0, seed=k * 5)
    for x in (230, 850):
        ampoule(c, x, 380, gt, 400)
    parquet(c, 1500, '#8A5A3A')
    c.restore()


def comptoir(c, x0, x1, y, gt):
    shape(c, rrect(x0, y, x1 - x0, 520, 16), '#6B4226', 6)
    shape(c, rrect(x0 - 20, y - 30, x1 - x0 + 40, 50, 12), '#8C5A3C', 6)
    for k in range(4):
        shape(c, rrect(x0 + 30 + k * (x1 - x0 - 60) / 4, y + 60, (x1 - x0 - 60) / 4 - 20, 380, 10), '#5A3720', 3)
    cx = x1 - 170  # caisse enregistreuse en laiton
    shape(c, rrect(cx - 110, y - 190, 220, 160, 16), '#C9A24A', 5)
    shape(c, rrect(cx - 80, y - 250, 160, 70, 10), '#E0BE6A', 4)
    text(c, '480 000', cx, y - 205, 34, '#2A1E14')
    for k in range(3):
        for j in range(4):
            c.drawCircle(cx - 70 + j * 46, y - 150 + k * 38, 14, P('#F7EEDC')); c.drawCircle(cx - 70 + j * 46, y - 150 + k * 38, 14, P(LINE, 'stroke', 2))


def appart(c, gt, nuit=False):
    """Salon-cuisine de ta mère : papier peint, fenêtre, bibliothèque, lampe, cadres."""
    mur(c, 1450, '#E9D7B8', 'fleurs')
    shape(c, rrect(620, 300, 380, 470, 12), '#1B2547' if nuit else '#A9D8EE', 10)  # fenêtre
    if nuit:
        for k in range(10):
            c.drawRect(skia.Rect.MakeXYWH(650 + (k * 37) % 330, 520 + (k * 53) % 200, 22, 30), P('#FFD27A'))
        c.drawCircle(900, 380, 30, P('#FFF3C4'))
    else:
        shape(c, poly([(620, 770), (700, 600), (790, 700), (880, 560), (1000, 770)]), '#7FA8C8', 0)
    c.drawLine(810, 300, 810, 770, P('#F4EEE4', 'stroke', 14)); c.drawLine(620, 535, 1000, 535, P('#F4EEE4', 'stroke', 14))
    for s in (590, 1000):  # rideaux
        shape(c, rrect(s - 40, 270, 80, 560, 30), '#B85C4A', 5)
    shape(c, rrect(40, 380, 300, 960, 8), '#7A4E2E', 6)  # bibliothèque
    for k in range(4):
        y = 460 + k * 230
        c.drawRect(skia.Rect.MakeLTRB(55, y + 150, 325, y + 170), P('#5A3720'))
        for j in range(7):
            hh = 110 + (j * 17 + k * 7) % 40
            shape(c, rrect(65 + j * 36, y + 150 - hh, 30, hh, 4), ['#B3261E', '#3D6FA8', '#5E8C61', '#E0A243', '#9C5D8F'][(j + k) % 5], 2)
    for k, (x, y) in enumerate(((430, 420), (480, 600))):  # cadres photo
        shape(c, rrect(x - 50, y - 60, 100, 120, 6), '#C9A06A', 5)
        c.drawRect(skia.Rect.MakeXYWH(x - 38, y - 48, 76, 96), P('#E8DCC8'))
    c.drawLine(1010, 830, 1010, 1300, P(LINE, 'stroke', 8))  # lampe sur pied
    shape(c, poly([(950, 830), (1070, 830), (1040, 740), (980, 740)]), '#F2D27A', 5)
    halo(c, 1010, 800, 420, '#FFE6A6', 120 if nuit else 60, add=True)
    parquet(c, 1450)


def table(c, y, x0=60, x1=1020, assiettes=(), nappe='#F4EEE4'):
    shape(c, rrect(x0, y, x1 - x0, 60, 14), nappe, 6)
    c.drawRect(skia.Rect.MakeLTRB(x0, y + 60, x1, y + 260), P(teinte(nappe, -0.1)))
    c.drawRect(skia.Rect.MakeLTRB(x0, y + 60, x1, y + 260), P(LINE, 'stroke', 5))
    for k in range(6):
        c.drawLine(x0 + k * (x1 - x0) / 6, y + 60, x0 + k * (x1 - x0) / 6 + 20, y + 260, P(teinte(nappe, -0.2), 'stroke', 3))
    for x in assiettes:
        shape(c, oval(x, y + 10, 90, 22), '#FFFFFF', 4)


def chambre_enfant(c, gt, nuit=True):
    mur(c, 1450, '#2E3D6B' if nuit else '#9FC3E8')
    for k in range(25):  # étoiles phosphorescentes au mur
        rnd = random.Random(k)
        x, y = rnd.uniform(0, W), rnd.uniform(80, 1200)
        c.drawCircle(x, y, 6, P('#E8FF9A', a=170))
    shape(c, rrect(120, 360, 260, 340, 10), '#F2C14E', 6)  # poster fusée
    shape(c, poly([(250, 420), (300, 560), (200, 560)]), '#E8452C', 4); shape(c, rrect(225, 560, 50, 90, 10), '#FFFFFF', 3)
    shape(c, rrect(560, 1180, 520, 230, 30), '#5A3A26', 6)  # lit
    shape(c, rrect(560, 1100, 160, 120, 40), '#FFFFFF', 5)
    parquet(c, 1450, '#7A5A44')
    halo(c, 900, 1000, 500, '#FFE6A6', 50, add=True)


def commode(c, x, y, ouvert=0.0):
    shape(c, rrect(x, y, 600, 420, 14), '#8C5A3C', 6)
    for k in range(3):
        dy = 30 + k * 130
        off = ouvert * 140 if k == 0 else 0
        shape(c, rrect(x + 30, y + dy + off, 540, 110, 10), '#A87048', 5)
        shape(c, oval(x + 300, y + dy + 55 + off, 26, 12), '#E0BE6A', 3)


def hopital(c, gt):
    mur(c, 1450, '#D8E8EC')
    shape(c, rrect(600, 260, 420, 520, 8), '#BFE3F2', 8)  # fenêtre avec stores
    for k in range(10):
        c.drawRect(skia.Rect.MakeLTRB(600, 270 + k * 52, 1020, 290 + k * 52), P('#F4F8FA'))
    for k in range(6):  # lumière des stores sur le sol
        shape(c, poly([(560 + k * 70, 1460), (600 + k * 70, 1460), (520 + k * 110, 1900), (450 + k * 110, 1900)]), '#FFFFFF', 0)
    shape(c, rrect(80, 420, 230, 180, 14), '#2C3446', 6)  # moniteur
    pts = []
    for k in range(50):
        xx = 95 + k * 4; ph = (xx - gt * 200) % 90
        pts.append((xx, 520 - (50 if 40 < ph < 45 else (-20 if 45 <= ph < 50 else 0))))
    c.drawPath(poly(pts, False), P('#3FB950', 'stroke', 5))
    c.drawLine(380, 1450, 380, 520, P('#9AA3AD', 'stroke', 8)); shape(c, rrect(340, 500, 80, 120, 30), '#DDEFF5', 4)  # perfusion
    parquet(c, 1450, '#C9D3D8')


def rue_nuit(c, gt, cam=0.0):
    vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, 1500), ['#0B1030', '#1E1A44', '#2E2052'])
    rnd = random.Random(4)
    for _ in range(60):
        c.drawCircle(rnd.uniform(0, W), rnd.uniform(0, 400), rnd.uniform(1, 2.5), P('#FFFFFF', a=rnd.randint(80, 200)))
    c.save(); c.translate(-cam, 0)
    for k, (x, w, h, cc) in enumerate(((-100, 320, 1100, '#2A2548'), (900, 360, 1200, '#2E2850'))):  # immeubles voisins
        shape(c, rrect(x, 1500 - h, w, h, 6), cc, 5)
        for j in range(12):
            if (j * 7 + k) % 3:
                c.drawRect(skia.Rect.MakeXYWH(x + 40 + (j % 3) * 90, 1500 - h + 80 + (j // 3) * 200, 50, 80), P('#FFD27A', a=200))
    shape(c, rrect(170, 420, 740, 1080, 10), '#3E2E52', 6)  # façade de la boutique
    shape(c, rrect(230, 470, 620, 140, 16), '#1A1428', 5)
    halo(c, 540, 540, 450, '#FF8FB1', 130, add=True)
    text(c, 'MÉMORIA', 540, 580, 100, '#FFD6E5', '#FF5A9A', 6)
    shape(c, rrect(230, 680, 620, 620, 10), '#1A1428', 6)  # vitrine
    halo(c, 540, 990, 500, OR, 140, add=True)
    c.restore()
    vgrad(c, skia.Rect.MakeLTRB(-300, 1500, W + 300, H + 400), ['#1A1830', '#0B0A18'])  # trottoir mouillé
    halo(c, 540 - cam, 1650, 380, OR, 60, add=True)  # reflet de la vitrine dans les flaques
    for k in range(40):  # pluie
        x = (k * 97 + gt * 600) % (W + 200) - 100
        y = (k * 173 + gt * 1800) % (H + 200) - 100
        c.drawLine(x, y, x - 10, y + 50, P('#9FB4E0', 'stroke', 2, a=120))


# ------------------------------------------------------------------ finition
def finition(c, chaleur=0.5, vignette=170):
    p = skia.Paint(Color=skia.Color(255, 190, 120, int(28 * chaleur))); p.setBlendMode(skia.BlendMode.kSoftLight)
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    vg = skia.Paint(AntiAlias=True)
    vg.setShader(skia.GradientShader.MakeRadial((540, 900), 1300, [skia.Color(0, 0, 0, 0), skia.Color(10, 6, 20, vignette)], [0.5, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), vg)
