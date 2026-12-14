"""Style « Zima Blue » : silhouettes élancées (~7 têtes), aucun contour, aplats graphiques.
Chaque pièce a un ton moyen ; la lumière vient d'un côté (lx, ly) : on redessine la pièce décalée vers la lumière
dans son ton sombre (SrcATop) → un liseré lumineux net côté lumière, le reste dans l'ombre. Visage minimal.
perso(c, x, fy, h, qui, emo, pose, lumiere=(-1, -0.3), dos=False, a=255)"""
import math
import skia
from hilda import courbe as _courbe, ovale, col, mix

TK = 1.0            # 1 = courbes douces ; ~0.1 = formes anguleuses (Primal)
CONTOUR = 0.0       # épaisseur du contour noir de silhouette (fraction de h)
OMBRE = None        # None = liseré Zima ; sinon (décalage en fraction de h, mélange vers le noir) : grosses ombres Primal
VISAGE = 'zima'


def courbe(pts, ferme=True, tension=1.0):
    return _courbe(pts, ferme, tension * TK)

NUIT = '#0B1E2C'


def P(colr, a=255):
    return skia.Paint(AntiAlias=True, Color=col(colr, a))


def poly(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close(); return p


def membre(pts, w0, w1):
    """Polygone effilé le long d'une ligne brisée (largeur w0 → w1)."""
    n = len(pts)
    g, d = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[min(i + 1, n - 1)]; b = pts[max(i - 1, 0)]
        dx, dy = a[0] - b[0], a[1] - b[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        g.append((x + nx * w, y + ny * w)); d.append((x - nx * w, y - ny * w))
    return courbe(g + d[::-1], tension=0.5)


CAST = {
    'lucie': dict(femme=True, peau='#C99A82', cheveux='#3A2220', coiffure='natte', haut='#B88A3A', bas='#2E3442', chaussures='#2A1C18',
                  manteau='long', metre='#E8C84A', piece='#8A4A3A'),
    'petit': dict(enfant=True, peau='#B88468', cheveux='#1A1210', coiffure='boucles', haut='#2E6A7A', bas='#2A2A36', chaussures='#5A2A22',
                  manteau='court', echarpe='#D8423A'),
    'enzo': dict(enfant=True, peau='#E0BCA6', cheveux='#D8B050', coiffure='raie', haut='#1E2E58', bas='#A89A78', chaussures='#1A1412',
                 manteau='veste', blason='#E8B848', col_='#E8E4DC'),
    'vieux': dict(peau='#B88468', cheveux='#D8D4CC', coiffure='chauve', haut='#6A4632', bas='#343240', chaussures='#241A16',
                  manteau='gilet', echarpe='#D8423A', lunettes=True, vieux=True),
    'enzo_v': dict(peau='#D8B8A4', cheveux='#D0CCC4', coiffure='raie', haut='#22222C', bas='#22222C', chaussures='#121010',
                   manteau='long', canne=True, vieux=True, blason='#E8B848', col_='#E8E4DC'),
    'passant1': dict(femme=True, peau='#B88A70', cheveux='#1E1614', coiffure='chignon', haut='#3E5A4E', bas='#2A2A30', chaussures='#1A1412', manteau='long'),
    'passant2': dict(peau='#9A6A50', cheveux='#141010', coiffure='court', haut='#6A2E2A', bas='#2A2A36', chaussures='#1A1412', manteau='veste'),
    'passant3': dict(peau='#D0A890', cheveux='#6A4A30', coiffure='court', haut='#3A3A4A', bas='#3A3A4A', chaussures='#1A1412', manteau='long'),
}


def perso(c, x, fy, h, qui, emo='neutre', pose='bas', lumiere=(-1.0, -0.35), dos=False, a=255, t=0.0, liseré=None, visage=True):
    s = CAST[qui] if isinstance(qui, str) else qui
    enf = s.get('enfant')
    vieux = s.get('vieux')
    hd = h / (5.6 if enf else 7.2)            # hauteur de tête
    hw = hd * (0.36 if not enf else 0.4)       # demi-largeur
    top = fy - h + math.sin(t * 1.5) * h * 0.002
    hc = top + hd * 0.5
    if vieux and not s.get('canne'):
        hc += hd * 0.04
    neck = top + hd
    sh = neck + hd * (0.12 if s.get('femme') else 0.2)
    sw = h * (0.115 if not s.get('femme') else 0.1) * (0.95 if enf else 1.0)
    if vieux:
        sw *= 0.95
    waist = sh + h * 0.2
    hip = sh + h * (0.26 if not enf else 0.24)
    knee = hip + (fy - hip) * 0.5
    parts = []        # (path, couleur)

    def add(p, colr):
        parts.append((p, colr))
    # canne
    if s.get('canne'):
        cx_ = x + sw + h * 0.07
        add(membre([(cx_, hip - h * 0.02), (cx_ + h * 0.01, fy)], h * 0.012, h * 0.01), '#3A2418')
        add(ovale(cx_, hip - h * 0.025, h * 0.013, h * 0.01), '#D8A838')
    # jambes
    for sg in (-1, 1):
        lx = x + sg * h * 0.04
        add(membre([(lx, hip - h * 0.03), (lx + sg * h * 0.004, knee), (lx + sg * h * 0.008, fy - h * 0.025)], h * 0.068, h * 0.038), s['bas'])
        sx = lx + sg * h * 0.014
        add(courbe([(sx - h * 0.022, fy - h * 0.032), (sx + h * 0.022, fy - h * 0.032), (sx + h * 0.026 + sg * h * 0.012, fy - h * 0.004),
                    (sx + sg * h * 0.022, fy), (sx - sg * h * 0.018, fy), (sx - h * 0.026 + sg * h * 0.006, fy - h * 0.006)], tension=0.5), s['chaussures'])
    m = s.get('manteau', 'veste')
    hem = {'long': fy - h * 0.22, 'court': hip + h * 0.05, 'veste': hip + h * 0.03, 'gilet': hip + h * 0.03}[m]
    hwid = {'long': h * 0.13, 'court': h * 0.11, 'veste': h * 0.1, 'gilet': h * 0.1}[m]
    ww = sw * 0.72
    # bras arrière / torse / bras
    arms = []
    for sg in (-1, 1):
        x0 = x + sg * (sw - h * 0.02)
        if pose == 'bercer':
            pts = [(x0, sh + h * 0.02), (x0 + sg * h * 0.03, sh + h * 0.16), (x - sg * h * 0.05, sh + h * 0.2)]
        elif pose == 'tendre' and sg > 0:
            pts = [(x0, sh + h * 0.02), (x0 + h * 0.09, sh + h * 0.08), (x0 + h * 0.2, sh + h * 0.07)]
        elif s.get('canne') and sg > 0:
            pts = [(x0, sh + h * 0.02), (x0 + h * 0.04, sh + h * 0.15), (x + sw + h * 0.07, hip - h * 0.03)]
        else:
            pts = [(x0, sh + h * 0.02), (x0 + sg * h * 0.022, sh + h * 0.155), (x0 + sg * h * 0.026, sh + h * 0.3)]
        arms.append((sg, pts))
    torse = courbe([(x - sw * 0.6, sh - h * 0.012), (x + sw * 0.6, sh - h * 0.012), (x + sw, sh + h * 0.025), (x + ww, waist),
                    (x + hwid, hem), (x, hem + h * 0.004), (x - hwid, hem), (x - ww, waist), (x - sw, sh + h * 0.025)], tension=0.6)
    add(torse, s['haut'])
    if not dos:
        if s.get('col_'):
            add(poly([(x - sw * 0.3, sh - h * 0.01), (x + sw * 0.3, sh - h * 0.01), (x, sh + h * 0.08)]), s['col_'])
        if m in ('long', 'veste', 'gilet'):
            add(poly([(x - h * 0.003, sh + h * 0.07), (x + h * 0.003, sh + h * 0.07), (x + h * 0.003, hem), (x - h * 0.003, hem)]), mix(s['haut'], '#000000', 0.45))
        if s.get('blason'):
            bx, by = x - sw * 0.5, sh + h * 0.065
            add(courbe([(bx - h * 0.013, by - h * 0.011), (bx + h * 0.013, by - h * 0.011), (bx + h * 0.011, by + h * 0.006), (bx, by + h * 0.017),
                        (bx - h * 0.011, by + h * 0.006)], tension=0.3), s['blason'])
        if s.get('piece'):
            add(poly([(x - sw * 0.8, hip), (x - sw * 0.45, hip - h * 0.004), (x - sw * 0.44, hip + h * 0.035), (x - sw * 0.79, hip + h * 0.037)]), s['piece'])
        if s.get('metre'):
            for sg in (-1, 1):
                add(membre([(x + sg * hw * 0.5, sh - h * 0.004), (x + sg * sw * 0.36, sh + h * 0.09), (x + sg * sw * 0.34, sh + h * 0.17)], h * 0.01, h * 0.009), s['metre'])
    if m == 'long':
        add(poly([(x - ww * 1.02, waist - h * 0.008), (x + ww * 1.02, waist - h * 0.008), (x + ww * 1.03, waist + h * 0.008), (x - ww * 1.03, waist + h * 0.008)]),
            mix(s['haut'], '#000000', 0.3))
    for sg, pts in arms:
        add(membre(pts, h * 0.05, h * 0.036), s['haut'])
        hx, hy = pts[-1]
        add(ovale(hx, hy + h * 0.016, h * 0.015, h * 0.021), s['peau'])
    # cou + tête
    add(poly([(x - hw * 0.36, hc), (x + hw * 0.36, hc), (x + hw * 0.4, sh + h * 0.004), (x - hw * 0.4, sh + h * 0.004)]), s['peau'])
    cheveux_derriere(add, x, hc, hw, hd, s, dos)
    for sg in (-1, 1):
        add(ovale(x + sg * hw * 0.98, hc + hd * 0.03, hw * 0.13, hd * 0.09), s['peau'])
    tete = courbe([(x, hc - hd * 0.5), (x + hw * 0.92, hc - hd * 0.34), (x + hw, hc), (x + hw * 0.78, hc + hd * 0.3), (x + hw * 0.32, hc + hd * 0.5),
                   (x - hw * 0.32, hc + hd * 0.5), (x - hw * 0.78, hc + hd * 0.3), (x - hw, hc), (x - hw * 0.92, hc - hd * 0.34)], tension=0.75)
    add(tete, s['peau'])
    cheveux_devant(add, x, hc, hw, hd, s, dos)
    if s.get('echarpe'):
        e = s['echarpe']
        add(courbe([(x - sw * 0.62, sh - h * 0.028), (x + sw * 0.62, sh - h * 0.028), (x + sw * 0.66, sh + h * 0.018), (x - sw * 0.66, sh + h * 0.018)], tension=0.6), e)
        if not dos:
            add(poly([(x + sw * 0.18, sh), (x + sw * 0.5, sh), (x + sw * 0.52, sh + h * 0.17), (x + sw * 0.2, sh + h * 0.17)]), e)
        else:
            add(poly([(x - sw * 0.1, sh), (x + sw * 0.2, sh), (x + sw * 0.25, sh + h * 0.14), (x - sw * 0.05, sh + h * 0.14)]), e)

    # --------- rendu : aplats + ombre décalée (liseré côté lumière)
    lx, ly = lumiere
    lay = skia.Paint(); lay.setAlphaf(a / 255)
    c.saveLayer(None, lay if a < 255 else None)
    peau = s['peau']
    if CONTOUR:
        for p, colr in parts:
            pc = P('#0B0A0E'); pc.setStyle(skia.Paint.kStroke_Style); pc.setStrokeWidth(h * CONTOUR); pc.setStrokeJoin(skia.Paint.kMiter_Join)
            c.drawPath(p, pc)
    # chaque pièce est finie (aplat + ombre) avant la suivante : une pièce arrière ne salit jamais une pièce avant
    for p, colr in parts:
        if OMBRE is None:
            d = min(h * 0.009, 16)
            c.drawPath(p, P(mix(colr, '#D8F8FF', 0.5)))          # liseré éclairé, froid
            c.save(); c.clipPath(p, doAntiAlias=True)
            c.translate(-lx * d, -ly * d)
            c.drawPath(p, P(mix(colr, NUIT, 0.22 if colr == peau else 0.38)))
            c.restore()
        else:
            d = h * OMBRE[0] * (0.35 if colr == peau else 1.0)
            c.drawPath(p, P(mix(colr, '#FFE6C0', 0.08)))
            c.save(); c.clipPath(p, doAntiAlias=True)
            c.translate(lx * d, ly * d)
            c.clipPath(p, skia.ClipOp.kDifference, True)
            c.translate(-lx * d, -ly * d)
            c.drawPath(p, P(mix(colr, '#0B0A12', OMBRE[1])))
            c.restore()
    if liseré:
        # contre-jour : fin filet de lumière colorée sur la silhouette entière côté lumière
        pass
    if visage and not dos:
        (visage_primal if VISAGE == 'primal' else visage_z)(c, x, hc, hw, hd, s, emo, lx)
    c.restore()


def cheveux_derriere(add, x, cy, hw, hd, s, dos):
    st, hc = s['coiffure'], s['cheveux']
    if st == 'natte':
        add(courbe([(x - hw * 1.1, cy + hd * 0.05), (x - hw * 1.05, cy - hd * 0.45), (x, cy - hd * 0.6), (x + hw * 1.05, cy - hd * 0.45),
                    (x + hw * 1.1, cy + hd * 0.05), (x + hw * 0.9, cy + hd * 0.35), (x - hw * 0.9, cy + hd * 0.35)]), hc)
        bx = x + (hw * 0.9 if not dos else 0)
        add(membre([(bx, cy + hd * 0.2), (bx + hw * 0.15, cy + hd * 0.9), (bx + hw * 0.05, cy + hd * 1.6)], hw * 0.6, hw * 0.3), hc)
    elif st == 'chignon':
        add(ovale(x, cy - hd * 0.52, hw * 0.42, hd * 0.2), hc)
    elif st == 'boucles':
        add(courbe([(x - hw * 1.25, cy + hd * 0.1), (x - hw * 1.2, cy - hd * 0.45), (x, cy - hd * 0.72), (x + hw * 1.2, cy - hd * 0.45),
                    (x + hw * 1.25, cy + hd * 0.1), (x + hw * 0.8, cy + hd * 0.05), (x - hw * 0.8, cy + hd * 0.05)], tension=0.8), hc)


def cheveux_devant(add, x, cy, hw, hd, s, dos):
    st, hc = s['coiffure'], s['cheveux']
    if dos:
        bas = 0.42
        if st == 'chauve':
            for sg in (-1, 1):
                add(courbe([(x + sg * hw * 0.3, cy - hd * 0.1), (x + sg * hw * 1.05, cy - hd * 0.2), (x + sg * hw * 1.02, cy + hd * 0.2), (x + sg * hw * 0.2, cy + hd * 0.25)], tension=0.6), hc)
            return
        add(courbe([(x - hw * 1.02, cy + hd * bas), (x - hw * 1.04, cy - hd * 0.25), (x, cy - hd * 0.56), (x + hw * 1.04, cy - hd * 0.25),
                    (x + hw * 1.02, cy + hd * bas), (x, cy + hd * (bas + 0.06))], tension=0.75), hc)
        if st == 'chignon':
            add(ovale(x, cy - hd * 0.42, hw * 0.42, hd * 0.17), hc)
        return
    if st == 'natte':
        for sg in (-1, 1):
            add(courbe([(x, cy - hd * 0.53), (x + sg * hw * 0.8, cy - hd * 0.46), (x + sg * hw * 1.08, cy - hd * 0.1), (x + sg * hw * 1.0, cy + hd * 0.2),
                        (x + sg * hw * 0.85, cy - hd * 0.15), (x + sg * hw * 0.35, cy - hd * 0.33), (x + sg * hw * 0.02, cy - hd * 0.36)], tension=0.7), hc)
    elif st == 'chignon':
        add(courbe([(x - hw * 1.02, cy - hd * 0.02), (x - hw * 0.85, cy - hd * 0.45), (x, cy - hd * 0.55), (x + hw * 0.85, cy - hd * 0.45),
                    (x + hw * 1.02, cy - hd * 0.02), (x + hw * 0.7, cy - hd * 0.3), (x, cy - hd * 0.34), (x - hw * 0.7, cy - hd * 0.3)]), hc)
    elif st == 'boucles':
        for k in range(6):
            a = math.pi * (1.05 + k * 0.9 / 5)
            add(ovale(x + math.cos(a) * hw * 0.85, cy - hd * 0.15 + math.sin(a) * hd * 0.36, hw * 0.34, hd * 0.15), hc)
    elif st == 'chauve':
        for sg in (-1, 1):
            add(courbe([(x + sg * hw * 0.75, cy - hd * 0.3), (x + sg * hw * 1.1, cy - hd * 0.16), (x + sg * hw * 1.08, cy + hd * 0.1),
                        (x + sg * hw * 0.96, cy + hd * 0.02), (x + sg * hw * 0.92, cy - hd * 0.15)], tension=0.7), hc)
    elif st in ('raie', 'court'):
        add(courbe([(x - hw * 1.04, cy + hd * 0.02), (x - hw * 1.0, cy - hd * 0.36), (x - hw * 0.4, cy - hd * 0.57), (x + hw * 0.55, cy - hd * 0.55),
                    (x + hw * 1.04, cy - hd * 0.33), (x + hw * 1.04, cy - hd * 0.02), (x + hw * 0.9, cy - hd * 0.22), (x + hw * 0.1, cy - hd * 0.3),
                    (x - hw * 0.45, cy - hd * 0.38), (x - hw * 0.9, cy - hd * 0.2)], tension=0.7), hc)


def visage_z(c, x, cy, hw, hd, s, emo, lx):
    """Visage minimal, sans contour : yeux en amande sombres, sourcils en aplat, ombre du nez côté ombre."""
    sombre = mix(s['peau'], '#000000', 0.62)
    ey = cy + hd * 0.02
    ex = hw * 0.4
    rx, ry = hw * 0.17, hd * (0.05 if not s.get('enfant') else 0.06)
    if emo == 'choc':
        ry *= 1.6
    for sg in (-1, 1):
        cx = x + sg * ex
        p = courbe([(cx - rx, ey), (cx, ey - ry), (cx + rx, ey), (cx, ey + ry * 0.8)], tension=0.9)
        c.drawPath(p, P('#F4EEE4'))
        c.drawCircle(cx, ey + ry * 0.05, min(rx, ry) * 0.85, P('#1A1414'))
        c.drawCircle(cx - rx * 0.25, ey - ry * 0.3, ry * 0.22, P('#FFFFFF'))
        # paupière supérieure en aplat
        lid = courbe([(cx - rx * 1.15, ey + ry * 0.05), (cx, ey - ry * 1.25), (cx + rx * 1.15, ey + ry * 0.05), (cx, ey - ry * 0.75)], tension=0.9)
        c.drawPath(lid, P(sombre))
        if emo in ('triste', 'pleure'):
            c.save(); c.clipPath(courbe([(cx - rx * 1.15, ey + ry * 0.05), (cx, ey - ry * 1.25), (cx + rx * 1.15, ey + ry * 0.05), (cx, ey + ry)], tension=0.9), doAntiAlias=True)
            c.drawPath(poly([(cx - rx * 1.2, ey - ry * (0.9 if sg > 0 else -0.1)), (cx + rx * 1.2, ey - ry * (-0.1 if sg > 0 else 0.9)),
                             (cx + rx * 1.2, ey - ry * 2), (cx - rx * 1.2, ey - ry * 2)]), P(mix(s['peau'], '#000000', 0.62)))
            c.restore()
        # sourcil
        by = ey - hd * 0.1
        inner = {'triste': -0.035, 'pleure': -0.035, 'choc': -0.03, 'mepris': 0.02, 'determine': 0.025, 'colere': 0.03}.get(emo, 0) * hd
        outer = -0.03 * hd if emo == 'choc' else 0
        bx0, bx1 = cx - sg * rx * 1.1, cx + sg * rx * 1.2
        bc = s['cheveux'] if not s.get('vieux') else '#9A948C'
        c.drawPath(poly([(bx0, by + inner), (bx1, by + outer), (bx1, by + outer - hd * 0.022), (bx0, by + inner - hd * 0.03)]), P(mix(bc, '#000000', 0.3)))
        if emo == 'pleure':
            c.drawPath(membre([(cx + sg * rx * 0.3, ey + ry), (cx + sg * rx * 0.4, ey + hd * 0.2)], hw * 0.05, hw * 0.03), P('#9AD8F0', 220))
    # nez : ombre portée côté opposé à la lumière
    sgn = 1 if lx < 0 else -1
    c.drawPath(poly([(x, ey + hd * 0.02), (x + sgn * hw * 0.16, ey + hd * 0.17), (x, ey + hd * 0.18)]), P(sombre, 150))
    # bouche
    my = cy + hd * 0.3
    mw = hw * 0.24
    if emo == 'choc':
        c.drawPath(ovale(x, my, mw * 0.4, hd * 0.035), P('#4A1E1E'))
    else:
        k = {'content': 0.025, 'sourire': 0.025, 'triste': -0.02, 'pleure': -0.02, 'mepris': 0.012}.get(emo, 0.0) * hd
        p = skia.Path(); p.moveTo(x - mw, my - k); p.quadTo(x, my + k * 1.5, x + mw * (1.0 if emo != 'mepris' else 0.8), my - k * (1 if emo != 'mepris' else 2.5))
        pt = P(mix(s['peau'], '#000000', 0.55)); pt.setStyle(skia.Paint.kStroke_Style); pt.setStrokeWidth(hd * 0.022); pt.setStrokeCap(skia.Paint.kRound_Cap)
        c.drawPath(p, pt)
    if s.get('vieux'):
        pt = P(mix(s['peau'], '#000000', 0.35)); pt.setStyle(skia.Paint.kStroke_Style); pt.setStrokeWidth(hd * 0.012)
        for sg in (-1, 1):
            p = skia.Path(); p.moveTo(x + sg * hw * 0.3, ey + hd * 0.16); p.quadTo(x + sg * hw * 0.45, ey + hd * 0.26, x + sg * hw * 0.38, ey + hd * 0.34); c.drawPath(p, pt)
            p = skia.Path(); p.moveTo(x + sg * hw * 0.6, ey + hd * 0.08); p.lineTo(x + sg * hw * 0.75, ey + hd * 0.11); c.drawPath(p, pt)
    if s.get('lunettes'):
        pt = P('#1A1210'); pt.setStyle(skia.Paint.kStroke_Style); pt.setStrokeWidth(hd * 0.016)
        for sg in (-1, 1):
            c.drawCircle(x + sg * ex, ey, hw * 0.26, pt)
        p = skia.Path(); p.moveTo(x - ex + hw * 0.26, ey); p.lineTo(x + ex - hw * 0.26, ey); c.drawPath(p, pt)


def visage_primal(c, x, cy, hw, hd, s, emo, lx):
    """Primal : arcade sourcilière lourde qui jette une ombre noire sur les yeux, yeux = petites fentes brillantes,
    pommettes et nez taillés à la serpe."""
    noir = '#0B0A12'
    ey = cy + hd * 0.02
    ex = hw * 0.4
    sgl = -1 if lx < 0 else 1           # côté lumière
    # orbites dans l'ombre
    for sg in (-1, 1):
        cx = x + sg * ex
        inner = {'triste': 0.04, 'pleure': 0.04, 'choc': 0.03, 'determine': -0.04, 'mepris': -0.03, 'colere': -0.05}.get(emo, -0.01) * hd
        orb = poly([(cx - sg * hw * 0.2, ey - hd * 0.09 - inner), (cx + sg * hw * 0.3, ey - hd * 0.08), (cx + sg * hw * 0.24, ey + hd * 0.06),
                    (cx - sg * hw * 0.16, ey + hd * 0.05)])
        c.drawPath(orb, P(mix(s['peau'], noir, 0.8)))
        ouv = 0.03 if emo != 'choc' else 0.055
        if emo in ('triste', 'pleure'):
            ouv = 0.022
        c.drawPath(poly([(cx - hw * 0.15, ey + hd * 0.005), (cx, ey - hd * ouv), (cx + hw * 0.15, ey + hd * 0.005), (cx, ey + hd * ouv * 0.8)]), P('#EDE4D4'))
        c.drawCircle(cx + lx * -hw * 0.02, ey, hd * min(ouv, 0.03), P('#120E0E'))
        c.drawCircle(cx - hw * 0.03, ey - hd * 0.01, hd * 0.008, P('#FFFFFF'))
        # sourcil épais en coin
        c.drawPath(poly([(cx - sg * hw * 0.26, ey - hd * 0.1 - inner * 1.4), (cx + sg * hw * 0.34, ey - hd * 0.12), (cx + sg * hw * 0.3, ey - hd * 0.16),
                         (cx - sg * hw * 0.26, ey - hd * 0.14 - inner * 1.4)]), P(mix(s['cheveux'] if not s.get('vieux') else '#B0A8A0', noir, 0.55)))
        if emo == 'pleure':
            c.drawPath(membre([(cx + sg * hw * 0.05, ey + hd * 0.04), (cx + sg * hw * 0.1, ey + hd * 0.24)], hw * 0.05, hw * 0.02), P('#9AD8F0', 230))
    # nez : grand plan d'ombre côté opposé à la lumière
    c.drawPath(poly([(x, ey - hd * 0.04), (x - sgl * hw * 0.2, ey + hd * 0.19), (x, ey + hd * 0.2)]), P(mix(s['peau'], noir, 0.75)))
    # pommette dans l'ombre côté opposé
    c.drawPath(poly([(x - sgl * hw * 0.95, ey + hd * 0.05), (x - sgl * hw * 0.5, ey + hd * 0.14), (x - sgl * hw * 0.62, ey + hd * 0.36), (x - sgl * hw * 0.86, ey + hd * 0.3)]),
               P(mix(s['peau'], noir, 0.55)))
    my = cy + hd * 0.31
    mw = hw * 0.26
    if emo == 'choc':
        c.drawPath(poly([(x - mw * 0.4, my - hd * 0.02), (x + mw * 0.4, my - hd * 0.02), (x + mw * 0.3, my + hd * 0.05), (x - mw * 0.3, my + hd * 0.05)]), P('#1A0E0E'))
    else:
        k = {'content': 0.025, 'triste': -0.025, 'pleure': -0.025, 'mepris': 0.015}.get(emo, 0.0) * hd
        c.drawPath(poly([(x - mw, my - k), (x, my + k * 0.5), (x + mw * (1 if emo != 'mepris' else 0.8), my - k * (1 if emo != 'mepris' else 2.5)),
                         (x, my + k * 0.5 + hd * 0.02)]), P(mix(s['peau'], noir, 0.8)))
    if s.get('vieux'):
        for sg in (-1, 1):
            c.drawPath(poly([(x + sg * hw * 0.3, ey + hd * 0.16), (x + sg * hw * 0.42, ey + hd * 0.3), (x + sg * hw * 0.39, ey + hd * 0.36), (x + sg * hw * 0.32, ey + hd * 0.22)]),
                       P(mix(s['peau'], noir, 0.6)))
    if s.get('lunettes'):
        pt = P('#0B0A0E'); pt.setStyle(skia.Paint.kStroke_Style); pt.setStrokeWidth(hd * 0.02)
        for sg in (-1, 1):
            c.drawCircle(x + sg * ex, ey, hw * 0.27, pt)
