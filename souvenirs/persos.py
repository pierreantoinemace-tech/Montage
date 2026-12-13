"""Personnages uniques de la série LES SOUVENIRS (même ADN « tête ronde », mais vraies tenues,
coiffures, accessoires, morphologies, bras articulés et ombre au sol)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'survie'))
import skia
import dessin as D
from dessin import P, shape, rrect, oval, poly, text, lerp, clamp, LINE, LW


def col(h, a=255):
    h = h.lstrip('#'); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def teinte(h, k):
    """Éclaircit (k>0) ou assombrit (k<0) une couleur."""
    h = h.lstrip('#'); v = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    v = [min(255, int(x + (255 - x) * k)) if k > 0 else int(x * (1 + k)) for x in v]
    return '#' + ''.join(f'{x:02X}' for x in v)


def degrade(c, path, top, bot, y0, y1, lw=LW):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [col(top), col(bot)]))
    c.drawPath(path, p)
    if lw:
        c.drawPath(path, P(LINE, 'stroke', lw))


def ik(x0, y0, x1, y1, L1, L2, bend=1):
    dx, dy = x1 - x0, y1 - y0
    d = max(1e-3, min(math.hypot(dx, dy), L1 + L2 - 0.5))
    a = math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
    base = math.atan2(dy, dx)
    return x0 + math.cos(base + bend * a) * L1, y0 + math.sin(base + bend * a) * L1


def coude(sx, sy, hx, hy, L, cote):
    """Coude naturel : toujours sous la ligne épaule-main ; si le bras pend, légèrement vers l'extérieur."""
    e1 = ik(sx, sy, hx, hy, L, L, 1)
    e2 = ik(sx, sy, hx, hy, L, L, -1)
    if abs(e1[1] - e2[1]) < L * 0.25:  # bras presque vertical : coude vers l'extérieur du corps
        return e1 if (e1[0] - sx) * cote > (e2[0] - sx) * cote else e2
    return e1 if e1[1] > e2[1] else e2


def membre(c, pts, w, fill):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    st = P(LINE, 'stroke', w + 2 * LW); st.setStrokeCap(skia.Paint.kRound_Cap); st.setStrokeJoin(skia.Paint.kRound_Join)
    c.drawPath(p, st)
    f = P(fill, 'stroke', w); f.setStrokeCap(skia.Paint.kRound_Cap); f.setStrokeJoin(skia.Paint.kRound_Join)
    c.drawPath(p, f)


def ombre_sol(c, x, fy, h, a=70):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, fy), h * 0.3, [skia.Color(0, 0, 0, a), skia.Color(0, 0, 0, 0)]))
    c.save(); c.translate(x, fy); c.scale(1, 0.18); c.translate(-x, -fy)
    c.drawCircle(x, fy, h * 0.3, p)
    c.restore()


# ------------------------------------------------------------------ la distribution
CAST = {
    'maman': dict(peau='#F1D2BC', cheveux=('#6B3B24', 'chignon'), haut=('#D9A441', 'gilet', '#F7EEDC'), bas=('#2F5D5C', 'jupe'),
                  chaussures='#5A2E22', boucles='#F4F1E8', levres='#B8475A', cils=True, largeur=0.31),
    'toi': dict(peau='#E9C3A6', cheveux=('#2A1A14', 'boucles'), haut=('#4F7A52', 'bomber', '#F4F1E8'), bas=('#34466E', 'jean'),
                chaussures='#F4F4F4', taches=True, largeur=0.33),
    'enfant': dict(peau='#E9C3A6', cheveux=('#2A1A14', 'boucles'), haut=('#E8553E', 'rayures', '#FFFFFF'), bas=('#34466E', 'jean'),
                   chaussures='#F4F4F4', taches=True, largeur=0.36, tete=0.19),
    'oncle': dict(peau='#F0C7A8', cheveux=('#B9B4AC', 'chauve'), haut=('#E86A4A', 'hawai', '#FFE08A'), bas=('#C9B48A', 'pantalon'),
                  chaussures='#6B4226', moustache='#8A8580', ventre=True, largeur=0.42, joues=True),
    'vendeuse': dict(peau='#F4DDD0', cheveux=('#D9D9E3', 'carre'), haut=('#6A3E8C', 'robe', '#C9A2FF'), bas=('#4A2A66', 'jupe'),
                     chaussures='#2A1A2E', lunettes='#C9A24A', broche='#FFD23F', levres='#8C2E5A', cils=True, largeur=0.3),
    'client': dict(peau='#C68E6A', cheveux=('#1A1410', 'court'), haut=('#F2C14E', 'cire', '#E0A82E'), bas=('#3B3F52', 'jean'),
                   chaussures='#3A2A20', bonnet='#3D6FA8', largeur=0.34),
}


def cheveux_derriere(c, x, hcy, r, couleur, style, t):
    if style == 'carre':
        shape(c, rrect(x - r * 1.08, hcy - r * 1.05, r * 2.16, r * 1.85, r * 0.7), couleur)
    if style == 'chignon':
        shape(c, oval(x, hcy - r * 1.05, r * 0.42, r * 0.36), couleur)
    if style == 'longs':  # masse arrière : s'arrête aux épaules, pointes effilées
        sw = math.sin(t * 1.6) * r * 0.035
        fonce = teinte(couleur, -0.18)
        p = skia.Path(); p.moveTo(x - r * 0.98, hcy - r * 0.1)
        p.cubicTo(x - r * 1.08, hcy + r * 0.55, x - r * 1.04 + sw, hcy + r * 0.95, x - r * 0.96 + sw, hcy + r * 1.25)
        pts = [(-0.82, 1.08), (-0.7, 1.2), (-0.6, 1.0), (0.6, 1.0), (0.7, 1.2), (0.82, 1.08), (0.96, 1.25)]
        for px, py in pts:
            p.lineTo(x + r * px + sw, hcy + r * py)
        p.cubicTo(x + r * 1.04 + sw, hcy + r * 0.95, x + r * 1.08, hcy + r * 0.55, x + r * 0.98, hcy - r * 0.1)
        p.arcTo(skia.Rect.MakeLTRB(x - r * 1.06, hcy - r * 1.1, x + r * 1.06, hcy + r * 0.9), 0, -180, False)
        p.close()
        shape(c, p, fonce)


def cheveux_devant(c, x, hcy, r, couleur, style, t, back=False):
    clair = teinte(couleur, 0.25)
    if style == 'chauve':
        for s in (-1, 1):  # couronne grise sur les côtés
            shape(c, oval(x + s * r * 0.92, hcy - r * 0.05, r * 0.2, r * 0.4), couleur, 3)
        c.drawPath(oval(x - r * 0.3, hcy - r * 0.6, r * 0.25, r * 0.12), P('#FFFFFF', a=90))  # crâne qui brille
        return
    if style == 'boucles':
        for k in range(11):
            a = math.pi * (1.05 + k * 0.09)
            cx, cy = x + math.cos(a) * r * 0.92, hcy - r * 0.1 + math.sin(a) * r * 0.95
            shape(c, oval(cx, cy, r * 0.3, r * 0.3), couleur, 3)
        for k in range(4):
            shape(c, oval(x - r * 0.45 + k * r * 0.3, hcy - r * 0.72 + (k % 2) * r * 0.08, r * 0.24, r * 0.22), couleur, 3)
        c.drawPath(oval(x - r * 0.3, hcy - r * 0.85, r * 0.18, r * 0.07), P(clair, a=200))
        return
    if style == 'court':
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r * 1.02, hcy - r * 1.1, x + r * 1.02, hcy + r * 0.9), 180, 180)
        p.lineTo(x + r * 0.85, hcy - r * 0.5); p.quadTo(x, hcy - r * 0.78, x - r * 0.85, hcy - r * 0.5); p.close()
        shape(c, p, couleur)
        return
    if style == 'chignon':
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r * 1.02, hcy - r * 1.08, x + r * 1.02, hcy + r * 0.9), 180, 180)
        p.lineTo(x + r * 0.9, hcy - r * 0.2); p.quadTo(x + r * 0.2, hcy - r * 0.75, x - r * 0.35, hcy - r * 0.55)
        p.quadTo(x - r * 0.8, hcy - r * 0.35, x - r * 0.95, hcy + r * 0.1); p.close()
        shape(c, p, couleur)
        q = skia.Path(); q.moveTo(x - r * 0.8, hcy - r * 0.15)  # une mèche qui s'échappe
        q.quadTo(x - r * 0.98, hcy + r * 0.15 + math.sin(t * 2) * r * 0.04, x - r * 0.86, hcy + r * 0.32)
        c.drawPath(q, P(couleur, 'stroke', r * 0.06))
        c.drawPath(oval(x + r * 0.2, hcy - r * 0.8, r * 0.25, r * 0.07), P(clair, a=180))
        return
    if style == 'longs':
        if back:
            shape(c, oval(x, hcy - r * 0.08, r * 1.08, r * 1.04), couleur)
            return
        fonce = teinte(couleur, -0.25)
        sw = math.sin(t * 1.6 + 1) * r * 0.03
        # calotte
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r * 1.07, hcy - r * 1.12, x + r * 1.07, hcy + r * 0.88), 180, 180)
        p.lineTo(x + r * 1.02, hcy - r * 0.05); p.quadTo(x + r * 0.6, hcy - r * 0.7, x, hcy - r * 0.72)
        p.quadTo(x - r * 0.6, hcy - r * 0.7, x - r * 1.02, hcy - r * 0.05); p.close()
        shape(c, p, couleur)
        # frange en 3 mèches, décalée sur le côté
        for (a, b, cc) in ((-0.95, -0.25, -0.15), (-0.35, 0.3, -0.28), (0.2, 0.85, -0.2)):
            q = skia.Path(); q.moveTo(x + r * a, hcy - r * 0.72)
            q.quadTo(x + r * (a + b) / 2, hcy - r * 0.9, x + r * b, hcy - r * 0.7)
            q.quadTo(x + r * (b - 0.05), hcy - r * 0.45, x + r * (a + b) / 2 + r * 0.12, hcy + r * cc)
            q.quadTo(x + r * (a + 0.1), hcy - r * 0.42, x + r * a, hcy - r * 0.72); q.close()
            shape(c, q, couleur, 3)
        # mèches avant le long des joues, effilées
        for s_ in (-1, 1):
            q = skia.Path(); q.moveTo(x + s_ * r * 0.86, hcy - r * 0.35)
            q.cubicTo(x + s_ * r * 0.92, hcy + r * 0.35, x + s_ * r * 0.86 + sw, hcy + r * 0.85, x + s_ * r * 0.78 + sw, hcy + r * 1.3)
            q.cubicTo(x + s_ * r * 1.0 + sw, hcy + r * 1.0, x + s_ * r * 1.12, hcy + r * 0.4, x + s_ * r * 1.06, hcy - r * 0.3); q.close()
            shape(c, q, couleur, 3)
            for k in range(2):  # texture
                tq = skia.Path(); tq.moveTo(x + s_ * r * (0.92 + k * 0.07), hcy)
                tq.quadTo(x + s_ * r * (0.97 + k * 0.05), hcy + r * 0.5, x + s_ * r * (0.88 + k * 0.08) + sw, hcy + r * 0.95)
                c.drawPath(tq, P(fonce, 'stroke', max(2, r * 0.03)))
        for k in range(3):  # texture sur la calotte
            tq = skia.Path(); tq.moveTo(x - r * 0.1 + k * r * 0.25, hcy - r * 1.05)
            tq.quadTo(x + r * 0.2 + k * r * 0.25, hcy - r * 0.95, x + r * 0.35 + k * r * 0.22, hcy - r * 0.78)
            c.drawPath(tq, P(fonce, 'stroke', max(2, r * 0.03)))
        c.drawPath(oval(x - r * 0.4, hcy - r * 0.86, r * 0.28, r * 0.06), P(clair, a=210))
        c.drawPath(oval(x + r * 0.95, hcy + r * 0.3, r * 0.04, r * 0.2), P(clair, a=150))
        return
    if style == 'carre':
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r * 1.08, hcy - r * 1.1, x + r * 1.08, hcy + r * 0.9), 180, 180)
        p.lineTo(x + r * 1.08, hcy + r * 0.5); p.lineTo(x + r * 0.75, hcy + r * 0.5); p.lineTo(x + r * 0.75, hcy - r * 0.3)
        p.quadTo(x, hcy - r * 0.62, x - r * 0.45, hcy - r * 0.45); p.lineTo(x - r * 0.75, hcy - r * 0.2)
        p.lineTo(x - r * 0.75, hcy + r * 0.5); p.lineTo(x - r * 1.08, hcy + r * 0.5); p.close()
        shape(c, p, couleur)
        c.drawPath(oval(x - r * 0.3, hcy - r * 0.85, r * 0.3, r * 0.07), P('#FFFFFF', a=150))


EXPRESSIF = False  # activé par les séries qui veulent des yeux détaillés (iris, reflets, paupières)


def visage_expressif(c, x, cy, r, spec, emo, look, blink, mouth):
    peau = spec['peau']
    iris = spec.get('iris', '#6B4226')
    lx = (look or 0) * r * 0.06
    ouv = {'choc': 1.3, 'peur': 1.25, 'triste': 0.9, 'colere': 0.85, 'decide': 0.8}.get(emo, 1.0)
    for s in (-1, 1):
        ex, ey = x + s * r * 0.33, cy
        rx, ry = r * 0.16, r * 0.19 * ouv
        if blink:
            p = skia.Path(); p.moveTo(ex - rx, ey); p.quadTo(ex, ey + ry * 0.7, ex + rx, ey)
            c.drawPath(p, P(LINE, 'stroke', max(4, r * 0.06)))
            continue
        c.save()
        clip = skia.Path(); clip.addOval(skia.Rect.MakeLTRB(ex - rx, ey - ry, ex + rx, ey + ry))
        c.drawPath(clip, P('#FFFFFF'))
        c.clipPath(clip, doAntiAlias=True)
        ir = r * (0.085 if emo in ('choc', 'peur') else 0.115)
        iy = ey + (r * 0.05 if emo == 'triste' else 0)
        c.drawCircle(ex + lx, iy, ir, P(iris)); c.drawCircle(ex + lx, iy, ir * 0.55, P('#1A1210'))
        c.drawCircle(ex + lx - ir * 0.35, iy - ir * 0.4, ir * 0.32, P('#FFFFFF'))
        c.drawCircle(ex + lx + ir * 0.35, iy + ir * 0.35, ir * 0.14, P('#FFFFFF'))
        # paupières selon l'émotion (couleur peau)
        if emo == 'triste':
            c.drawPath(poly([(ex - rx * 1.2, ey - ry * 1.2), (ex + rx * 1.2, ey - ry * 1.2), (ex + s * rx * 1.2, ey - ry * 0.05), (ex - s * rx * 1.2, ey - ry * 0.55)]), P(peau))
        elif emo in ('colere', 'decide'):
            c.drawPath(poly([(ex - rx * 1.2, ey - ry * 1.2), (ex + rx * 1.2, ey - ry * 1.2), (ex + s * rx * 1.2, ey - ry * 0.55), (ex - s * rx * 1.2, ey - ry * (0.0 if emo == 'colere' else 0.35))]), P(peau))
        elif emo == 'fier':
            c.drawPath(oval(ex, ey + ry * 1.25, rx * 1.3, ry * 0.65), P(peau))
        c.restore()
        c.drawPath(clip, P(LINE, 'stroke', max(3, r * 0.045)))
        p = skia.Path(); p.moveTo(ex - rx * 1.05, ey - ry * 0.2); p.quadTo(ex, ey - ry * 1.35, ex + rx * 1.05, ey - ry * 0.2)
        c.drawPath(p, P(LINE, 'stroke', max(4, r * 0.07)))
        if emo == 'triste' and spec.get('larmes', True):
            c.drawPath(oval(ex + s * rx * 0.5, ey + ry * 1.25, r * 0.035, r * 0.055), P('#9FD0E8', a=220))
    by = cy - r * 0.33
    for s in (-1, 1):  # sourcils très expressifs
        bx = x + s * r * 0.34
        if emo in ('triste', 'peur'):
            a, b = (bx - s * r * 0.17, by - r * 0.12), (bx + s * r * 0.15, by + r * 0.02)
        elif emo == 'choc':
            a, b = (bx - s * r * 0.16, by - r * 0.16), (bx + s * r * 0.16, by - r * 0.14)
        elif emo == 'colere':
            a, b = (bx - s * r * 0.17, by + r * 0.12), (bx + s * r * 0.15, by - r * 0.08)
        elif emo == 'decide':
            a, b = (bx - s * r * 0.17, by + r * 0.06), (bx + s * r * 0.15, by - r * 0.04)
        else:
            a, b = (bx - s * r * 0.16, by - r * 0.04), (bx + s * r * 0.16, by - r * 0.08)
        c.drawLine(*a, *b, P(LINE, 'stroke', max(5, r * 0.08)))
    my = cy + r * 0.52
    if mouth is None:
        mouth = {'peur': 0.7, 'choc': 0.9}.get(emo, 0)
    if mouth > 0.05:
        shape(c, oval(x, my, r * 0.14 + r * 0.03 * mouth, r * 0.06 + r * 0.16 * mouth), '#5A1E1E', 4)
        c.drawPath(oval(x, my + r * 0.05 * mouth, r * 0.08, r * 0.04 * mouth), P('#E8857A'))
    elif emo == 'triste':
        p = skia.Path(); p.moveTo(x - r * 0.18, my + r * 0.05); p.quadTo(x, my - r * 0.1, x + r * 0.18, my + r * 0.05)
        c.drawPath(p, P(LINE, 'stroke', max(4, r * 0.06)))
    elif emo == 'colere':
        shape(c, rrect(x - r * 0.2, my - r * 0.05, r * 0.4, r * 0.12, r * 0.04), '#FFFFFF', 4)
        c.drawLine(x - r * 0.2, my + r * 0.01, x + r * 0.2, my + r * 0.01, P(LINE, 'stroke', 3))
    elif emo == 'decide':
        c.drawLine(x - r * 0.18, my, x + r * 0.18, my - r * 0.03, P(LINE, 'stroke', max(4, r * 0.06)))
    elif emo == 'fier':
        p = skia.Path(); p.moveTo(x - r * 0.22, my - r * 0.05); p.quadTo(x, my + r * 0.22, x + r * 0.22, my - r * 0.05); p.close()
        shape(c, p, '#5A1E1E', 4)
        c.drawPath(rrect(x - r * 0.15, my - r * 0.04, r * 0.3, r * 0.06, r * 0.02), P('#FFFFFF'))
    else:
        p = skia.Path(); p.moveTo(x - r * 0.18, my - r * 0.02); p.quadTo(x, my + r * 0.1, x + r * 0.18, my - r * 0.02)
        c.drawPath(p, P(LINE, 'stroke', max(4, r * 0.06)))


def visage(c, x, hcy, r, spec, emo, look, blink, mouth):
    cy = hcy + r * 0.12
    for s in (-1, 1):  # oreilles
        shape(c, oval(x + s * r * 0.95, cy, r * 0.16, r * 0.22), spec['peau'], 3)
    if spec.get('joues') or emo in ('fier',):
        for s in (-1, 1):
            c.drawPath(oval(x + s * r * 0.5, cy + r * 0.3, r * 0.16, r * 0.09), P('#E8857A', a=110))
    if spec.get('taches'):
        for s in (-1, 1):
            for k in range(4):
                c.drawCircle(x + s * r * (0.38 + (k % 2) * 0.13), cy + r * (0.18 + (k // 2) * 0.1), r * 0.025, P('#B5714E', a=200))
    if EXPRESSIF:
        visage_expressif(c, x, cy, r, spec, emo, look, blink, mouth)
    else:
        D.face(c, x, cy, r, emo, 'x', blink, look, mouth)
    c.drawPath(oval(x, cy + r * 0.27, r * 0.07, r * 0.05), P(teinte(spec['peau'], -0.18)))  # petit nez
    if spec.get('cils') and not blink and emo not in ('peur', 'choc'):
        for s in (-1, 1):
            ex = x + s * r * 0.32
            for k in (-1, 0, 1):
                c.drawLine(ex + k * r * 0.05 + s * r * 0.05, cy - r * 0.05, ex + k * r * 0.07 + s * r * 0.1, cy - r * 0.14, P(LINE, 'stroke', 3))
    if spec.get('levres') and (mouth or 0) < 0.05 and emo not in ('peur', 'choc'):
        p = skia.Path(); my = cy + r * 0.5
        p.moveTo(x - r * 0.16, my); p.quadTo(x, my + r * (0.1 if emo != 'triste' else -0.08), x + r * 0.16, my)
        c.drawPath(p, P(spec['levres'], 'stroke', r * 0.07))
    if spec.get('moustache'):
        m = skia.Path(); my = cy + r * 0.4
        m.moveTo(x, my - r * 0.06)
        m.cubicTo(x - r * 0.2, my - r * 0.2, x - r * 0.5, my - r * 0.05, x - r * 0.62, my - r * 0.25)
        m.cubicTo(x - r * 0.55, my + r * 0.1, x - r * 0.2, my + r * 0.1, x, my + r * 0.02)
        m.cubicTo(x + r * 0.2, my + r * 0.1, x + r * 0.55, my + r * 0.1, x + r * 0.62, my - r * 0.25)
        m.cubicTo(x + r * 0.5, my - r * 0.05, x + r * 0.2, my - r * 0.2, x, my - r * 0.06)
        shape(c, m, spec['moustache'], 3)
    if spec.get('lunettes'):
        for s in (-1, 1):
            c.drawCircle(x + s * r * 0.32, cy, r * 0.21, P(spec['lunettes'], 'stroke', 6))
            c.drawCircle(x + s * r * 0.32, cy, r * 0.21, P('#FFFFFF', a=40))
        c.drawLine(x - r * 0.11, cy, x + r * 0.11, cy, P(spec['lunettes'], 'stroke', 5))
    if spec.get('boucles'):
        for s in (-1, 1):
            c.drawCircle(x + s * r * 0.95, cy + r * 0.25, r * 0.07, P(spec['boucles'])); c.drawCircle(x + s * r * 0.95, cy + r * 0.25, r * 0.07, P(LINE, 'stroke', 2))


def motif(c, clip, x, y0, y1, w, style, coul2, t):
    c.save(); c.clipPath(clip, doAntiAlias=True)
    if style == 'rayures':
        for k in range(12):
            c.drawRect(skia.Rect.MakeLTRB(x - w, y0 + k * (y1 - y0) / 7, x + w, y0 + k * (y1 - y0) / 7 + (y1 - y0) / 14), P(coul2))
    elif style == 'hawai':
        for k in range(14):
            fx = x - w * 0.5 + (k * 37 % 100) / 100 * w
            fy = y0 + (k * 53 % 100) / 100 * (y1 - y0)
            for a in range(5):
                ang = a * 72 + k * 20
                c.drawCircle(fx + math.cos(math.radians(ang)) * w * 0.05, fy + math.sin(math.radians(ang)) * w * 0.05, w * 0.045, P(coul2))
            c.drawCircle(fx, fy, w * 0.03, P('#FFFFFF'))
    elif style == 'gilet':
        c.drawRect(skia.Rect.MakeLTRB(x - w * 0.16, y0, x + w * 0.16, y1), P(coul2))  # chemisier au milieu
        for k in range(4):
            c.drawCircle(x + w * 0.2, y0 + (k + 1) * (y1 - y0) / 5, w * 0.03, P('#8C5A1E'))
        for k in range(8):  # côtes du tricot
            c.drawLine(x - w * 0.5 + k * w * 0.14, y1 - (y1 - y0) * 0.12, x - w * 0.5 + k * w * 0.14, y1, P(teinte('#D9A441', -0.2), 'stroke', 3))
    elif style == 'bomber':
        c.drawRect(skia.Rect.MakeLTRB(x - w * 0.1, y0, x + w * 0.1, y1), P(coul2))  # t-shirt
        c.drawLine(x + w * 0.1, y0, x + w * 0.1, y1, P('#C0C0C0', 'stroke', 4))  # zip
        c.drawRect(skia.Rect.MakeLTRB(x - w, y1 - (y1 - y0) * 0.1, x + w, y1), P(teinte('#4F7A52', -0.25)))
    elif style == 'robe':
        for k in range(3):
            c.drawLine(x - w, y0 + (k + 1) * (y1 - y0) / 4, x + w, y0 + (k + 1) * (y1 - y0) / 4, P(coul2, 'stroke', 3, a=120))
    elif style == 'cire':
        for k in range(3):
            c.drawRect(skia.Rect.MakeXYWH(x - w * 0.05, y0 + (k + 1) * (y1 - y0) / 4, w * 0.1, w * 0.06), P('#3A2A20'))
    c.restore()


def perso(c, x, fy, h, qui, emo='neutre', mains=None, t=0.0, look=0.0, blink=None, mouth=None, back=False, ombre=True, bob=True, casque=False):
    """Dessine un personnage de la distribution. mains : [(x,y) gauche, (x,y) droite] en coordonnées absolues
    (bras articulés au coude) ; None = bras le long du corps avec léger balancement."""
    spec = CAST[qui]
    r = h * spec.get('tete', 0.15)
    if ombre:
        ombre_sol(c, x, fy, h)
    fy_b = fy - (abs(math.sin(t * 2.2)) * h * 0.006 if bob else 0)
    hcy = fy_b - h + r
    sh_y = hcy + r * 1.05
    hip_y = fy_b - h * 0.40
    tw = h * spec.get('largeur', 0.33)
    if blink is None:
        blink = (t % 3.3) < 0.12
    # jambes
    jupe = spec['bas'][1] == 'jupe'
    for s in (-1, 1):
        lx = x + s * h * 0.072
        w1, w2 = h * (0.13 if not jupe else 0.09), h * 0.075
        leg = skia.Path()
        leg.moveTo(lx - w1 / 2, hip_y - 10); leg.lineTo(lx + w1 / 2, hip_y - 10)
        leg.quadTo(lx + w1 / 2 + h * 0.005, (hip_y + fy) / 2, lx + w2 / 2, fy - h * 0.04)
        leg.lineTo(lx - w2 / 2, fy - h * 0.04)
        leg.quadTo(lx - w1 / 2 - h * 0.005, (hip_y + fy) / 2, lx - w1 / 2, hip_y - 10); leg.close()
        shape(c, leg, spec['bas'][0] if not jupe else teinte(spec['peau'], -0.05))
        shape(c, oval(lx + s * h * 0.03, fy - h * 0.03, h * 0.095, h * 0.045), spec['chaussures'])
        c.drawPath(oval(lx + s * h * 0.01, fy - h * 0.05, h * 0.05, h * 0.012), P('#FFFFFF', a=80))
    # bras (cible des mains)
    if mains is None:
        sw = math.sin(t * 1.6) * h * 0.01
        mains = [(x - tw * 0.40 - h * 0.05, sh_y + h * 0.43 + sw), (x + tw * 0.40 + h * 0.05, sh_y + h * 0.43 - sw)]  # bras presque tendus le long du corps
    def bras():
        for k, s in enumerate((-1, 1)):
            sx, sy = x + s * tw * 0.40, sh_y + h * 0.05
            hx, hy = mains[k]
            ex, ey = coude(sx, sy, hx, hy, h * 0.2, s)
            membre(c, [(sx, sy), (ex, ey), (hx, hy)], h * 0.075, spec['haut'][0])
            ang = math.atan2(hy - ey, hx - ex)
            c.save(); c.translate(hx, hy); c.rotate(math.degrees(ang) - 90)
            shape(c, rrect(-h * 0.04, -h * 0.025, h * 0.08, h * 0.075, h * 0.035), spec['peau'], LW * 0.8)  # main douce
            c.drawPath(oval(s * -h * 0.035, -h * 0.005, h * 0.017, h * 0.03), P(teinte(spec['peau'], -0.12)))  # pouce
            c.restore()
    if not back:
        bras()
    # torse
    bottom = hip_y + (h * 0.22 if jupe else 0)
    flare = h * 0.07 if jupe else 0
    belly = h * 0.07 if spec.get('ventre') else 0
    tor = skia.Path()
    mid = (sh_y + bottom) / 2
    tor.moveTo(x - tw * 0.18, sh_y - h * 0.005)
    tor.quadTo(x, sh_y - h * 0.02, x + tw * 0.18, sh_y - h * 0.005)
    tor.cubicTo(x + tw * 0.46, sh_y, x + tw * 0.53, sh_y + h * 0.02, x + tw * 0.5, sh_y + h * 0.09)  # épaule ronde
    tor.cubicTo(x + tw * 0.44 + belly * 1.4, mid - h * 0.02, x + tw * 0.40 + belly * 1.2, mid + h * 0.05, x + tw * 0.47 + flare, bottom - h * 0.03)
    tor.quadTo(x + tw * 0.49 + flare, bottom, x + tw * 0.38 + flare, bottom)
    tor.quadTo(x, bottom + h * 0.012, x - tw * 0.38 - flare, bottom)
    tor.quadTo(x - tw * 0.49 - flare, bottom, x - tw * 0.47 - flare, bottom - h * 0.03)
    tor.cubicTo(x - tw * 0.40 - belly * 1.2, mid + h * 0.05, x - tw * 0.44 - belly * 1.4, mid - h * 0.02, x - tw * 0.5, sh_y + h * 0.09)
    tor.cubicTo(x - tw * 0.53, sh_y + h * 0.02, x - tw * 0.46, sh_y, x - tw * 0.18, sh_y - h * 0.005)
    tor.close()
    coul = spec['haut'][0]
    degrade(c, tor, teinte(coul, 0.12), teinte(coul, -0.12), sh_y, bottom)
    if not back:
        motif(c, tor, x, sh_y, hip_y, tw, spec['haut'][1], spec['haut'][2], t)
        if jupe:
            c.save(); c.clipPath(tor, doAntiAlias=True)
            c.drawRect(skia.Rect.MakeLTRB(x - tw, hip_y - h * 0.02, x + tw, bottom + 5), P(spec['bas'][0]))
            c.restore()
        if spec.get('broche'):
            shape(c, oval(x - tw * 0.25, sh_y + h * 0.08, h * 0.022, h * 0.022), spec['broche'], 3)
        if spec['haut'][1] == 'hawai':  # col ouvert
            shape(c, poly([(x - tw * 0.22, sh_y + 2), (x, sh_y + h * 0.09), (x + tw * 0.22, sh_y + 2)]), spec['peau'], 3)
        if spec['haut'][1] == 'cire':
            shape(c, poly([(x - tw * 0.25, sh_y + 2), (x, sh_y + h * 0.07), (x + tw * 0.25, sh_y + 2)]), teinte(coul, -0.15), 3)
    c.drawPath(tor, P(LINE, 'stroke', LW))
    c.save(); c.clipPath(tor, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(x + tw * 0.18, sh_y, x + tw + flare + belly, bottom), P('#000000', a=40))
    c.restore()
    if back:
        bras()
    # tête
    coul_ch, style = spec['cheveux']
    cheveux_derriere(c, x, hcy, r, coul_ch, style, t)
    shape(c, rrect(x - r * 0.24, hcy + r * 0.7, r * 0.48, r * 0.5, r * 0.2), spec['peau'])  # cou
    head = oval(x, hcy, r * 0.95, r * 1.05)
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x - r * 0.3, hcy - r * 0.35), r * 1.5, [col(teinte(spec['peau'], 0.25)), col(spec['peau']), col(teinte(spec['peau'], -0.12))], [0, 0.55, 1]))
    c.drawPath(head, p); c.drawPath(head, P(LINE, 'stroke', LW))
    if back:
        if style != 'chauve':
            shape(c, rrect(x - r * 1.0, hcy - r * 1.08, r * 2.0, r * (2.1 if style == 'longs' else (1.7 if style in ('carre', 'chignon') else 1.3)), r * 0.9), coul_ch)
        if style == 'chignon':
            shape(c, oval(x, hcy - r * 0.6, r * 0.42, r * 0.36), coul_ch)
    else:
        visage(c, x, hcy, r, spec, emo, look, blink, mouth)
        cheveux_devant(c, x, hcy, r, coul_ch, style, t)
    if spec.get('bonnet'):
        b = skia.Path(); b.addArc(skia.Rect.MakeLTRB(x - r * 1.02, hcy - r * 1.25, x + r * 1.02, hcy + r * 0.6), 180, 180); b.close()
        shape(c, b, spec['bonnet'])
        shape(c, rrect(x - r * 1.05, hcy - r * 0.5, r * 2.1, r * 0.22, r * 0.1), teinte(spec['bonnet'], -0.2), 3)
        c.drawCircle(x, hcy - r * 1.3, r * 0.15, P('#FFFFFF')); c.drawCircle(x, hcy - r * 1.3, r * 0.15, P(LINE, 'stroke', 3))
    if casque:
        casque_souvenir(c, x, hcy, r, t)
    return dict(head=(x, hcy, r), hands=mains, sh=(sh_y, tw))


def casque_souvenir(c, x, hcy, r, t, on=1.0):
    b = skia.Path(); b.addArc(skia.Rect.MakeLTRB(x - r * 1.12, hcy - r * 1.22, x + r * 1.12, hcy + r * 0.7), 180, 180); b.close()
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(x - r, hcy - r), (x + r, hcy)], [col('#E4E9F0'), col('#8E99A8')]))
    c.drawPath(b, p); c.drawPath(b, P(LINE, 'stroke', LW))
    shape(c, rrect(x - r * 1.18, hcy - r * 0.4, r * 2.36, r * 0.2, r * 0.1), '#5C6675', 3)
    for k in range(5):
        on_k = (int(t * 6) + k) % 2
        c.drawCircle(x - r * 0.6 + k * r * 0.3, hcy - r * 0.75, r * 0.075, P('#7FD3FF' if on_k else '#2E6FA8'))
    c.drawPath(poly([(x + r * 0.9, hcy - r * 0.8), (x + r * 1.6, hcy - r * 1.8), (x + r * 1.7, hcy - r * 1.75), (x + r * 1.0, hcy - r * 0.7)]), P('#5C6675'))
    c.drawCircle(x + r * 1.65, hcy - r * 1.8, r * 0.1, P('#FF5A3C'))
