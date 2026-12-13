"""Nouveaux corps de personnages (4 styles) — même tête / même visage que persos.perso, corps redessiné.
perso(c, x, fy, h, qui, emo, mains, t, look, blink, mouth, back, ombre, bob, style=...)  (signature compatible persos.perso)
"""
import math
import skia
import persos as PS
from persos import CAST, teinte, col, coude, LW
from dessin import P, shape, rrect, oval, poly, LINE

STYLES = {
    # tête (× ratio du perso), cou, demi-largeur épaules, taille, hanches, longueur torse, jambes (haut, bas), bras, main, chaussure, contour
    'realiste': dict(tk=0.52, cou=0.035, epa=0.125, taille=0.085, hanche=0.1, torse=0.30, jh=0.085, jb=0.055, bras=0.055, main=0.05, chaus=0.075, lw=0.8, rond=0.3),
    'arrondi':  dict(tk=0.9, cou=0.01, epa=0.13, taille=0.19, hanche=0.23, torse=0.26, jh=0.11, jb=0.1, bras=0.1, main=0.085, chaus=0.11, lw=1.0, rond=1.0),
    'flat':     dict(tk=0.6, cou=0.04, epa=0.14, taille=0.075, hanche=0.08, torse=0.29, jh=0.06, jb=0.04, bras=0.042, main=0.038, chaus=0.06, lw=0.45, rond=0.0),
    'corrige':  dict(tk=1.0, cou=0.025, epa=0.15, taille=0.12, hanche=0.13, torse=0.24, jh=0.1, jb=0.075, bras=0.08, main=0.075, chaus=0.1, lw=1.0, rond=0.6),
}
STYLE = 'corrige'


def _membre(c, pts, w0, w1, fill, lw):
    """Membre effilé (épaisseur w0 → w1) passant par une articulation, extrémités arrondies : rempli puis contour unique."""
    (ax, ay), (bx, by), (cx, cy) = pts
    wm = (w0 + w1) / 2
    o = skia.Path()
    for (x0, y0, wa), (x1, y1, wb) in (((ax, ay, w0), (bx, by, wm)), ((bx, by, wm), (cx, cy, w1))):
        dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        seg = skia.Path()
        seg.moveTo(x0 + nx * wa / 2, y0 + ny * wa / 2); seg.lineTo(x1 + nx * wb / 2, y1 + ny * wb / 2)
        seg.lineTo(x1 - nx * wb / 2, y1 - ny * wb / 2); seg.lineTo(x0 - nx * wa / 2, y0 - ny * wa / 2); seg.close()
        o = skia.Op(o, seg, skia.PathOp.kUnion_PathOp) or o
    for (x0, y0, w) in ((ax, ay, w0), (bx, by, wm), (cx, cy, w1)):
        ci = skia.Path(); ci.addCircle(x0, y0, w / 2)
        o = skia.Op(o, ci, skia.PathOp.kUnion_PathOp) or o
    c.drawPath(o, P(fill)); c.drawPath(o, P(LINE, 'stroke', lw))


def _torse(x, sh_y, hip_y, s, h, jupe=False):
    """Forme du torse : épaules → taille → hanches, plus ou moins arrondie."""
    e, t_, hp, r = s['epa'] * h, s['taille'] * h, s['hanche'] * h, s['rond']
    wy = sh_y + (hip_y - sh_y) * 0.62
    pth = skia.Path()
    pth.moveTo(x - e * 0.45, sh_y - h * 0.004)
    pth.quadTo(x, sh_y - h * 0.012, x + e * 0.45, sh_y - h * 0.004)
    pth.cubicTo(x + e * (0.8 + 0.1 * r), sh_y, x + e * 1.0, sh_y + h * 0.01, x + e * 1.0, sh_y + h * (0.04 + 0.02 * r))
    pth.cubicTo(x + e * 0.98, wy - h * 0.06, x + t_, wy - h * 0.02, x + t_, wy)
    pth.cubicTo(x + t_, wy + h * 0.03, x + hp, hip_y - h * 0.03, x + hp, hip_y - h * 0.008 * (1 + r))
    pth.quadTo(x + hp, hip_y + h * 0.01 * r, x + hp * 0.8, hip_y + h * 0.006)
    pth.quadTo(x, hip_y + h * 0.014, x - hp * 0.8, hip_y + h * 0.006)
    pth.quadTo(x - hp, hip_y + h * 0.01 * r, x - hp, hip_y - h * 0.008 * (1 + r))
    pth.cubicTo(x - hp, hip_y - h * 0.03, x - t_, wy + h * 0.03, x - t_, wy)
    pth.cubicTo(x - t_, wy - h * 0.02, x - e * 0.98, wy - h * 0.06, x - e * 1.0, sh_y + h * (0.04 + 0.02 * r))
    pth.cubicTo(x - e * 1.0, sh_y + h * 0.01, x - e * (0.8 + 0.1 * r), sh_y, x - e * 0.45, sh_y - h * 0.004)
    pth.close()
    return pth


def perso(c, x, fy, h, qui, emo='neutre', mains=None, t=0.0, look=0.0, blink=None, mouth=None, back=False, ombre=True, bob=True, casque=False, style=None):
    s = STYLES[style or STYLE]
    spec = CAST[qui]
    lw = LW * s['lw']
    r = h * spec.get('tete', 0.15) * s['tk']
    enfant = spec.get('tete', 0.15) >= 0.2
    if ombre:
        PS.ombre_sol(c, x, fy, h)
    fy = fy - (abs(math.sin(t * 2.2)) * h * 0.006 if bob else 0)
    hcy = fy - h + r
    sh_y = hcy + r * 0.92 + s['cou'] * h
    hip_y = sh_y + s['torse'] * h * (0.85 if enfant else 1.0)
    if blink is None:
        blink = (t % 3.3) < 0.12
    jupe = spec['bas'][1] == 'jupe'
    coul_b = spec['bas'][0]
    # jambes
    for sg in (-1, 1):
        hx0 = x + sg * s['hanche'] * h * 0.5
        kx, ky = x + sg * s['hanche'] * h * 0.47, hip_y + (fy - hip_y) * 0.5
        ax_, ay_ = x + sg * s['hanche'] * h * 0.48, fy - s['chaus'] * h * 0.35
        _membre(c, [(hx0, hip_y - h * 0.01), (kx, ky), (ax_, ay_)], s['jh'] * h, s['jb'] * h, coul_b if not jupe else teinte(spec['peau'], -0.05), lw)
        if spec['bas'][1] == 'jean' and not jupe:
            c.drawLine(kx - sg * s['jh'] * h * 0.2, ky - h * 0.02, kx - sg * s['jh'] * h * 0.1, ky + h * 0.015, P(teinte(coul_b, -0.2), 'stroke', lw * 0.6))
        cw = s['chaus'] * h
        shape(c, rrect(ax_ - cw * 0.5 + sg * cw * 0.25, fy - cw * 0.45, cw * 1.05, cw * 0.48, cw * 0.24), spec['chaussures'], lw)
        c.drawPath(rrect(ax_ - cw * 0.45 + sg * cw * 0.25, fy - cw * 0.12, cw * 0.95, cw * 0.1, cw * 0.05), P(teinte(spec['chaussures'], -0.25)))
    # torse
    tor = _torse(x, sh_y, hip_y, s, h)
    coul = spec['haut'][0]
    if jupe:
        sk = skia.Path()
        sk.moveTo(x - s['hanche'] * h * 0.95, hip_y - h * 0.04); sk.lineTo(x + s['hanche'] * h * 0.95, hip_y - h * 0.04)
        sk.lineTo(x + s['hanche'] * h * 1.35, hip_y + h * 0.2); sk.quadTo(x, hip_y + h * 0.225, x - s['hanche'] * h * 1.35, hip_y + h * 0.2); sk.close()
        shape(c, sk, coul_b, lw)
    PS.degrade(c, tor, teinte(coul, 0.12), teinte(coul, -0.12), sh_y, hip_y, lw)
    if not back:
        PS.motif(c, tor, x, sh_y, hip_y, s['epa'] * h * 2, spec['haut'][1], spec['haut'][2], t)
        if spec['haut'][1] in ('cire', 'gilet', 'bomber'):
            shape(c, poly([(x - s['epa'] * h * 0.42, sh_y + 2), (x, sh_y + h * 0.06), (x + s['epa'] * h * 0.42, sh_y + 2)]), teinte(coul, -0.15), lw * 0.7)
    c.drawPath(tor, P(LINE, 'stroke', lw))
    c.save(); c.clipPath(tor, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(x + s['epa'] * h * 0.45, sh_y, x + h, hip_y + h * 0.05), P('#000000', a=35))
    c.restore()
    if not jupe:  # ceinture
        c.drawPath(rrect(x - s['hanche'] * h * 0.95, hip_y - h * 0.02, s['hanche'] * h * 1.9, h * 0.022, h * 0.01), P(teinte(coul_b, -0.25)))
    # bras
    L = (hip_y - sh_y) * 0.62
    if mains is None:
        sw = math.sin(t * 1.6) * h * 0.008
        mains = []
        for sg in (-1, 1):
            sx, sy = x + sg * (s['epa'] * h - s['bras'] * h * 0.35), sh_y + s['bras'] * h * 0.45
            mains.append((sx + sg * 0.3 * L, sy + math.sqrt((1.94 * L) ** 2 - (0.3 * L) ** 2) + sg * sw))
    for k, sg in enumerate((-1, 1)):
        sx, sy = x + sg * (s['epa'] * h - s['bras'] * h * 0.35), sh_y + s['bras'] * h * 0.45
        hx, hy = mains[k]
        ex, ey = coude(sx, sy, hx, hy, L, sg)
        _membre(c, [(sx, sy), (ex, ey), (hx, hy)], s['bras'] * h, s['bras'] * h * 0.82, coul, lw)
        ang = math.atan2(hy - ey, hx - ex)
        c.save(); c.translate(hx, hy); c.rotate(math.degrees(ang) - 90)
        m = s['main'] * h
        c.drawPath(rrect(-s['bras'] * h * 0.45, -m * 0.25, s['bras'] * h * 0.9, m * 0.22, m * 0.1), P(teinte(coul, -0.2)))  # poignet
        shape(c, oval(0, m * 0.45, m * 0.5, m * 0.55), spec['peau'], lw * 0.8)
        shape(c, oval(sg * -m * 0.42, m * 0.3, m * 0.17, m * 0.27), spec['peau'], lw * 0.6)
        c.restore()
    # tête (identique à persos.perso)
    coul_ch, sty = spec['cheveux']
    PS.cheveux_derriere(c, x, hcy, r, coul_ch, sty, t)
    shape(c, rrect(x - r * 0.26, hcy + r * 0.6, r * 0.52, sh_y - hcy - r * 0.5, r * 0.2), spec['peau'], lw)
    head = oval(x, hcy, r * 0.95, r * 1.05)
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x - r * 0.3, hcy - r * 0.35), r * 1.5, [col(teinte(spec['peau'], 0.25)), col(spec['peau']), col(teinte(spec['peau'], -0.12))], [0, 0.55, 1]))
    c.drawPath(head, p); c.drawPath(head, P(LINE, 'stroke', LW))
    PS.visage(c, x, hcy, r, spec, emo, look, blink, mouth)
    PS.cheveux_devant(c, x, hcy, r, coul_ch, sty, t)
    return dict(head=(x, hcy, r), hands=mains, sh=(sh_y, s['epa'] * h))
