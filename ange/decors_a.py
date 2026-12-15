"""ANGE GARDIEN — distribution et décors en style Hilda (réutilise personne/hilda.py et personne/decors_h.py)."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'personne'))
import skia
import hilda as Hd
import decors_h as D
from hilda import fill, trait, forme, courbe, ovale, mix, LINE

OR = '#F2C84A'

# ------------------------------------------------------------------ distribution
Hd.CAST['frere'] = dict(adulte=False, peau='#F0C8A8', cheveux='#6A3E24', coiffure='court', haut='#3F7C8C', haut2='#326573', col_='#F3E9D2',
                        bas='#3E3A48', jambes='#3E3A48', bottes='#8C3A2C', manteau='court', echarpe='#E0A458', joues='#E89A8A', taches=True)
Hd.CAST['lina'] = dict(adulte=False, femme=True, peau='#F2CDAE', cheveux='#8A4A2A', coiffure='natte', haut='#C8382E', haut2='#A82A22',
                       bas='#3E4A5C', jambes='#3E4A5C', bottes='#E0B040', manteau='court', joues='#F09A8A', sac='#E89AB0', taches=True)
Hd.CAST['maman'] = dict(adulte=True, femme=True, peau='#F0C8A8', cheveux='#6A3E24', coiffure='chignon', haut='#9A88B0', haut2='#7E6E96', col_='#F3E9D2',
                        bas='#4A4652', jambes='#4A4652', bottes='#5A3A2A', manteau='gilet', joues='#E89A8A')
Hd.CAST['ouvrier'] = dict(adulte=True, peau='#D8A888', cheveux='#2A1C16', coiffure='court', haut='#E0A458', haut2='#C08838',
                          bas='#3E4A6A', jambes='#3E4A6A', bottes='#3A2A22', manteau='veste', joues='#D8907A')


# ------------------------------------------------------------------ plume dorée
def plume(c, x, y, s=1.0, rot=0.0, a=255, lueur=True):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if lueur:
        c.drawCircle(0, 0, 150, fill('#FFF2B0', int(50 * a / 255)))
    p = courbe([(0, -120), (34, -70), (40, 0), (24, 70), (0, 110), (-26, 60), (-38, -10), (-28, -80)], tension=0.8)
    c.drawPath(p, fill(OR, a)); c.drawPath(p, trait(4.5, a=a))
    for k in range(6):   # barbes
        yy = -80 + k * 30
        c.drawLine(0, yy + 14, 30 - abs(k - 2) * 4, yy - 6, trait(2.5, '#C8962E', a))
        c.drawLine(0, yy + 14, -28 + abs(k - 2) * 4, yy - 6, trait(2.5, '#C8962E', a))
    c.drawLine(0, -110, 0, 150, trait(5, '#B8862A', a)); c.drawLine(0, 110, 0, 150, trait(4.5, a=a))
    c.restore()


def eclair_dore(c, x, y, u):
    """Flash doré du sauvetage (u : 0 → 1)."""
    if 0 <= u <= 1:
        a = int(255 * (1 - u))
        c.drawCircle(x, y, 300 + 900 * u, fill('#FFE89A', int(a * 0.7)))
        c.drawCircle(x, y, 120 + 400 * u, fill('#FFFFFF', a))
        for k in range(12):
            ang = k * math.pi / 6 + u
            c.drawLine(x + math.cos(ang) * 150, y + math.sin(ang) * 150, x + math.cos(ang) * (400 + 900 * u), y + math.sin(ang) * (400 + 900 * u),
                       trait(10, '#FFF4C0', a))


def bocal(c, x, y, n, s=1.0, couvercle=None, gt=0.0):
    """Bocal en verre avec n plumes dorées, couvercle (et éventuellement un mot écrit dessus)."""
    from dessin import text
    c.save(); c.translate(x, y); c.scale(s, s)
    corps = courbe([(-150, -230), (150, -230), (175, -150), (175, 200), (140, 250), (-140, 250), (-175, 200), (-175, -150)], tension=0.6)
    c.drawPath(corps, fill('#DDEEF2', 140))
    rnd = random.Random(4)
    for k in range(n):
        plume(c, rnd.uniform(-90, 90), 120 - k * 26 + rnd.uniform(-10, 10), 0.55, rnd.uniform(-60, 60), lueur=False)
    c.drawPath(corps, fill('#FFFFFF', 40))
    c.drawPath(corps, trait(6))
    c.drawLine(-120, -150, -120, 150, trait(10, '#FFFFFF', 160))
    forme(c, D.rrect(-165, -300, 330, 80, 18), '#C8624A', 6)
    if couvercle:
        text(c, couvercle, 0, -245, 44, '#F3E9D2', font='marker')
    c.restore()


# ------------------------------------------------------------------ décors
def passage_niveau(c, gt, barriere=0.0, feux=True, train_u=None, nuit=False):
    """Passage à niveau : rails en perspective vers le fond, barrières rouge et blanc, feux qui clignotent, train au loin."""
    D.ciel(c, 'soir' if not nuit else 'nuit', soleil=(820, 520, 110), etoiles=nuit)
    D.montagnes(c, 980)
    forme(c, D.rect(-600, 1080, 2300, 1400), '#9AAA7A', 0)       # champs
    c.drawLine(-600, 1080, 1700, 1080, trait(5))
    # ballast et rails en perspective (point de fuite 540, 1080)
    forme(c, D.poly([(470, 1080), (610, 1080), (1500, 2400), (-420, 2400)]), '#A8988A', 5)
    for k in range(18):
        f = (k / 17) ** 1.8
        y = 1080 + f * 1320; w = 70 + f * 1700
        forme(c, D.rect(540 - w / 2, y, w, 18 + f * 40), '#6A4A36', 3)
    for sg in (-1, 1):
        c.drawLine(540 + sg * 18, 1080, 540 + sg * 700, 2400, trait(22, '#8A8A96')); c.drawLine(540 + sg * 18, 1080, 540 + sg * 700, 2400, trait(5))
    # route qui coupe les rails
    forme(c, D.poly([(-600, 1480), (1700, 1480), (1700, 1640), (-600, 1640)]), '#7A7280', 5)
    for k in range(9):
        c.drawRect(skia.Rect.MakeXYWH(-560 + k * 260, 1550, 140, 18), fill('#F3E9D2'))
    # train au loin qui grossit
    if train_u is not None:
        u = max(0.0, min(1.0, train_u))
        s = 0.08 + 1.4 * u ** 2
        tx, ty = 540, 1080 + 300 * u ** 2
        c.drawCircle(tx, ty - 100 * s, 260 * s, fill('#FFF4C0', 60))
        forme(c, D.rrect(tx - 260 * s, ty - 420 * s, 520 * s, 420 * s, 40 * s), '#C8382E', 5)
        forme(c, D.rrect(tx - 200 * s, ty - 380 * s, 400 * s, 140 * s, 20 * s), '#3A4A6A', 4)
        for sg in (-1, 1):
            c.drawCircle(tx + sg * 150 * s, ty - 120 * s, 40 * s, fill('#FFF4C0')); c.drawCircle(tx + sg * 150 * s, ty - 120 * s, 40 * s, trait(4))
    # poteaux de signalisation + feux
    for sg, xx in ((-1, 120), (1, 960)):
        c.drawLine(xx, 1700, xx, 1050, trait(24)); c.drawLine(xx, 1700, xx, 1050, trait(14, '#F3E9D2'))
        forme(c, D.poly([(xx - 90, 1090), (xx + 90, 1160), (xx + 90, 1190), (xx - 90, 1120)]), '#F3E9D2', 4)
        forme(c, D.poly([(xx - 90, 1160), (xx + 90, 1090), (xx + 90, 1120), (xx - 90, 1190)]), '#F3E9D2', 4)
        forme(c, D.rrect(xx - 90, 1210, 180, 80, 30), '#2A2A30', 4)
        for j, dx in enumerate((-45, 45)):
            on = feux and (int(gt * 3) + j) % 2 == 0
            c.drawCircle(xx + dx, 1250, 26, fill('#E8553E' if on else '#5A2A2A')); c.drawCircle(xx + dx, 1250, 26, trait(3))
            if on:
                c.drawCircle(xx + dx, 1250, 90, fill('#FF8A6A', 70))
    # barrières (0 = levées, 1 = baissées)
    for dr, xx in ((1, 150), (-1, 930)):
        c.save(); c.translate(xx, 1440)
        c.rotate(-dr * 80 * (1 - barriere))
        L = 420
        for k in range(6):
            x0 = dr * k * L / 6
            forme(c, D.rect(min(x0, x0 + dr * L / 6), -14, L / 6, 28), '#E8553E' if k % 2 == 0 else '#F3E9D2', 3)
        c.restore()
        forme(c, D.rect(xx - 30, 1420, 60, 120), '#4A4A52', 4)


def cuisine(c, gt):
    D.interieur(c, '#E8D4A8', '#DCC496', '#9A6A44', 1450)
    D.fenetre(c, 600, 360, 380, 460, 'soir', rideaux='#5E8C8A')
    forme(c, D.rect(-100, 900, 560, 40), '#8A5A3A', D.LW)   # étagère
    for k in range(4):
        forme(c, D.rrect(-40 + k * 110, 820, 80, 80, 14), ['#C8624A', '#5E8C8A', '#E0A458', '#9A88B0'][k], 4)


def rue_ecole(c, gt):
    D.ciel(c, 'jour', soleil=(860, 320, 90))
    D.montagnes(c, 950)
    D.ville(c, 1300, seed=17)
    D.paves(c, 1300)


def chambre(c, gt, nuit=True):
    D.interieur(c, '#B8C4D8', '#ACB8CC', '#8A6244', 1450)
    D.fenetre(c, 120, 380, 320, 420, 'nuit' if nuit else 'jour', rideaux='#E89AB0')
    D.table_bois(c, 560, 1250, 420, coul='#C8826A')
