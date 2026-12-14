"""Décors et accessoires en style Hilda (aplats, contour brun régulier, pas de dégradés durs)."""
import math, random
import skia
import hilda as Hd
from hilda import fill, trait, forme, courbe, ovale, mix, LINE

W, H = 1080, 1920
LW = 5


def rect(x, y, w, h):
    return skia.Path.Rect(skia.Rect.MakeXYWH(x, y, w, h))


def rrect(x, y, w, h, r):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)); return p


def poly(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close(); return p


def bandes(c, couleurs, y0=-2000, y1=3000):
    n = len(couleurs)
    for k, colr in enumerate(couleurs):
        c.drawRect(skia.Rect.MakeLTRB(-2000, y0 + (y1 - y0) * k / n if k else -4000, 4000, 6000), fill(colr))


CIELS = {
    'jour': ['#9CC8D8', '#B4D6DE', '#CCE2E0', '#E2ECDC'],
    'soir': ['#E9B98E', '#EFC79C', '#F4D6AE', '#F7E3C2'],
    'nuit': ['#1E2440', '#26305A', '#303C6A', '#3C4A7A'],
    'aube': ['#C8A8C8', '#E0B8B8', '#F0CCB0', '#F8E2BE'],
}


def ciel(c, mode='soir', soleil=None, etoiles=False, seed=1):
    cols = CIELS[mode]
    for k, colr in enumerate(cols):
        c.drawRect(skia.Rect.MakeLTRB(-2000, -3000 if k == 0 else k * 220, 4000, 6000), fill(colr))
    if soleil:
        x, y, r = soleil
        c.drawCircle(x, y, r * 1.5, fill('#FFFFFF', 40))
        c.drawCircle(x, y, r, fill('#FBEBCB' if mode != 'nuit' else '#F2EED8'))
        if mode == 'nuit':
            c.drawCircle(x + r * 0.35, y - r * 0.2, r * 0.85, fill(cols[1]))
    if etoiles:
        rnd = random.Random(seed)
        for k in range(70):
            c.drawCircle(rnd.uniform(-200, 1300), rnd.uniform(-300, 900), rnd.uniform(1.5, 3.5), fill('#F4EED8', int(rnd.uniform(120, 230))))


def montagnes(c, y=900, coul=('#B9A2A8', '#9E8B98'), seed=0):
    forme(c, courbe([(-300, y + 60), (150, y - 340), (330, y - 200), (560, y - 420), (820, y - 220), (1000, y - 340), (1400, y + 60)], tension=0.5), coul[0], 0)
    forme(c, courbe([(-300, y + 110), (200, y - 160), (450, y - 60), (700, y - 200), (1400, y + 110)], tension=0.5), coul[1], 0)


MAISONS = ['#C8624A', '#E0A458', '#5E8C8A', '#B9C4A8', '#D98E6A', '#6E7FA0', '#A86E8A']


def ville(c, y=1300, seed=4, nuit=False, x0=-300, x1=1400, echelle=1.0):
    """Rangée de maisons à pignons pointus, fenêtres à croisillons, portes."""
    rnd = random.Random(seed)
    x = x0
    while x < x1:
        w = rnd.randint(170, 240) * echelle; h = rnd.randint(420, 620) * echelle
        colr = MAISONS[rnd.randrange(len(MAISONS))]
        if nuit:
            colr = mix(colr, '#1E2440', 0.55)
        forme(c, rect(x, y - h, w, h), colr, LW)
        pk = rnd.randint(140, 220) * echelle
        forme(c, poly([(x - 18, y - h), (x + w / 2, y - h - pk), (x + w + 18, y - h)]), '#4A3A44' if not nuit else '#2A2236', LW)
        for j in range(2):
            for i in range(int((h - 160 * echelle) // (150 * echelle))):
                wx, wy = x + 30 * echelle + j * (w - 100 * echelle), y - h + 50 * echelle + i * 150 * echelle
                allume = (not nuit) or rnd.random() < 0.55
                forme(c, rect(wx, wy, 44 * echelle, 70 * echelle), '#FBE7A8' if allume else '#3A3A5A', 4)
                c.drawLine(wx + 22 * echelle, wy, wx + 22 * echelle, wy + 70 * echelle, trait(3))
                if nuit and allume:
                    c.drawCircle(wx + 22 * echelle, wy + 35 * echelle, 60 * echelle, fill('#FFE8A0', 30))
        forme(c, rect(x + w / 2 - 34 * echelle, y - 130 * echelle, 68 * echelle, 130 * echelle), '#5A3A2A', LW)
        x += w + 6


def paves(c, y=1300, coul='#BFA88A', nuit=False):
    if nuit:
        coul = mix(coul, '#1E2440', 0.5)
    c.drawRect(skia.Rect.MakeLTRB(-2000, y, 4000, 5000), fill(coul))
    c.drawLine(-2000, y, 4000, y, trait(LW))
    for i in range(60):
        yy = y + 30 + (i // 10) * 80; xx = -300 + (i % 10) * 170 + ((i // 10) % 2) * 85
        c.drawPath(ovale(xx, yy, 56, 15), fill(mix(coul, '#000000', 0.08)))


def interieur(c, mur='#D8B894', papier='#C9A47E', sol='#8A6244', y=1420, motif=True):
    c.drawRect(skia.Rect.MakeLTRB(-2000, -3000, 4000, y), fill(mur))
    if motif:
        for k in range(-20, 40):
            x = k * 90
            c.drawRect(skia.Rect.MakeLTRB(x, -3000, x + 30, y), fill(papier))
    c.drawRect(skia.Rect.MakeLTRB(-2000, y, 4000, 5000), fill(sol))
    for k in range(-20, 40):
        c.drawLine(k * 140, y, k * 140 - 120, y + 600, trait(3, mix(sol, '#000000', 0.25)))
    c.drawRect(skia.Rect.MakeLTRB(-2000, y - 40, 4000, y), fill(mix(mur, '#5A3A2A', 0.5)))
    c.drawLine(-2000, y - 40, 4000, y - 40, trait(LW)); c.drawLine(-2000, y, 4000, y, trait(LW))


def fenetre(c, x, y, w, h, mode='nuit', rideaux='#B8584A'):
    forme(c, rect(x - 14, y - 14, w + 28, h + 28), '#6A4A36', LW)
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    c.translate(x, y); c.scale(w / 1080, h / 1500)
    ciel(c, mode, soleil=(760, 420, 120), etoiles=(mode == 'nuit'))
    ville(c, y=1500, seed=9, nuit=(mode == 'nuit'), echelle=0.8)
    c.restore()
    forme(c, rect(x, y, w, h), None, LW)
    c.drawLine(x + w / 2, y, x + w / 2, y + h, trait(LW * 1.4, '#6A4A36')); c.drawLine(x, y + h / 2, x + w, y + h / 2, trait(LW * 1.4, '#6A4A36'))
    if rideaux:
        for sg, xx in ((1, x - 40), (-1, x + w + 40)):
            forme(c, courbe([(xx, y - 40), (xx + sg * 90, y - 40), (xx + sg * 60, y + h * 0.5), (xx + sg * 110, y + h + 40), (xx, y + h + 40)], tension=0.4), rideaux, LW)


def bougie(c, x, y, gt, s=1.0):
    forme(c, rect(x - 14 * s, y - 70 * s, 28 * s, 70 * s), '#F2E6C8', LW * 0.8)
    fl = 1 + 0.08 * math.sin(gt * 13) + 0.05 * math.sin(gt * 7.3)
    c.drawCircle(x, y - 95 * s, 160 * s, fill('#FFD98A', 45))
    forme(c, courbe([(x, y - 125 * s * fl), (x + 12 * s, y - 92 * s), (x, y - 78 * s), (x - 12 * s, y - 92 * s)], tension=0.8), '#FFC44A', LW * 0.6)


def bulle(c, x, y, txt, size=54, queue=(0, 1), colr='#FFFFFF', alpha=255, scale=1.0, couleur_txt=LINE):
    from dessin import measure, text
    w = measure(txt, size) + 70
    h = size * 1.6
    c.save(); c.translate(x, y); c.scale(scale, scale)
    qx, qy = queue
    p = rrect(-w / 2, -h / 2, w, h, h / 2)
    t = poly([(qx * w * 0.2 - 22, h / 2 - 8), (qx * w * 0.2 + 22, h / 2 - 8), (qx * w * 0.35, h / 2 + 46)])
    c.drawPath(p, fill(colr, alpha)); c.drawPath(t, fill(colr, alpha))
    c.drawPath(p, trait(LW, a=alpha)); c.drawPath(t, trait(LW, a=alpha))
    c.drawRect(skia.Rect.MakeLTRB(qx * w * 0.2 - 19, h / 2 - 14, qx * w * 0.2 + 19, h / 2 - 2), fill(colr, alpha))
    text(c, txt, 0, size * 0.36, size, couleur_txt, alpha=alpha)
    c.restore()


def compteur(c, x, y, n, s=1.0, a=255, rouge=False, txt=None):
    """Chiffre de vie au-dessus des têtes : étiquette crème cernée, sablier."""
    from dessin import measure, text
    if txt is None:
        n = int(n)
        txt = f'{n:,}'.replace(',', ' ') + (' JOUR' if n <= 1 else ' JOURS')
    size = 50
    w = measure(txt, size) + 110
    c.save(); c.translate(x, y); c.scale(s, s)
    fond = '#F3E9D2' if not rouge else '#E8553E'
    p = rrect(-w / 2, -42, w, 84, 42)
    c.drawPath(p, fill(fond, a)); c.drawPath(p, trait(LW, a=a))
    sx = -w / 2 + 40
    sab = poly([(sx - 14, -24), (sx + 14, -24), (sx + 2, 0), (sx + 14, 24), (sx - 14, 24), (sx - 2, 0)])
    c.drawPath(sab, fill('#D9A441' if not rouge else '#FFFFFF', a)); c.drawPath(sab, trait(3.5, a=a))
    text(c, txt, sx + 28, 18, size, LINE if not rouge else '#FFFFFF', align='left', alpha=a)
    c.restore()


def plus_un(c, x, y, u, txt='+1'):
    from dessin import text
    if 0 < u < 1:
        a = int(255 * (1 - u) ** 0.5)
        text(c, txt, x, y - 90 * u, 64, '#7CC46A', LINE, 10, alpha=a, scale=0.8 + 0.4 * min(1, u * 4))


def particules(c, x, y0, y1, u, gt, n=90, seed=1, larg=220):
    """Le corps s'envole en paillettes crème et jaunes (style aplat cerné)."""
    rnd = random.Random(seed)
    for k in range(int(n * min(1, u * 1.6))):
        px = x + rnd.uniform(-larg, larg); py = rnd.uniform(y1, y0)
        dy = (gt * rnd.uniform(60, 150) + rnd.uniform(0, 320)) % 420
        al = max(0, int(255 * (1 - dy / 420) * min(1, (1.2 - u) * 2 + 0.3)))
        r = rnd.uniform(4, 9)
        c.drawCircle(px + math.sin(gt * 2 + k) * 10, py - dy, r, fill('#FFF4D6' if k % 3 else '#F2C84A', al))
        c.drawCircle(px + math.sin(gt * 2 + k) * 10, py - dy, r, trait(2.2, a=al))


def couverture(c, x, y, w, h, texte='PERSONNE', revele=1.0, gt=0.0, plie=0.0, coul='#9CC0D0'):
    """Couverture de bébé tricotée, bordure festonnée, prénom brodé au fil rouge (révélé lettre par lettre)."""
    from dessin import text, measure
    p = rrect(x - w / 2, y - h / 2, w, h, 30)
    forme(c, p, coul, LW)
    c.save(); c.clipPath(p, doAntiAlias=True)
    for k in range(-30, 30):   # mailles
        for j in range(-20, 20):
            cx, cy = x + k * 34, y + j * 30
            c.drawPath(courbe([(cx - 10, cy - 8), (cx, cy + 8), (cx + 10, cy - 8)], ferme=False), trait(2.5, mix(coul, '#000000', 0.15)))
    c.restore()
    # bordure festonnée
    for k in range(int(w // 50)):
        c.drawCircle(x - w / 2 + 25 + k * 50, y - h / 2, 16, fill('#F3E9D2')); c.drawCircle(x - w / 2 + 25 + k * 50, y - h / 2, 16, trait(3.5))
        c.drawCircle(x - w / 2 + 25 + k * 50, y + h / 2, 16, fill('#F3E9D2')); c.drawCircle(x - w / 2 + 25 + k * 50, y + h / 2, 16, trait(3.5))
    if texte and revele > 0:
        size = min(150, w / (len(texte) * 0.62))
        n = int(math.ceil(len(texte) * revele))
        s = texte[:n]
        tw = measure(texte, size, 'marker')
        text(c, s, x - tw / 2, y + size * 0.35, size, '#C8382E', '#7A1E18', 4, font='marker', align='left')
        # points de couture
        if revele < 1:
            nx = x - tw / 2 + measure(s, size, 'marker')
            c.drawLine(nx, y - size * 0.4, nx + 60, y - size * 1.2, trait(4, '#B8B8C0'))
            c.drawPath(courbe([(nx, y), (nx + 40, y - 40), (nx + 90, y - 20), (nx + 140, y - 90)], ferme=False), trait(3, '#C8382E'))


def bebe(c, x, y, s=1.0, gt=0.0, texte=None, revele=0.0, dort=True):
    """Nourrisson emmailloté dans la couverture bleue."""
    c.save(); c.translate(x, y); c.scale(s, s)
    forme(c, courbe([(-120, -40), (-60, -95), (70, -90), (130, -20), (110, 60), (-90, 70), (-140, 20)], tension=0.8), '#9CC0D0', LW)
    for k in range(4):
        c.drawPath(courbe([(-100 + k * 50, -60), (-60 + k * 50, 40)], ferme=False), trait(2.5, '#7EA2B4'))
    forme(c, ovale(-60, -55, 58, 54), '#F2CDAE', LW)
    c.drawPath(ovale(-80, -40, 12, 7), fill('#E89A8A', 150))
    for sg in (-1, 1):
        cx = -60 + sg * 20
        p = skia.Path(); p.moveTo(cx - 9, -58); p.quadTo(cx, -52 if dort else -64, cx + 9, -58); c.drawPath(p, trait(3.5))
    c.drawPath(ovale(-60, -36, 6, 4), fill('#C87A6A'))
    forme(c, courbe([(-110, -80), (-60, -118), (-10, -85), (-60, -95)], tension=0.8), '#5B3424', 3.5)
    c.restore()


def porte(c, x, y, w=300, h=560, ouv=0.0, coul='#6A4A36', lumiere=False):
    forme(c, rect(x - 30, y - h - 30, w + 60, h + 30), '#8A7A6A', LW)
    if lumiere:
        c.drawRect(skia.Rect.MakeXYWH(x, y - h, w, h), fill('#FFE0A0'))
    dw = w * (1 - ouv)
    forme(c, rect(x, y - h, dw, h), coul, LW)
    if dw > 60:
        for k in range(2):
            forme(c, rect(x + 30, y - h + 40 + k * (h / 2 - 20), dw - 60, h / 2 - 70), mix(coul, '#000000', 0.12), 3.5)
        forme(c, ovale(x + dw - 40, y - h / 2, 14, 14), '#E0B040', 3.5)


def table_bois(c, x, y, w, h=40, coul='#8A5A3A'):
    forme(c, rect(x, y, w, h), coul, LW)
    for xx in (x + 30, x + w - 60):
        forme(c, rect(xx, y + h, 30, 300), mix(coul, '#000000', 0.15), LW)


def lit(c, x, y, w=620, coul='#C8624A'):
    forme(c, rect(x, y - 260, 40, 380), '#6A4A36', LW)
    forme(c, rect(x + w - 40, y - 140, 40, 260), '#6A4A36', LW)
    forme(c, rect(x, y - 60, w, 120), '#F3E9D2', LW)
    forme(c, courbe([(x + 180, y - 70), (x + w - 20, y - 90), (x + w, y + 40), (x + 160, y + 60)], tension=0.5), coul, LW)
    forme(c, rrect(x + 40, y - 130, 170, 80, 36), '#FFFFFF', LW)


def berceau(c, x, y, w=420):
    forme(c, courbe([(x - w / 2, y - 160), (x + w / 2, y - 160), (x + w / 2 - 30, y), (x - w / 2 + 30, y)], tension=0.4), '#D9A441', LW)
    for k in range(7):
        xx = x - w / 2 + 50 + k * (w - 100) / 6
        c.drawLine(xx, y - 150, xx, y - 20, trait(4))
    forme(c, courbe([(x - w / 2 - 20, y), (x, y + 50), (x + w / 2 + 20, y)], ferme=False), None, LW)


def tableau_prenoms(c, x, y, w, h, gt=0.0, gratuit_u=1.0):
    """Tableau de la mairie : prénoms et prix, un seul GRATUIT tout en bas."""
    from dessin import text
    forme(c, rect(x, y, w, h), '#2E4A3E', LW)
    forme(c, rect(x - 16, y - 16, w + 32, h + 32), None, LW)
    noms = [('ALEXANDRE', '2 000 000 €'), ('VICTORIA', '1 500 000 €'), ('GABRIEL', '900 000 €'), ('LÉONIE', '400 000 €'),
            ('JULES', '80 000 €'), ('SAM', '5 000 €')]
    for k, (n, p) in enumerate(noms):
        yy = y + 70 + k * 72
        text(c, n, x + 40, yy, 46, '#F3E9D2', align='left')
        text(c, p, x + w - 40, yy, 40, '#E0B040', align='right')
        c.drawLine(x + 30, yy + 18, x + w - 30, yy + 18, trait(2, '#F3E9D2', 70))
    yy = y + 70 + len(noms) * 72 + 10
    forme(c, rect(x + 30, yy - 50, w - 60, 70), '#F3E9D2', 4)
    text(c, '? ? ? ? ? ? ? ?', x + 60, yy + 6, 42, LINE, align='left')
    text(c, 'GRATUIT', x + w - 60, yy + 6, 44, '#C8382E', align='right', alpha=int(255 * gratuit_u))
