"""Corps « cartoon 2D avec relief » : ombrage en aplats (cel shading), vrais vêtements, mains et baskets.
Même tête / même visage que persos.perso ; signature compatible : perso(c, x, fy, h, qui, emo, mains, t, look, blink, mouth, back, ombre, bob).
"""
import math
import skia
import persos as PS
import visage as VZ
from persos import CAST, teinte, col, LW
from dessin import P, shape, rrect, oval, poly, LINE

LUM = (-1.0, -0.55)
TK = 1.0  # échelle de la tête (style adulte : ~0.68)
DROIT = False  # pose droite et naturelle (pas de déhanché)  # lumière venant d'en haut à gauche


def _dec(path, dx, dy):
    q = skia.Path(path); q.offset(dx, dy); return q


def _op(a, b, op):
    r = skia.Op(a, b, op)
    return r if r is not None else skia.Path()


def cel(c, path, base, d, lw=LW, ombre=0.28, lumiere=0.22, trait=True):
    """Aplat + bande d'ombre (côté opposé à la lumière) + reflet (côté lumière) + contour."""
    c.drawPath(path, P(base))
    sh = _op(path, _dec(path, -d, -d * 0.45), skia.PathOp.kDifference_PathOp)
    c.drawPath(sh, P(teinte(base, -ombre)))
    hl = _op(path, _dec(path, d * 0.55, d * 0.55), skia.PathOp.kDifference_PathOp)
    c.drawPath(hl, P(teinte(base, lumiere), a=200))
    if trait:
        c.drawPath(path, P(LINE, 'stroke', lw))


def tube(pts, ws):
    """Silhouette d'un membre : segments effilés + articulations rondes (union)."""
    o = skia.Path()
    for (x0, y0), (x1, y1), wa, wb in zip(pts, pts[1:], ws, ws[1:]):
        dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        s = skia.Path()
        s.moveTo(x0 + nx * wa / 2, y0 + ny * wa / 2); s.lineTo(x1 + nx * wb / 2, y1 + ny * wb / 2)
        s.lineTo(x1 - nx * wb / 2, y1 - ny * wb / 2); s.lineTo(x0 - nx * wa / 2, y0 - ny * wa / 2); s.close()
        o = _op(o, s, skia.PathOp.kUnion_PathOp)
    for (x0, y0), w in zip(pts, ws):
        ci = skia.Path(); ci.addCircle(x0, y0, w / 2)
        o = _op(o, ci, skia.PathOp.kUnion_PathOp)
    return o


def _torse(x, sh_y, hip_y, tw, h, cou):
    mid = sh_y + (hip_y - sh_y) * 0.58
    p = skia.Path()
    p.moveTo(x - cou, sh_y - h * 0.006)
    p.quadTo(x, sh_y + h * 0.006, x + cou, sh_y - h * 0.006)
    p.cubicTo(x + tw * 0.75, sh_y - h * 0.004, x + tw * 1.02, sh_y + h * 0.012, x + tw * 1.0, sh_y + h * 0.06)
    p.cubicTo(x + tw * 0.98, mid - h * 0.04, x + tw * 0.86, mid, x + tw * 0.86, mid + h * 0.02)
    p.cubicTo(x + tw * 0.86, hip_y - h * 0.05, x + tw * 0.95, hip_y - h * 0.02, x + tw * 0.94, hip_y + h * 0.012)
    p.quadTo(x, hip_y + h * 0.03, x - tw * 0.94, hip_y + h * 0.012)
    p.cubicTo(x - tw * 0.95, hip_y - h * 0.02, x - tw * 0.86, hip_y - h * 0.05, x - tw * 0.86, mid + h * 0.02)
    p.cubicTo(x - tw * 0.86, mid, x - tw * 0.98, mid - h * 0.04, x - tw * 1.0, sh_y + h * 0.06)
    p.cubicTo(x - tw * 1.02, sh_y + h * 0.012, x - tw * 0.75, sh_y - h * 0.004, x - cou, sh_y - h * 0.006)
    p.close()
    return p


def main(c, hx, hy, ang, s, peau, sg, lw):
    """Main cartoon : paume ronde, quatre doigts dodus légèrement repliés, pouce détaché, ongles suggérés."""
    c.save(); c.translate(hx, hy); c.rotate(math.degrees(ang) - 90)
    m = skia.Path(); m.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-s * 0.46, -s * 0.18, s * 0.46, s * 0.62), s * 0.36, s * 0.36))
    for k in range(4):  # doigts
        fx = -s * 0.33 + k * s * 0.22
        L = s * (0.36 if k in (1, 2) else 0.3)
        f = skia.Path(); f.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(fx - s * 0.11, s * 0.4, fx + s * 0.11, s * 0.4 + L + s * 0.12), s * 0.11, s * 0.11))
        m = _op(m, f, skia.PathOp.kUnion_PathOp)
    th = skia.Path(); th.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-s * 0.12, -s * 0.12, s * 0.12, s * 0.42), s * 0.12, s * 0.12))
    mt = skia.Matrix(); mt.setRotate(-sg * 38); mt.postTranslate(-sg * s * 0.48, s * 0.18); th.transform(mt)
    m = _op(m, th, skia.PathOp.kUnion_PathOp)
    cel(c, m, peau, s * 0.12, lw * 0.85, 0.2, 0.18)
    for k in range(3):  # séparation des doigts
        fx = -s * 0.22 + k * s * 0.22
        c.drawLine(fx, s * 0.5, fx, s * 0.78, P(teinte(peau, -0.35), 'stroke', lw * 0.45))
    c.restore()


def basket(c, ax, ay, fy, s, coul, sg, lw):
    """Basket vue de face (légèrement tournée vers l'extérieur) : bout rond, semelle blanche épaisse, lacets."""
    cx = ax + sg * s * 0.08
    up = skia.Path(); up.addOval(skia.Rect.MakeLTRB(cx - s * 0.52, fy - s * 0.62, cx + s * 0.52, fy - s * 0.05))
    cel(c, up, coul, s * 0.09, lw, 0.25, 0.28)
    sole = skia.Path(); sole.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - s * 0.6, fy - s * 0.2, cx + s * 0.6, fy + s * 0.02), s * 0.11, s * 0.11))
    cel(c, sole, '#F4F4F4', s * 0.05, lw, 0.15, 0.1)
    c.drawLine(cx - s * 0.5, fy - s * 0.1, cx + s * 0.5, fy - s * 0.1, P('#D8D8DE', 'stroke', lw * 0.5))
    for k in range(3):  # lacets
        y = fy - s * 0.52 + k * s * 0.1
        c.drawLine(cx - s * 0.16, y, cx + s * 0.16, y + s * 0.03, P('#FFFFFF', 'stroke', lw * 0.7))
    c.drawPath(oval(cx - s * 0.2, fy - s * 0.42, s * 0.12, s * 0.07), P('#FFFFFF', a=110))


def _tete(x, hcy, r):
    """Tête avec un vrai menton (plus douce qu'un cercle)."""
    p = skia.Path()
    p.moveTo(x, hcy - r * 1.05)
    p.cubicTo(x + r * 0.6, hcy - r * 1.05, x + r * 0.97, hcy - r * 0.6, x + r * 0.96, hcy + r * 0.05)
    p.cubicTo(x + r * 0.95, hcy + r * 0.55, x + r * 0.62, hcy + r * 0.95, x, hcy + r * 1.07)
    p.cubicTo(x - r * 0.62, hcy + r * 0.95, x - r * 0.95, hcy + r * 0.55, x - r * 0.96, hcy + r * 0.05)
    p.cubicTo(x - r * 0.97, hcy - r * 0.6, x - r * 0.6, hcy - r * 1.05, x, hcy - r * 1.05)
    p.close()
    return p


def _rot(px, py, ox, oy, deg):
    a = math.radians(deg); dx, dy = px - ox, py - oy
    return ox + dx * math.cos(a) - dy * math.sin(a), oy + dx * math.sin(a) + dy * math.cos(a)


def perso(c, x, fy, h, qui, emo='neutre', mains=None, t=0.0, look=0.0, blink=None, mouth=None, back=False, ombre=True, bob=True, casque=False, poids=-1):
    spec = CAST[qui]
    lw = LW * 0.8
    r = h * spec.get('tete', 0.15) * spec.get('tk', TK)
    enfant = spec.get('tete', 0.15) >= 0.2
    if ombre:
        PS.ombre_sol(c, x, fy, h)
    fy_b = fy - (abs(math.sin(t * 2.2)) * h * 0.006 if bob else 0)
    hcy = fy_b - h + r
    sh_y = hcy + r * 0.93 + h * 0.018
    hip_y = fy_b - h * (0.37 if enfant else 0.43)
    tw = h * spec.get('largeur', 0.33) * 0.5 * (1.0 if not spec.get('ventre') else 1.15)
    d = h * 0.022
    if blink is None:
        blink = (t % 3.3) < 0.12
    haut, h_style, h2 = spec['haut']
    bas, b_style = spec['bas'][0], spec['bas'][1]
    jupe = b_style == 'jupe'
    court = h_style in ('rayures', 'hawai')
    peau = spec['peau']
    # ---------- pose : poids sur une jambe, hanches décalées, épaules et tête inclinées (courbe en S)
    pd = 0 if DROIT else poids
    xh = x + pd * h * 0.014
    rot = 2.2 * pd + (0 if DROIT else math.sin(t * 0.9) * 0.4)
    # ---------- jambes
    sole = h * (0.06 if not enfant else 0.075)
    wl = [h * 0.105, h * 0.082, h * 0.07] if not enfant else [h * 0.12, h * 0.1, h * 0.088]
    for sg in (-1, 1):
        appui = sg == pd
        hx0, hy0 = _rot(xh + sg * tw * 0.42, hip_y - h * 0.02, xh, hip_y, -rot * 0.8)
        if pd == 0:  # debout, bien droit, pieds légèrement écartés
            ax_, ay_ = x + sg * tw * 0.46, fy_b - sole * 0.75
            kx, ky = (hx0 + ax_) / 2, (hy0 + ay_) / 2
        elif appui:
            ax_, ay_ = x + sg * tw * 0.18, fy_b - sole * 0.75
            kx, ky = (hx0 + ax_) / 2 + sg * h * 0.004, (hy0 + ay_) / 2
        else:
            ax_, ay_ = x + sg * tw * 0.62, fy_b - sole * 0.75 - h * 0.006
            kx, ky = (hx0 + ax_) / 2 - sg * h * 0.022, (hy0 + ay_) / 2
        leg = tube([(hx0, hy0), (kx, ky), (ax_, ay_)], wl)
        cel(c, leg, bas if not jupe else teinte(peau, -0.04), d * 0.8, lw)
        if not jupe:
            c.drawLine(kx - sg * wl[1] * 0.25, ky - h * 0.015, kx - sg * wl[1] * 0.05, ky + h * 0.012, P(teinte(bas, -0.3), 'stroke', lw * 0.55))
            c.drawLine(ax_ - wl[2] * 0.5, ay_ - h * 0.012, ax_ + wl[2] * 0.5, ay_ - h * 0.012, P(teinte(bas, -0.3), 'stroke', lw * 0.6))
        basket(c, ax_, ay_, fy_b - (0 if appui else h * 0.006), sole * 1.45, spec['chaussures'], sg, lw)
    # ---------- haut du corps, incliné autour du bassin
    c.save(); c.translate(xh, hip_y); c.rotate(rot); c.translate(-xh, -hip_y)
    if mains is not None:  # les mains restent à leur place absolue
        mains = [_rot(mx, my, xh, hip_y, -rot) for (mx, my) in mains]
    X = xh
    if jupe:
        sk = skia.Path()
        sk.moveTo(X - tw * 0.9, hip_y - h * 0.05); sk.lineTo(X + tw * 0.9, hip_y - h * 0.05)
        sk.cubicTo(X + tw * 1.2, hip_y + h * 0.08, X + tw * 1.35, hip_y + h * 0.16, X + tw * 1.4, hip_y + h * 0.2)
        sk.quadTo(X, hip_y + h * 0.235, X - tw * 1.4, hip_y + h * 0.2)
        sk.cubicTo(X - tw * 1.35, hip_y + h * 0.16, X - tw * 1.2, hip_y + h * 0.08, X - tw * 0.9, hip_y - h * 0.05)
        sk.close()
        cel(c, sk, bas, d, lw)
        for k in (-0.5, 0.0, 0.5):
            c.drawLine(X + tw * k * 0.9, hip_y + h * 0.02, X + tw * k * 1.3, hip_y + h * 0.2, P(teinte(bas, -0.25), 'stroke', lw * 0.6))
    cou = r * 0.3
    tor = _torse(X, sh_y, hip_y, tw, h, cou)
    cel(c, tor, haut, d, lw, 0.26, 0.18, trait=False)
    if not back:
        c.save(); c.clipPath(tor, doAntiAlias=True)
        if h_style == 'rayures':
            for k in range(14):
                y = sh_y + k * (hip_y - sh_y) / 7
                c.drawRect(skia.Rect.MakeLTRB(X - tw * 1.2, y, X + tw * 1.2, y + (hip_y - sh_y) / 14), P(h2, a=230))
            c.drawRect(skia.Rect.MakeLTRB(X + tw * 0.45, sh_y, X + tw * 1.2, hip_y + h * 0.05), P('#000000', a=30))
        elif h_style in ('bomber', 'cire'):
            c.drawLine(X, sh_y + h * 0.02, X, hip_y, P(teinte(haut, -0.35), 'stroke', lw * 0.7))
            for k in range(6):
                yy = sh_y + h * 0.04 + k * (hip_y - sh_y) / 6.5
                c.drawLine(X - h * 0.006, yy, X + h * 0.006, yy, P('#D0D0D8', 'stroke', lw * 0.5))
            for sg in (-1, 1):
                c.drawLine(X + sg * tw * 0.35, hip_y - (hip_y - sh_y) * 0.38, X + sg * tw * 0.6, hip_y - (hip_y - sh_y) * 0.15, P(teinte(haut, -0.35), 'stroke', lw * 0.6))
            c.drawRect(skia.Rect.MakeLTRB(X - tw * 1.2, hip_y - h * 0.03, X + tw * 1.2, hip_y + h * 0.05), P(teinte(haut, -0.2)))
            for k in range(12):
                xx = X - tw + k * tw / 6
                c.drawLine(xx, hip_y - h * 0.028, xx, hip_y + h * 0.02, P(teinte(haut, -0.35), 'stroke', lw * 0.35))
        elif h_style == 'gilet':
            c.drawPath(poly([(X - cou * 1.1, sh_y - 2), (X, sh_y + (hip_y - sh_y) * 0.55), (X + cou * 1.1, sh_y - 2)]), P(h2))
            c.drawRect(skia.Rect.MakeLTRB(X - tw * 0.12, sh_y + (hip_y - sh_y) * 0.5, X + tw * 0.12, hip_y + h * 0.05), P(teinte(haut, -0.12)))
            for k in range(4):
                c.drawCircle(X + tw * 0.05, sh_y + (hip_y - sh_y) * (0.58 + k * 0.11), h * 0.006, P(teinte(haut, -0.45)))
        elif h_style == 'robe':
            for k in range(3):
                c.drawLine(X - tw, sh_y + (k + 1) * (hip_y - sh_y) / 4, X + tw, sh_y + (k + 1) * (hip_y - sh_y) / 4, P(h2, 'stroke', lw * 0.6, a=140))
        elif h_style == 'hawai':
            PS.motif(c, tor, X, sh_y, hip_y, tw * 2, 'hawai', h2, t)
        for sg in (-1, 1):
            c.drawLine(X + sg * tw * 0.75, sh_y + (hip_y - sh_y) * 0.62, X + sg * tw * 0.5, sh_y + (hip_y - sh_y) * 0.72, P(teinte(haut, -0.3), 'stroke', lw * 0.45))
        c.drawPath(oval(X, sh_y + h * 0.01, cou * 2.2, h * 0.03), P(teinte(haut, -0.4), a=120))  # ombre portée de la tête
        c.restore()
        if h_style in ('bomber', 'cire'):
            colp = skia.Path(); colp.moveTo(X - cou * 1.35, sh_y - h * 0.012)
            colp.quadTo(X, sh_y + h * 0.04, X + cou * 1.35, sh_y - h * 0.012); colp.lineTo(X + cou * 1.1, sh_y + h * 0.012)
            colp.quadTo(X, sh_y + h * 0.065, X - cou * 1.1, sh_y + h * 0.012); colp.close()
            cel(c, colp, teinte(haut, -0.18), d * 0.4, lw * 0.8)
        elif h_style in ('rayures', 'hawai'):
            c.drawPath(oval(X, sh_y + h * 0.004, cou * 1.05, h * 0.016), P(teinte(haut, -0.2), 'stroke', lw * 1.1))
    c.drawPath(tor, P(LINE, 'stroke', lw))
    # bras
    L = min((hip_y - sh_y) * 0.52 + h * 0.02, h * 0.165)  # bras proportionnés même quand la tête est petite
    wa = h * (0.07 if not enfant else 0.08)
    mains_auto = mains is None
    if mains is None and spec.get('poches'):
        mains = [(X - tw * 0.72, hip_y - h * 0.01), (X + tw * 0.72, hip_y - h * 0.01)]
    if mains is None:
        sw = math.sin(t * 1.6) * h * 0.006
        mains = []
        for sg in (-1, 1):
            sx = X + sg * (tw - wa * 0.35)
            ex_ = 0.2 if sg == pd else 0.12
            mains.append((sx + sg * ex_ * L, sh_y + wa * 0.4 + math.sqrt((1.9 * L) ** 2 - (ex_ * L) ** 2) + sg * sw))
    for k, sg in enumerate((-1, 1)):
        sx, sy = X + sg * (tw - wa * 0.35), sh_y + wa * 0.4
        hx, hy = mains[k]
        ex, ey = PS.coude(sx, sy, hx, hy, L, sg)
        ang = math.atan2(hy - ey, hx - ex)
        wx, wy = hx - math.cos(ang) * wa * 0.25, hy - math.sin(ang) * wa * 0.25
        if court:
            cel(c, tube([(sx, sy), (ex, ey), (wx, wy)], [wa * 0.78, wa * 0.7, wa * 0.58]), peau, d * 0.6, lw)
            mx, my = sx + (ex - sx) * 0.6, sy + (ey - sy) * 0.6
            sl = tube([(sx, sy), (mx, my)], [wa * 1.1, wa * 1.05])
            cel(c, sl, haut, d * 0.7, lw)
            if h_style == 'rayures':
                c.save(); c.clipPath(sl, doAntiAlias=True)
                ang0 = math.atan2(my - sy, mx - sx); nx, ny = -math.sin(ang0), math.cos(ang0)
                for j in range(3):
                    u = (j + 0.6) / 3.2
                    cx_, cy_ = sx + (mx - sx) * u, sy + (my - sy) * u
                    c.drawLine(cx_ - nx * wa, cy_ - ny * wa, cx_ + nx * wa, cy_ + ny * wa, P(h2, 'stroke', wa * 0.22))
                c.restore()
                c.drawPath(sl, P(LINE, 'stroke', lw))
        else:
            cel(c, tube([(sx, sy), (ex, ey), (wx, wy)], [wa * 1.02, wa * 0.9, wa * 0.78]), haut, d * 0.7, lw)
            c.drawLine(ex - math.sin(ang) * wa * 0.2, ey + math.cos(ang) * wa * 0.2, ex + math.cos(ang) * wa * 0.3, ey + math.sin(ang) * wa * 0.3, P(teinte(haut, -0.3), 'stroke', lw * 0.45))
            cuff = tube([(wx - math.cos(ang) * wa * 0.3, wy - math.sin(ang) * wa * 0.3), (wx, wy)], [wa * 0.86, wa * 0.86])
            cel(c, cuff, teinte(haut, -0.15), d * 0.3, lw * 0.8)
        if spec.get('poches') and mains_auto:  # mains dans les poches : le poignet disparaît dans la poche
            c.drawPath(oval(hx, hy - wa * 0.1, wa * 0.55, wa * 0.25), P(teinte(bas if not court else haut, -0.35)))
        else:
            main(c, hx, hy, ang, wa * 0.82, peau, sg, lw)
        if spec.get('canne') and k == 1:
            c.drawLine(hx + 4, hy, hx + h * 0.03, fy_b, P('#3A2418', 'stroke', h * 0.016)); c.drawLine(hx + 4, hy, hx + h * 0.03, fy_b, P(LINE, 'stroke', lw * 0.5))
        if spec.get('montre') and k == 0:  # la montre de papa, au poignet gauche
            mx_, my_ = wx - math.cos(ang) * wa * 0.15, wy - math.sin(ang) * wa * 0.15
            c.drawPath(tube([(mx_ - math.cos(ang) * wa * 0.12, my_ - math.sin(ang) * wa * 0.12), (mx_ + math.cos(ang) * wa * 0.12, my_ + math.sin(ang) * wa * 0.12)], [wa * 0.95, wa * 0.95]), P('#5A3A26'))
            c.drawCircle(mx_, my_, wa * 0.38, P('#E0C060')); c.drawCircle(mx_, my_, wa * 0.38, P(LINE, 'stroke', lw * 0.8))
            c.drawCircle(mx_, my_, wa * 0.26, P('#F4F1E8'))
            c.drawCircle(mx_ - wa * 0.1, my_ - wa * 0.1, wa * 0.08, P('#FFFFFF'))
    # ---------- tête, légèrement penchée à l'opposé des épaules
    c.save(); c.translate(X, sh_y); c.rotate(-rot * 1.8); c.translate(-X, -sh_y)
    nk = skia.Path(); nk.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(X - r * 0.23, hcy + r * 0.6, X + r * 0.23, sh_y + h * 0.01), r * 0.15, r * 0.15))
    cel(c, nk, peau, d * 0.5, lw)
    c.drawPath(oval(X, hcy + r * 1.0, r * 0.22, r * 0.07), P(teinte(peau, -0.3)))
    VZ.tete(c, X, hcy, r, spec, emo, look, blink, t, back, LW * 0.85)
    if spec.get('echarpe'):
        ec = spec['echarpe']
        band = skia.Path(); band.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(X - cou * 1.6, sh_y - h * 0.022, X + cou * 1.6, sh_y + h * 0.022), h * 0.02, h * 0.02))
        cel(c, band, ec, d * 0.5, lw)
        tail = tube([(X + cou * 0.8, sh_y), (X + cou * 1.0, sh_y + h * 0.09), (X + cou * 0.9, sh_y + h * 0.16)], [h * 0.04, h * 0.038, h * 0.036])
        cel(c, tail, ec, d * 0.5, lw)
        for k2 in range(3):
            c.drawLine(X + cou * 0.9 - h * 0.016, sh_y + h * (0.155 + 0.008 * k2), X + cou * 0.9 + h * 0.016, sh_y + h * (0.155 + 0.008 * k2), P(teinte(ec, -0.3), 'stroke', lw * 0.4))
    if spec.get('metre'):
        for sg in (-1, 1):
            m = skia.Path(); m.moveTo(X + sg * cou * 1.2, sh_y - h * 0.005)
            m.cubicTo(X + sg * cou * 1.5, sh_y + h * 0.06, X + sg * cou * 1.3, sh_y + h * 0.14, X + sg * cou * 1.35, sh_y + h * 0.2)
            c.drawPath(m, P('#F2C94A', 'stroke', h * 0.016)); c.drawPath(m, P('#8A6A1A', 'stroke', h * 0.004))
    if spec.get('blason') and not back:
        c.drawPath(poly([(X - tw * 0.5, sh_y + h * 0.05), (X - tw * 0.3, sh_y + h * 0.05), (X - tw * 0.3, sh_y + h * 0.085), (X - tw * 0.4, sh_y + h * 0.1), (X - tw * 0.5, sh_y + h * 0.085)]), P('#E0B850'))
    c.restore()
    c.restore()
    return dict(head=(X, hcy, r), hands=mains, sh=(sh_y, tw))
