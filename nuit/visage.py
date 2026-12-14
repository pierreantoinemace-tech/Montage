"""Têtes « belles » pour le style cartoon : visage (yeux brillants, sourcils, nez, bouche) et coiffures avec volume."""
import math
import skia
import persos as PS
from persos import teinte, col
from dessin import P, oval, poly, LINE

TRAIT = '#2B1C16'
MAT = False  # style « adulte » : visage plus long, yeux plus petits, nez dessiné


def _op(a, b, op):
    r = skia.Op(a, b, op)
    return r if r is not None else skia.Path()


def _dec(p, dx, dy):
    q = skia.Path(p); q.offset(dx, dy); return q


def cel(c, path, base, d, lw, ombre=0.25, lum=0.2):
    c.drawPath(path, P(base))
    c.drawPath(_op(path, _dec(path, -d, -d * 0.5), skia.PathOp.kDifference_PathOp), P(teinte(base, -ombre)))
    c.drawPath(_op(path, _dec(path, d * 0.5, d * 0.6), skia.PathOp.kDifference_PathOp), P(teinte(base, lum), a=190))
    if lw:
        c.drawPath(path, P(TRAIT, 'stroke', lw))


def tete_forme(x, hcy, r):
    if MAT:  # visage plus long, mâchoire et menton marqués
        p = skia.Path()
        p.moveTo(x, hcy - r * 1.05)
        p.cubicTo(x + r * 0.62, hcy - r * 1.05, x + r * 0.93, hcy - r * 0.62, x + r * 0.9, hcy + r * 0.05)
        p.cubicTo(x + r * 0.88, hcy + r * 0.5, x + r * 0.72, hcy + r * 0.86, x + r * 0.38, hcy + r * 1.12)
        p.quadTo(x, hcy + r * 1.3, x - r * 0.38, hcy + r * 1.12)
        p.cubicTo(x - r * 0.72, hcy + r * 0.86, x - r * 0.88, hcy + r * 0.5, x - r * 0.9, hcy + r * 0.05)
        p.cubicTo(x - r * 0.93, hcy - r * 0.62, x - r * 0.62, hcy - r * 1.05, x, hcy - r * 1.05)
        p.close()
        return p
    p = skia.Path()
    p.moveTo(x, hcy - r * 1.05)
    p.cubicTo(x + r * 0.6, hcy - r * 1.05, x + r * 0.97, hcy - r * 0.6, x + r * 0.96, hcy + r * 0.05)
    p.cubicTo(x + r * 0.95, hcy + r * 0.55, x + r * 0.62, hcy + r * 0.95, x, hcy + r * 1.07)
    p.cubicTo(x - r * 0.62, hcy + r * 0.95, x - r * 0.95, hcy + r * 0.55, x - r * 0.96, hcy + r * 0.05)
    p.cubicTo(x - r * 0.97, hcy - r * 0.6, x - r * 0.6, hcy - r * 1.05, x, hcy - r * 1.05)
    p.close()
    return p


# ------------------------------------------------------------------ coiffures
def _court_devant(x, hcy, r):
    p = skia.Path()
    p.moveTo(x - r * 0.97, hcy + r * 0.05)
    p.cubicTo(x - r * 1.04, hcy - r * 0.55, x - r * 0.8, hcy - r * 1.18, x - r * 0.05, hcy - r * 1.22)
    p.quadTo(x + r * 0.1, hcy - r * 1.42, x + r * 0.3, hcy - r * 1.3)  # épi
    p.cubicTo(x + r * 0.85, hcy - r * 1.15, x + r * 1.04, hcy - r * 0.6, x + r * 0.98, hcy - r * 0.05)
    p.quadTo(x + r * 0.9, hcy - r * 0.3, x + r * 0.78, hcy - r * 0.32)
    tufts = [(0.62, -0.62, 0.48, -0.42), (0.36, -0.7, 0.2, -0.46), (0.05, -0.74, -0.12, -0.5), (-0.28, -0.72, -0.44, -0.46), (-0.6, -0.66, -0.74, -0.3)]
    for (cx_, cy_, ex, ey) in tufts:
        p.quadTo(x + r * cx_, hcy + r * cy_, x + r * ex, hcy + r * ey)
    p.quadTo(x - r * 0.84, hcy - r * 0.1, x - r * 0.97, hcy + r * 0.05)
    p.close()
    return p


def _plaque_devant(x, hcy, r):
    """Cheveux plaqués en arrière avec raie sur le côté (fils de riche)."""
    p = skia.Path()
    p.moveTo(x - r * 0.95, hcy + r * 0.0)
    p.cubicTo(x - r * 1.02, hcy - r * 0.7, x - r * 0.6, hcy - r * 1.25, x - r * 0.25, hcy - r * 1.22)
    p.lineTo(x - r * 0.2, hcy - r * 1.1)  # raie
    p.cubicTo(x + r * 0.35, hcy - r * 1.32, x + r * 1.02, hcy - r * 1.0, x + r * 0.97, hcy - r * 0.05)
    p.cubicTo(x + r * 0.85, hcy - r * 0.45, x + r * 0.5, hcy - r * 0.72, x - r * 0.05, hcy - r * 0.68)
    p.cubicTo(x - r * 0.5, hcy - r * 0.66, x - r * 0.78, hcy - r * 0.5, x - r * 0.95, hcy + r * 0.0)
    p.close()
    return p


def _carre_derriere(x, hcy, r):
    p = skia.Path()
    p.moveTo(x - r * 1.08, hcy - r * 0.3)
    p.cubicTo(x - r * 1.15, hcy - r * 1.2, x + r * 1.15, hcy - r * 1.2, x + r * 1.08, hcy - r * 0.3)
    p.cubicTo(x + r * 1.12, hcy + r * 0.4, x + r * 1.1, hcy + r * 0.75, x + r * 1.28, hcy + r * 0.92)  # pointe relevée
    p.quadTo(x + r * 1.0, hcy + r * 1.02, x + r * 0.7, hcy + r * 0.86)
    p.lineTo(x - r * 0.7, hcy + r * 0.86)
    p.quadTo(x - r * 1.0, hcy + r * 1.02, x - r * 1.28, hcy + r * 0.92)
    p.cubicTo(x - r * 1.1, hcy + r * 0.75, x - r * 1.12, hcy + r * 0.4, x - r * 1.08, hcy - r * 0.3)
    p.close()
    return p


def _carre_devant(x, hcy, r):
    p = skia.Path()  # frange de côté + mèches qui couvrent les oreilles
    p.moveTo(x + r * 0.25, hcy - r * 1.12)
    p.cubicTo(x + r * 0.85, hcy - r * 1.08, x + r * 1.05, hcy - r * 0.6, x + r * 1.0, hcy + r * 0.1)
    p.cubicTo(x + r * 0.98, hcy + r * 0.5, x + r * 1.02, hcy + r * 0.75, x + r * 1.1, hcy + r * 0.88)
    p.quadTo(x + r * 0.9, hcy + r * 0.9, x + r * 0.78, hcy + r * 0.72)
    p.cubicTo(x + r * 0.84, hcy + r * 0.3, x + r * 0.84, hcy - r * 0.2, x + r * 0.62, hcy - r * 0.42)
    p.cubicTo(x + r * 0.35, hcy - r * 0.7, x - r * 0.2, hcy - r * 0.45, x - r * 0.62, hcy - r * 0.3)  # frange en biais
    p.cubicTo(x - r * 0.82, hcy - r * 0.05, x - r * 0.84, hcy + r * 0.35, x - r * 0.78, hcy + r * 0.72)
    p.quadTo(x - r * 0.9, hcy + r * 0.9, x - r * 1.1, hcy + r * 0.88)
    p.cubicTo(x - r * 1.02, hcy + r * 0.75, x - r * 0.98, hcy + r * 0.5, x - r * 1.0, hcy + r * 0.1)
    p.cubicTo(x - r * 1.05, hcy - r * 0.7, x - r * 0.4, hcy - r * 1.15, x + r * 0.25, hcy - r * 1.12)
    p.close()
    return p


def _meches(c, x, hcy, r, coul, lignes):
    for (a, b, q) in lignes:
        pth = skia.Path(); pth.moveTo(x + a[0] * r, hcy + a[1] * r); pth.quadTo(x + q[0] * r, hcy + q[1] * r, x + b[0] * r, hcy + b[1] * r)
        st = P(teinte(coul, -0.4), 'stroke', r * 0.035); st.setStrokeCap(skia.Paint.kRound_Cap)
        c.drawPath(pth, st)


def _reflet(c, x, hcy, r, a0=200, sweep=60, rr=0.85, dy=-0.15):
    arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(x - r * rr, hcy + r * (dy - rr), x + r * rr, hcy + r * (dy + rr)), a0, sweep)
    st = P('#FFFFFF', 'stroke', r * 0.1, a=85); st.setStrokeCap(skia.Paint.kRound_Cap)
    c.drawPath(arc, st)


def cheveux_derriere(c, x, hcy, r, coul, style, t, lw):
    if style == 'carre':
        cel(c, _carre_derriere(x, hcy, r), teinte(coul, -0.12), r * 0.08, lw)
    elif style not in ('court', 'plaque'):
        PS.cheveux_derriere(c, x, hcy, r, coul, style, t)


def cheveux_devant(c, x, hcy, r, coul, style, t, lw):
    if style == 'court':
        cel(c, _court_devant(x, hcy, r), coul, r * 0.09, lw, 0.3, 0.22)
        _meches(c, x, hcy, r, coul, [((-0.5, -0.95), (-0.35, -0.55), (-0.5, -0.75)), ((0.0, -1.05), (0.1, -0.6), (0.02, -0.85)), ((0.5, -0.9), (0.42, -0.5), (0.55, -0.7))])
        _reflet(c, x, hcy, r, 205, 50, 0.82, -0.25)
    elif style == 'plaque':
        cel(c, _plaque_devant(x, hcy, r), coul, r * 0.09, lw, 0.28, 0.25)
        _meches(c, x, hcy, r, coul, [((-0.15, -1.08), (0.7, -0.6), (0.3, -1.05)), ((0.0, -0.95), (0.8, -0.35), (0.55, -0.85)), ((-0.3, -1.0), (-0.85, -0.2), (-0.75, -0.8))])
        _reflet(c, x, hcy, r, 220, 60, 0.85, -0.3)
    elif style == 'carre':
        cel(c, _carre_devant(x, hcy, r), coul, r * 0.09, lw, 0.3, 0.22)
        _meches(c, x, hcy, r, coul, [((0.3, -1.0), (-0.3, -0.48), (0.0, -0.8)), ((0.7, -0.8), (0.9, 0.6), (0.98, -0.1)), ((-0.75, -0.6), (-0.92, 0.6), (-0.98, 0.0))])
        _reflet(c, x, hcy, r, 215, 55, 0.88, -0.2)
    else:
        PS.cheveux_devant(c, x, hcy, r, coul, style, t)
        if style != 'chauve':
            _reflet(c, x, hcy, r, 210, 50, 0.85, -0.2)


# ------------------------------------------------------------------ visage
def visage_adulte(c, x, hcy, r, spec, emo, look, blink, coul_ch):
    """Visage plus adulte : yeux en amande plus petits, sourcils épais, nez avec narine, bouche fine, pommettes."""
    peau = spec['peau']
    cy = hcy + r * 0.12
    iris = spec.get('iris', '#6B4226')
    lx = (look or 0) * r * 0.05
    for s in (-1, 1):  # pommettes
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial((x + s * r * 0.55, cy + r * 0.35), r * 0.25, [col(teinte(peau, -0.25), 90), col(peau, 0)]))
        c.drawCircle(x + s * r * 0.55, cy + r * 0.35, r * 0.25, p)
        p.setShader(skia.GradientShader.MakeRadial((x + s * r * 0.5, cy + r * 0.3), r * 0.18, [col('#E8857A', 70), col('#E8857A', 0)]))
        c.drawCircle(x + s * r * 0.5, cy + r * 0.3, r * 0.18, p)
    ouv = {'choc': 1.3, 'peur': 1.25, 'triste': 0.9, 'colere': 0.8, 'decide': 0.8, 'fier': 0.85}.get(emo, 1.0)
    for s in (-1, 1):
        ex, ey = x + s * r * 0.36, cy
        rx, ry = r * 0.21, r * 0.17 * ouv
        if blink:
            pth = skia.Path(); pth.moveTo(ex - rx, ey); pth.quadTo(ex, ey + ry * 0.5, ex + rx, ey)
            st = P(TRAIT, 'stroke', r * 0.04); st.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(pth, st)
        else:
            oeil = skia.Path()  # amande
            oeil.moveTo(ex - rx, ey); oeil.cubicTo(ex - rx * 0.5, ey - ry * 1.3, ex + rx * 0.5, ey - ry * 1.3, ex + rx, ey - ry * 0.1)
            oeil.cubicTo(ex + rx * 0.5, ey + ry * 1.0, ex - rx * 0.5, ey + ry * 1.0, ex - rx, ey); oeil.close()
            c.drawPath(oeil, P('#FAF7F2'))
            c.save(); c.clipPath(oeil, doAntiAlias=True)
            ir = r * 0.125
            g = skia.Paint(AntiAlias=True)
            g.setShader(skia.GradientShader.MakeLinear([(0, ey - ir), (0, ey + ir)], [col(teinte(iris, -0.45)), col(iris), col(teinte(iris, 0.3))], [0, 0.55, 1]))
            c.drawCircle(ex + lx, ey, ir, g)
            c.drawCircle(ex + lx, ey, ir * 0.45, P('#140C0A'))
            c.drawCircle(ex + lx - ir * 0.35, ey - ir * 0.4, ir * 0.28, P('#FFFFFF'))
            c.drawPath(oval(ex, ey - ry * 1.0, rx * 1.3, ry * 0.5), P(teinte(peau, -0.2), a=120))
            if emo == 'triste':
                c.drawPath(poly([(ex - rx * 1.3, ey - ry * 1.5), (ex + rx * 1.3, ey - ry * 1.5), (ex + s * rx * 1.3, ey - ry * 0.2), (ex - s * rx * 1.3, ey - ry * 0.7)]), P(peau))
            elif emo in ('colere', 'decide'):
                c.drawPath(poly([(ex - rx * 1.3, ey - ry * 1.5), (ex + rx * 1.3, ey - ry * 1.5), (ex + s * rx * 1.3, ey - ry * 0.6), (ex - s * rx * 1.3, ey - ry * (0.1 if emo == 'colere' else 0.4))]), P(peau))
            c.restore()
            pth = skia.Path(); pth.moveTo(ex - rx * 1.05, ey + ry * 0.05); pth.cubicTo(ex - rx * 0.5, ey - ry * 1.35, ex + rx * 0.5, ey - ry * 1.35, ex + rx * 1.08, ey - ry * 0.1)
            st = P(TRAIT, 'stroke', r * 0.035); st.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(pth, st)
            c.drawLine(ex + s * rx * 1.0, ey - ry * 0.1, ex + s * rx * 1.25, ey - ry * 0.4, st) if spec.get('cils') else None
            c.drawPath(oval(ex, ey + ry * 1.1, rx * 0.7, r * 0.01), P(teinte(peau, -0.25)))  # pli sous l'œil
            if spec.get('rides'):
                for k in range(2):
                    c.drawLine(ex + s * rx * 1.15, ey + k * r * 0.05, ex + s * rx * 1.45, ey - r * 0.04 + k * r * 0.08, P(teinte(peau, -0.35), 'stroke', r * 0.015))
            if emo == 'triste' and spec.get('larmes', True):
                c.drawPath(oval(ex + s * rx * 0.5, ey + ry * 1.6, r * 0.025, r * 0.045), P('#9FD0E8', a=230))
    if spec.get('lunettes'):
        for s in (-1, 1):
            c.drawPath(oval(x + s * r * 0.36, cy, r * 0.25, r * 0.22), P(spec['lunettes'], 'stroke', r * 0.035))
            c.drawPath(oval(x + s * r * 0.36 - r * 0.08, cy - r * 0.08, r * 0.05, r * 0.03), P('#FFFFFF', a=140))
        c.drawLine(x - r * 0.11, cy - r * 0.02, x + r * 0.11, cy - r * 0.02, P(spec['lunettes'], 'stroke', r * 0.03))
    by = cy - r * 0.3
    bc = teinte(coul_ch, -0.2)
    for s in (-1, 1):  # sourcils épais
        bx = x + s * r * 0.35
        ang = {'triste': -14, 'peur': -14, 'choc': 2, 'colere': 18, 'decide': 12}.get(emo, -3)
        dy = {'choc': -0.1, 'triste': -0.03}.get(emo, 0) * r
        c.save(); c.translate(bx, by + dy); c.rotate(-s * ang)
        b = skia.Path(); b.moveTo(-s * r * 0.2, r * 0.02); b.quadTo(0, -r * 0.06, s * r * 0.2, -r * 0.01); b.lineTo(s * r * 0.19, r * 0.03); b.quadTo(0, -r * 0.01, -s * r * 0.2, r * 0.05); b.close()
        c.drawPath(b, P(bc))
        c.restore()
    # nez : arête + narine
    n = skia.Path(); n.moveTo(x + r * 0.03, cy + r * 0.02); n.quadTo(x + r * 0.08, cy + r * 0.25, x + r * 0.07, cy + r * 0.38)
    n.quadTo(x, cy + r * 0.44, x - r * 0.08, cy + r * 0.38)
    st = P(teinte(peau, -0.38), 'stroke', r * 0.028); st.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(n, st)
    c.drawPath(oval(x - r * 0.04, cy + r * 0.25, r * 0.03, r * 0.1), P('#FFFFFF', a=90))
    my = cy + r * 0.62
    st = P('#6A3030', 'stroke', r * 0.03); st.setStrokeCap(skia.Paint.kRound_Cap)
    if emo in ('choc', 'peur'):
        b = oval(x, my + r * 0.02, r * 0.08, r * 0.1); c.drawPath(b, P('#4A1A1A')); c.drawPath(b, st)
    elif emo == 'fier':
        b = skia.Path(); b.moveTo(x - r * 0.16, my - r * 0.02); b.quadTo(x, my + r * 0.14, x + r * 0.16, my - r * 0.02); b.quadTo(x, my + r * 0.03, x - r * 0.16, my - r * 0.02); b.close()
        c.drawPath(b, P('#4A1A1A'))
        c.save(); c.clipPath(b, doAntiAlias=True); c.drawRect(skia.Rect.MakeLTRB(x - r * 0.16, my - r * 0.03, x + r * 0.16, my + r * 0.03), P('#FFFFFF')); c.restore()
    elif emo == 'triste':
        b = skia.Path(); b.moveTo(x - r * 0.12, my + r * 0.04); b.quadTo(x, my - r * 0.04, x + r * 0.12, my + r * 0.04); c.drawPath(b, st)
    elif emo in ('colere', 'decide'):
        c.drawLine(x - r * 0.12, my, x + r * 0.12, my - r * 0.01, st)
    else:
        b = skia.Path(); b.moveTo(x - r * 0.12, my); b.quadTo(x, my + r * 0.04, x + r * 0.12, my); c.drawPath(b, st)
    lv = spec.get('levres')
    if lv and emo not in ('choc', 'peur', 'fier'):
        c.drawPath(oval(x, my + r * 0.035, r * 0.08, r * 0.022), P(lv, a=150))
    if spec.get('rides'):
        for k in range(3):  # front et sillons
            c.drawLine(x - r * 0.3, hcy - r * 0.55 + k * r * 0.1, x + r * 0.3, hcy - r * 0.56 + k * r * 0.1, P(teinte(peau, -0.3), 'stroke', r * 0.015))
        for s in (-1, 1):
            c.drawLine(x + s * r * 0.2, cy + r * 0.4, x + s * r * 0.26, cy + r * 0.6, P(teinte(peau, -0.3), 'stroke', r * 0.02))


def visage(c, x, hcy, r, spec, emo, look, blink, coul_ch):
    peau = spec['peau']
    cy = hcy + r * 0.16
    iris = spec.get('iris', '#6B4226')
    lx = (look or 0) * r * 0.07
    # joues
    for s in (-1, 1):
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial((x + s * r * 0.52, cy + r * 0.32), r * 0.22, [col('#F08A80', 120), col('#F08A80', 0)]))
        c.drawCircle(x + s * r * 0.52, cy + r * 0.32, r * 0.22, p)
    if spec.get('taches'):
        for s in (-1, 1):
            for k in range(5):
                c.drawCircle(x + s * r * (0.4 + (k % 3) * 0.1), cy + r * (0.22 + (k // 3) * 0.09 + (k % 2) * 0.03), r * 0.018, P('#B5714E', a=170))
    ouv = {'choc': 1.25, 'peur': 1.2, 'triste': 0.95, 'colere': 0.85, 'decide': 0.85, 'fier': 0.9}.get(emo, 1.0)
    for s in (-1, 1):
        ex, ey = x + s * r * 0.36, cy
        rx, ry = r * 0.19, r * 0.24 * ouv
        if blink:
            p = skia.Path(); p.moveTo(ex - rx, ey); p.quadTo(ex, ey + ry * 0.6, ex + rx, ey)
            st = P(TRAIT, 'stroke', r * 0.05); st.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(p, st)
        else:
            oeil = skia.Path(); oeil.addOval(skia.Rect.MakeLTRB(ex - rx, ey - ry, ex + rx, ey + ry))
            c.drawPath(oeil, P('#FFFFFF'))
            c.save(); c.clipPath(oeil, doAntiAlias=True)
            c.drawPath(oval(ex, ey - ry * 0.9, rx * 1.2, ry * 0.45), P('#D8DEE8'))  # ombre de paupière sur le blanc
            ir = r * (0.11 if emo in ('choc', 'peur') else 0.15)
            iy = ey + (r * 0.04 if emo == 'triste' else r * 0.01)
            g = skia.Paint(AntiAlias=True)
            g.setShader(skia.GradientShader.MakeLinear([(0, iy - ir), (0, iy + ir)], [col(teinte(iris, -0.45)), col(iris), col(teinte(iris, 0.35))], [0, 0.55, 1]))
            c.drawCircle(ex + lx, iy, ir, g)
            c.drawCircle(ex + lx, iy, ir * 0.5, P('#140C0A'))
            c.drawCircle(ex + lx - ir * 0.38, iy - ir * 0.42, ir * 0.34, P('#FFFFFF'))
            c.drawCircle(ex + lx + ir * 0.4, iy + ir * 0.38, ir * 0.15, P('#FFFFFF', a=230))
            if emo == 'triste':
                c.drawPath(poly([(ex - rx * 1.3, ey - ry * 1.3), (ex + rx * 1.3, ey - ry * 1.3), (ex + s * rx * 1.3, ey - ry * 0.1), (ex - s * rx * 1.3, ey - ry * 0.6)]), P(peau))
            elif emo in ('colere', 'decide'):
                c.drawPath(poly([(ex - rx * 1.3, ey - ry * 1.3), (ex + rx * 1.3, ey - ry * 1.3), (ex + s * rx * 1.3, ey - ry * 0.55), (ex - s * rx * 1.3, ey - ry * (0.0 if emo == 'colere' else 0.3))]), P(peau))
            elif emo == 'fier':
                c.drawPath(oval(ex, ey + ry * 1.3, rx * 1.4, ry * 0.7), P(peau))
            c.restore()
            # trait de paupière épais + petit cil extérieur
            p = skia.Path(); p.moveTo(ex - rx * 1.08, ey + ry * 0.05); p.cubicTo(ex - rx * 0.8, ey - ry * 1.15, ex + rx * 0.8, ey - ry * 1.15, ex + rx * 1.08, ey + ry * 0.05)
            st = P(TRAIT, 'stroke', r * 0.055); st.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(p, st)
            n = 2 if spec.get('cils') else 1
            for k in range(n):
                ox, oy = ex + s * rx * (1.0 - k * 0.25), ey - ry * (0.15 + k * 0.45)
                c.drawLine(ox, oy, ox + s * r * 0.08, oy - r * 0.06, st)
            c.drawPath(oval(ex, ey + ry * 0.98, rx * 0.6, r * 0.008), P(teinte(peau, -0.3)))
            if emo == 'triste' and spec.get('larmes', True):
                c.drawPath(oval(ex + s * rx * 0.55, ey + ry * 1.3, r * 0.035, r * 0.055), P('#9FD0E8', a=230))
    # sourcils (forme effilée, couleur des cheveux)
    by = cy - r * 0.36
    bc = teinte(coul_ch, -0.15)
    for s in (-1, 1):
        bx = x + s * r * 0.35
        ang = {'triste': -14, 'peur': -14, 'choc': 2, 'colere': 18, 'decide': 10}.get(emo, -4)
        dy = {'choc': -0.12, 'triste': -0.04}.get(emo, 0) * r
        c.save(); c.translate(bx, by + dy); c.rotate(-s * ang)
        b = skia.Path(); b.moveTo(-s * r * 0.18, r * 0.02); b.quadTo(0, -r * 0.08, s * r * 0.18, -r * 0.01); b.quadTo(0, -r * 0.02, -s * r * 0.18, r * 0.02); b.close()
        c.drawPath(b, P(bc)); c.drawPath(b, P(bc, 'stroke', r * 0.03))
        c.restore()
    # nez
    n = skia.Path(); n.moveTo(x + r * 0.02, cy + r * 0.18); n.quadTo(x + r * 0.09, cy + r * 0.3, x - r * 0.02, cy + r * 0.31)
    st = P(teinte(peau, -0.35), 'stroke', r * 0.035); st.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(n, st)
    c.drawCircle(x - r * 0.02, cy + r * 0.2, r * 0.025, P('#FFFFFF', a=110))
    # bouche
    my = cy + r * 0.5
    lv = spec.get('levres')
    st = P('#5A2626', 'stroke', r * 0.04); st.setStrokeCap(skia.Paint.kRound_Cap)
    if emo in ('choc', 'peur'):
        b = oval(x, my + r * 0.02, r * 0.1, r * 0.14); c.drawPath(b, P('#5A1E1E')); c.drawPath(b, st)
        c.drawPath(oval(x, my + r * 0.1, r * 0.06, r * 0.035), P('#E8857A'))
    elif emo == 'fier':
        b = skia.Path(); b.moveTo(x - r * 0.2, my - r * 0.04); b.quadTo(x, my + r * 0.24, x + r * 0.2, my - r * 0.04); b.quadTo(x, my + r * 0.02, x - r * 0.2, my - r * 0.04); b.close()
        c.drawPath(b, P('#5A1E1E'))
        c.save(); c.clipPath(b, doAntiAlias=True); c.drawRect(skia.Rect.MakeLTRB(x - r * 0.2, my - r * 0.06, x + r * 0.2, my + r * 0.03), P('#FFFFFF'))
        c.drawPath(oval(x, my + r * 0.15, r * 0.09, r * 0.05), P('#E8857A')); c.restore()
        c.drawPath(b, st)
    elif emo == 'triste':
        b = skia.Path(); b.moveTo(x - r * 0.14, my + r * 0.06); b.quadTo(x, my - r * 0.06, x + r * 0.14, my + r * 0.06); c.drawPath(b, st)
    elif emo == 'colere':
        b = skia.Path(); b.moveTo(x - r * 0.16, my + r * 0.04); b.quadTo(x, my - r * 0.04, x + r * 0.16, my + r * 0.04); c.drawPath(b, st)
    elif emo == 'decide':
        c.drawLine(x - r * 0.13, my + r * 0.01, x + r * 0.13, my - r * 0.02, st)
    else:
        b = skia.Path(); b.moveTo(x - r * 0.14, my - r * 0.01); b.quadTo(x, my + r * 0.08, x + r * 0.14, my - r * 0.01); c.drawPath(b, st)
    if lv and emo not in ('choc', 'peur', 'fier'):
        c.drawPath(oval(x, my + r * 0.04, r * 0.1, r * 0.03), P(lv, a=150))


def tete(c, x, hcy, r, spec, emo, look, blink, t, back, lw):
    coul_ch, style = spec['cheveux']
    peau = spec['peau']
    cheveux_derriere(c, x, hcy, r, coul_ch, style, t, lw)
    for s in (-1, 1):  # oreilles discrètes
        e = oval(x + s * r * 0.93, hcy + r * 0.2, r * 0.12, r * 0.17)
        c.drawPath(e, P(peau)); c.drawPath(e, P(TRAIT, 'stroke', lw * 0.8))
        c.drawPath(oval(x + s * r * 0.93, hcy + r * 0.2, r * 0.05, r * 0.09), P(teinte(peau, -0.2)))
    head = tete_forme(x, hcy, r)
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x - r * 0.3, hcy - r * 0.35), r * 1.6, [col(teinte(peau, 0.22)), col(peau), col(teinte(peau, -0.1))], [0, 0.55, 1]))
    c.drawPath(head, p)
    c.save(); c.clipPath(head, doAntiAlias=True)
    c.drawPath(_op(head, _dec(head, -r * 0.12, -r * 0.04), skia.PathOp.kDifference_PathOp), P(teinte(peau, -0.16), a=160))
    if style in ('court', 'carre', 'plaque') and not back:
        f = {'court': _court_devant, 'carre': _carre_devant, 'plaque': _plaque_devant}[style]
        c.drawPath(_dec(f(x, hcy, r), r * 0.04, r * 0.08), P(teinte(peau, -0.22), a=140))  # ombre des cheveux sur le front
    c.restore()
    c.drawPath(head, P(TRAIT, 'stroke', lw))
    if back:
        if style in ('court', 'plaque'):
            pth = tete_forme(x, hcy - r * 0.05, r * 1.04)
            cel(c, _op(pth, oval(x, hcy + r * 1.1, r * 1.2, r * 0.55), skia.PathOp.kDifference_PathOp), coul_ch, r * 0.09, lw)
        elif style == 'carre':
            cel(c, _carre_derriere(x, hcy, r), coul_ch, r * 0.09, lw)
        else:
            PS.cheveux_derriere(c, x, hcy, r, coul_ch, style, t)
            from dessin import shape, rrect
            if style != 'chauve':
                shape(c, rrect(x - r * 1.0, hcy - r * 1.08, r * 2.0, r * (2.1 if style == 'longs' else 1.4), r * 0.9), coul_ch)
        _reflet(c, x, hcy, r, 200, 70, 0.85, -0.1)
    else:
        (visage_adulte if (MAT or spec.get('mature')) else visage)(c, x, hcy, r, spec, emo, look, blink, coul_ch)
        cheveux_devant(c, x, hcy, r, coul_ch, style, t, lw)
