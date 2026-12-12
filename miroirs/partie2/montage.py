"""LES MIROIRS — Partie 2 (fin) : il dit tout.
python3 montage.py apercu [t...] | rendu
"""
import importlib.util, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
_argv = sys.argv
sys.argv = sys.argv[:1]
_spec = importlib.util.spec_from_file_location('mir1', os.path.join(SERIE, 'partie1', 'montage.py'))
P1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P1)
sys.argv = _argv
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, back_out, LINE, ST
import persos as PS
import couches as K
from couches import calque, tour, halo, rayons, nino_corde, rose_fenetre, tour_quad

plan, ciel, eteindre, titre, etiquette = P1.plan, P1.ciel, P1.eteindre, P1.titre, P1.etiquette
ville_loin, ville_mil, miroirs_toit, bureau = P1.ville_loin, P1.ville_mil, P1.miroirs_toit, P1.bureau
KW_LOIN, KW_MIL, KW_PROCHE, KW_PERSO, KW_AVANT = P1.KW_LOIN, P1.KW_MIL, P1.KW_PROCHE, P1.KW_PERSO, P1.KW_AVANT
JAUNE, ROUGE, SAFE_CX, PROCHE, MILIEU = P1.JAUNE, P1.ROUGE, P1.SAFE_CX, P1.PROCHE, P1.MILIEU
NUIT = ['#141B3A', '#3A3F78']


def _fix(words):
    for w in words:
        if w['t'] == 'COULEUR':
            w['t'] = 'COULEURS'


V = S.Voix(HERE, fix={'GRIMPER': 'GRIMPÉ'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 3.0, 2)


def faisceau(c, x0, y0, x1, y1, w0, w1, a=170, coul='#FFF3C4'):
    p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
    p.setShader(skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [K.col(coul, a), K.col(coul, int(a * 0.6))]))
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy) or 1
    nx, ny = -dy / n, dx / n
    c.drawPath(poly([(x0 + nx * w0, y0 + ny * w0), (x0 - nx * w0, y0 - ny * w0), (x1 - nx * w1, y1 - ny * w1), (x1 + nx * w1, y1 + ny * w1)]), p)


def miroir(c, x, y, s, ang, eclat=0.0):
    c.save(); c.translate(x, y); c.rotate(ang)
    shape(c, rrect(-55 * s, -80 * s, 110 * s, 80 * s, 6 * s), '#BFE6F7', 4)
    c.drawPath(poly([(-40 * s, -10 * s), (-10 * s, -70 * s), (10 * s, -70 * s), (-20 * s, -10 * s)]), P('#FFFFFF', a=190))
    if eclat:
        halo(c, 0, -40 * s, 160 * s, '#FFFFFF', int(200 * eclat))
    c.restore()
    c.drawLine(x, y, x, y + 34 * s, P(LINE, 'stroke', 5))


# ------------------------------------------------------------------ plans
def s_rappel(c, lt, gt):
    """Rappel : les miroirs des toits envoient le soleil chez les riches, la ville d'en bas est grise."""
    u = lt / 5.3
    sky = lambda c: ciel(c, soleil=(160, 300), gt=gt)

    def toits(c):
        tour(c, 60, 820, 420, 70, PROCHE, 1, 40, seed=91, lw=4, allume=0.0, y_bas=4000)
        for k in range(4):
            miroir(c, 120 + k * 100, 800, 0.8, -28)
        tour(c, 700, 120, 360, 60, '#F4E1C0', -1, 34, seed=92, lw=4, allume=0.5, y_bas=4000)

    def faisceaux(c):
        for k in range(4):
            faisceau(c, 160, 300, 120 + k * 100, 760, 14, 22, 150)
            faisceau(c, 120 + k * 100, 760, 860, 300 + k * 60, 22, 30, 150)
        halo(c, 900, 380, 320, '#FFF3C4', 190)
    plan(c, [(0.05, sky, None), (0.3, ville_loin(31, 900), KW_LOIN), (1.0, toits, KW_PROCHE), (1.0, faisceaux, None)], lerp(-30, 30, u), lerp(40, -40, u), lerp(1.0, 1.08, u))
    eteindre(c, 1250, doux=60)
    etiquette(c, 'PARTIE 2', SAFE_CX, 230, 56, ROUGE, '#FFFFFF', 1.0)
    titre(c, 'ILS VOLENT', 360, 110, '#FFFFFF')
    titre(c, 'LE SOLEIL', 480, 130, JAUNE)


def s_refus(c, lt, gt):
    """Le maire tend la clé, Nino la repousse : J'AI REFUSÉ."""
    z = lerp(1.0, 1.08, lt / 2.7)
    tr = wt('REFUSÉ', 7)
    pousse = ease((gt - tr + 0.3) / 0.4)

    def maire(c):
        shape(c, rrect(330, 520, 420, 640, 60), '#8C2E3A', 7)
        PS.perso(c, 540, 1500, 900, 'maire', 'fier' if pousse < 0.5 else 'colere', mains=[(430, 1220), (lerp(700, 640, pousse), lerp(1150, 1190, pousse))], t=gt)
        shape(c, rrect(120, 1200, 840, 140, 10), '#6B3A22', 7)
        shape(c, rrect(100, 1180, 880, 40, 6), '#8C5232', 6)
        kx = lerp(600, 760, pousse)
        shape(c, rrect(kx - 8, 1060, 16, 110, 6), '#E0B84A', 4); c.drawCircle(kx, 1050, 30, P('#E0B84A')); c.drawCircle(kx, 1050, 30, P(LINE, 'stroke', 4))

    def nino(c):
        PS.perso(c, 300, 2100, 1100, 'nino', 'decide', mains=[(lerp(260, 520, pousse), lerp(1500, 1250, pousse)), (420, 1600)], t=gt, back=True, ombre=False, bob=False)
    plan(c, [(0.6, lambda c: bureau(c, gt), dict(contour=2)), (0.9, maire, KW_PERSO), (1.3, nino, KW_PERSO)], 0, 0, z)
    if gt > tr - 0.1:
        etiquette(c, 'REFUSÉ', SAFE_CX, 330, 120, ROUGE, '#FFFFFF', (gt - tr + 0.1) / 0.2, rot=-8)


def rue(c, gt):
    """Rue d'en bas, au pied des tours (dans l'ombre)."""
    P1.ciel(c, ['#7BB8DA', '#3B4A66'], soleil=None)
    tour(c, -200, -900, 560, 60, PROCHE, 1, 50, seed=95, lw=4, allume=0.15, y_bas=1500, fen_h=80, fen_pas=150)
    tour(c, 640, -900, 640, 60, '#E6C2B4', -1, 50, seed=96, lw=4, allume=0.15, y_bas=1500, fen_h=80, fen_pas=150)
    c.drawRect(skia.Rect.MakeLTRB(-300, 1450, W + 300, H + 300), P('#9A8F86')); c.drawLine(-300, 1450, W + 300, 1450, P(LINE, 'stroke', 6))
    shape(c, rrect(380, 1150, 300, 300, 8), '#6B4A3A', 6)  # porte d'immeuble


def s_raconte(c, lt, gt):
    """Nino raconte tout aux voisins : personne ne le croit."""
    z = lerp(1.0, 1.06, lt / 2.6)

    def gens(c):
        rire = math.sin(gt * 12) * 10
        for x, qui, lk in ((150, 'voisin', 0.5), (870, 'mamie2', -0.5), (720, 'oncle', -0.6)):
            PS.perso(c, x, 1800 + (0 if qui != 'oncle' else -60), 560, qui, 'fier', t=gt, look=lk, mouth=0.5 + 0.3 * math.sin(gt * 14))
        PS.perso(c, 430, 1840, 560, 'nino', 'colere', mains=[(330, 1400 + rire), (560, 1380 - rire)], t=gt, look=0.4, mouth=0.6)
    plan(c, [(0.6, lambda c: rue(c, gt), dict(contour=2)), (1.0, gens, KW_PERSO)], 0, 0, z)
    eteindre(c, -2000, doux=10)
    D.bubble(c, 120, 200, 760, 190, (430, 1250), clamp(lt / 0.2))
    text(c, '« DES MIROIRS ?! »', SAFE_CX, 320, 74, LINE)
    tp = wt('PERSONNE', 9)
    if gt > tp - 0.1:
        for k, (x, y) in enumerate(((180, 1080), (860, 1050), (690, 980))):
            etiquette(c, 'HA HA', x, y, 44, '#FFFFFF', LINE, (gt - tp - k * 0.12) / 0.2, rot=(-1) ** k * 8)


def s_corde(c, lt, gt):
    """Gros plan : un gardien coupe la corde de Nino. Interdit."""
    z = lerp(1.05, 1.15, lt / 2.1)
    tc = wt('CORDE', 12)
    coupe = ease((gt - tc + 0.25) / 0.3)

    def fond(c):
        tour(c, -100, -400, 1280, 0, PROCHE, -1, 70, seed=97, lw=5, allume=0.0, y_bas=3000, fen_h=120, fen_pas=220)

    def scene(c):
        # corde (coupée en deux)
        c.drawLine(360, -200, 360, 900, P('#3A2A20', 'stroke', 12))
        dy = coupe * 900
        c.drawLine(360, 960 + dy, 360, 2300 + dy, P('#3A2A20', 'stroke', 12))
        # ciseaux géants du gardien
        sx, sy = 360, 930
        ang = lerp(28, 4, coupe)
        for s in (-1, 1):
            c.save(); c.translate(sx, sy); c.rotate(s * ang)
            shape(c, rrect(0, -18, 420, 36, 18), '#B8BEC8', 5)
            c.drawCircle(470, 0, 60, P('#E8553E')); c.drawCircle(470, 0, 60, P(LINE, 'stroke', 6)); c.drawCircle(470, 0, 28, P('#BFE3F2'))
            c.restore()
        c.drawCircle(sx, sy, 16, P(LINE))
    plan(c, [(0.7, fond, KW_PROCHE), (1.0, scene, KW_PERSO)], 0, 0, z)
    if gt > tc - 0.1:
        etiquette(c, 'INTERDIT', SAFE_CX, 1180, 90, ROUGE, '#FFFFFF', (gt - tc + 0.1) / 0.2, rot=-7)


def s_nuit(c, lt, gt):
    """La nuit, Nino grimpe à mains nues, fenêtre après fenêtre ; la caméra le suit, la ville s'enfonce."""
    u = lt / 4.5
    camy = lerp(1500, -1500, ease(u))
    sky = lambda c: (ciel(c, NUIT, soleil=(820, 260), sc='#F4F1E0', gt=gt, r=60))

    def tourp(c):
        tour(c, 300, -3600, 900, 110, '#9A8CB8', -1, 62, seed=98, lw=4.5, allume=0.35, fen_lum='#FFD27A', fen_h=100, fen_pas=180, y_bas=5000, nuit=True)

    def nino(c):
        y = 1500 + camy
        x = 480
        ph = gt * 6
        a, b = math.sin(ph) * 60, math.sin(ph + math.pi) * 60
        PS.perso(c, x, y, 560, 'nino', 'decide', mains=[(x - 120, y - 560 + a), (x + 120, y - 560 + b)], t=gt, back=True, ombre=False, bob=False)
    plan(c, [(0.05, sky, None), (0.25, ville_loin(33, 900, coul='#4A4F80', allume=0.45), dict(KW_LOIN, voile=(NUIT[1], 0.35))),
             (0.55, ville_mil(34, 1200, coul='#5D5C94', allume=0.45), dict(KW_MIL, voile=(NUIT[1], 0.2))), (1.0, tourp, KW_PROCHE), (1.0, nino, KW_PERSO)], 0, camy, 1.0)
    n = int(lerp(1, 200, ease(u * 1.1)))
    etiquette(c, f'ÉTAGE {n}', SAFE_CX, 280, 70, '#FFFFFF', LINE, clamp(lt / 0.25))
    tm = wt('MAINS', 14)
    if gt > tm - 0.1:
        titre(c, 'À MAINS NUES', 420, 100, JAUNE, tm, gt)


def s_midi(c, lt, gt):
    """Midi pile, sur le toit : Nino tourne un miroir vers le bas."""
    u = lt / 2.8
    tt = wt('TOURNÉ', 18)
    rot = ease((gt - tt) / 0.9)
    sky = lambda c: (ciel(c, soleil=(780, 160), gt=gt, r=95), rayons(c, 780, 160, 7, 2600, '#FFF1C2', 55, gt))

    def toit(c):
        miroirs_toit(c, gt, 5, 1050, faisceaux=False)

    def scene(c):
        mx, my = 600, 1180
        miroir(c, mx, my, 2.6, lerp(-28, 40, rot))
        PS.perso(c, 300, 1800, 760, 'nino', 'decide', mains=[(470, lerp(1050, 1120, rot)), (560, lerp(1000, 1120, rot))], t=gt, look=0.6)
    plan(c, [(0.05, sky, None), (0.6, toit, dict(contour=1.6, ombre=(12, 18, 10, 100))), (1.0, scene, KW_PERSO)], 0, lerp(-40, 40, u), lerp(1.05, 1.15, u))
    etiquette(c, '12:00', SAFE_CX, 280, 90, '#FFFFFF', LINE, clamp(lt / 0.25))
    if rot > 0.05:
        z = lerp(1.05, 1.15, u)
        halo(c, 540 + (600 - 540) * z, 960 + (1080 - 960 - lerp(-40, 40, u)) * z, 380, '#FFFFFF', int(200 * rot))
    if rot > 0.6:
        faisceau(c, 600, 1150, 700, 2200, 40, 110, int(200 * (rot - 0.6) / 0.4))


def s_rayon(c, lt, gt):
    """Vue plongeante : le rayon descend le long de la tour jusqu'à la rue grise."""
    ciel(c, ['#7BB8DA', '#3B4A66'], soleil=None)
    vx, vy = 540, H + 2400

    def vers(x, y, k):
        return lerp(x, vx, k), lerp(y, vy, k)

    def fond(c):
        for i, (x0, x1, k) in enumerate([(-420, -60, 0.5), (1140, 1500, 0.5)]):
            q = [(x0, -100), (x1, -100), vers(x1, -100, k), vers(x0, -100, k)]
            tour_quad(c, q, MILIEU, 3, 18, seed=i + 40, lw=3, allume=0.2)
    q = [(60, -100), (1020, -100), vers(1020, -100, 0.62), vers(60, -100, 0.62)]

    def facade(c):
        tour_quad(c, q, PROCHE, 5, 20, seed=48, lw=5, allume=0.05)
    dz = lerp(1.0, 1.1, lt / 3)
    c.save(); c.translate(540, 900); c.scale(dz, dz); c.translate(-540, -900)
    K.calque_fixe(c, 'rayon_fond', fond, contour=1.5, flou=2, ombre=(8, 12, 8, 80))
    K.calque_fixe(c, 'rayon_facade', facade, contour=2.4, ombre=(16, 22, 10, 130))
    eteindre(c, 200, doux=60)
    pr = ease(lt / 1.6)
    yb = lerp(-100, 1650, pr)
    faisceau(c, 540, -100, 540, yb, 70, 46, 210)
    if pr > 0.95:
        halo(c, 540, 1660, 360, '#FFF3C4', 230)
        c.drawPath(oval(540, 1660, 150, 46), P('#FFF3C4', a=200))
    c.restore()
    t80 = wt('80', 22)
    if gt > t80 - 0.1:
        titre(c, 'LE PREMIER', 300, 100, '#FFFFFF', t80 - 0.4, gt)
        titre(c, 'DEPUIS 80 ANS', 420, 110, JAUNE, t80, gt)


def s_mains(c, lt, gt):
    """Dans la rue, les gens tendent les mains dans le rayon : leurs mains reprennent leurs couleurs."""
    z = lerp(1.0, 1.1, ease(lt / 3.8))
    beam = poly([(430, -200), (650, -200), (840, H + 200), (300, H + 200)])

    def gens(c):
        for k, (x, qui, lk) in enumerate(((210, 'voisin', 0.6), (850, 'mamie2', -0.6), (560, 'enfant', 0.0))):
            h = 640 if qui != 'enfant' else 480
            tend = ease((lt - 0.3 - k * 0.3) / 0.6)
            hx = lerp(x + (60 if x < 540 else -60), 540 + (x - 540) * 0.25, tend)
            PS.perso(c, x, 1850, h, qui, 'fier' if tend > 0.5 else 'neutre', mains=[(hx - 30, lerp(1850 - h * 0.45, 1850 - h * 0.78, tend)), (hx + 30, lerp(1850 - h * 0.45, 1850 - h * 0.78, tend))], t=gt + k, look=(540 - x) / 400)
    plan(c, [(0.6, lambda c: rue(c, gt), dict(contour=2)), (1.0, gens, KW_PERSO)], 0, 0, z)
    # tout est gris… sauf dans le rayon
    c.save(); c.clipPath(beam, skia.ClipOp.kDifference, True)
    eteindre(c, -2000, doux=10)
    c.restore()
    p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
    p.setShader(skia.GradientShader.MakeLinear([(540, 0), (540, H)], [K.col('#FFF3C4', 130), K.col('#FFF3C4', 60)]))
    c.drawPath(beam, p)
    tc = wt('COULEURS', 26)
    if gt > tc - 0.1:
        titre(c, 'LES COULEURS', 300, 110, JAUNE, tc, gt)


def s_soir(c, lt, gt):
    """Le soir même : tous les miroirs regardent vers le bas, la ville entière est en couleurs."""
    u = lt / 2.5
    sky = lambda c: (ciel(c, ['#F2A66B', '#FFE1B8'], soleil=(860, 520), sc='#FFD98A', gt=gt), rayons(c, 860, 520, 7, 2600, '#FFD98A', 50, gt))

    def ville(c):
        ville_mil(35, 700, coul='#E8B48C', allume=0.4)(c)

    def faisceaux(c):
        for k in range(7):
            x = -40 + k * 190
            faisceau(c, x, 650, x + 40, 2000, 18, 50, 90, '#FFE7B0')
    plan(c, [(0.05, sky, None), (0.3, ville_loin(36, 600, coul='#F0C9A8', allume=0.4), dict(KW_LOIN, voile=('#FFE1B8', 0.35))),
             (0.7, ville, dict(KW_MIL, voile=('#FFE1B8', 0.15))), (0.7, faisceaux, None)], 0, lerp(-80, 40, u), lerp(1.0, 1.08, u))
    tm = wt('MIROIRS', 27.5)
    if gt > tm - 0.1:
        titre(c, 'TOUS LES MIROIRS', 300, 100, '#FFFFFF', tm, gt)
        titre(c, 'VERS LE BAS', 420, 120, JAUNE, tm + 0.3, gt)


def s_vitres(c, lt, gt):
    """Les fenêtres du maire couvertes de ses propres miroirs, tournés vers l'extérieur."""
    u = lt / 6.0
    tc = wt('COUVERT', 32)
    sky = lambda c: (ciel(c, soleil=(860, 220), gt=gt), rayons(c, 860, 220, 7, 2600, '#FFF1C2', 45, gt))

    def tour_maire(c):
        tour(c, 160, 360, 760, 110, '#F4E1C0', -1, 70, seed=99, lw=4.5, allume=0.0, y_bas=4000, fen_h=120, fen_pas=210)
        shape(c, rrect(330, 240, 420, 110, 12), '#FFFFFF', 6)
        text(c, 'MAIRIE', 540, 320, 70, LINE)

    def couvre(c):
        k_max = int(clamp((gt - tc + 0.2) / 2.2) * 12)
        for k in range(12):
            i, j = k % 4, k // 4
            x, y = 245 + i * 170, 520 + j * 210
            if k < k_max:
                shape(c, rrect(x - 4, y - 4, 128, 128, 6), '#CFEFFC', 5)
                c.drawPath(poly([(x + 14, y + 110), (x + 60, y + 12), (x + 84, y + 12), (x + 38, y + 110)]), P('#FFFFFF', a=200))
        if k_max >= 12:
            for k in range(3):
                faisceau(c, 540, 700, 1300, 200 + k * 200, 60, 160, 120)
    plan(c, [(0.05, sky, None), (0.3, ville_loin(37, 900), KW_LOIN), (1.0, tour_maire, KW_PROCHE), (1.0, couvre, None)], 0, lerp(-80, 60, u), lerp(1.0, 1.1, u))
    etiquette(c, 'ÉTAGE DU MAIRE', SAFE_CX, 1090, 60, '#FFFFFF', LINE, clamp(lt / 0.25))


def s_gris(c, lt, gt):
    """Le maire, dans son bureau doré… en noir et blanc."""
    z = lerp(1.0, 1.12, ease(lt / 2.8))

    def maire(c):
        shape(c, rrect(330, 520, 420, 640, 60), '#8C2E3A', 7)
        PS.perso(c, 540, 1500, 900, 'maire', 'triste', mains=[(430, 1220), (650, 1220)], t=gt, look=0.0)
        shape(c, rrect(120, 1200, 840, 140, 10), '#6B3A22', 7)
        shape(c, rrect(100, 1180, 880, 40, 6), '#8C5232', 6)

    def fond(c):
        bureau(c, gt)
        for i in range(2):  # baies vitrées couvertes de miroirs
            c.drawRect(skia.Rect.MakeXYWH(165 + i * 380, 305, 370, 630), P('#9AA4AE'))
    plan(c, [(0.6, fond, dict(contour=2)), (1.0, maire, KW_PERSO)], 0, 0, z)
    eteindre(c, -2000, doux=10, sombre=0.75)
    tn = wt('NOIR', 37)
    if gt > tn - 0.1:
        titre(c, 'EN NOIR ET BLANC', 320, 100, '#FFFFFF', tn, gt)


def s_mamies(c, lt, gt):
    """Rose descend au premier étage : ses copines tricotent… en couleurs."""
    z = lerp(1.0, 1.06, lt / 5)
    te = wt('PREMIER', 40.5)

    def salon(c):
        K.vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), ['#F2DDB8', '#E2C496'])
        shape(c, rrect(100, 420, 380, 460, 10), '#FFF3C4', 7)
        c.drawLine(290, 420, 290, 880, P(LINE, 'stroke', 6))
        halo(c, 290, 650, 500, '#FFF3C4', 200)
        p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
        p.setShader(skia.GradientShader.MakeLinear([(290, 650), (700, 1700)], [K.col('#FFF3C4', 150), K.col('#FFF3C4', 0)]))
        c.drawPath(poly([(100, 880), (480, 880), (1100, 1900), (400, 1900)]), p)
        c.drawRect(skia.Rect.MakeLTRB(-300, 1420, W + 300, H + 300), P('#B8875A'))
        shape(c, rrect(60, 1180, 700, 300, 70), '#E86A8A', 7)
        shape(c, rrect(90, 1050, 640, 200, 70), '#F28CA0', 7)

    def gens(c):
        a = math.sin(gt * 9) * 14
        for x, qui, lk in ((230, 'mamie2', 0.5), (560, 'voisin', 0.5)):
            if qui == 'voisin':
                qui = 'mamie2'
            PS.perso(c, x, 1720, 760, qui, 'fier', mains=[(x - 60 + a, 1360), (x + 60 - a, 1360)], t=gt + x, look=lk)
            shape(c, rrect(x - 70, 1360, 140, 70, 20), ['#3FB950', '#FFC94A'][x > 400], 5)
        arr = ease((gt - te + 0.6) / 1.2)
        rx = lerp(1250, 860, arr)
        PS.perso(c, rx, 1760, 820, 'rose', 'fier', mains=[(rx - 120, 1300), (rx + 80, 1380)], t=gt, look=-0.6)
    plan(c, [(0.6, salon, dict(contour=2)), (1.0, gens, KW_PERSO)], 0, 0, z)
    if gt > te - 0.1:
        etiquette(c, '1er ÉTAGE', SAFE_CX, 280, 70, JAUNE, LINE, (gt - te + 0.1) / 0.25)


def s_fin(c, lt, gt):
    """Fin : la tour de Rose en plein soleil, plus d'ombre, Nino et Rose."""
    P1.scene_nino(c, lt, gt, camx=lerp(-20, 20, lt / 3), camy=-60, zoom=lerp(1.0, 1.04, lt / 3), ligne=3000, emo='fier', look=0.9)
    titre(c, 'FIN', 330, 200, '#FFFFFF', gt - lt, gt)
    tc = wt('ABONNE-TOI', 43) - 0.1
    if gt > tc:
        c.save(); c.translate(SAFE_CX - 540, 0)
        S.subscribe_cta(c, gt, tc, y=1340, sub="POUR D'AUTRES HISTOIRES")
        c.restore()


def _c(word, after=0, nth=1, d=0.06):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_rappel, 'left', False),
    (_c('LE', 5.2), s_refus, 'up', True),
    (_c("J'AI", 8), s_raconte, 'left', True),
    (_c('ET', 10.5), s_corde, 'left', True),
    (_c('ALORS', 12.6), s_nuit, 'up', True),
    (_c('À', 17.2), s_midi, 'up', True),
    (_c('UN', 20), s_rayon, 'down', True),
    (_c('LES', 23), s_mains, 'left', True),
    (_c('LE', 27), s_soir, 'up', True),
    (_c('LE', 29.4), s_vitres, 'left', True),
    (_c('PLUS', 35.4), s_gris, 'left', True),
    (_c('ET', 38.2), s_mamies, 'left', True),
    (_c('ABONNE-TOI', 43.4), s_fin, 'up', True),
]


class Final(P1.Final):
    pass


def build():
    ep = Final(HERE, V, PLAN, END, name='miroirs_p2', cap_y=1280,
               key_y={'SOLEIL', 'MIROIRS', 'MIROIR', 'RAYON', 'COULEURS', 'GRAND-MÈRE', 'MIDI', 'BAS', 'PREMIER'},
               key_r={'REFUSÉ', 'CRU', 'CORDE', 'NOIR', 'BLANC', "L'OMBRE", 'MAIRE'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.05), (cu[12] - 0.05, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); cu = ep.cuts
    return [(0.0, L['wind'](5), 0.3), (wt('REFUSÉ', 7) - 0.05, 'impact', 0.6), (wt('PERSONNE', 9), 'boing', 0.4),
            (wt('CORDE', 12) - 0.2, 'click', 0.8), (wt('CORDE', 12) - 0.1, L['thud'](), 0.5), (cu[4], L['wind'](4.5), 0.35),
            (wt('TOURNÉ', 18), 'scrub', 0.5), (wt('TOURNÉ', 18) + 0.8, 'sparkle', 0.7), (cu[6], 'rise', 0.5), (cu[6] + 1.5, 'ding', 0.4),
            (wt('COULEURS', 26) - 0.1, 'sparkle', 0.8), (cu[8] + 0.2, 'sparkle', 0.5), (wt('COUVERT', 32), 'flip', 0.5),
            (wt('COUVERT', 32) + 0.7, 'flip', 0.5), (wt('COUVERT', 32) + 1.4, 'flip', 0.5), (wt('NOIR', 37) - 0.1, 'powerdown', 0.5),
            (wt('PREMIER', 40.5), 'ting', 0.4), (wt('ABONNE-TOI', 43) - 0.1, 'pop', 0.6), (wt('ABONNE-TOI', 43) + 0.1, 'ting', 0.5)]


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        n = len(PLAN)
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < n else END - 0.6 for i in range(n)]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        ep.apercu(ts)
        from PIL import Image
        cols, rows = 7, (len(ts) + 6) // 7
        s = Image.new('RGB', (cols * 240, rows * 427), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((240, 427)), ((i % cols) * 240, (i // cols) * 427))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
