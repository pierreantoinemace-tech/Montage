"""Corps « cartoon 2D avec relief » : ombrage en aplats (cel shading), vrais vêtements, mains et baskets.
Même tête / même visage que persos.perso ; signature compatible : perso(c, x, fy, h, qui, emo, mains, t, look, blink, mouth, back, ombre, bob).
"""
import math
import skia
import persos as PS
from persos import CAST, teinte, col, LW
from dessin import P, shape, rrect, oval, poly, LINE

LUM = (-1.0, -0.55)  # lumière venant d'en haut à gauche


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
    """Main cartoon : paume ronde, pouce, trois doigts suggérés."""
    c.save(); c.translate(hx, hy); c.rotate(math.degrees(ang) - 90)
    pm = skia.Path(); pm.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-s * 0.5, -s * 0.2, s * 0.5, s * 0.95), s * 0.45, s * 0.45))
    po = skia.Path(); po.addOval(skia.Rect.MakeLTRB(-s * 0.5 - s * 0.32 if sg < 0 else s * 0.18, s * 0.05, -s * 0.18 if sg < 0 else s * 0.5 + s * 0.32, s * 0.45))
    m = _op(pm, po, skia.PathOp.kUnion_PathOp)
    cel(c, m, peau, s * 0.14, lw * 0.85, 0.22, 0.2)
    for k in (-0.17, 0.12):
        c.drawLine(k * s, s * 0.62, k * s, s * 0.92, P(teinte(peau, -0.35), 'stroke', lw * 0.5))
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


def perso(c, x, fy, h, qui, emo='neutre', mains=None, t=0.0, look=0.0, blink=None, mouth=None, back=False, ombre=True, bob=True, casque=False):
    spec = CAST[qui]
    lw = LW
    r = h * spec.get('tete', 0.15)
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
    court = h_style in ('rayures', 'hawai')  # t-shirt : avant-bras nus
    peau = spec['peau']
    # ---------- jambes
    sole = h * (0.075 if not enfant else 0.09)
    for sg in (-1, 1):
        hx0 = x + sg * tw * 0.42
        kx, ky = x + sg * tw * 0.47, hip_y + (fy_b - hip_y) * 0.5
        ax_, ay_ = x + sg * tw * 0.5, fy_b - sole * 0.75
        wl = [h * 0.12, h * 0.095, h * 0.085] if not enfant else [h * 0.13, h * 0.11, h * 0.1]
        leg = tube([(hx0, hip_y - h * 0.02), (kx, ky), (ax_, ay_)], wl)
        cel(c, leg, bas if not jupe else teinte(peau, -0.04), d * 0.8, lw)
        if not jupe:
            c.drawLine(kx - sg * wl[1] * 0.25, ky - h * 0.015, kx - sg * wl[1] * 0.05, ky + h * 0.012, P(teinte(bas, -0.3), 'stroke', lw * 0.55))
            c.drawLine(ax_ - wl[2] * 0.5, ay_ - h * 0.012, ax_ + wl[2] * 0.5, ay_ - h * 0.012, P(teinte(bas, -0.3), 'stroke', lw * 0.6))
        basket(c, ax_, ay_, fy_b, sole * 1.6, spec['chaussures'], sg, lw)
    # ---------- jupe
    if jupe:
        sk = skia.Path()
        sk.moveTo(x - tw * 0.9, hip_y - h * 0.05); sk.lineTo(x + tw * 0.9, hip_y - h * 0.05)
        sk.cubicTo(x + tw * 1.2, hip_y + h * 0.08, x + tw * 1.35, hip_y + h * 0.16, x + tw * 1.4, hip_y + h * 0.2)
        sk.quadTo(x, hip_y + h * 0.235, x - tw * 1.4, hip_y + h * 0.2)
        sk.cubicTo(x - tw * 1.35, hip_y + h * 0.16, x - tw * 1.2, hip_y + h * 0.08, x - tw * 0.9, hip_y - h * 0.05)
        sk.close()
        cel(c, sk, bas, d, lw)
        for k in (-0.5, 0.0, 0.5):
            c.drawLine(x + tw * k * 0.9, hip_y + h * 0.02, x + tw * k * 1.3, hip_y + h * 0.2, P(teinte(bas, -0.25), 'stroke', lw * 0.6))
    # ---------- torse
    cou = r * 0.32
    tor = _torse(x, sh_y, hip_y, tw, h, cou)
    cel(c, tor, haut, d, lw, 0.26, 0.18, trait=False)
    if not back:
        c.save(); c.clipPath(tor, doAntiAlias=True)
        if h_style == 'rayures':
            for k in range(14):
                y = sh_y + k * (hip_y - sh_y) / 7
                c.drawRect(skia.Rect.MakeLTRB(x - tw * 1.2, y, x + tw * 1.2, y + (hip_y - sh_y) / 14), P(h2, a=230))
        elif h_style in ('bomber', 'cire'):
            c.drawLine(x, sh_y + h * 0.02, x, hip_y, P(teinte(haut, -0.35), 'stroke', lw * 0.7))  # fermeture
            for k in range(6):
                c.drawLine(x - h * 0.006, sh_y + h * 0.04 + k * (hip_y - sh_y) / 6.5, x + h * 0.006, sh_y + h * 0.04 + k * (hip_y - sh_y) / 6.5, P('#D0D0D8', 'stroke', lw * 0.5))
            for sg in (-1, 1):  # poches
                c.drawLine(x + sg * tw * 0.35, hip_y - (hip_y - sh_y) * 0.38, x + sg * tw * 0.6, hip_y - (hip_y - sh_y) * 0.15, P(teinte(haut, -0.35), 'stroke', lw * 0.6))
            c.drawRect(skia.Rect.MakeLTRB(x - tw * 1.2, hip_y - h * 0.03, x + tw * 1.2, hip_y + h * 0.05), P(teinte(haut, -0.2)))  # bas côtelé
            for k in range(12):
                xx = x - tw + k * tw / 6
                c.drawLine(xx, hip_y - h * 0.028, xx, hip_y + h * 0.02, P(teinte(haut, -0.35), 'stroke', lw * 0.35))
        elif h_style == 'gilet':
            pv = poly([(x - cou * 1.1, sh_y - 2), (x, sh_y + (hip_y - sh_y) * 0.55), (x + cou * 1.1, sh_y - 2)])
            c.drawPath(pv, P(h2))
            c.drawRect(skia.Rect.MakeLTRB(x - tw * 0.12, sh_y + (hip_y - sh_y) * 0.5, x + tw * 0.12, hip_y + h * 0.05), P(teinte(haut, -0.12)))
            for k in range(4):
                c.drawCircle(x + tw * 0.05, sh_y + (hip_y - sh_y) * (0.58 + k * 0.11), h * 0.006, P(teinte(haut, -0.45)))
        elif h_style == 'robe':
            for k in range(3):
                c.drawLine(x - tw, sh_y + (k + 1) * (hip_y - sh_y) / 4, x + tw, sh_y + (k + 1) * (hip_y - sh_y) / 4, P(h2, 'stroke', lw * 0.6, a=140))
        elif h_style == 'hawai':
            PS.motif(c, tor, x, sh_y, hip_y, tw * 2, 'hawai', h2, t)
        # plis de tissu à la taille
        for sg in (-1, 1):
            c.drawLine(x + sg * tw * 0.75, sh_y + (hip_y - sh_y) * 0.62, x + sg * tw * 0.5, sh_y + (hip_y - sh_y) * 0.72, P(teinte(haut, -0.3), 'stroke', lw * 0.45))
        c.restore()
        # col
        if h_style in ('bomber', 'cire'):
            colp = skia.Path(); colp.moveTo(x - cou * 1.35, sh_y - h * 0.012)
            colp.quadTo(x, sh_y + h * 0.04, x + cou * 1.35, sh_y - h * 0.012); colp.lineTo(x + cou * 1.1, sh_y + h * 0.012)
            colp.quadTo(x, sh_y + h * 0.065, x - cou * 1.1, sh_y + h * 0.012); colp.close()
            cel(c, colp, teinte(haut, -0.18), d * 0.4, lw * 0.8)
        elif h_style in ('rayures', 'hawai'):
            c.drawPath(oval(x, sh_y + h * 0.004, cou * 1.05, h * 0.016), P(teinte(haut, -0.2), 'stroke', lw * 1.1))
    c.drawPath(tor, P(LINE, 'stroke', lw))
    # ---------- bras
    L = (hip_y - sh_y) * 0.52 + h * 0.02
    wa = h * (0.078 if not enfant else 0.085)
    if mains is None:
        sw = math.sin(t * 1.6) * h * 0.006
        mains = []
        for sg in (-1, 1):
            sx = x + sg * (tw - wa * 0.35)
            mains.append((sx + sg * 0.16 * L, sh_y + wa * 0.4 + math.sqrt((1.9 * L) ** 2 - (0.16 * L) ** 2) + sg * sw))
    for k, sg in enumerate((-1, 1)):
        sx, sy = x + sg * (tw - wa * 0.35), sh_y + wa * 0.4
        hx, hy = mains[k]
        ex, ey = PS.coude(sx, sy, hx, hy, L, sg)
        ang = math.atan2(hy - ey, hx - ex)
        wx, wy = hx - math.cos(ang) * wa * 0.25, hy - math.sin(ang) * wa * 0.25
        if court:
            cel(c, tube([(sx, sy), (ex, ey), (wx, wy)], [wa * 0.8, wa * 0.72, wa * 0.62]), peau, d * 0.6, lw)
            mx, my = sx + (ex - sx) * 0.6, sy + (ey - sy) * 0.6
            cel(c, tube([(sx, sy), (mx, my)], [wa * 1.12, wa * 1.08]), haut, d * 0.7, lw)
            if h_style == 'rayures':
                c.save(); c.clipPath(tube([(sx, sy), (mx, my)], [wa * 1.12, wa * 1.08]), doAntiAlias=True)
                ang0 = math.atan2(my - sy, mx - sx); nx, ny = -math.sin(ang0), math.cos(ang0)
                for j in range(3):
                    u = (j + 0.6) / 3.2
                    cx_, cy_ = sx + (mx - sx) * u, sy + (my - sy) * u
                    c.drawLine(cx_ - nx * wa, cy_ - ny * wa, cx_ + nx * wa, cy_ + ny * wa, P(h2, 'stroke', wa * 0.22))
                c.restore()
        else:
            cel(c, tube([(sx, sy), (ex, ey), (wx, wy)], [wa * 1.02, wa * 0.92, wa * 0.82]), haut, d * 0.7, lw)
            c.drawLine(ex - math.sin(ang) * wa * 0.2, ey + math.cos(ang) * wa * 0.2, ex + math.cos(ang) * wa * 0.3, ey + math.sin(ang) * wa * 0.3, P(teinte(haut, -0.3), 'stroke', lw * 0.45))  # pli au coude
            cuff = tube([(wx - math.cos(ang) * wa * 0.3, wy - math.sin(ang) * wa * 0.3), (wx, wy)], [wa * 0.9, wa * 0.9])
            cel(c, cuff, teinte(haut, -0.15), d * 0.3, lw * 0.8)
        main(c, hx, hy, ang, wa * 0.95, peau, sg, lw)
    # ---------- tête (identique à persos.perso)
    coul_ch, style = spec['cheveux']
    PS.cheveux_derriere(c, x, hcy, r, coul_ch, style, t)
    nk = skia.Path(); nk.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - r * 0.25, hcy + r * 0.6, x + r * 0.25, sh_y + h * 0.01), r * 0.15, r * 0.15))
    cel(c, nk, peau, d * 0.5, lw)
    c.drawPath(oval(x, hcy + r * 0.98, r * 0.24, r * 0.08), P(teinte(peau, -0.3)))  # ombre du menton
    head = oval(x, hcy, r * 0.95, r * 1.05)
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x - r * 0.3, hcy - r * 0.35), r * 1.5, [col(teinte(peau, 0.25)), col(peau), col(teinte(peau, -0.12))], [0, 0.55, 1]))
    c.drawPath(head, p); c.drawPath(head, P(LINE, 'stroke', LW))
    if back:
        if style != 'chauve':
            shape(c, rrect(x - r * 1.0, hcy - r * 1.08, r * 2.0, r * (2.1 if style == 'longs' else (1.7 if style in ('carre', 'chignon') else 1.3)), r * 0.9), coul_ch)
        if style == 'chignon':
            shape(c, oval(x, hcy - r * 0.6, r * 0.42, r * 0.36), coul_ch)
    else:
        PS.visage(c, x, hcy, r, spec, emo, look, blink, mouth)
        PS.cheveux_devant(c, x, hcy, r, coul_ch, style, t)
    return dict(head=(x, hcy, r), hands=mains, sh=(sh_y, tw))
