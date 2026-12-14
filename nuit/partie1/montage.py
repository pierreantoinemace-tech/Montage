"""LA NUIT — Partie 1. Ce qui reste dehors la nuit, la nuit le garde. Coupes franches, plans de cinéma.
python3 montage.py apercu [t...] | rendu
"""
import importlib.util, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
ROOT = os.path.dirname(SERIE)
_argv = sys.argv
sys.argv = sys.argv[:1]
_spec = importlib.util.spec_from_file_location('omb2', os.path.join(ROOT, 'ombres', 'partie2', 'montage.py'))
O2 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(O2)
sys.argv = _argv
import skia
import serie as S
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, back_out, LINE
import persos as PS
import couches as K
from couches import calque, halo, vgrad
import monde as HM
import decor as DC
sys.path.insert(0, SERIE)
import cartoon as CT
PS.perso = CT.perso  # nouveau style : cartoon 2D avec relief

O1, HZ = O2.O1, O2.HZ
titre, etiquette, plan = O1.titre, O1.etiquette, O1.plan
JAUNE, ROUGE, SAFE_CX, KW_PERSO = O1.JAUNE, O1.ROUGE, O1.SAFE_CX, O1.KW_PERSO
chaud, mur_brique, souvenir = O1.chaud, O1.mur_brique, O2.souvenir
COUCHANT = ['#4A3F7A', '#E8807A', '#FFC98A']
NUIT = ['#1A2550', '#2E4078', '#4F68A6']
LUNE = '#CFE0FF'
VERT = '#3FB950'

PS.EXPRESSIF = True
PS.CAST['nathan'] = dict(peau='#E2B592', cheveux=('#3A2418', 'court'), haut=('#2F7A6A', 'cire', '#24604F'), bas=('#34466E', 'jean'),
                         chaussures='#F4F4F4', largeur=0.35, tete=0.2, iris='#6A4A2A', taches=True)
PS.CAST['tom'] = dict(peau='#E2B592', cheveux=('#3A2418', 'boucles'), haut=('#F2B33D', 'rayures', '#FFFFFF'), bas=('#34466E', 'jean'),
                      chaussures='#E8553E', largeur=0.37, tete=0.22, iris='#6A4A2A', joues=True)
PS.CAST['maman_n'] = dict(peau='#E8BFA0', cheveux=('#3A2418', 'carre'), haut=('#7FC8C0', 'gilet', '#E8F6F4'), bas=('#5FA8A0', 'pantalon'),
                          chaussures='#F4F4F4', levres='#B8475A', cils=True, largeur=0.31, iris='#6A4A2A')
PS.CAST['papa_n'] = dict(peau='#E2B592', cheveux=('#3A2418', 'court'), haut=('#8A4A3A', 'cire', '#6E3A2E'), bas=('#3B3F52', 'jean'),
                         chaussures='#4A2E22', moustache='#3A2418', largeur=0.38, iris='#6A4A2A', montre=True)


def _fix(words):
    for w in words:
        if w['t'] == 'A' and 26.5 < w['s'] < 26.9:
            w['t'] = 'À'


V = S.Voix(HERE, fix={'SIRENE': 'SIRÈNE', 'OÙ': 'OU'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 1.6, 2)


# ------------------------------------------------------------------ décors
def _mix(a, b, u):
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{int(lerp(x, y, clamp(u))):02X}' for x, y in zip(ca, cb))


def ciel(c, u=0.0):
    """u = 0 : coucher de soleil ; u = 1 : nuit bleue."""
    cols = [_mix(a, b, u) for a, b in zip(COUCHANT, NUIT)]
    vgrad(c, skia.Rect.MakeLTRB(-3000, -3000, 4000, 3000), cols)
    if u < 1:
        halo(c, 820, lerp(900, 1500, u), 500, '#FFD08A', int(200 * (1 - u)))
        c.drawCircle(820, lerp(900, 1500, u), 140, P('#FFE2A8', a=int(255 * (1 - u))))
    if u > 0:
        halo(c, 230, 300, 300, LUNE, int(150 * u))
        c.drawCircle(230, 300, 70, P('#F4F7FF', a=int(255 * u)))
        rnd = random.Random(4)
        for k in range(40):
            c.drawCircle(rnd.uniform(-200, 1300), rnd.uniform(-300, 900), rnd.uniform(2, 4), P('#FFFFFF', a=int(200 * u)))


def nuit_voile(c, u):
    """Voile bleu nocturne posé sur une scène dessinée au couchant."""
    if u <= 0:
        return
    p = skia.Paint(); p.setBlendMode(skia.BlendMode.kSrcATop); p.setColor(skia.Color(22, 32, 90, int(200 * clamp(u))))
    c.drawRect(skia.Rect.MakeLTRB(-3000, -3000, 4000, 4000), p)


def maison(c, x, y, w, h, coul, toit, volets=0.0, nuit=0.0, seed=0, porte=True):
    """Façade avec volets d'acier qui descendent (volets 0..1)."""
    shape(c, poly([(x + w, y), (x + w + 40, y - 20), (x + w + 40, y - h - 20), (x + w, y - h)]), K.teinte(coul, -0.25), 6)
    shape(c, rrect(x, y - h, w, h, 6), coul, 6)
    shape(c, poly([(x - 14, y - h), (x + w + 14, y - h), (x + w + 44, y - h - 20), (x + w / 2 + 20, y - h - 140), (x + w / 2, y - h - 120)]), toit, 6)
    for k in range(int((h - 230) // 190)):
        for j in range(2):
            fx, fy, fw, fh = x + w * (0.15 + j * 0.45), y - h + 50 + k * 190, w * 0.3, 110
            shape(c, rrect(fx, fy, fw, fh, 6), '#FFE7A0' if nuit < 0.5 else '#3A4A70', 4)
            if volets > 0:
                c.drawRect(skia.Rect.MakeXYWH(fx, fy, fw, fh * volets), P('#8C93A3'))
                for r in range(int(fh * volets // 14)):
                    c.drawLine(fx, fy + r * 14, fx + fw, fy + r * 14, P('#6A7080', 'stroke', 3))
                c.drawRect(skia.Rect.MakeXYWH(fx, fy, fw, fh * volets), P(LINE, 'stroke', 4))
    if porte:
        shape(c, rrect(x + w / 2 - 55, y - 210, 110, 210, 8), K.teinte(toit, -0.2), 5)
        c.drawCircle(x + w / 2 + 30, y - 100, 8, P('#E0C060'))


def rue(c, gt, volets=0.0, nuit=0.0, seed=3, y=1500, lampes=True):
    rnd = random.Random(seed)
    x = -700
    while x < 1800:
        w = rnd.uniform(270, 360); h = rnd.uniform(620, 920)
        maison(c, x, y, w, h, rnd.choice(HM.COUL_Q), rnd.choice(HM.TOITS), volets, nuit, int(x))
        x += w + 50
    c.drawRect(skia.Rect.MakeLTRB(-3000, y, 4000, 3000), P('#8C7A6A')); c.drawLine(-3000, y, 4000, y, P(LINE, 'stroke', 6))
    c.drawRect(skia.Rect.MakeLTRB(-3000, y + 90, 4000, y + 110), P('#E9E2D6'))
    if lampes:
        for lx in (-350, 450, 1250):
            DC.lampadaire(c, lx, y + 60, 900, False)
            if nuit > 0.3:
                c.drawCircle(lx + 130, y + 60 - 900 + 14, 20, P('#FFF3C4'))


def sirene(c, x, y, gt, on=True, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in (-1, 1):
        c.drawLine(k * 60, 0, k * 20, -520, P(LINE, 'stroke', 22)); c.drawLine(k * 60, 0, k * 20, -520, P('#6A7080', 'stroke', 12))
    for j in range(4):
        c.drawLine(-55 + j * 4, -120 * j - 40, 55 - j * 4, -120 * j - 100, P(LINE, 'stroke', 8))
    shape(c, rrect(-70, -600, 140, 90, 16), '#C2453A', 7)
    for k in (-1, 1):
        shape(c, poly([(k * 60, -580), (k * 200, -640), (k * 200, -470), (k * 60, -530)]), '#E0E0E8', 6)
    if on:
        for j in range(3):
            u = (gt * 1.4 + j / 3) % 1.0
            for k in (-1, 1):
                pth = skia.Path(); r = 220 + u * 520
                pth.addArc(skia.Rect.MakeLTRB(-r, -555 - r, r, -555 + r), -30 if k > 0 else 150, 60)
                c.drawPath(pth, P('#FFE58A', 'stroke', 14, a=int(255 * (1 - u))))
        halo(c, 0, -555, 300, '#FF6A4A', int(120 + 80 * math.sin(gt * 12)))
    c.restore()


def porte(c, x, y, w=520, h=1100, verrou=0.0, sec=0.0, fente=0.0, gt=0.0, nuit=True):
    """Porte d'entrée vue de l'intérieur : trois verrous d'acier, fente à courrier."""
    dx = sec * math.sin(gt * 70) * 10
    c.save(); c.translate(dx, 0)
    shape(c, rrect(x - w / 2 - 40, y - h - 40, w + 80, h + 40, 10), '#6A4A34', 8)
    shape(c, rrect(x - w / 2, y - h, w, h, 6), '#8C5A3C', 7)
    for k in range(2):
        shape(c, rrect(x - w / 2 + 50, y - h + 60 + k * 520, w - 100, 440, 10), '#7A4C32', 5)
    shape(c, rrect(x - 130, y - 560, 260, 46, 8), '#5A3A26', 5)  # fente à courrier
    if fente > 0:
        c.drawRect(skia.Rect.MakeXYWH(x - 120, y - 556, 240, 38), P('#1A2550'))
        halo(c, x, y - 537, 160 * fente, LUNE, int(160 * fente))
    c.drawRect(skia.Rect.MakeXYWH(x - 120, y - 556, 240, 38 * (1 - fente * 0.8)), P('#B8B8C0'))
    c.drawCircle(x + w / 2 - 70, y - 520, 22, P('#E0C060')); c.drawCircle(x + w / 2 - 70, y - 520, 22, P(LINE, 'stroke', 5))
    for k, vy in enumerate((y - h + 180, y - 700, y - 260)):  # verrous
        v = clamp(verrou * 3 - k)
        shape(c, rrect(x + w / 2 + 8, vy - 34, 60, 68, 8), '#5A6070', 5)  # gâche sur le chambranle
        shape(c, rrect(x + w / 2 - 250, vy - 36, 200, 72, 10), '#6A7080', 6)  # boîtier sur la porte
        bx = lerp(x + w / 2 - 160, x + w / 2 - 40, ease(v))
        shape(c, rrect(bx - 85, vy - 16, 170, 32, 10), '#C4CAD6', 5)
        shape(c, rrect(bx - 40, vy - 46, 26, 34, 8), '#C4CAD6', 4)  # poignée du verrou
        if 0 < v < 1:
            for j in range(4):
                a = j * 1.6 + gt * 20
                c.drawLine(x + w / 2 + 40, vy, x + w / 2 + 40 + math.cos(a) * 50, vy + math.sin(a) * 50, P('#FFE58A', 'stroke', 5))
    c.restore()


def entree(c, gt, nuit=1.0, photo=True):
    """Le hall d'entrée : papier peint, porte-manteau, chaussures, photo de papa, lampe."""
    vgrad(c, skia.Rect.MakeLTRB(-800, -800, W + 800, H + 800), ['#C9A97A', '#A8865A'])
    for x in range(-800, W + 800, 90):
        c.drawLine(x, -800, x, 1500, P('#B8986A', 'stroke', 10))
    c.drawRect(skia.Rect.MakeLTRB(-800, 1500, W + 800, H + 800), P('#7A5A40'))
    for x in range(-800, W + 800, 160):
        c.drawLine(x, 1500, x - 80, H + 800, P('#6A4A34', 'stroke', 4))
    c.drawLine(-800, 1500, W + 800, 1500, P(LINE, 'stroke', 6))
    for k in range(3):  # porte-manteau
        c.drawCircle(-80 + k * 90, 560, 14, P(LINE))
    shape(c, rrect(-150, 580, 150, 420, 40), '#3D6FA8', 6)
    shape(c, rrect(10, 580, 130, 340, 40), '#C2453A', 6)
    for k, col in enumerate(('#E8553E', '#F4F4F4', '#5A3A28')):
        shape(c, rrect(-160 + k * 110, 1470, 90, 36, 14), col, 4)
    if photo:
        shape(c, rrect(870, 560, 220, 270, 8), '#C9A06A', 7)
        c.drawRect(skia.Rect.MakeXYWH(890, 580, 180, 230), P('#FFE6A6'))
        clip = skia.Path(); clip.addRect(skia.Rect.MakeXYWH(890, 580, 180, 230))
        c.save(); c.clipPath(clip, doAntiAlias=True)
        PS.perso(c, 990, 1150, 600, 'papa_n', 'fier', mains=[(915, 700), (1050, 880)], t=0.6, ombre=False, bob=False)
        c.restore()
        c.drawRect(skia.Rect.MakeXYWH(890, 580, 180, 230), P(LINE, 'stroke', 5))
        c.drawLine(890, 600, 1070, 790, P('#2A2A2A', 'stroke', 14, a=160))  # ruban de deuil
    c.drawLine(540, -800, 540, 160, P(LINE, 'stroke', 5))
    shape(c, poly([(470, 160), (610, 160), (580, 100), (500, 100)]), '#E0A243', 6)
    halo(c, 540, 300, 600, '#FFD98A', 140)


def toc(c, gt, t0, x, y, n=3, coul='#FFFFFF'):
    """Onomatopées « TOC » qui claquent en rythme."""
    for k in range(n):
        tk = t0 + k * 0.32
        if gt < tk:
            continue
        u = clamp((gt - tk) / 0.18)
        text(c, 'TOC', x + (k - 1) * 230, y + (k % 2) * 70, 110, coul, LINE, 10, rot=(-8, 6, -4)[k % 3], scale=back_out(u))


def ville_crep(c, m, gt, u, cle):
    """Vue aérienne de la ville (2,5D) qui passe du couchant à la nuit."""
    ciel(c, u)
    c.save(); c.concat(m)
    K.calque_fixe(c, cle, O1.sol_ville, contour=0, borne=skia.Rect.MakeLTRB(-3000, -4000, 3000, 4000))
    c.restore()
    items = []
    for it in O1._ville_items():
        sx, sy, k = HM.projette(m, it[1], it[2])
        if k <= 0 or k > 3 or sx < -200 or sx > W + 200 or sy < -100 or sy > H + 400:
            continue
        items.append((sy, sx, k, it))
    items.sort(key=lambda e: e[0])
    for sy, sx, k, it in items:
        if it[0] == 'arbre':
            HM._arbre_vol(c, sx, sy, it[3] * k * 1.6)
        else:
            HM._maison_vol(c, sx, sy, it[3] * k * 1.25, it[4], K.teinte(it[5], 0.1), 0.0)
    nuit_voile(c, u * 0.75)
    if u < 0.5:
        chaud(c, int(80 * (1 - 2 * u)))


def skyline(c, u, y=1250, seed=2):
    """Silhouettes lointaines de toits et de cheminées (plan éloigné)."""
    rnd = random.Random(seed)
    x = -900
    coul = _mix('#B0708A', '#25305C', u)
    while x < 2000:
        w = rnd.uniform(160, 300); hh = rnd.uniform(250, 520)
        c.drawRect(skia.Rect.MakeLTRB(x, y - hh, x + w, y + 400), P(coul))
        c.drawPath(poly([(x - 10, y - hh), (x + w / 2, y - hh - rnd.uniform(60, 120)), (x + w + 10, y - hh)]), P(coul))
        if rnd.random() < 0.5:
            c.drawRect(skia.Rect.MakeXYWH(x + w * 0.7, y - hh - 90, 26, 70), P(coul))
        for k in range(3):
            if rnd.random() < 0.6:
                c.drawRect(skia.Rect.MakeXYWH(x + 30 + k * 60, y - hh + 60 + rnd.uniform(0, 150), 22, 30), P('#FFE7A0' if u < 0.6 else '#3A4A70', a=200))
        x += w + rnd.uniform(-20, 30)


def salle_manger(c, gt, sec=0.0):
    """Salle à manger d'une maison voisine : volets d'acier fermés, suspension, cadres, buffet, porte qui tremble."""
    vgrad(c, skia.Rect.MakeLTRB(-800, -800, W + 800, H + 800), ['#B88A6A', '#9A6E50'])
    for x in range(-800, W + 800, 120):
        c.drawLine(x, -800, x, 1450, P('#A87C5C', 'stroke', 14))
    shape(c, rrect(-300, 380, 520, 600, 8), '#6A7080', 7)  # fenêtre aux volets d'acier
    for y in range(400, 980, 30):
        c.drawLine(-300, y, 220, y, P('#555B6A', 'stroke', 5))
    DC.affiche_mur(c, 330, 520, 160, 200, '#3D6FA8', -3, 1)
    DC.horloge_murale(c, 560, 420, 70, gt)
    shape(c, rrect(-260, 1180, 560, 280, 10), '#6A4430', 7)  # buffet
    for k in range(2):
        shape(c, rrect(-230 + k * 270, 1220, 230, 200, 6), '#7A5238', 4)
    DC.plante(c, 220, 1180, 0.9)
    c.drawRect(skia.Rect.MakeLTRB(-800, 1450, W + 800, H + 800), P('#6E4A34'))
    c.drawLine(-800, 1450, W + 800, 1450, P(LINE, 'stroke', 6))
    porte(c, 900, 1450, w=360, h=900, verrou=1.0, sec=sec, gt=gt)
    c.drawLine(540, -800, 540, 560, P(LINE, 'stroke', 5))  # suspension
    shape(c, poly([(420, 640), (660, 640), (610, 560), (470, 560)]), '#C2453A', 6)
    halo(c, 540, 760, 520, '#FFD98A', 150)


def table_famille(c, gt):
    shape(c, rrect(-200, 1500, 1180, 90, 12), '#F4EEE0', 7)  # nappe
    c.drawRect(skia.Rect.MakeLTRB(-200, 1590, 980, 1980), P('#E8E0CC')); c.drawRect(skia.Rect.MakeLTRB(-200, 1590, 980, 1980), P(LINE, 'stroke', 7))
    for k in range(6):
        c.drawLine(-200 + k * 200, 1590, -180 + k * 200, 1980, P('#D8CEB6', 'stroke', 5))
    for x in (80, 420, 760):
        shape(c, oval(x, 1525, 90, 24), '#FFFFFF', 5); c.drawPath(oval(x, 1522, 50, 12), P('#E8B470'))
    for x in (230, 600):
        shape(c, rrect(x - 18, 1430, 36, 90, 8), '#CFE8F2', 4)
    shape(c, rrect(345, 1390, 26, 120, 6), '#F7EEDC', 4)
    halo(c, 358, 1370, 120, '#FFD27A', 200); c.drawPath(oval(358 + math.sin(gt * 8) * 2, 1372, 10, 22), P('#FFC94A'))


def rue_dans_porte(c, gt):
    """Ce qu'on voit par la porte ouverte : la rue de nuit, bleue."""
    ciel(c, 1.0)
    skyline(c, 1.0, y=1100, seed=6)
    c.drawRect(skia.Rect.MakeLTRB(-800, 1250, W + 800, H + 800), P('#2E3A60'))
    for lx in (120, 900):
        DC.lampadaire(c, lx, 1300, 620, True)


def porche(c, gt):
    """Le perron de la maison, la nuit : grande porte, fente à courrier, paillasson, plante, numéro."""
    ciel(c, 1.0)
    c.drawRect(skia.Rect.MakeLTRB(-800, -800, W + 800, 1700), P('#8C7A9A'))
    for y in range(-800, 1700, 70):
        c.drawLine(-800, y, W + 800, y, P('#7C6A8A', 'stroke', 4))
        for x in range(-800 + (y // 70 % 2) * 70, W + 800, 140):
            c.drawLine(x, y, x, y + 70, P('#7C6A8A', 'stroke', 4))
    shape(c, rrect(250, 560, 600, 1140, 10), '#4A3A4A', 9)  # chambranle
    shape(c, rrect(290, 600, 520, 1100, 6), '#8C5A3C', 7)
    for k in range(2):
        shape(c, rrect(340, 660 + k * 520, 420, 440, 10), '#7A4C32', 5)
    shape(c, rrect(420, 1120, 260, 46, 8), '#5A3A26', 5)  # fente à courrier (même place que dedans)
    c.drawRect(skia.Rect.MakeXYWH(430, 1124, 240, 38), P('#B8B8C0'))
    c.drawCircle(360, 1160, 22, P('#E0C060')); c.drawCircle(360, 1160, 22, P(LINE, 'stroke', 5))
    shape(c, rrect(890, 700, 120, 80, 10), '#C9A23A', 5); text(c, '12', 950, 760, 54, '#3A2A20')
    shape(c, rrect(160, 1700, 780, 70, 8), '#6E5A50', 6)  # marche
    shape(c, rrect(350, 1690, 400, 30, 6), '#B8875A', 4)  # paillasson
    c.drawRect(skia.Rect.MakeLTRB(-800, 1770, W + 800, H + 800), P('#3A4062'))
    DC.pot(c, 140, 1700, 1.2, '#3FA06B')
    shape(c, rrect(980, 520, 60, 90, 10), '#2E3550', 5)  # applique éteinte
    nuit_voile(c, 0.45)
    halo(c, 120, 200, 900, LUNE, 70)


def contre_jour(c, fn, dx=-9, dy=-7, coul=LUNE, a=200, flou=5, dessine=True):
    """Liseré de lumière de lune sur le contour d'un personnage : silhouette claire floutée, décalée, derrière lui."""
    p = skia.Paint()
    p.setColorFilter(skia.ColorFilters.Blend(K.col(coul, a), skia.BlendMode.kSrcIn))
    p.setImageFilter(skia.ImageFilters.Blur(flou, flou))
    c.saveLayer(None, p)
    c.translate(dx, dy)
    fn(c)
    c.restore()
    if dessine:
        fn(c)


def brume(c, gt, y=1500, a=70, n=4):
    """Bandes de brume bleutée qui dérivent lentement au ras du sol."""
    for k in range(n):
        x = (gt * (30 + k * 12) + k * 400) % 2200 - 900
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial((x + 500, y + k * 60), 600, [K.col('#B8C8F0', a), K.col('#B8C8F0', 0)]))
        c.save(); c.translate(x + 500, y + k * 60); c.scale(1, 0.22); c.translate(-(x + 500), -(y + k * 60))
        c.drawCircle(x + 500, y + k * 60, 600, p)
        c.restore()


def ombre_mur(c, fn, dx=85, dy=18, a=120, flou=3):
    """Ombre portée du personnage sur le mur / la porte derrière lui (lune en haut à gauche)."""
    p = skia.Paint()
    p.setColorFilter(skia.ColorFilters.Blend(K.col('#0E1330', a), skia.BlendMode.kSrcIn))
    p.setImageFilter(skia.ImageFilters.Blur(flou, flou))
    c.saveLayer(None, p); c.translate(dx, dy); fn(c); c.restore()


def ombre_sol2(c, fn, x, fy, sk=-0.9, sy=-0.22, a=110, flou=4):
    """Ombre portée couchée au sol, étirée dans le sens opposé à la lumière."""
    p = skia.Paint()
    p.setColorFilter(skia.ColorFilters.Blend(K.col('#120C20', a), skia.BlendMode.kSrcIn))
    p.setImageFilter(skia.ImageFilters.Blur(flou, flou))
    c.saveLayer(None, p)
    c.translate(x, fy); c.concat(skia.Matrix.MakeAll(1, sk, 0, 0, sy, 0, 0, 0, 1)); c.translate(-x, -fy)
    fn(c)
    c.restore()


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    """Ouverture choc : Tom seul la nuit, frappe à la porte en sanglotant (contre-jour de lune, brume)…
    puis coupe franche sur la rue : un vélo oublié s'efface dans la nuit."""
    if lt < 2.05:
        cx, cy, z, r = DC.camera(lt, 2.05, [(0, 0, 120, 1.0, 0), (1, -30, 0, 1.2, 0)], gt, 0.5)
        sang = math.sin(gt * 18) * 4

        f = lambda cc: PS.perso(cc, 200, 1760 + sang, 600, 'tom', 'triste', mains=[(150, 1600), (lerp(300, 330, abs(math.sin(gt * 9))), 1320)], t=gt, look=0.8, ombre=False)
        plan(c, [(0.8, lambda c: porche(c, gt), dict(contour=2)),
                 (1.0, lambda c: (ombre_mur(c, f), contre_jour(c, f, dessine=False)), None),
                 (1.0, lambda c: (f(c), nuit_voile(c, 0.2)), dict(contour=5, anim=True))], cx, cy, z, r)
        brume(c, gt, 1750, 60)
        if (gt * 3) % 1 < 0.22:
            text(c, 'TOC', 560, 1000, 90, '#CFE0FF', LINE, 9, rot=8)
    else:
        l2 = lt - 2.05
        cx, cy, z, r = DC.camera(l2, 1.7, [(0, 0, 0, 1.05, 0), (1, 40, 30, 1.2, 0)], gt, 0.3)
        disp = clamp((l2 - 0.7) / 0.5)
        plan(c, [(0.05, lambda c: ciel(c, 1.0), None),
                 (0.25, lambda c: skyline(c, 1.0, y=1200), dict(contour=0)),
                 (0.5, lambda c: (rue(c, gt, 1.0, 1.0, seed=8, y=1500), nuit_voile(c, 0.6)), dict(contour=2)),
                 (1.0, lambda c: (c.drawRect(skia.Rect.MakeLTRB(-3000, 1700, 4000, 3000), P('#6A5E52')), nuit_voile(c, 0.6)), dict(contour=0)),
                 (1.0, lambda c: (DC.velo(c, 600, 1800, 1.1, '#E8553E') if disp < 1 else None, nuit_voile(c, 0.3)), dict(contour=3, anim=True, voile=('#CFE0FF', disp) if disp > 0 else None))],
             cx, cy, z, r)
        brume(c, gt, 1700, 60)
        if 0 < disp < 1:
            halo(c, 540 + (600 - 540 - cx) * z, 1700, 320 * (1 - disp), '#CFE0FF', int(220 * (1 - disp)))
    titre(c, 'CE QUI RESTE DEHORS', 300, 100)
    titre(c, 'LA NUIT LE GARDE', 420, 120, JAUNE)


def s_sirene(c, lt, gt):
    """Contre-plongée sur la tour de la sirène qui hurle ; les passants se figent et lèvent la tête."""
    cx, cy, z, r = DC.camera(lt, 2.46, [(0, 0, -200, 1.15, -4), (1, 0, 60, 1.0, 3)], gt, 0.9)
    plan(c, [(0.05, lambda c: ciel(c, 0.15), None),
             (0.5, lambda c: rue(c, gt, 0.2, 0.0, seed=11, y=1500), dict(contour=2, voile=('#E8807A', 0.25))),
             (0.8, lambda c: sirene(c, 540, 1300, gt, True, 1.3), None),
             (1.0, lambda c: [ombre_sol2(c, lambda cc, x=x, q=q, k=k, lk=lk, pd=pd: PS.perso(cc, x, 1900 + k * 30, 640, q, 'choc', t=gt + k, look=lk, poids=pd, ombre=False), x, 1900 + k * 30, sk=0.9)
                              for k, (x, q, lk, pd) in enumerate(((80, 'client', 0.5, 1), (540, 'mamie2', -0.3, -1), (960, 'voisin', -0.6, 1)))], None),
             (1.0, lambda c: [PS.perso(c, x, 1900 + k * 30, 640, q, 'choc', t=gt + k, look=lk, poids=pd) for k, (x, q, lk, pd) in enumerate(((80, 'client', 0.5, 1), (540, 'mamie2', -0.3, -1), (960, 'voisin', -0.6, 1)))], KW_PERSO)],
         cx, cy, z, r)
    chaud(c, 70)
    ts = wt('SIRÈNE', 5)
    if gt > ts - 0.1:
        etiquette(c, 'LA SIRÈNE', SAFE_CX, 300, 80, ROUGE, LINE, (gt - ts + 0.1) / 0.25, rot=-3)


def s_verrous(c, lt, gt):
    """Insert : les trois verrous d'acier claquent l'un après l'autre ; compte à rebours."""
    cx, cy, z, r = DC.camera(lt, 2.34, [(0, 60, 0, 1.5, 0), (1, 60, -40, 1.6, 0)], gt, 0.3)
    tv = wt('VERROUILLENT', 7.9)
    v = clamp((gt - tv + 0.2) / 0.7)
    plan(c, [(1.0, lambda c: (entree(c, gt, 1.0, photo=False), porte(c, 540, 1500, verrou=v, gt=gt)), dict(contour=0, anim=True))], cx, cy, z, r)
    sec = max(0, int(10 - lt * 4.5))
    O1.horloge_txt(c, f'0:{sec:02d}', 300, 120, ROUGE if sec < 4 else '#FFFFFF')


def s_frapper(c, lt, gt):
    """Plan large de la rue en pleine nuit, volets fermés ; les portes tremblent, des « TOC » partout."""
    cx, cy, z, r = DC.camera(lt, 1.92, [(0, -160, 0, 1.05, 0), (1, 120, -40, 1.12, 0)], gt, 0.4)
    plan(c, [(0.05, lambda c: ciel(c, 1.0), None),
             (0.6, lambda c: (rue(c, gt, 1.0, 1.0, seed=5, y=1550), nuit_voile(c, 0.55)), dict(contour=2))], cx, cy, z, r)
    brume(c, gt, 1600, 70)
    tf = wt('FRAPPER', 9.7)
    if gt > tf - 0.3:
        for k, (x, y) in enumerate(((240, 1150), (760, 900), (470, 1450))):
            tk = tf - 0.3 + k * 0.28
            if gt > tk:
                text(c, 'TOC', x, y, 90, '#CFE0FF', LINE, 9, rot=(-8, 6, -4)[k], scale=back_out(clamp((gt - tk) / 0.18)))


def s_disparus(c, lt, gt):
    """Chez les voisins : la famille figée autour de la table, la porte tremble sous les coups ; personne ne se lève."""
    cx, cy, z, r = DC.camera(lt, 2.64, [(0, -60, 0, 1.0, 0), (1, 40, -60, 1.12, 0)], gt, 0.3)
    k = (gt * 2.2) % 1 < 0.25

    def famille(c):
        PS.perso(c, 90, 1840, 900, 'mamie2', 'triste', t=gt, look=0.7)
        PS.perso(c, 420, 1860, 1000, 'voisin', 'choc', t=gt, look=0.8, blink=False)
        PS.perso(c, 720, 1880, 640, 'enfant', 'peur', t=gt, look=0.9, blink=False)
    plan(c, [(0.8, lambda c: salle_manger(c, gt, 1.0 if k else 0.0), dict(contour=2, anim=True)),
             (1.0, famille, KW_PERSO),
             (1.05, lambda c: table_famille(c, gt), dict(contour=2, ombre=(14, 20, 10, 100), anim=True))], cx, cy, z, r)
    nuit_voile(c, 0.2)
    if k:
        text(c, 'TOC', 860, 640, 100, '#FFFFFF', LINE, 9, rot=6)
    ts = wt('SUPPLIENT', 11.6)
    if gt > ts - 0.1:
        titre(c, 'OUVREZ-NOUS…', 300, 100, '#CFE0FF', ts, gt)


def s_regle(c, lt, gt):
    """La règle en image : quelqu'un ouvre la porte sur la nuit — l'ombre du dehors entre, celui qui a ouvert est aspiré dehors."""
    cx, cy, z, r = DC.camera(lt, 4.76, [(0, 0, 0, 1.0, 0), (1, 0, -40, 1.12, 0)], gt, 0.3)
    op = ease(clamp(lt / 0.7))
    u = ease((gt - wt('RENTRER', 15.3)) / 1.5)

    def fond(c):
        vgrad(c, skia.Rect.MakeLTRB(-800, -800, W + 800, H + 800), ['#3A3048', '#2A2238'])
        clip = skia.Path(); clip.addRect(skia.Rect.MakeLTRB(300, 480, 780, 1500))
        c.save(); c.clipPath(clip, doAntiAlias=True); rue_dans_porte(c, gt); c.restore()
        halo(c, 540, 1300, 520, LUNE, int(110 * op))
        c.drawRect(skia.Rect.MakeLTRB(-800, 1500, W + 800, H + 800), P('#4A3A34'))
        shape(c, poly([(300, 1500), (780, 1500), (1000, 2100), (80, 2100)]), None, 0)
        p = skia.Paint(AntiAlias=True); p.setShader(skia.GradientShader.MakeLinear([(0, 1500), (0, 2100)], [K.col(LUNE, int(120 * op)), K.col(LUNE, 0)]))
        c.drawPath(poly([(300, 1500), (780, 1500), (1100, 2200), (-20, 2200)]), p)  # lumière de lune sur le sol
        c.drawRect(skia.Rect.MakeLTRB(270, 450, 810, 1500), P(LINE, 'stroke', 14))
        c.save(); c.translate(780, 0); c.scale(lerp(1, 0.12, op), 1); c.translate(-780, 0)
        shape(c, rrect(300, 480, 480, 1020, 6), '#8C5A3C', 7)
        c.restore()

    def gens(c):
        # le disparu : silhouette qui entre
        sx, sh = lerp(540, 380, u), lerp(520, 980, u)
        O1.silhouette(c, lambda cc: PS.perso(cc, sx, lerp(1480, 1960, u), sh, 'voisin', 'fier', t=gt, ombre=False, bob=False), a=int(lerp(150, 230, u)), flou=lerp(3, 0.5, u))
        # celui qui a ouvert : aspiré dehors (de dos), devient silhouette
        px, ph = lerp(700, 560, u), lerp(1000, 500, u)
        if u < 0.6:
            PS.perso(c, px, lerp(1960, 1480, u), ph, 'client', 'choc', t=gt, back=True, ombre=False)
        else:
            O1.silhouette(c, lambda cc: PS.perso(cc, px, lerp(1960, 1480, u), ph, 'client', 'choc', t=gt, back=True, ombre=False, bob=False), a=200, flou=2)
    plan(c, [(0.8, fond, dict(contour=0, anim=True)), (1.0, gens, dict(contour=3, anim=True))], cx, cy, z, r)
    if u > 0.2:
        titre(c, 'UN QUI ENTRE', 280, 100, '#CFE0FF')
    if u > 0.6:
        titre(c, 'UN QUI SORT', 390, 100, ROUGE)


def s_papa(c, lt, gt):
    """Flashback sépia : papa arrive en courant au crépuscule… la porte se referme devant lui. Travelling avant."""
    cx, cy, z, r = DC.camera(lt, 1.92, [(0, 0, 60, 1.0, 0), (1, 40, -30, 1.15, 0)], gt, 0.5)
    f = ease(clamp(lt / 1.2))

    def decor(c):
        ciel(c, 0.6)
        skyline(c, 0.6, y=1150, seed=9)
        maison(c, -60, 1650, 1200, 1300, '#E8C8A0', '#8C4A3C', 1.0, 0.6, porte=False)
        shape(c, rrect(130, 1060, 420, 590, 8), '#4A3A4A', 8)
        c.drawRect(skia.Rect.MakeLTRB(150, 1080, 530, 1650), P('#FFD98A'))  # lumière de l'intérieur
        c.save(); c.translate(150, 0); c.scale(lerp(0.15, 1.0, f), 1); c.translate(-150, 0)
        shape(c, rrect(150, 1080, 380, 570, 6), '#7A4C3A', 6)
        c.restore()
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1650, 4000, 3000), P('#6A5E52'))
        nuit_voile(c, 0.35)

    def papa(c):
        PS.perso(c, 800, 2050, 1000, 'papa_n', 'peur', mains=[(570, 1480), (980, 1700)], t=gt * 2, look=-0.8, blink=False)
    souvenir(c, lambda c: plan(c, [(0.7, decor, dict(contour=2, anim=True)), (1.0, papa, KW_PERSO)], cx, cy, z, r))
    etiquette(c, 'IL Y A 3 ANS', SAFE_CX, 300, 70, '#FFFFFF', LINE, clamp(lt / 0.3), rot=-3)


def s_promesse(c, lt, gt):
    """Très gros plan en champ-contrechamp serré : maman, à genoux, tient son fils par les épaules. « JAMAIS. »"""
    cx, cy, z, r = DC.camera(lt, 4.52, [(0, -60, 0, 1.0, 0), (0.6, 40, -20, 1.1, 0), (1, 100, -40, 1.22, 1.5)], gt, 0.5)
    tj = wt('JAMAIS', 23.5)

    def gens(c):
        PS.perso(c, 830, 2750, 1850, 'maman_n', 'decide' if gt > tj - 0.2 else 'triste', mains=[(500, 1720), (560, 1900)], t=gt, look=-0.8, ombre=False, bob=False)
        PS.perso(c, 300, 2550, 1500, 'nathan', 'triste', t=gt, look=0.7, ombre=False, bob=False)
    plan(c, [(0.6, lambda c: O1.chambre(c, gt, False, True), dict(contour=2, flou=6)), (1.0, gens, KW_PERSO)], cx, cy, z, r)
    nuit_voile(c, 0.2)
    halo(c, 900, 300, 600, '#FFD98A', 60)
    if gt > tj - 0.1:
        titre(c, 'JAMAIS.', 330, 160, ROUGE, tj, gt)


def hopital(c, gt):
    vgrad(c, skia.Rect.MakeLTRB(-800, -800, W + 800, H + 800), ['#DDEDEB', '#BFD8D4'])
    shape(c, rrect(-200, 380, 760, 700, 10), '#E8807A', 8)
    c.save(); clip = skia.Path(); clip.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-200, 380, 760, 700), 10, 10)); c.clipPath(clip, doAntiAlias=True)
    ciel(c, 0.2)
    O1.rue(c, gt, seed=40, y=1200)
    c.restore()
    c.drawLine(180, 380, 180, 1080, P(LINE, 'stroke', 8)); c.drawLine(-200, 730, 560, 730, P(LINE, 'stroke', 8))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-200, 380, 760, 700), 10, 10), P(LINE, 'stroke', 8))
    shape(c, rrect(700, 400, 300, 120, 12), '#FFFFFF', 6)
    text(c, '+', 760, 490, 90, '#C2453A'); text(c, 'URGENCES', 900, 480, 36, '#2E3550')
    c.drawRect(skia.Rect.MakeLTRB(-800, 1500, W + 800, H + 800), P('#9AB0AC'))
    DC.plante(c, 1100, 1500, 1.2)


def s_hopital(c, lt, gt):
    """Travelling latéral : maman en blouse à l'hôpital, regarde le soleil tomber par la fenêtre, téléphone en main."""
    cx, cy, z, r = DC.camera(lt, 2.28, [(0, -120, 0, 1.05, 0), (1, 80, -20, 1.12, 0)], gt, 0.4)
    plan(c, [(0.7, lambda c: hopital(c, gt), dict(contour=2)),
             (1.0, lambda c: PS.perso(c, 620, 1950, 1050, 'maman_n', 'triste', mains=[(560, 1360), (700, 1300)], t=gt, look=-0.8), KW_PERSO),
             (1.0, lambda c: shape(c, rrect(670, 1230, 60, 100, 10), '#2E3550', 4), dict(contour=0))], cx, cy, z, r)
    etiquette(c, 'DE GARDE', SAFE_CX, 300, 80, '#7FC8C0', LINE, clamp((gt - wt('GARDE', 25.5) + 0.1) / 0.25), rot=-3)


def s_chat(c, lt, gt):
    """Plongée depuis la fenêtre : Tom, accroupi dans la rue, tend la main vers le chat ; la sirène hurle, le ciel s'assombrit."""
    cx, cy, z, r = DC.camera(lt, 2.54, [(0, 0, -60, 1.0, 0), (1, 60, 40, 1.18, 0)], gt, 0.6)
    plan(c, [(0.05, lambda c: ciel(c, 0.4 + 0.2 * lt / 2.5), None),
             (0.6, lambda c: (rue(c, gt, 0.6, 0.3, seed=21, y=1300), nuit_voile(c, 0.2)), dict(contour=2)),
             (1.0, lambda c: (c.drawRect(skia.Rect.MakeLTRB(-3000, 1500, 4000, 3000), P('#7A6E62')), DC.chat(c, 760, 1720, 0.9, gt, '#E0A243'),
                              PS.perso(c, 460, 1760, 520, 'tom', 'fier', mains=[(400, 1600), (lerp(560, 620, 0.5 + 0.5 * math.sin(gt * 2)), 1580)], t=gt, look=0.9, poids=1)), KW_PERSO)],
         cx, cy, z, r)
    nuit_voile(c, 0.2)
    sirene(c, 960, 700, gt, True, 0.45)
    etiquette(c, 'TOM, 7 ANS', SAFE_CX, 300, 70, JAUNE, LINE, clamp((gt - wt('TOM', 27.9) + 0.1) / 0.25), rot=-3)


def s_verrouillee(c, lt, gt):
    """Contrechamp : Tom se retourne — la porte claque devant lui, la lumière de la maison disparaît, la nuit tombe."""
    cx, cy, z, r = DC.camera(lt, 1.52, [(0, 0, -40, 1.05, 0), (1, 0, -80, 1.2, 0)], gt, 0.6)
    f = ease(clamp(lt / 0.3))

    def decor(c):
        porche(c, gt)
        lum = 1 - f
        if lum > 0:
            c.drawRect(skia.Rect.MakeLTRB(290, 600, 810, 1700), P('#FFD98A', a=int(255 * lum)))
            halo(c, 550, 1500, 700, '#FFD98A', int(160 * lum))
        c.save(); c.translate(290, 0); c.scale(lerp(0.1, 1.0, f), 1); c.translate(-290, 0)
        shape(c, rrect(290, 600, 520, 1100, 6), '#8C5A3C', 7)
        for k in range(2):
            shape(c, rrect(340, 660 + k * 520, 420, 440, 10), '#7A4C32', 5)
        c.restore()
        nuit_voile(c, 0.3 * f)
    plan(c, [(0.8, decor, dict(contour=2, anim=True)),
             (1.0, lambda c: (ombre_mur(c, lambda cc: PS.perso(cc, 560, 2000, 760, 'tom', 'choc', t=gt, look=0.0, blink=False, ombre=False), a=int(120 * f)),
                              contre_jour(c, lambda cc: PS.perso(cc, 560, 2000, 760, 'tom', 'choc', t=gt, look=0.0, blink=False), a=int(200 * f), dessine=False)), None),
             (1.0, lambda c: (PS.perso(c, 560, 2000, 760, 'tom', 'choc', t=gt, look=0.0, blink=False), nuit_voile(c, 0.2 + 0.2 * f)), dict(contour=5, anim=True))], cx, cy, z, r)
    brume(c, gt, 1800, int(60 * f))
    if lt > 0.25:
        text(c, 'CLAC', 820, 900, 120, '#FFFFFF', LINE, 10, rot=-6, scale=back_out(clamp((lt - 0.25) / 0.15)))


def s_toc(c, lt, gt):
    """Intérieur, plan fixe sur la porte : elle tremble sous les coups. TOC TOC TOC."""
    cx, cy, z, r = DC.camera(lt, 1.1, [(0, 0, 0, 1.1, 0), (1, 0, 0, 1.2, 0)], gt, 0.6)
    k = (gt * 3) % 1 < 0.2
    plan(c, [(1.0, lambda c: (entree(c, gt), porte(c, 540, 1500, verrou=1.0, sec=1.0 if k else 0.0, gt=gt)), dict(contour=0, anim=True))], cx, cy, z, r)
    nuit_voile(c, 0.15)
    toc(c, gt, wt('FRAPPÉ', 31) - 0.1, 540, 700)


def s_peur(c, lt, gt):
    """Dehors, la nuit, contre-plongée : Tom, minuscule devant la grande porte, frappe en pleurant. Lente poussée."""
    cx, cy, z, r = DC.camera(lt, 1.5, [(0, 0, 80, 1.0, 0), (1, -40, -20, 1.18, 0)], gt, 0.5)
    kk = (gt * 3) % 1

    sang = math.sin(gt * 18) * 4  # sanglots
    f = lambda cc: PS.perso(cc, 200, 1760 + sang, 600, 'tom', 'triste', mains=[(150, 1600), (lerp(300, 330, abs(math.sin(gt * 9))), 1320)], t=gt, look=0.8, ombre=False)
    plan(c, [(0.8, lambda c: porche(c, gt), dict(contour=2)),
             (1.0, lambda c: (ombre_mur(c, f), contre_jour(c, f, dessine=False)), None),
             (1.0, lambda c: (f(c), nuit_voile(c, 0.2)), dict(contour=5, anim=True))], cx, cy, z, r)
    brume(c, gt, 1750, 60)
    if kk < 0.22:
        text(c, 'TOC', 560, 1000, 90, '#CFE0FF', LINE, 9, rot=8)


def s_promis(c, lt, gt):
    """Plan penché : le grand frère dos à la porte, glisse jusqu'au sol, les mains sur les oreilles."""
    cx, cy, z, r = DC.camera(lt, 1.82, [(0, 0, 0, 1.05, -7), (1, 0, -40, 1.2, -3)], gt, 0.6)
    y = lerp(1950, 2150, ease(lt / 1.2))
    plan(c, [(0.8, lambda c: (entree(c, gt), porte(c, 540, 1500, verrou=1.0, sec=1.0 if (gt * 3) % 1 < 0.2 else 0.0, gt=gt)), dict(contour=0, flou=3, anim=True)),
             (1.0, lambda c: PS.perso(c, 540, y, 1100, 'nathan', 'triste', mains=[(400, y - 900), (680, y - 900)], t=gt, look=0.0, ombre=False, bob=False), KW_PERSO)],
         cx, cy, z, r)
    nuit_voile(c, 0.2)


def s_fente(c, lt, gt):
    """Insert : la fente à courrier se soulève lentement… quelque chose glisse et tombe."""
    cx, cy, z, r = DC.camera(lt, 3.16, [(0, 0, 0, 2.2, 0), (1, 0, 0, 2.6, 0)], gt, 0.3)
    tg = wt('GLISSÉ', 37.2)
    f = clamp((gt - (tg - 1.2)) / 0.6)
    d = clamp((gt - tg) / 0.5)

    def scene(c):
        entree(c, gt, photo=False)
        porte(c, 540, 1500, verrou=1.0, fente=f, gt=gt)
        if f > 0:
            p = skia.Paint(AntiAlias=True)
            p.setShader(skia.GradientShader.MakeLinear([(540, 950), (540, 1700)], [K.col(LUNE, int(150 * f)), K.col(LUNE, 0)]))
            c.drawPath(poly([(420, 962), (660, 962), (900, 1750), (180, 1750)]), p)
        if d > 0:
            yy = lerp(-560, -380, d * d) + 1500
            shape(c, oval(540, yy, 34, 34), '#E0C060', 5); c.drawCircle(540, yy, 22, P('#F4F1E8'))
            c.drawLine(540, yy - 34, 540, yy - 70, P('#5A3A26', 'stroke', 12))
    plan(c, [(1.0, scene, dict(contour=0, anim=True))], cx, cy + 150, z, r)
    nuit_voile(c, 0.15)


def s_montre(c, lt, gt):
    """Très gros plan sur la montre de papa tombée au sol : la mise au point se fait, reflet de lune, poussée lente."""
    cx, cy, z, r = DC.camera(lt, 1.12, [(0, 0, 0, 1.0, -4), (1, 0, -20, 1.15, 0)], gt, 0.2)
    f = ease(lt / 0.6)

    def montre(c):
        c.drawRect(skia.Rect.MakeLTRB(-400, -400, W + 400, H + 400), P('#7A5A40'))
        for x in range(-400, W + 400, 200):
            c.drawLine(x, -400, x - 100, H + 400, P('#6A4A34', 'stroke', 6))
        c.drawLine(140, 1200, 940, 1200, P('#5A3A26', 'stroke', 120))
        shape(c, oval(540, 1200, 240, 240), '#E0C060', 12)
        shape(c, oval(540, 1200, 190, 190), '#F4F1E8', 8)
        for k in range(12):
            a = k * math.pi / 6
            c.drawLine(540 + math.cos(a) * 150, 1200 + math.sin(a) * 150, 540 + math.cos(a) * 175, 1200 + math.sin(a) * 175, P(LINE, 'stroke', 8))
        c.drawLine(540, 1200, 540, 1080, P(LINE, 'stroke', 12)); c.drawLine(540, 1200, 620, 1240, P(LINE, 'stroke', 12))
        text(c, 'P.', 540, 1300, 40, '#8C5A3C')
    plan(c, [(1.0, montre, dict(contour=0, flou=lerp(8, 0, f), anim=True))], cx, cy, z, r)
    nuit_voile(c, 0.15)
    halo(c, 470, 1080, 180, '#FFFFFF', int(170 * f))
    titre(c, 'LA MONTRE DE PAPA', 300, 100, JAUNE)


def s_choix(c, lt, gt):
    """Fin : la porte, la main du frère sur le verrou ; deux boutons. Les coups continuent."""
    cx, cy, z, r = DC.camera(lt, 5.0, [(0, 0, 0, 1.0, 0), (1, 0, -40, 1.1, 0)], gt, 0.3)
    k = (gt * 2.5) % 1 < 0.18
    plan(c, [(1.0, lambda c: (entree(c, gt), porte(c, 540, 1500, verrou=1.0, sec=1.0 if k else 0.0, gt=gt)), dict(contour=0, anim=True))], cx, cy, z, r)
    sh = skia.Paint(); sh.setColor(skia.Color(10, 14, 40, 120)); c.drawRect(skia.Rect.MakeWH(W, H), sh)
    pulse = lambda ph: 1 + 0.03 * math.sin(gt * 6 + ph)
    for (t0, y, colr, txt, ph, sz) in ((wt("J'OUVRE", 39.5) - 0.1, 620, VERT, "J'OUVRE", 0, 110), (wt('TIENS', 41.5) - 0.1, 900, ROUGE, 'JE TIENS MA PROMESSE', 2, 70)):
        if gt > t0:
            sc = back_out((gt - t0) / 0.22) * pulse(ph)
            c.save(); c.translate(SAFE_CX, y); c.scale(sc, sc)
            shape(c, rrect(-380, -115, 760, 210, 56), colr, 10)
            text(c, txt, 0, 36 if sz > 100 else 25, sz, '#FFFFFF', LINE, 12)
            c.restore()
    tr = wt('RÉPONDS', 42.6)
    if gt > tr - 0.1:
        text(c, 'RÉPONDS EN COMMENTAIRE', SAFE_CX, 1100, 60, JAUNE, LINE, 10, scale=back_out((gt - tr + 0.1) / 0.25))


def _c(word, after=0, nth=1, d=0.05):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'left', False),
    (_c('AU', 3.8), s_sirene, 'left', True),
    (_c('10', 6.2), s_verrous, 'left', True),
    (_c('ET', 8.6), s_frapper, 'left', True),
    (_c('CE', 10.5), s_disparus, 'left', True),
    (_c('MAIS', 13.1), s_regle, 'left', True),
    (_c('MON', 17.9), s_papa, 'left', True),
    (_c('DEPUIS', 19.8), s_promesse, 'left', True),
    (_c('HIER', 24.3), s_hopital, 'left', True),
    (_c('À', 26.6), s_chat, 'left', True),
    (_c('ET', 29.2), s_verrouillee, 'left', True),
    (_c('IL', 30.8), s_toc, 'left', True),
    (_c('OUVRE', 31.9), s_peur, 'left', True),
    (_c("J'AVAIS", 33.4), s_promis, 'left', True),
    (_c('ET', 35.2), s_fente, 'left', True),
    (_c('LA', 38.4), s_montre, 'left', True),
    (_c("J'OUVRE", 39.5), s_choix, 'left', True),
]


class Final(HZ.Final):
    pass


def build():
    ep = Final(HERE, V, PLAN, END, name='nuit_p1', cap_y=1280,
               key_y={'NUIT', 'SIRÈNE', 'DISPARUS', 'PLACE', 'TOM', 'CHAT', 'MONTRE', 'PÈRE'},
               key_r={'FRAPPER', 'JAMAIS', 'PEUR', 'VERROUILLENT', 'VERROUILLÉES', 'PROMIS'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.05), (cu[16], END + 1)]
    return ep


def events(ep):
    """Bruitages volontairement bas (une musique sera ajoutée sur TikTok) + ambiance de nuit très discrète."""
    L = S.sfx_lib(); cu = ep.cuts
    ev = [(0.0, L['thud'](), 0.3), (0.33, L['thud'](), 0.3), (0.66, L['thud'](), 0.3), (2.05, L['wind'](2), 0.15), (2.9, 'sparkle', 0.2),
          (cu[1], 'hum', 0.25), (wt('VERROUILLENT', 7.9) - 0.1, 'impact', 0.25),
          (wt('VERROUILLENT', 7.9) + 0.15, 'impact', 0.2), (wt('VERROUILLENT', 7.9) + 0.4, 'impact', 0.2),
          (wt('FRAPPER', 9.7) - 0.2, L['thud'](), 0.25), (cu[5], L['wind'](3), 0.12),
          (cu[6], 'ting', 0.15), (wt('JAMAIS', 23.5), 'impact', 0.3), (cu[9], 'hum', 0.2), (cu[10] + 0.3, 'impact', 0.3),
          (wt('FRAPPÉ', 31) - 0.1, L['thud'](), 0.3), (wt('FRAPPÉ', 31) + 0.22, L['thud'](), 0.3), (wt('FRAPPÉ', 31) + 0.54, L['thud'](), 0.3),
          (wt('GLISSÉ', 37.2), 'scrub', 0.2), (wt('GLISSÉ', 37.2) + 0.5, 'ting', 0.25), (cu[15], 'impact', 0.25),
          (wt("J'OUVRE", 39.5) - 0.1, 'pop', 0.3), (wt('TIENS', 41.5) - 0.1, 'pop', 0.3), (wt('RÉPONDS', 42.6), 'ting', 0.25)]
    t = cu[3]  # ambiance : vent de nuit très bas + coups lointains dans la ville
    while t < END - 2:
        ev.append((t, L['wind'](3), 0.06)); t += 2.8
    for t in (9.9, 12.4, 15.2, 20.6, 33.8, 36.4):
        ev.append((t, L['thud'](), 0.07))
    for k, t in enumerate((39.7, 40.5, 41.2, 41.8, 42.3, 42.75, 43.15)):  # cœur qui accélère jusqu'au choix
        ev.append((t, 'heartbeat', 0.12 + 0.02 * k))
    return ev


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        n = len(PLAN)
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < n else END - 0.8 for i in range(n)]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        os.makedirs(os.path.join(HERE, 'apercu'), exist_ok=True)
        ep.apercu(ts)
        from PIL import Image
        cols, rows = 6, (len(ts) + 5) // 6
        s = Image.new('RGB', (cols * 220, rows * 391), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((220, 391)), ((i % cols) * 220, (i // cols) * 391))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
