"""Style « Hilda » : aplats doux, contour brun épais et régulier, yeux blancs ronds à pupille point,
membres fins, grosses bottes. Proportions adultes ~5,5 têtes, enfants ~4 têtes.
perso(c, x, fy, h, qui, emo, pose, look, t) — origine aux pieds."""
import math
import skia

LINE = '#2B211C'
CREME = '#F3E9D2'
LW_K = 1.0        # épaisseur du trait
YEUX = 'ronds'    # 'ronds' (Hilda) ou 'points' (Over the Garden Wall)
NEZ = 'court'     # 'court' ou 'long'


def col(h, a=255):
    h = h.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(a, b, t):
    ca, cb = col(a), col(b)
    f = lambda i, j: int(i + (j - i) * t)
    return '#%02X%02X%02X' % (f(skia.ColorGetR(ca), skia.ColorGetR(cb)), f(skia.ColorGetG(ca), skia.ColorGetG(cb)), f(skia.ColorGetB(ca), skia.ColorGetB(cb)))


def fill(colr, a=255):
    return skia.Paint(AntiAlias=True, Color=col(colr, a))


def trait(w, colr=None, a=255):
    colr = colr or LINE
    p = skia.Paint(AntiAlias=True, Color=col(colr, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w)
    p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def courbe(pts, ferme=True, tension=1.0):
    """Chemin lisse (Catmull-Rom) passant par les points."""
    p = skia.Path()
    n = len(pts)
    if n < 2:
        return p
    p.moveTo(*pts[0])
    rng = range(n) if ferme else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if (ferme or i > 0) else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (ferme or i + 2 < n) else p2
        k = tension / 6
        c1 = (p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k)
        c2 = (p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k)
        p.cubicTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    if ferme:
        p.close()
    return p


def forme(c, path, colr, lw, a=255):
    if colr:
        c.drawPath(path, fill(colr, a))
    if lw:
        c.drawPath(path, trait(lw, a=a))


def tube(c, pts, w, colr, lw):
    """Membre : trait épais cerné (contour puis remplissage)."""
    p = courbe(pts, ferme=False, tension=0.8) if len(pts) > 2 else skia.Path()
    if len(pts) == 2:
        p.moveTo(*pts[0]); p.lineTo(*pts[1])
    c.drawPath(p, trait(w + 2 * lw))
    c.drawPath(p, trait(w, colr))


def ovale(cx, cy, rx, ry):
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)); return p


# ------------------------------------------------------------------ distribution
CAST = {
    # Lucie : couturière pauvre, longue natte, manteau moutarde reprisé, mètre ruban
    'lucie': dict(adulte=True, femme=True, peau='#F2CDAE', cheveux='#5B3424', coiffure='natte',
                  haut='#D9A441', haut2='#B9832B', col_='#F3E9D2', bas='#3E4A5C', jambes='#3B3030', bottes='#6E3B2A',
                  manteau='long', metre=True, piece=True, joues='#E89A8A'),
    # le petit : boucles brunes, écharpe rouge tricotée par sa mère, ciré bleu
    'petit': dict(adulte=False, peau='#E2B08C', cheveux='#2E1D16', coiffure='boucles',
                  haut='#3F7C8C', haut2='#326573', bas='#3E3A48', jambes='#3E3A48', bottes='#8C3A2C',
                  manteau='court', echarpe='#C8382E', joues='#E08C7A', taches=True),
    # Enzo enfant : blond peigné, uniforme marine à blason, petit air supérieur
    'enzo': dict(adulte=False, peau='#F6D9C2', cheveux='#E8C25A', coiffure='raie',
                 haut='#253A66', haut2='#1C2D52', col_='#FFFFFF', bas='#C9B98E', jambes='#C9B98E', bottes='#2A1E1A',
                 manteau='veste', blason=True, joues='#F0A8A0'),
    # le vieil homme (le petit, 80 ans plus tard) : boucles blanches, lunettes rondes, même écharpe rouge
    'vieux': dict(adulte=True, peau='#E2B08C', cheveux='#EDE8DE', coiffure='boucles_vieux',
                  haut='#8A5A3C', haut2='#6E4630', col_='#F3E9D2', bas='#4A4652', jambes='#4A4652', bottes='#3A2A22',
                  manteau='gilet', echarpe='#C8382E', lunettes=True, rides=True, joues='#D88C7A'),
    # Enzo vieux : cheveux blancs plaqués, long manteau noir élégant, canne à pommeau doré
    'enzo_v': dict(adulte=True, peau='#F0D3BE', cheveux='#E4E0D8', coiffure='raie_vieux',
                   haut='#2C2B36', haut2='#1F1E28', col_='#FFFFFF', bas='#2C2B36', jambes='#2C2B36', bottes='#1A1512',
                   manteau='long', canne=True, rides=True, blason=True, joues='#E8A8A0'),
    # figurants
    'passant1': dict(adulte=True, femme=True, peau='#E8BC98', cheveux='#5A3828', coiffure='chignon',
                     haut='#4E7A5E', haut2='#3E6450', bas='#4E7A5E', jambes='#3A3030', bottes='#3A2A22', manteau='long', joues='#E09A8A'),
    'passant2': dict(adulte=True, peau='#C9906A', cheveux='#3E2A20', coiffure='court',
                     haut='#9C4A3A', haut2='#7E3A2E', bas='#3E3A48', jambes='#3E3A48', bottes='#2A1E1A', manteau='veste', joues='#C87A6A'),
    # PERSONNE : seconds rôles
    'inconnu': dict(adulte=True, peau='#E8BC98', cheveux='#E4E0D8', coiffure='raie_vieux', haut='#5E7A5A', haut2='#4A6448', col_='#F3E9D2',
                    bas='#4A4652', jambes='#4A4652', bottes='#3A2A22', manteau='long', rides=True, joues='#D88C7A'),
    'lea': dict(adulte=True, femme=True, peau='#F0C8A8', cheveux='#C8743A', coiffure='chignon', haut='#5E8C8A', haut2='#4A7472',
                bas='#3E4A5C', jambes='#3B3030', bottes='#6E3B2A', manteau='court', joues='#E89A8A', taches=True),
    'star': dict(adulte=True, femme=True, peau='#F6D9C2', cheveux='#F0CC60', coiffure='chignon', haut='#C8382E', haut2='#A82A22',
                 bas='#C8382E', jambes='#F6D9C2', bottes='#E0B040', manteau='long', joues='#F0A0A0', piece=False),
    'vieille': dict(adulte=True, femme=True, peau='#EAC8B0', cheveux='#EDE8DE', coiffure='chignon', haut='#9A88B0', haut2='#7E6E96', col_='#F3E9D2',
                    bas='#5A5068', jambes='#5A5068', bottes='#4A3A3A', manteau='gilet', rides=True, lunettes=True, joues='#E0A0A0'),
    'riche': dict(adulte=True, peau='#F2D2BC', cheveux='#2A1C16', coiffure='raie', haut='#2A2A3A', haut2='#1E1E2C', col_='#FFFFFF',
                  bas='#2A2A3A', jambes='#2A2A3A', bottes='#1A1512', manteau='veste', blason=True, joues='#E8A8A0'),
    'employe': dict(adulte=True, peau='#E2B898', cheveux='#6A5A4A', coiffure='court', haut='#7A7A6A', haut2='#626254', col_='#F3E9D2',
                    bas='#4A4652', jambes='#4A4652', bottes='#2A1E1A', manteau='gilet', lunettes=True, joues='#D8907A'),
    'kid1': dict(adulte=False, peau='#F2D2BC', cheveux='#2A1C16', coiffure='raie', haut='#253A66', haut2='#1C2D52', col_='#FFFFFF',
                 bas='#C9B98E', jambes='#C9B98E', bottes='#2A1E1A', manteau='veste', blason=True, joues='#F0A8A0'),
    'kid2': dict(adulte=False, peau='#D8A888', cheveux='#8A4A2A', coiffure='court', haut='#253A66', haut2='#1C2D52', col_='#FFFFFF',
                 bas='#C9B98E', jambes='#C9B98E', bottes='#2A1E1A', manteau='veste', blason=True, joues='#E89A8A', taches=True),
    'kid3': dict(adulte=False, femme=True, peau='#F0C8A8', cheveux='#3A2418', coiffure='natte', haut='#B85A4A', haut2='#9A4A3C',
                 bas='#3E4A5C', jambes='#3B3030', bottes='#6E3B2A', manteau='court', joues='#E89A8A'),
}


# ------------------------------------------------------------------ tête
def tete(c, x, cy, hw, hh, s, emo='neutre', look=0.0, lw=4.0, blink=False):
    """Tête ronde-ovale, oreilles, visage style Hilda. hw/hh = demi-largeur/demi-hauteur."""
    peau = s['peau']
    vieux = s.get('rides')
    # cheveux arrière
    cheveux_derriere(c, x, cy, hw, hh, s, lw)
    # oreilles
    for sg in (-1, 1):
        forme(c, ovale(x + sg * hw * 0.97, cy + hh * 0.08, hw * 0.16, hh * 0.17), peau, lw)
    # crâne / visage : plus large aux joues, petit menton arrondi
    pts = [(x, cy - hh), (x + hw * 0.78, cy - hh * 0.8), (x + hw, cy - hh * 0.1), (x + hw * 0.86, cy + hh * 0.55),
           (x + hw * 0.42, cy + hh * 0.95), (x, cy + hh), (x - hw * 0.42, cy + hh * 0.95), (x - hw * 0.86, cy + hh * 0.55),
           (x - hw, cy - hh * 0.1), (x - hw * 0.78, cy - hh * 0.8)]
    forme(c, courbe(pts), peau, lw)
    # joues
    if s.get('joues'):
        for sg in (-1, 1):
            c.drawPath(ovale(x + sg * hw * 0.55, cy + hh * 0.38, hw * 0.17, hh * 0.1), fill(s['joues'], 150))
    if s.get('taches'):
        for sg in (-1, 1):
            for k, (dx, dy) in enumerate(((0.45, 0.3), (0.58, 0.26), (0.52, 0.4))):
                c.drawCircle(x + sg * hw * dx, cy + hh * dy, hw * 0.025, fill('#A8664A'))
    visage(c, x, cy, hw, hh, s, emo, look, lw, blink)
    cheveux_devant(c, x, cy, hw, hh, s, lw)
    if s.get('lunettes'):
        for sg in (-1, 1):
            c.drawPath(ovale(x + sg * hw * 0.36, cy + hh * 0.02, hw * 0.25, hh * 0.21), trait(lw * 0.8, '#3A2A20'))
        p = skia.Path(); p.moveTo(x - hw * 0.12, cy - hh * 0.02); p.quadTo(x, cy - hh * 0.09, x + hw * 0.12, cy - hh * 0.02)
        c.drawPath(p, trait(lw * 0.8, '#3A2A20'))


def visage(c, x, cy, hw, hh, s, emo, look, lw, blink):
    vieux = s.get('rides')
    ey = cy + hh * 0.02
    ex = hw * 0.38
    rx, ry = hw * 0.23, hh * 0.25
    if emo == 'choc':
        rx, ry = rx * 1.12, ry * 1.15
    if vieux:
        ry *= 0.85
    lt = 0.9 * lw
    if YEUX == 'points' and emo != 'choc':
        visage_points(c, x, cy, hw, hh, s, emo, look, lw, blink)
        return
    for sg in (-1, 1):
        cx = x + sg * ex
        if blink:
            p = skia.Path(); p.moveTo(cx - rx, ey); p.quadTo(cx, ey + ry * 0.5, cx + rx, ey); c.drawPath(p, trait(lt)); continue
        oeil = ovale(cx, ey, rx, ry)
        c.drawPath(oeil, fill('#FFFFFF'))
        pr = rx * (0.3 if emo == 'choc' else 0.38)
        px = cx + look * rx * 0.45 + (-sg * rx * 0.08)
        py = ey + ry * (0.12 if emo in ('triste', 'pleure') else 0.05)
        c.save(); c.clipPath(oeil, doAntiAlias=True)
        c.drawCircle(px, py, pr, fill(LINE))
        c.drawCircle(px - pr * 0.35, py - pr * 0.4, pr * 0.3, fill('#FFFFFF'))
        # paupière : tristesse / détermination / vieillesse
        lid = None
        if emo in ('triste', 'pleure'):
            lid = [(cx - rx * 1.2, ey - ry * (1.2 if sg > 0 else 0.25)), (cx + rx * 1.2, ey - ry * (0.25 if sg > 0 else 1.2))]
        elif emo in ('determine', 'mepris'):
            lid = [(cx - rx * 1.2, ey - ry * (0.2 if sg > 0 else 1.1)), (cx + rx * 1.2, ey - ry * (1.1 if sg > 0 else 0.2))]
        elif vieux:
            lid = [(cx - rx * 1.2, ey - ry * 0.55), (cx + rx * 1.2, ey - ry * 0.55)]
        if lid:
            p = skia.Path(); p.moveTo(*lid[0]); p.lineTo(*lid[1]); p.lineTo(cx + rx * 1.3, ey - ry * 1.4); p.lineTo(cx - rx * 1.3, ey - ry * 1.4); p.close()
            c.drawPath(p, fill(s['peau'])); c.drawPath(p, trait(lt))
        c.restore()
        c.drawPath(oeil, trait(lt))
        # sourcils fins
        bx = cx; by = ey - ry * 1.45
        if emo in ('triste', 'pleure', 'choc'):
            a, b = (by - hh * 0.04 * (1 if emo != 'choc' else 1.6), by + hh * 0.05) if sg < 0 else (by + hh * 0.05, by - hh * 0.04 * (1 if emo != 'choc' else 1.6))
            a, b = (by + hh * 0.04, by - hh * 0.06) if sg < 0 else (by - hh * 0.06, by + hh * 0.04)
            if emo == 'choc':
                a = b = by - hh * 0.07
        elif emo in ('determine', 'mepris', 'colere'):
            a, b = (by - hh * 0.03, by + hh * 0.06) if sg < 0 else (by + hh * 0.06, by - hh * 0.03)
        else:
            a = b = by
        p = skia.Path(); p.moveTo(bx - rx * 0.95, a); p.quadTo(bx, min(a, b) - hh * 0.05, bx + rx * 0.95, b)
        c.drawPath(p, trait(lw * 1.1, mix(s['cheveux'], LINE, 0.35) if not vieux else '#8A8078'))
        if vieux:
            for k in range(2):
                p = skia.Path(); p.moveTo(cx + sg * rx * 1.15, ey + ry * (0.1 + 0.35 * k)); p.lineTo(cx + sg * rx * 1.45, ey + ry * (0.0 + 0.45 * k))
                c.drawPath(p, trait(lw * 0.6))
        if emo == 'pleure':
            p = courbe([(cx + sg * rx * 0.4, ey + ry * 0.9), (cx + sg * rx * 0.55, ey + ry * 1.8), (cx + sg * rx * 0.4, ey + ry * 2.4)], ferme=False)
            c.drawPath(p, trait(lw * 1.4, '#8EC8E8'))
    # nez : petite courbe
    ny = cy + hh * 0.36
    p = skia.Path(); p.moveTo(x - hw * 0.02, ny - hh * 0.14); p.quadTo(x + hw * 0.14, ny + hh * 0.02, x - hw * 0.04, ny + hh * 0.04)
    c.drawPath(p, trait(lt))
    # bouche
    my = cy + hh * 0.6
    mw = hw * 0.22
    p = skia.Path()
    if emo == 'choc':
        forme(c, ovale(x, my + hh * 0.04, hw * 0.1, hh * 0.1), '#6A2A2A', lt)
        return
    if emo in ('content', 'sourire'):
        p.moveTo(x - mw, my - hh * 0.02); p.quadTo(x, my + hh * 0.12, x + mw, my - hh * 0.02)
    elif emo in ('triste', 'pleure'):
        p.moveTo(x - mw * 0.8, my + hh * 0.05); p.quadTo(x, my - hh * 0.05, x + mw * 0.8, my + hh * 0.05)
    elif emo == 'mepris':
        p.moveTo(x - mw * 0.8, my + hh * 0.02); p.quadTo(x + mw * 0.2, my + hh * 0.03, x + mw, my - hh * 0.05)
    elif emo == 'determine':
        p.moveTo(x - mw * 0.7, my); p.lineTo(x + mw * 0.7, my)
    else:
        p.moveTo(x - mw * 0.6, my); p.quadTo(x, my + hh * 0.03, x + mw * 0.6, my)
    c.drawPath(p, trait(lt))
    if s.get('rides'):
        for sg in (-1, 1):
            p = skia.Path(); p.moveTo(x + sg * hw * 0.3, cy + hh * 0.4); p.quadTo(x + sg * hw * 0.42, cy + hh * 0.55, x + sg * hw * 0.36, cy + hh * 0.7)
            c.drawPath(p, trait(lw * 0.6))


def nez(c, x, cy, hw, hh, s, lw):
    ny = cy + hh * 0.36
    if NEZ == 'long':
        p = courbe([(x - hw * 0.03, cy + hh * 0.02), (x + hw * 0.07, cy + hh * 0.14), (x + hw * 0.17, ny + hh * 0.02), (x + hw * 0.1, ny + hh * 0.13),
                    (x - hw * 0.04, ny + hh * 0.1), (x - hw * 0.07, ny - hh * 0.02)], ferme=True, tension=0.9)
        c.drawPath(p, fill(mix(s['peau'], '#C0604A', 0.18))); c.drawPath(p, trait(lw * 0.9))
    else:
        p = skia.Path(); p.moveTo(x - hw * 0.02, ny - hh * 0.14); p.quadTo(x + hw * 0.14, ny + hh * 0.02, x - hw * 0.04, ny + hh * 0.04)
        c.drawPath(p, trait(0.9 * lw))


def visage_points(c, x, cy, hw, hh, s, emo, look, lw, blink):
    """Over the Garden Wall : petits yeux noirs ovales, sourcils fins très mobiles, long nez, bouche minuscule."""
    ey = cy + hh * 0.0
    for sg in (-1, 1):
        cx = x + sg * hw * 0.34 + look * hw * 0.06
        if blink or emo == 'dort':
            p = skia.Path(); p.moveTo(cx - hw * 0.08, ey); p.quadTo(cx, ey + hh * 0.05, cx + hw * 0.08, ey); c.drawPath(p, trait(lw)); 
        else:
            c.drawPath(ovale(cx, ey, hw * 0.075, hh * 0.1), fill(LINE))
            c.drawCircle(cx - hw * 0.025, ey - hh * 0.035, hw * 0.022, fill('#FFFFFF'))
        by = ey - hh * 0.27
        tilt = {'triste': 0.07, 'pleure': 0.08, 'determine': -0.06, 'mepris': -0.05, 'colere': -0.08}.get(emo, 0.0) * hh
        p = skia.Path(); p.moveTo(cx - sg * hw * 0.12, by - tilt); p.quadTo(cx, by - hh * 0.06, cx + sg * hw * 0.13, by + tilt * 0.4)
        c.drawPath(p, trait(lw * 1.0, mix(s['cheveux'], LINE, 0.5) if not s.get('rides') else '#8A8078'))
        if emo == 'pleure':
            c.drawPath(courbe([(cx, ey + hh * 0.12), (cx + sg * hw * 0.03, ey + hh * 0.3), (cx, ey + hh * 0.45)], ferme=False), trait(lw * 1.2, '#8EC8E8'))
        if s.get('rides'):
            p = skia.Path(); p.moveTo(cx + sg * hw * 0.12, ey + hh * 0.04); p.lineTo(cx + sg * hw * 0.24, ey + hh * 0.0); c.drawPath(p, trait(lw * 0.6))
    nez(c, x, cy, hw, hh, s, lw)
    my = cy + hh * 0.62
    mw = hw * 0.14
    p = skia.Path()
    if emo in ('content', 'sourire'):
        p.moveTo(x - mw, my - hh * 0.02); p.quadTo(x, my + hh * 0.09, x + mw, my - hh * 0.02)
    elif emo in ('triste', 'pleure'):
        p.moveTo(x - mw, my + hh * 0.04); p.quadTo(x, my - hh * 0.04, x + mw, my + hh * 0.04)
    elif emo == 'mepris':
        p.moveTo(x - mw, my + hh * 0.02); p.quadTo(x + mw * 0.2, my + hh * 0.02, x + mw * 1.1, my - hh * 0.05)
    else:
        p.moveTo(x - mw * 0.6, my); p.lineTo(x + mw * 0.6, my)
    c.drawPath(p, trait(lw * 0.9))


def cheveux_derriere(c, x, cy, hw, hh, s, lw):
    st, hc = s['coiffure'], s['cheveux']
    if st == 'natte':
        # masse arrière + natte qui tombe sur l'épaule droite
        forme(c, courbe([(x - hw * 1.12, cy - hh * 0.1), (x - hw * 1.05, cy - hh * 1.0), (x, cy - hh * 1.22), (x + hw * 1.05, cy - hh * 1.0),
                         (x + hw * 1.15, cy - hh * 0.1), (x + hw * 1.0, cy + hh * 0.6), (x - hw * 1.0, cy + hh * 0.6)]), hc, lw)
        for k in range(6):
            yy = cy + hh * (0.55 + k * 0.32)
            xx = x + hw * (0.95 + 0.05 * math.sin(k))
            forme(c, ovale(xx, yy, hw * 0.24, hh * 0.2), hc, lw)
        forme(c, ovale(x + hw * 0.98, cy + hh * 2.45, hw * 0.12, hh * 0.08), '#C8382E', lw * 0.8)
    elif st == 'chignon':
        forme(c, ovale(x, cy - hh * 1.05, hw * 0.45, hh * 0.35), hc, lw)
    elif st == 'boucles':
        for k in range(11):
            a = math.pi * (0.95 + k * 1.1 / 10)
            forme(c, ovale(x + math.cos(a) * hw * 1.0, cy - hh * 0.15 + math.sin(a) * hh * 1.0, hw * 0.33, hh * 0.3), hc, lw)
    elif st == 'boucles_vieux':
        for sg in (-1, 1):
            for k in range(4):
                forme(c, ovale(x + sg * hw * (1.0 + 0.05 * (k % 2)), cy - hh * (0.55 - 0.24 * k), hw * 0.2, hh * 0.17), hc, lw)


def cheveux_devant(c, x, cy, hw, hh, s, lw):
    st, hc = s['coiffure'], s['cheveux']
    if st == 'natte':
        # raie au milieu, deux bandeaux qui encadrent le visage
        for sg in (-1, 1):
            forme(c, courbe([(x, cy - hh * 1.04), (x + sg * hw * 0.7, cy - hh * 0.92), (x + sg * hw * 1.08, cy - hh * 0.35),
                             (x + sg * hw * 1.02, cy + hh * 0.25), (x + sg * hw * 0.86, cy - hh * 0.25), (x + sg * hw * 0.45, cy - hh * 0.62),
                             (x + sg * hw * 0.04, cy - hh * 0.7)]), hc, lw)
    elif st == 'chignon':
        forme(c, courbe([(x - hw * 1.02, cy - hh * 0.15), (x - hw * 0.8, cy - hh * 0.9), (x, cy - hh * 1.06), (x + hw * 0.8, cy - hh * 0.9),
                         (x + hw * 1.02, cy - hh * 0.15), (x + hw * 0.7, cy - hh * 0.55), (x, cy - hh * 0.62), (x - hw * 0.7, cy - hh * 0.55)]), hc, lw)
    elif st == 'boucles':
        for k in range(7):
            a = math.pi * (1.1 + k * 0.8 / 6)
            forme(c, ovale(x + math.cos(a) * hw * 0.78, cy - hh * 0.35 + math.sin(a) * hh * 0.62, hw * 0.3, hh * 0.26), hc, lw)
    elif st == 'boucles_vieux':
        # crâne dégarni + petite houppe
        for sg in (-1, 1):
            forme(c, courbe([(x + sg * hw * 0.55, cy - hh * 0.78), (x + sg * hw * 1.02, cy - hh * 0.55), (x + sg * hw * 1.12, cy - hh * 0.05),
                             (x + sg * hw * 0.98, cy + hh * 0.08), (x + sg * hw * 0.9, cy - hh * 0.4)]), hc, lw)
    elif st in ('raie', 'raie_vieux', 'court'):
        # cheveux plaqués, raie sur le côté, mèche qui balaie le front
        pts = [(x - hw * 1.04, cy - hh * 0.05), (x - hw * 0.98, cy - hh * 0.75), (x - hw * 0.4, cy - hh * 1.12), (x + hw * 0.5, cy - hh * 1.1),
               (x + hw * 1.0, cy - hh * 0.7), (x + hw * 1.04, cy - hh * 0.1), (x + hw * 0.92, cy - hh * 0.45),
               (x + hw * 0.2, cy - hh * 0.62), (x - hw * 0.35, cy - hh * 0.78), (x - hw * 0.85, cy - hh * 0.45)]
        if st == 'court':
            pts = [(x - hw * 1.0, cy - hh * 0.2), (x - hw * 0.9, cy - hh * 0.85), (x, cy - hh * 1.1), (x + hw * 0.9, cy - hh * 0.85),
                   (x + hw * 1.0, cy - hh * 0.2), (x + hw * 0.8, cy - hh * 0.6), (x, cy - hh * 0.72), (x - hw * 0.8, cy - hh * 0.6)]
        forme(c, courbe(pts), hc, lw)
        if st != 'court':
            p = skia.Path(); p.moveTo(x - hw * 0.45, cy - hh * 1.08); p.quadTo(x - hw * 0.3, cy - hh * 0.9, x - hw * 0.35, cy - hh * 0.8)
            c.drawPath(p, trait(lw * 0.8))


def tete_dos(c, x, cy, hw, hh, s, lw):
    """Tête vue de dos : nuque, oreilles, masse de cheveux avec mèches, reflet et bas de coupe découpé."""
    hc = s['cheveux']
    for sg in (-1, 1):
        forme(c, ovale(x + sg * hw * 0.97, cy + hh * 0.1, hw * 0.16, hh * 0.17), s['peau'], lw)
    forme(c, courbe([(x - hw * 0.95, cy - hh * 0.1), (x, cy - hh), (x + hw * 0.95, cy - hh * 0.1), (x + hw * 0.6, cy + hh * 0.85), (x, cy + hh * 0.98),
                     (x - hw * 0.6, cy + hh * 0.85)], tension=0.8), s['peau'], lw)
    st = s['coiffure']
    court = st in ('court', 'raie', 'raie_vieux', 'chignon', 'boucles', 'boucles_vieux')
    bas = 0.45 if court else 1.05
    # bas de la coupe en dents arrondies (mèches)
    pts = [(x - hw * 1.04, cy + hh * bas * 0.9), (x - hw * 1.06, cy - hh * 0.4), (x - hw * 0.62, cy - hh * 1.03), (x, cy - hh * 1.1),
           (x + hw * 0.62, cy - hh * 1.03), (x + hw * 1.06, cy - hh * 0.4), (x + hw * 1.04, cy + hh * bas * 0.9)]
    n = 5
    for k in range(n):
        xa = x + hw * (1.0 - 2.0 * (k + 0.5) / n)
        pts.append((xa, cy + hh * (bas + (0.12 if k % 2 == 0 else 0.02))))
    forme(c, courbe(pts, tension=0.7), hc, lw)
    clair = mix(hc, '#FFFFFF', 0.28)
    for k in range(3):   # mèches
        xx = x + hw * (-0.5 + 0.5 * k)
        p = skia.Path(); p.moveTo(x + hw * (-0.15 + 0.15 * k), cy - hh * 0.95); p.quadTo(xx, cy - hh * 0.2, xx * 0.9 + x * 0.1, cy + hh * bas * 0.85)
        c.drawPath(p, trait(lw * 0.8, mix(hc, LINE, 0.4)))
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - hw * 0.8, cy - hh * 0.92, x + hw * 0.5, cy + hh * 0.2), 200, 60)
    c.drawPath(p, trait(lw * 1.6, clair))
    if st == 'chignon':
        forme(c, ovale(x, cy - hh * 0.55, hw * 0.4, hh * 0.32), hc, lw)
        c.drawPath(ovale(x, cy - hh * 0.25, hw * 0.3, hh * 0.07), fill('#C8382E')); c.drawPath(ovale(x, cy - hh * 0.25, hw * 0.3, hh * 0.07), trait(lw * 0.7))
    if st == 'natte':
        for k in range(5):
            forme(c, ovale(x, cy + hh * (1.1 + k * 0.32), hw * 0.24, hh * 0.2), hc, lw)


def D_rr(x, y, w, h, r):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)); return p


# ------------------------------------------------------------------ corps
POSES = {
    #          coude (dx, dy) et poignet (dx, dy) en fraction de h, pour le bras côté +x ; le côté -x est symétrique
    'bas': ((0.022, 0.14), (0.018, 0.27)),
    'mains_jointes': ((0.03, 0.14), (-0.035, 0.22)),
    'bercer': ((0.06, 0.12), (-0.05, 0.13)),
    'tendre': ((0.1, 0.07), (0.2, 0.06)),
    'canne': ((0.05, 0.13), (0.1, 0.25)),
}


def perso(c, x, fy, h, qui, emo='neutre', pose='bas', look=0.0, t=0.0, blink=False, a=255, objet=None, dos=False):
    s = CAST[qui] if isinstance(qui, str) else qui
    ad = s.get('adulte', True)
    lw = max(2.0, h * 0.0055 * LW_K)
    hh = h * (0.098 if ad else 0.125)           # demi-hauteur de tête
    hw = hh * (0.88 if ad else 0.95)
    breath = math.sin(t * 1.6) * h * 0.003
    y0 = fy - h + breath
    hc = y0 + hh
    sh = hc + hh * 1.2                          # épaules
    sw = h * (0.105 if (ad and not s.get('femme')) else 0.092 if ad else 0.085)
    hip = sh + h * (0.3 if ad else 0.26)
    knee = (hip + fy) / 2
    if a < 255:
        c.saveLayer(None, fill('#000000', a))
    # ombre au sol
    c.drawPath(ovale(x, fy, h * 0.16, h * 0.018), fill(LINE, 50))
    # canne derrière la main
    wr = POSES['canne' if s.get('canne') and pose == 'bas' else pose]
    if s.get('canne') and pose == 'bas':
        cx_ = x + sw + h * 0.1
        tube(c, [(cx_, sh + h * 0.25), (cx_ + h * 0.01, fy)], lw * 1.6, '#3A2418', lw * 0.8)
        forme(c, ovale(cx_, sh + h * 0.245, lw * 2.4, lw * 2.0), '#E0B040', lw * 0.8)
    # jambes + bottes
    lg = h * (0.04 if ad else 0.038)
    for sg in (-1, 1):
        lx = x + sg * h * 0.035
        tube(c, [(lx, hip - h * 0.02), (lx + sg * h * 0.004, knee), (lx + sg * h * 0.006, fy - h * 0.03)], lg, s['jambes'], lw)
        bx = lx + sg * h * 0.012
        bw = h * 0.034
        forme(c, courbe([(bx - bw * 0.85, fy - h * 0.065), (bx + bw * 0.85, fy - h * 0.065), (bx + bw * 0.95 + sg * bw * 0.5, fy - h * 0.012),
                         (bx + sg * bw * 0.9, fy + h * 0.002), (bx - sg * bw * 0.5, fy + h * 0.002), (bx - bw * 0.95 + sg * bw * 0.3, fy - h * 0.012)], tension=0.8),
              s['bottes'], lw)
    # bras arrière (côté gauche) dessiné avant le torse si pose croisée
    m = s.get('manteau', 'veste')
    hem = {'long': fy - h * 0.2, 'court': hip + h * 0.06, 'veste': hip + h * 0.03, 'gilet': hip + h * 0.04}[m]
    if s.get('femme') and m != 'long':
        hem = hip + h * 0.12
    hwid = {'long': h * 0.115, 'court': h * 0.095, 'veste': h * 0.085, 'gilet': h * 0.085}[m]
    ww = sw * 0.8
    # pantalon visible sous une veste courte
    if m != 'long':
        forme(c, courbe([(x - ww * 0.95, hip - h * 0.05), (x + ww * 0.95, hip - h * 0.05), (x + ww * 0.92, hip + h * 0.06), (x, hip + h * 0.07),
                         (x - ww * 0.92, hip + h * 0.06)]), s['bas'], lw)
    # torse / manteau
    sac = s.get('sac')
    if sac and not dos:   # cartable vu de face : il dépasse derrière les épaules
        forme(c, D_rr(x - sw * 1.15, sh + h * 0.0, sw * 2.3, h * 0.2, h * 0.03), sac, lw)
    torse = courbe([(x - sw * 0.55, sh - h * 0.012), (x + sw * 0.55, sh - h * 0.012), (x + sw, sh + h * 0.03), (x + ww, hip - h * 0.08),
                    (x + hwid, hem), (x, hem + h * 0.008), (x - hwid, hem), (x - ww, hip - h * 0.08), (x - sw, sh + h * 0.03)], tension=0.7)
    forme(c, torse, s['haut'], lw)
    # ombre douce sur le côté (un seul ton, style aplat)
    c.save(); c.clipPath(torse, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(x + sw * 0.55, sh - h * 0.1, x + hwid * 1.3, hem + 10), fill(s['haut2']))
    c.restore(); c.drawPath(torse, trait(lw))
    # col / chemise
    if not dos and s.get('col_'):
        forme(c, courbe([(x - sw * 0.32, sh - h * 0.01), (x + sw * 0.32, sh - h * 0.01), (x, sh + h * 0.07)], tension=0.3), s['col_'], lw * 0.8)
    # boutonnage / couture centrale
    if not dos and m in ('long', 'gilet', 'veste'):
        p = skia.Path(); p.moveTo(x, sh + h * 0.06); p.lineTo(x, hem); c.drawPath(p, trait(lw * 0.7))
        for k in range(4 if m == 'long' else 3):
            c.drawCircle(x + sw * 0.15, sh + h * (0.09 + 0.07 * k), lw * 1.0, fill(LINE))
    if m == 'long':
        p = skia.Path(); p.moveTo(x - ww, hip - h * 0.08); p.lineTo(x + ww, hip - h * 0.08); c.drawPath(p, trait(lw * 2.2, s['haut2']))
        c.drawPath(p, trait(lw * 0.5))
    if not dos and s.get('piece'):  # pièce reprisée sur le manteau
        r = skia.Rect.MakeXYWH(x - sw * 0.75, hip - h * 0.02, h * 0.045, h * 0.04)
        pr = skia.Path(); pr.addRect(r); forme(c, pr, '#A85E4A', lw * 0.7)
        for k in range(3):
            p = skia.Path(); p.moveTo(r.left() + 4 + k * r.width() / 3, r.top() - 3); p.lineTo(r.left() + 4 + k * r.width() / 3, r.top() + 5)
            c.drawPath(p, trait(lw * 0.5))
    if not dos and s.get('blason'):
        bx, by = x - sw * 0.5, sh + h * 0.07
        forme(c, courbe([(bx - h * 0.017, by - h * 0.015), (bx + h * 0.017, by - h * 0.015), (bx + h * 0.015, by + h * 0.008), (bx, by + h * 0.022),
                         (bx - h * 0.015, by + h * 0.008)], tension=0.4), '#E0B040', lw * 0.7)
    # cou
    forme(c, skia.Path.Rect(skia.Rect.MakeLTRB(x - hw * 0.28, hc + hh * 0.7, x + hw * 0.28, sh + h * 0.005)), s['peau'], 0)
    # mètre ruban de couturière autour du cou
    if not dos and s.get('metre'):
        for sg in (-1, 1):
            tube(c, [(x + sg * hw * 0.35, sh - h * 0.005), (x + sg * sw * 0.38, sh + h * 0.08), (x + sg * sw * 0.36, sh + h * 0.17)], h * 0.011, '#E8C84A', lw * 0.6)
    # bras
    (ex, ey), (wx, wy) = POSES[pose] if pose in POSES else POSES['bas']
    for sg in (-1, 1):
        ex_, wx_ = ex, wx
        if pose in ('mains_jointes', 'bercer') or (pose == 'tendre' and sg < 0):
            ex_, wx_ = POSES['bas'][0][0], POSES['bas'][1][0]
            if pose != 'tendre':
                ex_, wx_ = ex, wx
        if pose == 'tendre' and sg < 0:
            (ex_, ey_), (wx_, wy_) = POSES['bas']
        else:
            ey_, wy_ = ey, wy
        if s.get('canne') and pose == 'bas' and sg > 0:
            (ex_, ey_), (wx_, wy_) = POSES['canne']
        x0 = x + sg * (sw - h * 0.012)
        pts = [(x0, sh + h * 0.025), (x0 + sg * h * ex_, sh + h * ey_), (x0 + sg * h * wx_, sh + h * wy_)]
        tube(c, pts, h * (0.036 if ad else 0.04), s['haut'], lw)
        # poignet + main mitaine
        hx, hy = pts[-1]
        forme(c, ovale(hx, hy + h * 0.014, h * 0.019, h * 0.022), s['peau'], lw * 0.9)
        p = skia.Path(); p.moveTo(hx - sg * h * 0.012, hy + h * 0.005); p.quadTo(hx - sg * h * 0.028, hy + h * 0.01, hx - sg * h * 0.018, hy + h * 0.025)
        c.drawPath(p, fill(s['peau'])); c.drawPath(p, trait(lw * 0.8))
    if objet:
        objet(c, x, sh + h * 0.13, h)
    # écharpe
    if sac and not dos:   # bretelles
        for sg in (-1, 1):
            tube(c, [(x + sg * sw * 0.55, sh - h * 0.005), (x + sg * sw * 0.62, sh + h * 0.08), (x + sg * sw * 0.66, sh + h * 0.17)], h * 0.014, mix(sac, LINE, 0.25), lw * 0.7)
    if sac and dos:
        forme(c, D_rr(x - sw * 0.85, sh + h * 0.02, sw * 1.7, h * 0.22, h * 0.04), sac, lw)
        forme(c, D_rr(x - sw * 0.6, sh + h * 0.13, sw * 1.2, h * 0.08, h * 0.02), mix(sac, '#FFFFFF', 0.25), lw * 0.8)
    if s.get('echarpe'):
        e = s['echarpe']
        forme(c, courbe([(x - sw * 0.55, sh - h * 0.03), (x + sw * 0.55, sh - h * 0.03), (x + sw * 0.6, sh + h * 0.02), (x - sw * 0.6, sh + h * 0.02)], tension=0.6), e, lw)
        tail = courbe([(x + sw * 0.2, sh), (x + sw * 0.48, sh + h * 0.005), (x + sw * 0.5, sh + h * 0.17), (x + sw * 0.18, sh + h * 0.17)], tension=0.2)
        forme(c, tail, e, lw)
        for k in range(4):
            p = skia.Path(); fx = x + sw * (0.22 + 0.08 * k); p.moveTo(fx, sh + h * 0.17); p.lineTo(fx, sh + h * 0.195); c.drawPath(p, trait(lw * 0.9, e))
        for k in range(3):
            p = skia.Path(); p.moveTo(x + sw * 0.2, sh + h * (0.05 + 0.04 * k)); p.lineTo(x + sw * 0.49, sh + h * (0.05 + 0.04 * k))
            c.drawPath(p, trait(lw * 0.5, mix(e, LINE, 0.4)))
    if dos:
        tete_dos(c, x, hc, hw, hh, s, lw)
    else:
        tete(c, x, hc, hw, hh, s, emo, look, lw, blink)
    if a < 255:
        c.restore()
