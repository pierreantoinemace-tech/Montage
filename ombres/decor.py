"""LES OMBRES DU SOIR — accessoires de décor et caméra de cinéma."""
import math, random
import skia
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, LINE
import couches as K
from couches import halo


# ------------------------------------------------------------------ caméra
def camera(lt, dur, cles, gt=0.0, epaule=0.0):
    """cles : liste de (u, x, y, zoom, rot) avec u de 0 à 1 sur la durée du plan. Interpolation douce + tremblé caméra à l'épaule."""
    u = clamp(lt / max(dur, 0.01))
    for a, b in zip(cles, cles[1:]):
        if a[0] <= u <= b[0]:
            k = ease((u - a[0]) / max(b[0] - a[0], 1e-6))
            x, y, z, r = (lerp(a[i], b[i], k) for i in range(1, 5))
            break
    else:
        x, y, z, r = cles[-1][1:]
    if epaule:
        x += (math.sin(gt * 1.7) * 7 + math.sin(gt * 3.3) * 3) * epaule
        y += (math.sin(gt * 2.1 + 1) * 6 + math.sin(gt * 4.1) * 2) * epaule
        r += math.sin(gt * 1.3) * 0.4 * epaule
    return x, y, z, r


# ------------------------------------------------------------------ rue
def lampadaire(c, x, y, h=900, on=True):
    c.drawLine(x, y, x, y - h, P(LINE, 'stroke', 26)); c.drawLine(x, y, x, y - h, P('#2E3550', 'stroke', 16))
    c.drawLine(x, y - h, x + 120, y - h - 40, P(LINE, 'stroke', 16))
    shape(c, poly([(x + 80, y - h - 40), (x + 180, y - h - 40), (x + 160, y - h + 10), (x + 100, y - h + 10)]), '#2E3550', 6)
    if on:
        halo(c, x + 130, y - h + 30, 260, '#FFD27A', 170)
        c.drawCircle(x + 130, y - h + 14, 20, P('#FFF3C4'))
    shape(c, rrect(x - 40, y - 40, 80, 40, 8), '#2E3550', 6)


def banc(c, x, y, w=420):
    shape(c, rrect(x, y - 110, w, 30, 8), '#8C5A3C', 6)
    shape(c, rrect(x, y - 190, w, 26, 8), '#8C5A3C', 6)
    for k in (40, w - 50):
        c.drawRect(skia.Rect.MakeLTRB(x + k, y - 110, x + k + 14, y), P(LINE))


def pot(c, x, y, s=1.0, coul='#E8553E'):
    shape(c, poly([(x - 50 * s, y - 90 * s), (x + 50 * s, y - 90 * s), (x + 36 * s, y), (x - 36 * s, y)]), '#C9733A', 5)
    for k in range(5):
        a = -0.9 + k * 0.45
        c.drawLine(x, y - 90 * s, x + math.sin(a) * 70 * s, y - 90 * s - math.cos(a) * 80 * s, P('#3F7D5A', 'stroke', 8 * s))
        shape(c, oval(x + math.sin(a) * 80 * s, y - 90 * s - math.cos(a) * 95 * s, 20 * s, 20 * s), coul, 3)


def chat(c, x, y, s, gt, coul='#3A3A44'):
    q = math.sin(gt * 2.2) * 25
    p = skia.Path(); p.moveTo(x + 60 * s, y - 10 * s); p.quadTo(x + 140 * s, y - 20 * s + q * s, x + 120 * s, y - 110 * s + q * s)
    c.drawPath(p, P(LINE, 'stroke', 22 * s)); c.drawPath(p, P(coul, 'stroke', 14 * s))
    shape(c, oval(x, y - 60 * s, 70 * s, 65 * s), coul, 5)
    shape(c, oval(x, y - 150 * s, 50 * s, 46 * s), coul, 5)
    for d in (-1, 1):
        shape(c, poly([(x + d * 40 * s, y - 175 * s), (x + d * 18 * s, y - 190 * s), (x + d * 44 * s, y - 220 * s)]), coul, 4)
        c.drawCircle(x + d * 18 * s, y - 155 * s, 7 * s, P('#FFE58A'))


def oiseaux(c, gt, n=5, y0=300, seed=1):
    rnd = random.Random(seed)
    for k in range(n):
        x = (rnd.uniform(0, 1400) + gt * rnd.uniform(40, 90)) % 1500 - 200
        y = y0 + rnd.uniform(-100, 120) + math.sin(gt * 2 + k) * 10
        a = math.sin(gt * 9 + k) * 12
        p = skia.Path(); p.moveTo(x - 24, y - a); p.quadTo(x - 10, y - 10, x, y); p.quadTo(x + 10, y - 10, x + 24, y - a)
        c.drawPath(p, P('#3A2A4A', 'stroke', 5))


def nuages(c, gt, y=400, seed=2, coul='#FFD9B8'):
    rnd = random.Random(seed)
    for k in range(4):
        x = (rnd.uniform(-200, 1200) + gt * 12) % 1600 - 300
        yy = y + rnd.uniform(-150, 150)
        for j in range(4):
            c.drawCircle(x + j * 60, yy - (j % 2) * 30, 60 + (j % 2) * 20, P(coul, a=200))


def guirlande(c, x0, x1, y, gt, n=10):
    p = skia.Path(); p.moveTo(x0, y); p.quadTo((x0 + x1) / 2, y + 120, x1, y)
    c.drawPath(p, P(LINE, 'stroke', 4))
    for k in range(n):
        u = (k + 0.5) / n
        xx = lerp(x0, x1, u)
        yy = y + 120 * 4 * u * (1 - u) * 0.5 * 2 / 2
        on = 0.6 + 0.4 * math.sin(gt * 4 + k)
        halo(c, xx, yy + 14, 60, '#FFE7A0', int(150 * on))
        c.drawCircle(xx, yy + 14, 12, P('#FFE7A0'))


def table_cafe(c, x, y):
    shape(c, oval(x, y - 200, 110, 22), '#F7EEDC', 5)
    c.drawLine(x, y - 200, x, y, P(LINE, 'stroke', 10))
    shape(c, oval(x, y, 60, 12), '#2E3550', 4)
    shape(c, rrect(x - 30, y - 250, 26, 40, 6), '#C9A06A', 3)  # tasse
    for d in (-1, 1):  # chaises
        cx = x + d * 170
        shape(c, rrect(cx - 50, y - 130, 100, 20, 6), '#C2453A', 4)
        c.drawLine(cx - 40, y - 110, cx - 40, y, P(LINE, 'stroke', 6)); c.drawLine(cx + 40, y - 110, cx + 40, y, P(LINE, 'stroke', 6))
        c.drawLine(cx + d * 45, y - 130, cx + d * 55, y - 260, P(LINE, 'stroke', 8))


def auvent(c, x, y, w, c1='#C2453A', c2='#F7EEDC'):
    n = int(w // 70)
    for k in range(n):
        shape(c, poly([(x + k * 70, y), (x + (k + 1) * 70, y), (x + (k + 1) * 70 + 10, y + 110), (x + k * 70 + 10, y + 110)]), c1 if k % 2 == 0 else c2, 4)
    for k in range(n):
        c.drawPath(oval(x + k * 70 + 45, y + 115, 35, 18), P(c1 if k % 2 == 0 else c2))


def vitrine_pain(c, x, y, w, h):
    shape(c, rrect(x, y, w, h, 10), '#FFE9C2', 7)
    for r in range(2):
        c.drawLine(x + 10, y + h * (0.45 + r * 0.42), x + w - 10, y + h * (0.45 + r * 0.42), P('#8C5A3C', 'stroke', 10))
        for k in range(5):
            bx = x + 40 + k * (w - 80) / 4
            by = y + h * (0.38 + r * 0.42)
            if (k + r) % 2:
                shape(c, oval(bx, by, 48, 22), '#D99A4A', 4)
                for j in range(3):
                    c.drawLine(bx - 25 + j * 22, by - 10, bx - 15 + j * 22, by + 10, P('#8C5A2A', 'stroke', 3))
            else:
                shape(c, oval(bx, by - 6, 34, 30), '#C98A3A', 4)
    c.drawPath(poly([(x + 20, y + h - 20), (x + 120, y + 20), (x + 160, y + 20), (x + 60, y + h - 20)]), P('#FFFFFF', a=90))


def velo(c, x, y, s=1.0, coul='#3FA06B', gt=0.0, roule=False):
    for d in (-1, 1):
        cx = x + d * 150 * s
        c.drawCircle(cx, y, 105 * s, P(LINE, 'stroke', 12 * s))
        c.save(); c.translate(cx, y); c.rotate(gt * 400 if roule else 20)
        for a in range(0, 180, 45):
            c.save(); c.rotate(a); c.drawLine(-95 * s, 0, 95 * s, 0, P(LINE, 'stroke', 3 * s)); c.restore()
        c.restore()
    c.drawPath(poly([(x - 150 * s, y), (x - 20 * s, y - 140 * s), (x + 150 * s, y), (x + 60 * s, y - 140 * s)], close=False), P(coul, 'stroke', 16 * s))
    c.drawLine(x - 20 * s, y - 140 * s, x - 40 * s, y - 180 * s, P(LINE, 'stroke', 10 * s))
    shape(c, rrect(x - 80 * s, y - 196 * s, 90 * s, 22 * s, 10 * s), '#2A2A2A', 4)


def affiche_mur(c, x, y, w, h, coul, rot=0, motif=0):
    c.save(); c.translate(x, y); c.rotate(rot)
    shape(c, rrect(-w / 2, -h / 2, w, h, 6), coul, 5)
    if motif == 0:
        c.drawCircle(0, -h * 0.1, w * 0.25, P('#FFFFFF', a=170))
    else:
        for k in range(3):
            c.drawRect(skia.Rect.MakeXYWH(-w * 0.35, -h * 0.3 + k * h * 0.2, w * 0.7, h * 0.08), P('#FFFFFF', a=170))
    c.restore()


# ------------------------------------------------------------------ intérieur
def lit(c, x, y, w=700):
    shape(c, rrect(x, y - 260, 60, 260, 10), '#8C5A3C', 6)
    shape(c, rrect(x + 40, y - 160, w, 110, 20), '#F7EEDC', 6)
    shape(c, rrect(x + 60, y - 140, w * 0.55, 100, 30), '#5FA0D0', 6)
    shape(c, rrect(x + w * 0.62, y - 190, w * 0.3, 70, 30), '#FFFFFF', 5)
    c.drawRect(skia.Rect.MakeLTRB(x + 40, y - 50, x + 60, y), P(LINE)); c.drawRect(skia.Rect.MakeLTRB(x + w + 20, y - 50, x + w + 40, y), P(LINE))


def etagere(c, x, y, w, gt, livres=True):
    shape(c, rrect(x, y, w, 26, 4), '#8C5A3C', 5)
    if livres:
        rnd = random.Random(int(x))
        bx = x + 20
        while bx < x + w * 0.6:
            bw = rnd.uniform(24, 40); bh = rnd.uniform(90, 140)
            shape(c, rrect(bx, y - bh, bw, bh, 4), rnd.choice(['#C2453A', '#3D6FA8', '#3FA06B', '#E0A243', '#6A3E8C']), 3)
            bx += bw + 4


def plante(c, x, y, s=1.0):
    shape(c, rrect(x - 60 * s, y - 120 * s, 120 * s, 120 * s, 14 * s), '#E8C890', 5)
    for k in range(7):
        a = -1.2 + k * 0.4
        p = skia.Path(); p.moveTo(x, y - 110 * s)
        p.quadTo(x + math.sin(a) * 120 * s, y - 200 * s, x + math.sin(a) * 160 * s, y - 120 * s - math.cos(a) * 200 * s)
        c.drawPath(p, P(LINE, 'stroke', 22 * s)); c.drawPath(p, P('#4F9A5A', 'stroke', 14 * s))


def horloge_murale(c, x, y, r, gt):
    c.drawCircle(x, y, r, P('#F7EEDC')); c.drawCircle(x, y, r, P(LINE, 'stroke', 7))
    for k in range(12):
        a = k * math.pi / 6
        c.drawLine(x + math.sin(a) * r * 0.8, y - math.cos(a) * r * 0.8, x + math.sin(a) * r * 0.9, y - math.cos(a) * r * 0.9, P(LINE, 'stroke', 4))
    a = math.radians(int(gt) * 6)
    c.drawLine(x, y, x + math.sin(a) * r * 0.75, y - math.cos(a) * r * 0.75, P('#C2453A', 'stroke', 3))
    c.drawLine(x, y, x + r * 0.45, y + r * 0.1, P(LINE, 'stroke', 7))
    c.drawLine(x, y, x - r * 0.1, y - r * 0.6, P(LINE, 'stroke', 5))


def lampe_bureau(c, x, y, on=True):
    shape(c, rrect(x - 60, y - 20, 120, 20, 6), '#2E3550', 4)
    c.drawLine(x, y - 20, x + 40, y - 180, P(LINE, 'stroke', 10)); c.drawLine(x + 40, y - 180, x - 30, y - 260, P(LINE, 'stroke', 10))
    shape(c, poly([(x - 80, y - 240), (x + 10, y - 290), (x + 10, y - 220), (x - 60, y - 200)]), '#E8553E', 5)
    if on:
        halo(c, x - 40, y - 180, 260, '#FFE7A0', 160)


def guirlande_chambre(c, x0, x1, y, gt):
    guirlande(c, x0, x1, y, gt, 12)


def mouettes(c, gt):
    oiseaux(c, gt, 6, 380, 7)


def parasol_ferme(c, x, y, coul='#C2453A'):
    c.drawLine(x, y, x, y - 520, P(LINE, 'stroke', 10))
    shape(c, poly([(x - 30, y - 300), (x + 30, y - 300), (x + 8, y - 560), (x - 8, y - 560)]), coul, 5)


def ponton(c, y, gt):
    shape(c, rrect(600, y - 30, 900, 40, 4), '#8C5A3C', 5)
    for x in range(640, 1500, 120):
        c.drawRect(skia.Rect.MakeLTRB(x, y + 10, x + 22, y + 220), P('#5A3A22'))
