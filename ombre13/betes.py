"""Ombres vivantes : loup, lion, dragon, « chaussette », et le grand dragon noir. Silhouettes sombres aux yeux lumineux."""
import math
import skia
from dessin import P, oval, poly
import couches as K

NOIR = '#140E22'


def _fill(c, pth, a=235, coul=NOIR, flou=1.5, lueur=None):
    if lueur:  # halo coloré autour de l'ombre
        p = skia.Paint(AntiAlias=True)
        p.setColorFilter(skia.ColorFilters.Blend(K.col(lueur, 150), skia.BlendMode.kSrcIn))
        p.setImageFilter(skia.ImageFilters.Blur(18, 18))
        c.saveLayer(None, p); c.drawPath(pth, P('#000000')); c.restore()
    p = skia.Paint(AntiAlias=True); p.setColor(K.col(coul, a))
    if flou:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, flou))
    c.drawPath(pth, p)


def yeux(c, pts, r, coul, a=255):
    for (x, y) in pts:
        K.halo(c, x, y, r * 4, coul, int(160 * a / 255))
        c.drawPath(oval(x, y, r * 1.2, r * 0.7), P(coul, a=a))
        c.drawPath(oval(x, y, r * 0.5, r * 0.3), P('#FFFFFF', a=a))


def pied(c, x, y, w, a=200):
    """Flaque d'ombre au sol qui relie la bête à son propriétaire."""
    c.drawPath(oval(x, y, w, w * 0.16), P(NOIR, a=a))


def loup(c, x, y, s, t=0.0, a=235, lueur='#7A9CFF'):
    """Loup assis qui hurle (y = sol)."""
    p = skia.Path()
    p.moveTo(x - 120 * s, y)
    p.cubicTo(x - 140 * s, y - 120 * s, x - 90 * s, y - 230 * s, x - 20 * s, y - 260 * s)
    p.lineTo(x + 10 * s, y - 330 * s); p.lineTo(x + 30 * s, y - 300 * s)  # oreille
    p.lineTo(x + 50 * s, y - 340 * s); p.lineTo(x + 62 * s, y - 290 * s)
    p.cubicTo(x + 90 * s, y - 300 * s, x + 130 * s, y - 330 * s, x + 150 * s, y - 360 * s)  # museau levé
    p.lineTo(x + 158 * s, y - 330 * s)
    p.cubicTo(x + 110 * s, y - 280 * s, x + 90 * s, y - 230 * s, x + 80 * s, y - 180 * s)
    p.cubicTo(x + 70 * s, y - 100 * s, x + 90 * s, y - 30 * s, x + 110 * s, y)
    p.close()
    q = tail = skia.Path(); tail.moveTo(x - 110 * s, y - 20 * s); tail.cubicTo(x - 220 * s, y - 10 * s + math.sin(t * 3) * 10 * s, x - 260 * s, y - 70 * s, x - 240 * s, y - 120 * s)
    tail.cubicTo(x - 230 * s, y - 60 * s, x - 180 * s, y - 40 * s, x - 100 * s, y - 50 * s); tail.close()
    p.addPath(q)
    _fill(c, p, a, lueur=lueur)
    yeux(c, [(x + 70 * s, y - 300 * s)], 9 * s, '#BFD8FF', a)


def lion(c, x, y, s, t=0.0, a=235, lueur='#FFB060'):
    """Lion debout, crinière en flammes d'ombre."""
    p = skia.Path()
    p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 230 * s, y - 230 * s, x + 120 * s, y - 90 * s), 70 * s, 70 * s))  # corps
    for lx in (-200, -110, 20, 90):
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + (lx - 22) * s, y - 140 * s, x + (lx + 22) * s, y), 18 * s, 18 * s))
    crin = skia.Path()
    n = 14
    for k in range(n + 1):
        ang = k / n * 2 * math.pi
        rr = (125 if k % 2 == 0 else 95) * s + math.sin(t * 5 + k) * 6 * s
        px, py = x + 130 * s + math.cos(ang) * rr, y - 260 * s + math.sin(ang) * rr
        (crin.moveTo if k == 0 else crin.lineTo)(px, py)
    crin.close()
    p.addPath(crin)
    p.addOval(skia.Rect.MakeLTRB(x + 120 * s, y - 300 * s, x + 230 * s, y - 210 * s))  # museau
    tail = skia.Path(); tail.moveTo(x - 225 * s, y - 200 * s); tail.cubicTo(x - 320 * s, y - 230 * s, x - 330 * s, y - 330 * s, x - 300 * s, y - 360 * s + math.sin(t * 4) * 10 * s)
    tail.lineTo(x - 290 * s, y - 330 * s); tail.cubicTo(x - 300 * s, y - 260 * s, x - 280 * s, y - 230 * s, x - 220 * s, y - 180 * s); tail.close()
    p.addPath(tail)
    _fill(c, p, a, lueur=lueur)
    yeux(c, [(x + 170 * s, y - 275 * s)], 10 * s, '#FFC870', a)


def dragon(c, x, y, s, t=0.0, a=235, ailes=1.0, lueur='#FF4A3C', oeil='#FF5A3C', gueule=0.0):
    """Dragon dressé, ailes déployées (ailes 0..1), gueule qui s'ouvre (0..1). y = sol, tourné vers la droite."""
    p = skia.Path()
    # corps
    p.addOval(skia.Rect.MakeLTRB(x - 170 * s, y - 330 * s, x + 130 * s, y - 80 * s))
    for lx in (-110, 60):
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + (lx - 35) * s, y - 160 * s, x + (lx + 35) * s, y), 25 * s, 25 * s))
    # cou + tête
    neck = skia.Path(); neck.moveTo(x + 40 * s, y - 300 * s)
    neck.cubicTo(x + 120 * s, y - 420 * s, x + 110 * s, y - 520 * s, x + 170 * s, y - 580 * s)
    neck.lineTo(x + 230 * s, y - 560 * s)
    neck.cubicTo(x + 180 * s, y - 500 * s, x + 200 * s, y - 400 * s, x + 120 * s, y - 250 * s); neck.close()
    p.addPath(neck)
    g = gueule * 30
    head = skia.Path(); head.moveTo(x + 150 * s, y - 610 * s)
    head.lineTo(x + 175 * s, y - 680 * s); head.lineTo(x + 200 * s, y - 620 * s)  # corne
    head.lineTo(x + 330 * s, y - 610 * s - g * s); head.lineTo(x + 330 * s, y - 585 * s - g * 0.3 * s)
    head.lineTo(x + 250 * s, y - 580 * s)
    head.lineTo(x + 320 * s, y - 560 * s + g * s); head.lineTo(x + 230 * s, y - 540 * s); head.lineTo(x + 160 * s, y - 545 * s); head.close()
    p.addPath(head)
    # queue
    tail = skia.Path(); tail.moveTo(x - 150 * s, y - 150 * s)
    tail.cubicTo(x - 320 * s, y - 80 * s, x - 420 * s, y - 120 * s + math.sin(t * 2) * 20 * s, x - 520 * s, y - 60 * s)
    tail.lineTo(x - 560 * s, y - 90 * s); tail.lineTo(x - 540 * s, y - 30 * s)
    tail.cubicTo(x - 420 * s, y - 60 * s, x - 300 * s, y - 20 * s, x - 120 * s, y - 100 * s); tail.close()
    p.addPath(tail)
    # ailes
    if ailes > 0:
        for side, ox in ((1, -20), (-1, -90)):
            w = skia.Path()
            bx, by = x + ox * s, y - 300 * s
            span = 520 * s * ailes
            w.moveTo(bx, by)
            w.lineTo(bx - span * 0.35, by - span * 0.95)  # pointe haute
            w.lineTo(bx - span * 0.7, by - span * 0.75)
            w.lineTo(bx - span, by - span * 0.35)
            w.cubicTo(bx - span * 0.8, by - span * 0.3, bx - span * 0.7, by - span * 0.15, bx - span * 0.6, by - span * 0.05)
            w.cubicTo(bx - span * 0.45, by - span * 0.15, bx - span * 0.35, by - span * 0.05, bx - span * 0.25, by + span * 0.05)
            w.cubicTo(bx - span * 0.15, by - span * 0.05, bx - 40 * s, by + 20 * s, bx, by + 40 * s)
            w.close()
            if side < 0:
                m = skia.Matrix(); m.setScale(-0.85, 0.9, bx, by); w.transform(m)
            p.addPath(w)
    _fill(c, p, a, lueur=lueur)
    yeux(c, [(x + 235 * s, y - 598 * s)], 12 * s, oeil, a)


def chaussette(c, x, y, s, t=0.0, a=235):
    """Le petit bout d'ombre de Sami : une boule molle qui remue."""
    k = math.sin(t * 6) * 0.08
    p = skia.Path()
    p.moveTo(x - 60 * s, y)
    p.cubicTo(x - 70 * s, y - 70 * s * (1 + k), x - 10 * s, y - 110 * s * (1 + k), x + 30 * s, y - 80 * s)
    p.cubicTo(x + 60 * s, y - 60 * s, x + 90 * s, y - 50 * s * (1 - k), x + 70 * s, y)
    p.close()
    _fill(c, p, a, flou=2.5)
    for dx in (-8, 18):
        c.drawCircle(x + dx * s, y - 62 * s, 4.5 * s, P('#E8E0FF', a=a))
