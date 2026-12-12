"""LA VILLE-HORLOGE — le monde : cadran de 12 quartiers autour d'un gouffre, aiguilles-ponts, mécanisme."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'miroirs'))
sys.path.insert(0, os.path.join(ROOT, 'souvenirs'))
sys.path.insert(0, os.path.join(ROOT, 'survie'))
import skia
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, LINE
import persos as PS
import couches as K
from couches import calque, halo, vgrad

col = PS.col
teinte = PS.teinte
R1, R2 = 900.0, 1500.0       # bord du gouffre, bord extérieur des quartiers
COUL_Q = ['#F2C9A0', '#E8B4B8', '#C9D8A8', '#F2DDA0', '#B8D4E8', '#F0C090', '#D9C2E8', '#F2D0B4', '#BFE0C8', '#E8C8A0', '#C8C8E8', '#F2B8A0']
TOITS = ['#C2453A', '#3D6FA8', '#3FA06B', '#E0A243', '#8C5A3C', '#6A3E8C']

PS.CAST['lina'] = dict(peau='#F1D0B4', cheveux=('#3A2216', 'carre'), haut=('#4FA3D9', 'bomber', '#FFFFFF'), bas=('#2F3E5C', 'jupe'),
                       chaussures='#E8553E', taches=True, largeur=0.36, tete=0.2, cils=True)
PS.CAST['papa'] = dict(peau='#E9C3A6', cheveux=('#5A3A22', 'court'), haut=('#3F7D5A', 'gilet', '#F4F1E8'), bas=('#34466E', 'jean'),
                       chaussures='#5A3A28', lunettes='#5A3A22', largeur=0.36)
PS.CAST['horloger'] = dict(peau='#F0C7A8', cheveux=('#E8E4DE', 'chauve'), haut=('#8C5A3C', 'gilet', '#F7EEDC'), bas=('#4A3A2E', 'pantalon'),
                           chaussures='#2A1A14', moustache='#F4F1E8', lunettes='#C9A24A', largeur=0.38, joues=True)
PS.CAST['facteur'] = dict(peau='#D9A27E', cheveux=('#1A1410', 'court'), haut=('#F2C14E', 'cire', '#E0A82E'), bas=('#3D5A80', 'pantalon'),
                          chaussures='#3A2A20', bonnet='#3D6FA8', largeur=0.34)
PS.CAST['ado'] = dict(peau='#C68E6A', cheveux=('#1A1410', 'boucles'), haut=('#E8553E', 'bomber', '#1A1A1A'), bas=('#1A1A1A', 'jean'),
                      chaussures='#F4F4F4', largeur=0.34)
PS.CAST['mariee'] = dict(peau='#F4DDD0', cheveux=('#C9A06A', 'chignon'), haut=('#FFFFFF', 'robe', '#F7EEDC'), bas=('#FFFFFF', 'jupe'),
                         chaussures='#F4F4F4', levres='#C2453A', cils=True, boucles='#FFD23F', largeur=0.32)
PS.CAST['marie'] = dict(peau='#D9A27E', cheveux=('#2A1A14', 'court'), haut=('#2E3550', 'gilet', '#FFFFFF'), bas=('#2E3550', 'pantalon'),
                        chaussures='#1A1A1A', largeur=0.36)
PS.CAST['grincheux'] = dict(peau='#F0C7A8', cheveux=('#B9B4AC', 'chauve'), haut=('#8C8C9C', 'gilet', '#E8E4DE'), bas=('#4A4A5A', 'pantalon'),
                            chaussures='#2A1A14', moustache='#8A8580', ventre=True, largeur=0.42)


def ang_q(n):
    """Angle (degrés, 0 = vers le haut, sens horaire) du centre du quartier n (1..12)."""
    return (n % 12) * 30.0


def pol(a_deg, r):
    a = math.radians(a_deg)
    return math.sin(a) * r, -math.cos(a) * r


def secteur(a0, a1, r0, r1):
    p = skia.Path()
    rect_o = skia.Rect.MakeLTRB(-r1, -r1, r1, r1)
    rect_i = skia.Rect.MakeLTRB(-r0, -r0, r0, r0)
    p.arcTo(rect_o, a0 - 90, a1 - a0, True)
    p.arcTo(rect_i, a1 - 90, -(a1 - a0), False)
    p.close()
    return p


_QUART = None


def _maisons():
    global _QUART
    if _QUART is None:
        rnd = random.Random(7)
        _QUART = []
        for n in range(1, 13):
            a = ang_q(n)
            items = []
            for k in range(70):
                r = rnd.uniform(R1 + 170, R2 - 50)
                da = rnd.uniform(-12.5, 12.5)
                if rnd.random() < 0.22:
                    items.append(('arbre', a + da, r, rnd.uniform(16, 30)))
                else:
                    items.append(('maison', a + da, r, rnd.uniform(34, 60), rnd.choice(TOITS), rnd.uniform(-20, 20)))
            _QUART.append(items)
    return _QUART


def quartiers(c, gt=0.0, eteint=(), lum=(), numeros=True, dessin_maisons=True):
    """Anneau des 12 quartiers vu de dessus (coordonnées monde, centre 0,0)."""
    # sol extérieur (nuages)
    c.drawCircle(0, 0, R2 + 900, P('#DCEAF2'))
    for k in range(40):
        rnd = random.Random(k)
        a, r = rnd.uniform(0, 360), rnd.uniform(R2 + 150, R2 + 850)
        x, y = pol(a, r)
        c.drawCircle(x, y, rnd.uniform(60, 160), P('#FFFFFF', a=170))
    c.drawCircle(0, 0, R2 + 40, P(teinte('#8C7A66', -0.1)))  # falaise extérieure
    for n in range(1, 13):
        a = ang_q(n)
        pth = secteur(a - 14.2, a + 14.2, R1, R2)
        shape(c, pth, COUL_Q[n - 1], 6)
        # rues
        for rr in (R1 + 140, R1 + 330):
            arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(-rr, -rr, rr, rr), a - 104, 28)
            c.drawPath(arc, P('#E9E2D6', 'stroke', 26))
        x0, y0 = pol(a, R1 + 10); x1, y1 = pol(a, R2 - 10)
        c.drawLine(x0, y0, x1, y1, P('#E9E2D6', 'stroke', 30))
    for n, items in enumerate(_maisons(), 1):
        for it in (items if dessin_maisons else ()):
            if it[0] == 'arbre':
                _, a, r, s = it
                x, y = pol(a, r)
                c.drawCircle(x + 6, y + 8, s, P('#000000', a=40))
                shape(c, oval(x, y, s, s), '#5FA35A', 3)
            else:
                _, a, r, s, toit, rot = it
                x, y = pol(a, r)
                c.save(); c.translate(x, y); c.rotate(a + rot)
                c.drawRect(skia.Rect.MakeXYWH(-s / 2 + 8, -s * 0.4 + 10, s, s * 0.8), P('#000000', a=45))
                shape(c, rrect(-s / 2, -s * 0.4, s, s * 0.8, 4), toit, 3)
                c.drawLine(-s / 2, 0, s / 2, 0, P(teinte(toit, -0.25), 'stroke', 3))
                c.restore()
        if numeros:
            x, y = pol(ang_q(n), R1 + 85)
            c.save(); c.translate(x, y); c.rotate(ang_q(n))
            c.drawPath(rrect(-62, -62, 124, 124, 30), P('#FFFFFF')); c.drawPath(rrect(-62, -62, 124, 124, 30), P(LINE, 'stroke', 6))
            text(c, str(n), 0, 34, 96, LINE)
            c.restore()
    for n in lum:
        p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen); p.setColor(col('#FFE7A0', 150))
        c.drawPath(secteur(ang_q(n) - 14.2, ang_q(n) + 14.2, R1, R2), p)
    for n in eteint:
        c.drawPath(secteur(ang_q(n) - 14.2, ang_q(n) + 14.2, R1 - 2, R2 + 2), P('#1A1E34', a=120))


def gouffre(c, gt=0.0):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((0, 0), R1, [col('#05060F'), col('#141B3A'), col('#3A4470')], [0, 0.7, 1]))
    c.drawCircle(0, 0, R1, p)
    for k in range(6):  # strates de roche qui s'enfoncent
        c.drawCircle(0, 0, R1 * (0.92 - k * 0.1), P('#4A5480', 'stroke', 6, a=int(90 - k * 12)))
    rnd = random.Random(3)
    for k in range(26):  # brume qui tourne
        a = rnd.uniform(0, 360) + gt * rnd.uniform(4, 9)
        r = rnd.uniform(150, R1 - 80)
        x, y = pol(a, r)
        c.drawCircle(x, y, rnd.uniform(40, 110), P('#B8C4E8', a=28))
    c.drawCircle(0, 0, R1, P(LINE, 'stroke', 8))


def engrenage(c, x, y, r, n, ang, coul='#C9A24A', lw=5):
    pts = []
    for k in range(n * 2):
        a = math.radians(ang + k * 180 / n)
        rr = r if k % 2 == 0 else r * 0.84
        a2 = math.radians(ang + (k + 1) * 180 / n)
        pts += [(x + math.cos(a) * rr, y + math.sin(a) * rr), (x + math.cos(a2) * rr, y + math.sin(a2) * rr)]
    shape(c, poly(pts), coul, lw)
    c.drawCircle(x, y, r * 0.55, P(teinte(coul, -0.15))); c.drawCircle(x, y, r * 0.55, P(LINE, 'stroke', lw))
    for k in range(5):
        a = math.radians(ang + k * 72)
        c.drawCircle(x + math.cos(a) * r * 0.32, y + math.sin(a) * r * 0.32, r * 0.09, P(teinte(coul, -0.35)))
    c.drawCircle(x, y, r * 0.13, P(LINE))


def moyeu(c, gt=0.0):
    engrenage(c, 0, 0, 210, 18, gt * 6, '#C9A24A', 6)
    c.drawCircle(0, 0, 120, P('#8C5A3C')); c.drawCircle(0, 0, 120, P(LINE, 'stroke', 6))
    c.drawCircle(0, 0, 40, P('#E0B84A')); c.drawCircle(0, 0, 40, P(LINE, 'stroke', 5))


def aiguille(c, ang, longueur, larg, coul='#2E3550', gens=0, gt=0.0, pointe=True):
    """Aiguille-pont vue de dessus (planches + rambardes)."""
    c.save(); c.rotate(ang)
    shape(c, rrect(-larg / 2, -longueur, larg, longueur + 160, larg * 0.3), coul, 6)
    c.drawRect(skia.Rect.MakeLTRB(-larg / 2 + 10, -longueur + 30, larg / 2 - 10, 120), P(teinte(coul, 0.35)))
    for y in range(int(-longueur + 40), 110, 34):  # planches
        c.drawLine(-larg / 2 + 10, y, larg / 2 - 10, y, P(teinte(coul, 0.15), 'stroke', 3))
    for s in (-1, 1):  # rambardes
        c.drawLine(s * (larg / 2 - 6), -longueur + 20, s * (larg / 2 - 6), 120, P(LINE, 'stroke', 5))
    if pointe:
        shape(c, poly([(-larg * 0.9, -longueur + 10), (larg * 0.9, -longueur + 10), (0, -longueur - larg * 1.3)]), coul, 6)
    rnd = random.Random(int(ang * 7) % 1000)
    for k in range(gens):  # petits passants vus de dessus
        y = -longueur * ((k + 0.5) / gens) + math.sin(gt * 2 + k) * 30
        x = rnd.uniform(-larg / 4, larg / 4)
        c.drawCircle(x, y, 11, P(rnd.choice(TOITS))); c.drawCircle(x, y, 11, P(LINE, 'stroke', 3))
        c.drawCircle(x, y - 2, 6, P('#F1D0B4'))
    c.restore()


def heure_angles(h):
    """h en heures décimales -> (angle petite aiguille, angle grande aiguille)."""
    return (h % 12) * 30.0, (h % 1.0) * 360.0


def aiguilles(c, h, gt=0.0, sec=None, gens=(2, 3)):
    ah, am = heure_angles(h)
    aiguille(c, am, R1 + 70, 120, '#3A4470', gens[1], gt)
    aiguille(c, ah, R1 + 70, 170, '#2E3550', gens[0], gt)
    if sec is not None:
        aiguille(c, sec, R1 + 70, 34, '#C2453A', 0, gt, pointe=False)
    moyeu(c, gt)


def matrice_vue(cx, cy, zoom, rot=0.0, incl=0.0, ex=540, ey=960):
    """Monde -> écran : centre (cx,cy) du monde placé en (ex,ey), zoom, rotation, inclinaison perspective (0 = vue de dessus)."""
    m = skia.Matrix()
    m.setTranslate(ex, ey)
    if incl:
        pp = skia.Matrix.MakeAll(1, 0, 0, 0, 1 - incl * 0.45, 0, 0, -incl * 0.0011, 1)
        m.preConcat(pp)
    m.preScale(zoom, zoom)
    m.preRotate(rot)
    m.preTranslate(-cx, -cy)
    return m


def projette(m, x, y):
    """Position écran + facteur d'échelle local (pour poser des persos debout sur la carte)."""
    p = m.mapXY(x, y)
    p2 = m.mapXY(x, y - 10)
    return p.x(), p.y(), math.hypot(p2.x() - p.x(), p2.y() - p.y()) / 10


def numeros(c, m, gt=0.0, pop=None, taille=1.0):
    """Numéros des quartiers, toujours droits face à la caméra (billboards)."""
    for n in range(1, 13):
        x, y = pol(ang_q(n), R1 + 95)
        sx, sy, k = projette(m, x, y)
        s = min(1.25, max(0.25, k * 1.9)) * taille
        if pop is not None:
            s *= pop(n)
            if s <= 0:
                continue
        c.save(); c.translate(sx, sy); c.scale(s, s)
        c.drawPath(rrect(-50, -50, 100, 100, 26), P('#FFFFFF')); c.drawPath(rrect(-50, -50, 100, 100, 26), P(LINE, 'stroke', 6))
        text(c, str(n), 0, 28, 78, LINE)
        c.restore()


def ville(c, m, h, gt=0.0, sec=None, cle='ville', eteint=(), lum=(), gens=(2, 3), nums=True, pop=None, persos=None, taille_num=1.0, fond=True):
    """La ville entière vue depuis la caméra m (matrice monde->écran). persos(c, m) dessine des personnages debout (billboards)."""
    if fond:
        vgrad(c, skia.Rect.MakeLTRB(0, 0, W, H), ['#7EC4F0', '#DCEAF2'])
    c.save(); c.concat(m)
    K.calque_fixe(c, (cle, tuple(eteint), tuple(lum)), lambda cc: (quartiers(cc, 0, eteint, lum, numeros=False, dessin_maisons=False), gouffre(cc, 0)), contour=0,
                  borne=skia.Rect.MakeLTRB(-R2 - 900, -R2 - 900, R2 + 900, R2 + 900))
    c.restore()
    maisons_volume(c, m, eteint, lum)
    c.save(); c.concat(m)
    calque(c, lambda cc: aiguilles(cc, h, gt, sec, gens), contour=0, ombre=(110, 160, 40, 150))
    c.restore()
    if nums:
        numeros(c, m, gt, pop, taille_num)
    if persos:
        calque(c, lambda cc: persos(cc, m), contour=4, ombre=(10, 14, 8, 100))


# ------------------------------------------------------------------ volumes : maisons debout sur la carte (2,5D)
def _maison_vol(c, x, y, w, toit, mur, k_lum=0.0, k_dim=0.0):
    h = w * 0.85
    sw = w * 0.32  # mur latéral
    if k_dim:
        mur, toit = teinte(mur, -0.45 * k_dim), teinte(toit, -0.45 * k_dim)
    lw = max(1.2, w * 0.05)
    c.drawPath(oval(x + sw * 0.5, y + 2, w * 0.75, w * 0.18), P('#000000', a=55))
    shape(c, poly([(x + w / 2, y), (x + w / 2 + sw, y - sw * 0.5), (x + w / 2 + sw, y - h - sw * 0.5), (x + w / 2, y - h)]), teinte(mur, -0.25), lw)
    shape(c, rrect(x - w / 2, y - h, w, h, w * 0.04), mur, lw)
    shape(c, poly([(x - w / 2 - w * 0.06, y - h), (x + w / 2 + w * 0.06, y - h), (x + w / 2 + sw, y - h - sw * 0.5), (x + w * 0.1 + sw * 0.4, y - h - w * 0.55 - sw * 0.3), (x, y - h - w * 0.55)]), toit, lw)
    fen = '#FFE7A0' if k_lum > 0.2 else ('#3A4470' if k_dim > 0.5 else '#BFE3F2')
    for i in (-1, 1):
        c.drawRect(skia.Rect.MakeXYWH(x + i * w * 0.22 - w * 0.1, y - h * 0.72, w * 0.2, h * 0.24), P(fen))
    c.drawRect(skia.Rect.MakeXYWH(x - w * 0.09, y - h * 0.38, w * 0.18, h * 0.38), P(teinte(mur, -0.4)))


def _arbre_vol(c, x, y, s):
    c.drawPath(oval(x, y + 2, s * 0.7, s * 0.2), P('#000000', a=50))
    c.drawRect(skia.Rect.MakeXYWH(x - s * 0.1, y - s * 0.9, s * 0.2, s * 0.9), P('#6B4226'))
    shape(c, oval(x, y - s * 1.2, s * 0.62, s * 0.58), '#5FA35A', max(1.2, s * 0.05))
    c.drawCircle(x - s * 0.2, y - s * 1.35, s * 0.18, P('#7FC37A'))


def maisons_volume(c, m, eteint=(), lum=(), kmax=3.2):
    items = []
    for n, its in enumerate(_maisons(), 1):
        for it in its:
            x, y = pol(it[1], it[2])
            sx, sy, k = projette(m, x, y)
            if k <= 0 or k > kmax or sx < -200 or sx > W + 200 or sy < -100 or sy > H + 400:
                continue
            items.append((sy, sx, k, n, it))
    items.sort(key=lambda e: e[0])
    rnd = random.Random(1)
    for sy, sx, k, n, it in items:
        if it[0] == 'arbre':
            _arbre_vol(c, sx, sy, it[3] * k * 1.6)
        else:
            mur = COUL_Q[(n + int(it[2])) % 12]
            _maison_vol(c, sx, sy, it[3] * k * 1.25, it[4], teinte(mur, 0.15), 1.0 if n in lum else 0.0, 1.0 if n in eteint else 0.0)


# ------------------------------------------------------------------ décors du mécanisme
def mur_pierre(c, x0, y0, x1, y1, coul='#6A5A4A', gt=0.0):
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P(coul))
    rnd = random.Random(int(x0 + y0) % 97)
    hb = 70
    y = y0
    row = 0
    while y < y1:
        off = (row % 2) * 70
        x = x0 - off
        while x < x1:
            w = rnd.uniform(110, 160)
            c.drawPath(rrect(x + 4, y + 4, w - 8, hb - 8, 8), P(teinte(coul, rnd.uniform(-0.12, 0.1))))
            x += w
        y += hb; row += 1
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P(LINE, 'stroke', 6))


def lampe(c, x, y, gt, coul='#FFD27A', fil=200):
    c.drawLine(x, y - fil, x, y, P(LINE, 'stroke', 5))
    halo(c, x, y + 30, 320, coul, 150)
    shape(c, poly([(x - 50, y), (x + 50, y), (x + 30, y - 30), (x - 30, y - 30)]), '#3A3A44', 5)
    c.drawCircle(x, y + 16, 22, P('#FFF3C4')); c.drawCircle(x, y + 16, 22, P(LINE, 'stroke', 4))


def tuyau(c, pts, coul='#8C6A4A', w=34):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    c.drawPath(p, P(LINE, 'stroke', w + 10)); c.drawPath(p, P(coul, 'stroke', w))
    c.drawPath(p, P(teinte(coul, 0.3), 'stroke', w * 0.25))
    for q in pts[1:-1]:
        c.drawCircle(q[0], q[1], w * 0.75, P(teinte(coul, -0.15))); c.drawCircle(q[0], q[1], w * 0.75, P(LINE, 'stroke', 5))


def passerelle(c, x0, x1, y, coul='#4A4A58'):
    shape(c, rrect(x0, y, x1 - x0, 40, 6), coul, 6)
    for x in range(int(x0), int(x1), 60):
        c.drawLine(x, y + 6, x + 40, y + 34, P(teinte(coul, 0.2), 'stroke', 4))
    for x in range(int(x0) + 30, int(x1), 140):
        c.drawLine(x, y, x, y - 150, P(LINE, 'stroke', 7))
    c.drawLine(x0, y - 150, x1, y - 150, P(LINE, 'stroke', 9)); c.drawLine(x0, y - 80, x1, y - 80, P(LINE, 'stroke', 5))


def balancier(c, x, y, L, ang):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.drawLine(0, 0, 0, L, P(LINE, 'stroke', 22)); c.drawLine(0, 0, 0, L, P('#C9A24A', 'stroke', 14))
    c.drawCircle(0, L, 110, P('#C9A24A')); c.drawCircle(0, L, 110, P(LINE, 'stroke', 7))
    c.drawCircle(0, L, 60, P('#E0B84A')); c.drawCircle(-30, L - 40, 22, P('#FFF3C4', a=200))
    c.restore()
    c.drawCircle(x, y, 26, P(LINE))


def salle_fond(c, gt, vitesse=1.0):
    """Fond de la salle des machines : mur de pierre, grandes arches avec vue sur le gouffre, poutres."""
    mur_pierre(c, -600, -600, W + 600, H + 600, '#6A5A4A')
    for ax in (-140, 540, 1220):
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(ax - 210, 260, 420, 820), 210, 210))
        c.save(); c.clipPath(p, doAntiAlias=True)
        g = skia.Paint(); g.setShader(skia.GradientShader.MakeLinear([(0, 260), (0, 1080)], [col('#3A4470'), col('#05060F')]))
        c.drawRect(skia.Rect.MakeXYWH(ax - 210, 260, 420, 820), g)
        for k in range(5):
            c.drawPath(oval(ax + math.sin(gt * 0.3 + k) * 80, 500 + k * 110, 160, 26), P('#B8C4E8', a=35))
        c.restore()
        c.drawPath(p, P(LINE, 'stroke', 10))
        c.drawPath(p, P('#8C7A66', 'stroke', 22, a=160))
    c.drawRect(skia.Rect.MakeLTRB(-600, 140, W + 600, 210), P('#5A3A22')); c.drawRect(skia.Rect.MakeLTRB(-600, 140, W + 600, 210), P(LINE, 'stroke', 6))
    for x in range(-500, W + 600, 360):
        c.drawRect(skia.Rect.MakeLTRB(x, -600, x + 60, 210), P('#5A3A22')); c.drawRect(skia.Rect.MakeLTRB(x, -600, x + 60, 210), P(LINE, 'stroke', 5))
    c.drawRect(skia.Rect.MakeLTRB(-600, 1560, W + 600, H + 600), P('#4A3E34')); c.drawLine(-600, 1560, W + 600, 1560, P(LINE, 'stroke', 7))
    for x in range(-600, W + 600, 120):
        c.drawLine(x, 1560, x - 80, H + 600, P('#3A3028', 'stroke', 4))


def salle_milieu(c, gt, vitesse=1.0):
    a = gt * 20 * vitesse
    engrenage(c, 280, 820, 360, 22, a, '#C9A24A', 7)
    engrenage(c, 760, 1200, 260, 16, -a * 1.38 + 6, '#B8873A', 7)
    engrenage(c, 980, 560, 200, 12, -a * 1.8, '#D9B45A', 6)
    for (x, y) in ((280, 820), (760, 1200), (980, 560)):  # axes
        c.drawRect(skia.Rect.MakeXYWH(x - 14, y - 14, 28, 28), P('#3A3A44'))
    tuyau(c, [(-100, 400), (120, 400), (120, 1500), (-100, 1500)], '#8C6A4A', 30)
    tuyau(c, [(W + 100, 1000), (980, 1000), (980, 1550)], '#6A7A8A', 26)


def salle_avant(c, gt, vitesse=1.0, pend=True):
    if pend:
        balancier(c, 540, -120, 1100, math.sin(gt * 2.2 * vitesse) * 16)
    lampe(c, 160, 260, gt)
    lampe(c, 920, 220, gt)
    passerelle(c, -200, W + 200, 1580)
