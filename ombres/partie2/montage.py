"""LES OMBRES DU SOIR — Partie 2 (finale). Noah est le jumeau d'Inès ; flashback sépia ; l'ombre tend ses deux mains.
python3 montage.py apercu [t...] | rendu
"""
import importlib.util, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
_argv = sys.argv
sys.argv = sys.argv[:1]
_spec = importlib.util.spec_from_file_location('omb1', os.path.join(SERIE, 'partie1', 'montage.py'))
O1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(O1)
sys.argv = _argv
import skia
import serie as S
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, back_out, LINE
import persos as PS
import couches as K
from couches import calque, halo, vgrad
import monde as HM
import decor as DC

HZ = O1.HZ
titre, etiquette, plan = O1.titre, O1.etiquette, O1.plan
JAUNE, ROUGE, SAFE_CX, KW_PERSO = O1.JAUNE, O1.ROUGE, O1.SAFE_CX, O1.KW_PERSO
silhouette, chaud, mur_brique, apparition = O1.silhouette, O1.chaud, O1.mur_brique, O1.apparition
garage_complet, ciel_vivant, chambre, ville_ciel = O1.garage_complet, O1.ciel_vivant, O1.chambre, O1.ville_ciel
OMBRE = O1.OMBRE
VERT = '#3FB950'

PS.CAST['garagiste'] = dict(peau='#E2B08E', cheveux=('#3A2A1A', 'court'), haut=('#2E4A7A', 'cire', '#24395E'), bas=('#2E4A7A', 'pantalon'),
                            chaussures='#3A2A1A', moustache='#3A2A1A', largeur=0.38, joues=True)
PS.CAST['femme_g'] = dict(peau='#F0C7A8', cheveux=('#8A5A3A', 'carre'), haut=('#3F7D5A', 'gilet', '#F7EEDC'), bas=('#4A5A7A', 'jupe'),
                          chaussures='#5A2E22', levres='#B8475A', cils=True, largeur=0.31)
PS.CAST['ines_p'] = dict(PS.CAST['ines'], haut=('#E8553E', 'rayures', '#FFFFFF'))  # Inès petite
PS.CAST['noah_p'] = dict(PS.CAST['noah'], haut=('#3D6FA8', 'rayures', '#FFFFFF'))


def _fix(words):
    for w in words:
        if w['t'] == 'POUVAIT' and 25.0 < w['s'] < 25.3:
            w['t'] = 'POUVAIENT'


V = S.Voix(HERE, fix={'AUX': 'AU', 'GARAGISTES': 'GARAGISTE', 'EU': 'EUS', 'GARDÉ': 'GARDÉE', 'APPARU': 'APPARUE'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 1.6, 2)


# ------------------------------------------------------------------ outils
_SEP = [0.35 + 0.65 * 0.393, 0.65 * 0.769, 0.65 * 0.189, 0, 0,
        0.65 * 0.349, 0.35 + 0.65 * 0.686, 0.65 * 0.168, 0, 0,
        0.65 * 0.272, 0.65 * 0.534, 0.35 + 0.65 * 0.131, 0, 0,
        0, 0, 0, 1, 0]


def souvenir(c, fn):
    """Flashback : image sépia, chaude et un peu délavée, vignette sombre et grain léger."""
    p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Matrix(_SEP))
    c.saveLayer(None, p)
    fn(c)
    c.restore()
    v = skia.Paint(AntiAlias=True)
    v.setShader(skia.GradientShader.MakeRadial((540, 900), 1250, [K.col('#000000', 0), K.col('#2A1A10', 170)], [0.55, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), v)
    l = skia.Paint(); l.setBlendMode(skia.BlendMode.kSoftLight); l.setColor(skia.Color(255, 200, 140, 90))
    c.drawRect(skia.Rect.MakeWH(W, H), l)


def bebe(c, x, y, s=1.0, coul='#F7C6D0', rot=-20, dort=True):
    """Bébé emmailloté : couverture + visage rond."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    shape(c, rrect(-110, -60, 230, 125, 60), coul, 6)
    c.drawLine(-30, -55, 40, 60, P(K.teinte(coul, -0.15), 'stroke', 6))
    shape(c, oval(-80, 0, 58, 56), '#F4D3BC', 6)
    c.drawPath(oval(-80, -40, 50, 20), P(coul))
    if dort:
        for dx in (-100, -62):
            pth = skia.Path(); pth.moveTo(dx - 9, -2); pth.quadTo(dx, 7, dx + 9, -2)
            c.drawPath(pth, P(LINE, 'stroke', 4))
    else:
        for dx in (-100, -62):
            c.drawCircle(dx, 0, 6, P(LINE))
    c.drawCircle(-112, 18, 9, P('#F2A0A0', a=150)); c.drawCircle(-50, 18, 9, P('#F2A0A0', a=150))
    c.restore()


def berceau(c, x, y, w=360, nom=None, coul='#F7C6D0', bb=True):
    for k in range(7):
        xx = x - w / 2 + 25 + k * (w - 50) / 6
        c.drawLine(xx, y - 260, xx, y - 120, P(LINE, 'stroke', 5))
    c.drawLine(x - w / 2, y - 260, x + w / 2, y - 260, P(LINE, 'stroke', 7))
    shape(c, rrect(x - w / 2, y - 120, w, 150, 20), '#F2F2F6', 6)
    if bb:
        bebe(c, x + 30, y - 150, 1.15, coul, rot=-6)
    c.drawLine(x - w / 2 + 20, y + 30, x - w / 2 + 20, y + 140, P(LINE, 'stroke', 8))
    c.drawLine(x + w / 2 - 20, y + 30, x + w / 2 - 20, y + 140, P(LINE, 'stroke', 8))
    if nom:
        shape(c, rrect(x - 110, y - 70, 220, 80, 10), '#FFFFFF', 5)
        text(c, nom, x, y - 38, 30, LINE)
        text(c, '12/03', x, y - 2, 28, '#C2453A')


def voiture(c, x, y, s=1.0, coul='#C96B8A', capot=0.0, fumee=0.0, gt=0.0, sens=1):
    """Petite voiture vue de profil, capot qui s'ouvre, fumée."""
    c.save(); c.translate(x, y); c.scale(s * sens, s)
    shape(c, rrect(-260, -170, 520, 130, 40), coul, 7)
    shape(c, poly([(-160, -170), (-110, -280), (120, -280), (180, -170)]), K.teinte(coul, -0.1), 7)
    shape(c, poly([(-140, -180), (-100, -260), (0, -260), (0, -180)]), '#BFE3F2', 5)
    shape(c, poly([(20, -180), (20, -260), (110, -260), (160, -180)]), '#BFE3F2', 5)
    c.drawCircle(245, -120, 18, P('#FFE58A')); c.drawCircle(245, -120, 18, P(LINE, 'stroke', 4))
    for wx in (-160, 160):
        shape(c, oval(wx, -40, 58, 58), '#2A2A2A', 6); c.drawCircle(wx, -40, 24, P('#B8B8C0'))
    if capot > 0:
        c.save(); c.translate(180, -170); c.rotate(-55 * capot)
        shape(c, rrect(0, -14, 120, 20, 8), K.teinte(coul, 0.1), 5)
        c.restore()
    c.restore()
    if fumee > 0:
        for k in range(6):
            u = ((gt * 0.6 + k / 6) % 1.0)
            r = (40 + u * 110) * s
            c.drawCircle(x + sens * (200 + u * 60) * s, y - (190 + u * 420) * s, r, P('#E8E4E0', a=int(180 * (1 - u) * fumee)))


def pluie(c, gt, n=70, a=150):
    rnd = random.Random(5)
    for k in range(n):
        x0 = rnd.uniform(-200, W + 200); sp = rnd.uniform(1600, 2400)
        y = (rnd.uniform(0, H) + gt * sp) % (H + 200) - 100
        c.drawLine(x0 - (y * 0.12), y, x0 - (y * 0.12) - 14, y + 70, P('#BFD3F2', 'stroke', 3, a=a))


def nuit(c):
    vgrad(c, skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), ['#141A33', '#2A3358'])


def mur_garage_pluie(c, gt):
    """Le garage la nuit, sous la pluie, porte ouverte éclairée."""
    nuit(c)
    mur_brique(c, -300, 200, 1400, 1600, '#7A5A5A', 4)
    shape(c, rrect(560, 640, 640, 140, 14), '#1E2440', 7)
    text(c, 'GARAGE', 880, 740, 100, '#C9A23A')
    c.drawRect(skia.Rect.MakeLTRB(600, 820, 1160, 1600), P('#FFD98A'))
    halo(c, 880, 1300, 700, '#FFD98A', 120)
    c.drawRect(skia.Rect.MakeLTRB(600, 820, 1160, 1600), P(LINE, 'stroke', 7))
    DC.lampadaire(c, 160, 1640, 1100)
    c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#2E2E3E')); c.drawLine(-3000, 1600, 4000, 1600, P(LINE, 'stroke', 6))
    for k in range(5):
        c.drawPath(oval(100 + k * 230, 1700 + (k % 2) * 80, 90, 14), P('#FFD98A', a=60))


def garage_jour(c, gt, traits=False, ombre=0.0):
    """Le garage autrefois, en plein jour (pas d'ombre de maman)."""
    vgrad(c, skia.Rect.MakeLTRB(-3000, -3000, 4000, 3000), ['#8FC8F0', '#FFE6B8'])
    DC.nuages(c, gt, 380, 4, '#FFFFFF')
    garage_complet(c, gt, ombre, traits)


def couple_garage(c, x, fy, h, gt, look=-0.6, emo='triste', bras=False):
    PS.perso(c, x, fy, h, 'garagiste', emo, t=gt, look=look,
             mains=[(x - h * 0.22, fy - h * 0.62), (x + h * 0.02, fy - h * 0.6)] if bras else None)
    PS.perso(c, x + h * 0.36, fy + 10, h * 0.9, 'femme_g', emo, t=gt + 1, look=look)


MAIN_G, MAIN_D = (240, 1140), (840, 1140)


def mains_ombre(c, gt, a=1.0, d1=1.0, d2=1.0):
    """La grande ombre de maman qui tend les deux mains vers le bas, vers les enfants."""
    h1 = (lerp(400, MAIN_G[0], d1), lerp(1360, MAIN_G[1], d1))
    h2 = (lerp(680, MAIN_D[0], d2), lerp(1360, MAIN_D[1], d2))
    silhouette(c, lambda cc: PS.perso(cc, 540, 1640, 980, 'mere', 'fier', mains=[h1, h2], t=0.6, ombre=False, bob=False), a=int(150 * a), flou=4)
    return h1, h2


def enfants_mains(c, gt, d1, d2):
    PS.perso(c, 125, 1730, 560, 'ines', 'triste' if d1 < 0.5 else 'fier', mains=[(60, 1560), (lerp(210, MAIN_G[0] - 4, d1), lerp(1500, MAIN_G[1] + 10, d1))], t=gt, look=0.7)
    PS.perso(c, 955, 1730, 560, 'noah', 'triste' if d2 < 0.5 else 'fier', mains=[(lerp(870, MAIN_D[0] + 4, d2), lerp(1500, MAIN_D[1] + 10, d2)), (1020, 1560)], t=gt, look=-0.7)


def lueurs(c, d1, d2):
    for d, (hx, hy) in ((d1, MAIN_G), (d2, MAIN_D)):
        if d > 0.8:
            k = (d - 0.8) / 0.2
            halo(c, hx, hy, 110 * k, '#FFF4C8', 230)
            halo(c, hx, hy, 34 * k, '#FFFFFF', 220)


def mur_couchant(c):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, -200), (0, 1640)], [K.col('#F6CF9A'), K.col('#EFA07E'), K.col('#D9837A')], [0, 0.6, 1]))
    c.drawRect(skia.Rect.MakeLTRB(-400, -400, W + 400, 1640), p)
    halo(c, 980, 180, 900, '#FFF1D0', 150)
    p.setShader(skia.GradientShader.MakeLinear([(0, 1640), (0, H + 300)], [K.col('#8A5E66'), K.col('#4E3446')]))
    c.drawRect(skia.Rect.MakeLTRB(-400, 1640, W + 400, H + 400), p)
    c.drawLine(-400, 1640, W + 400, 1640, P('#6E4656', 'stroke', 4))


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    """Poussée lente vers le mur du garage : l'ombre de maman apparaît, Noah de dos ; titre « PARTIE 2 »."""
    cx, cy, z, r = DC.camera(lt, 4.8, [(0, 60, 80, 1.0, 0), (1, -40, -60, 1.3, 0)], gt, 0.5)
    a = apparition(lt, 0.2, 1.2)
    plan(c, [(0.05, lambda c: ciel_vivant(c, gt, soleil=(980, 500)), None),
             (0.8, lambda c: garage_complet(c, gt, a, traits=True), dict(contour=2, ombre=(14, 20, 10, 90), anim=True)),
             (0.8, lambda c: PS.perso(c, 760, 1600, 560, 'noah', 'triste', t=gt, back=True, ombre=False), dict(contour=4, anim=True))], cx, cy, z, r)
    chaud(c, 90)
    c.drawPath(rrect(SAFE_CX - 150, 200, 300, 76, 38), P('#E8553E')); c.drawPath(rrect(SAFE_CX - 150, 200, 300, 76, 38), P(LINE, 'stroke', 6))
    text(c, 'PARTIE 2', SAFE_CX, 258, 54, '#FFFFFF')
    titre(c, 'LE SECRET', 400, 130)
    titre(c, 'DE MAMAN', 530, 130, JAUNE)


def s_carte(c, lt, gt):
    """Vue aérienne en orbite : la maison d'Inès, le garage, la ligne entre les deux."""
    u = lt / 2.8
    m = HM.matrice_vue(lerp(900, 1500, u), lerp(-900, -1500, u), lerp(0.5, 0.62, ease(u)), lerp(-20, 10, u), 0.7, 540, 1000)
    ville_ciel(c, m, gt, 'carte2', marque=[(1500, -1500, 'GARAGE', JAUNE)], ombres=1.0)


def s_parle(c, lt, gt):
    """Travelling latéral : Inès s'approche de Noah devant le mur ; le choix des commentaires apparaît."""
    cx, cy, z, r = DC.camera(lt, 2.0, [(0, -140, 0, 1.05, 0), (1, 60, -30, 1.15, 0)], gt, 0.4)
    xi = lerp(150, 330, ease(lt / 1.6))
    plan(c, [(0.05, lambda c: ciel_vivant(c, gt, soleil=(980, 500)), None),
             (0.8, lambda c: garage_complet(c, gt, 1.0), dict(contour=2, ombre=(14, 20, 10, 90))),
             (1.0, lambda c: (PS.perso(c, 760, 1760, 820, 'noah', 'triste', t=gt, look=-0.8), PS.perso(c, xi, 1780, 820, 'ines', 'decide', t=gt, look=0.8)), KW_PERSO)],
         cx, cy, z, r)
    chaud(c, 90)
    t0 = wt('CHOISI', 7.5) - 0.1
    if gt > t0:
        sc = back_out((gt - t0) / 0.22)
        c.save(); c.translate(SAFE_CX, 330); c.scale(sc, sc); c.rotate(-3)
        shape(c, rrect(-330, -90, 660, 170, 50), VERT, 9)
        text(c, 'JE LUI PARLE', 0, 30, 84, '#FFFFFF', LINE, 10)
        c.restore()


def s_noah(c, lt, gt):
    """Gros plan sur Noah qui relève les yeux."""
    cx, cy, z, r = DC.camera(lt, 1.1, [(0, 0, 40, 1.0, 0), (1, 0, -20, 1.12, 0)], gt, 0.4)
    plan(c, [(0.05, lambda c: ciel_vivant(c, gt, soleil=(980, 500)), None), (0.6, lambda c: garage_complet(c, gt, 1.0, traits=True), dict(contour=2, flou=6)),
             (1.0, lambda c: PS.perso(c, 540, 2600, 1900, 'noah', 'triste' if lt < 0.5 else 'neutre', t=gt, look=-0.3, ombre=False, bob=False), KW_PERSO)], cx, cy, z, r)
    chaud(c, 80)
    etiquette(c, 'NOAH', SAFE_CX, 300, 90, JAUNE, LINE, clamp((gt - wt('NOAH', 9.9) + 0.1) / 0.25), rot=-3)


def maternite(c, gt):
    vgrad(c, skia.Rect.MakeLTRB(-800, -600, W + 800, H + 600), ['#E6F0F2', '#CFE0E4'])
    shape(c, rrect(-700, 300, 2500, 420, 10), '#BFE3F2', 7)
    for k in range(6):
        c.drawLine(-700 + k * 420, 300, -700 + k * 420, 720, P(LINE, 'stroke', 6))
    DC.horloge_murale(c, 540, 200, 80, gt)
    c.drawRect(skia.Rect.MakeLTRB(-3000, 1500, 4000, 3000), P('#B9C9CC'))
    DC.plante(c, -300, 1500, 1.0)
    berceau(c, 290, 1300, 380, 'INÈS', '#F7C6D0')
    berceau(c, 790, 1300, 380, 'NOAH', '#BFD8F2')


def s_naissance(c, lt, gt):
    """Flashback, maternité : panoramique d'un berceau à l'autre. Même date."""
    cx, cy, z, r = DC.camera(lt, 1.5, [(0, -180, 300, 1.6, 0), (1, 180, 300, 1.6, 0)], gt, 0.3)
    souvenir(c, lambda c: plan(c, [(1.0, lambda c: maternite(c, gt), dict(contour=2))], cx, cy, z, r))


def s_jumeau(c, lt, gt):
    """Plan à deux, très serré : les mêmes yeux verts. La caméra pousse ; « MON FRÈRE » puis « MON JUMEAU »."""
    cx, cy, z, r = DC.camera(lt, 2.46, [(0, 0, 0, 1.0, 0), (1, 0, -80, 1.25, 0)], gt, 0.5)
    plan(c, [(0.05, lambda c: ciel_vivant(c, gt, soleil=(980, 500)), None), (0.6, lambda c: garage_complet(c, gt, 1.0, traits=True), dict(contour=2, flou=6)),
             (1.0, lambda c: (PS.perso(c, 290, 2500, 1500, 'ines', 'choc', t=gt, look=0.5, ombre=False, bob=False),
                              PS.perso(c, 800, 2520, 1500, 'noah', 'triste', t=gt, look=-0.5, ombre=False, bob=False)), KW_PERSO)], cx, cy, z, r)
    chaud(c, 80)
    tf = wt('FRÈRE', 13)
    if gt > tf - 0.1:
        titre(c, 'MON FRÈRE', 300, 130, '#FFFFFF', tf, gt, rot=-2)
    tj = wt('JUMEAU', 13.8)
    if gt > tj - 0.1:
        titre(c, 'MON JUMEAU', 440, 130, JAUNE, tj, gt, rot=2)


def studio(c, gt, sombre=False):
    vgrad(c, skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), ['#D8C0A0', '#B89878'] if not sombre else ['#4A4058', '#2E2838'])
    shape(c, rrect(620, 360, 360, 460, 10), '#9FC8E8' if not sombre else '#24305A', 7)
    c.drawLine(800, 360, 800, 820, P(LINE, 'stroke', 6))
    if sombre:
        c.drawCircle(900, 460, 40, P('#F4F1E8'))
    DC.affiche_mur(c, 160, 460, 180, 240, '#C96B8A', -5, 0)
    c.drawRect(skia.Rect.MakeLTRB(-600, 1500, W + 600, H + 600), P('#8A6A4E'))
    for x in range(-600, W + 600, 140):
        c.drawLine(x, 1500, x - 60, H + 600, P('#7A5A40', 'stroke', 4))


def s_19ans(c, lt, gt):
    """Flashback : maman, toute jeune, seule avec deux bébés dans les bras. Lent travelling avant."""
    cx, cy, z, r = DC.camera(lt, 2.3, [(0, 0, 60, 1.0, 0), (1, 0, -40, 1.18, 0)], gt, 0.4)

    def scene(c):
        plan(c, [(0.6, lambda c: studio(c, gt), dict(contour=2)),
                 (1.0, lambda c: (PS.perso(c, 540, 1900, 1150, 'mere', 'triste', mains=[(380, 1290), (700, 1290)], t=gt, look=0.0),
                                  bebe(c, 450, 1260, 0.95, '#F7C6D0', -8), bebe(c, 640, 1260, 0.95, '#BFD8F2', 8)), KW_PERSO)], cx, cy, z, r)
    souvenir(c, scene)
    t9 = wt('19', 15.2)
    if gt > t9 - 0.1:
        etiquette(c, '19 ANS', SAFE_CX, 330, 100, JAUNE, LINE, (gt - t9 + 0.1) / 0.25, rot=-4)


def cuisine(c, gt):
    vgrad(c, skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), ['#3A3348', '#241F2E'])
    shape(c, rrect(620, 360, 360, 460, 10), '#24305A', 7)
    c.drawCircle(880, 470, 36, P('#F4F1E8'))
    c.drawLine(540, -200, 540, 700, P(LINE, 'stroke', 5))
    shape(c, poly([(440, 700), (640, 700), (590, 620), (490, 620)]), '#E0A243', 6)
    halo(c, 540, 1200, 700, '#FFD98A', 140)
    shape(c, rrect(-300, 1350, 1680, 90, 10), '#8C5A3C', 7)
    c.drawRect(skia.Rect.MakeLTRB(-300, 1440, 1380, 2600), P('#6A4430'))
    for k, (x, rt) in enumerate(((220, -8), (420, 5), (860, -4))):
        c.save(); c.translate(x, 1320); c.rotate(rt)
        shape(c, rrect(-90, -60, 180, 110, 6), '#F4F1E8', 5)
        text(c, 'À PAYER', 0, 14, 34, '#C2453A')
        c.restore()
    for k in range(3):
        shape(c, oval(660 + k * 40, 1340, 22, 10), '#C9A23A', 4)


def s_argent(c, lt, gt):
    """Flashback de nuit : la table de la cuisine, les factures, maman la tête dans les mains. Poussée lente."""
    cx, cy, z, r = DC.camera(lt, 1.9, [(0, 0, 0, 1.0, 0), (1, 0, -60, 1.15, 0)], gt, 0.3)

    def scene(c):
        plan(c, [(0.6, lambda c: cuisine(c, gt), dict(contour=2)),
                 (0.9, lambda c: PS.perso(c, 540, 1700, 900, 'mere', 'triste', mains=[(470, 1000), (610, 1000)], t=gt, look=0.0, blink=True), KW_PERSO),
                 (1.0, lambda c: (shape(c, rrect(-300, 1350, 1680, 90, 10), '#8C5A3C', 7), [shape(c, rrect(x - 90, 1260, 180, 110, 6), '#F4F1E8', 5) or text(c, 'À PAYER', x, 1330, 34, '#C2453A') for x in (220, 860)]), dict(contour=2))],
             cx, cy, z, r)
    souvenir(c, scene)


def chambre_bb(c, gt):
    studio(c, gt, True)
    berceau(c, 230, 1500, 340, None, '#F7C6D0')
    berceau(c, 850, 1500, 340, None, '#BFD8F2')


def s_choisir(c, lt, gt):
    """Flashback : maman debout entre les deux berceaux, plan penché qui pivote lentement — le dilemme."""
    cx, cy, z, r = DC.camera(lt, 2.9, [(0, 0, 0, 1.05, -6), (1, 0, -60, 1.2, 4)], gt, 0.4)
    ch = wt('CHOISIR', 20.8)
    look = math.sin(gt * 2.2) * 0.8 if gt < ch else 0.0

    def scene(c):
        plan(c, [(0.6, lambda c: chambre_bb(c, gt), dict(contour=2)),
                 (1.0, lambda c: PS.perso(c, 540, 1720, 1000, 'mere', 'triste', t=gt, look=look), KW_PERSO)], cx, cy, z, r)
    souvenir(c, scene)
    if gt > ch - 0.1:
        titre(c, 'CHOISIR', 320, 140, ROUGE, ch, gt)


def s_gardee(c, lt, gt):
    """Flashback, très gros plan : maman serre le bébé Inès contre elle."""
    cx, cy, z, r = DC.camera(lt, 1.12, [(0, 0, 0, 1.0, 0), (1, 0, -30, 1.08, 0)], gt, 0.3)

    def scene(c):
        plan(c, [(0.6, lambda c: studio(c, gt, True), dict(contour=2, flou=6)),
                 (1.0, lambda c: (PS.perso(c, 540, 2500, 1800, 'mere', 'triste', mains=[(420, 1500), (720, 1520)], t=gt, look=0.0, ombre=False, bob=False),
                                  bebe(c, 560, 1500, 1.6, '#F7C6D0', -6)), KW_PERSO)], cx, cy, z, r)
    souvenir(c, scene)


def s_confie(c, lt, gt):
    """Flashback de nuit sous la pluie : maman tend le bébé Noah au garagiste et à sa femme. La caméra recule."""
    cx, cy, z, r = DC.camera(lt, 3.6, [(0, 120, -60, 1.4, 0), (1, 0, 0, 1.0, 0)], gt, 0.4)
    tc = wt('CONFIÉ', 22.8)
    d = ease((gt - tc) / 1.2)
    bx, by = lerp(470, 640, d), lerp(1240, 1250, d)

    def scene(c):
        plan(c, [(0.6, lambda c: mur_garage_pluie(c, gt), dict(contour=2)),
                 (1.0, lambda c: (couple_garage(c, 790, 1720, 800, gt, -0.7, 'triste', True),
                                  PS.perso(c, 300, 1730, 820, 'mere', 'triste', mains=[(bx - 70, by + 10), (bx + 40, by + 20)], t=gt, look=0.8),
                                  bebe(c, bx, by, 0.75, '#BFD8F2', -12)), KW_PERSO)], cx, cy, z, r)
        pluie(c, gt)
    souvenir(c, scene)


def s_promesse(c, lt, gt):
    """Flashback : maman s'éloigne sous la pluie, de dos ; le couple reste dans la lumière de la porte."""
    cx, cy, z, r = DC.camera(lt, 1.8, [(0, 0, 0, 1.0, 0), (1, 0, 20, 0.95, 0)], gt, 0.3)
    xm = lerp(520, 240, lt / 1.8)

    def scene(c):
        plan(c, [(0.6, lambda c: mur_garage_pluie(c, gt), dict(contour=2)),
                 (0.8, lambda c: couple_garage(c, 790, 1600, 520, gt, 0.0, 'triste'), dict(contour=3, anim=True)),
                 (1.0, lambda c: (PS.perso(c, xm, 1950, 900, 'mere', 'triste', mains=[(xm - 90, 1450), (xm + 90, 1450)], t=gt, back=True)), KW_PERSO)], cx, cy, z, r)
        pluie(c, gt)
    souvenir(c, scene)
    tj = wt('JAMAIS', 27.3)
    if gt > tj - 0.1:
        titre(c, 'JAMAIS', 320, 130, '#FFFFFF', tj, gt)


def route(c, gt, y=1500):
    vgrad(c, skia.Rect.MakeLTRB(-3000, -3000, 4000, 3000), ['#8FC8F0', '#FFE6B8'])
    DC.nuages(c, gt, 380, 6, '#FFFFFF')
    O1.rue(c, gt, seed=30, y=y)


def s_samedi(c, lt, gt):
    """Flashback : la voiture rose de maman crachote et s'arrête ; caméra qui la suit puis s'immobilise."""
    u = clamp(lt / 2.2)
    xv = lerp(-200, 560, ease(u))
    cam = xv - 540
    tp = wt('PANNE', 30.7)
    fum = clamp((gt - wt('TOMBAIT', 29.8)) / 0.6)

    def scene(c):
        plan(c, [(0.3, lambda c: route(c, gt, 1300), dict(contour=2)),
                 (1.0, lambda c: voiture(c, xv, 1700, 1.2, '#C96B8A', 0, fum, gt), dict(contour=3, ombre=(14, 20, 10, 100), anim=True))],
             cam * 0.9, 0, 1.0)
    souvenir(c, scene)
    etiquette(c, 'SAMEDI', SAFE_CX, 330, 100, JAUNE, LINE, clamp((gt - wt('SAMEDI', 28.5) + 0.1) / 0.25), rot=-4)
    if gt > tp - 0.1:
        titre(c, 'EN PANNE', 1100, 110, ROUGE, tp, gt)


def s_meme(c, lt, gt):
    """Flashback : plan fixe sur le garage, la voiture rose est garée devant, capot ouvert."""
    cx, cy, z, r = DC.camera(lt, 1.5, [(0, 0, 0, 1.15, 0), (1, 40, 0, 1.05, 0)], gt, 0.2)

    def scene(c):
        plan(c, [(0.8, lambda c: garage_jour(c, gt), dict(contour=2)),
                 (1.0, lambda c: (voiture(c, 760, 1720, 1.1, '#C96B8A', 1.0), PS.perso(c, 360, 1720, 720, 'garagiste', 'fier', t=gt, look=0.6)), KW_PERSO)], cx, cy, z, r)
    souvenir(c, scene)
    titre(c, 'LE MÊME GARAGE', 300, 110, '#FFFFFF')


def s_moteur(c, lt, gt):
    """Flashback, plan moyen : maman et le garagiste penchés sur le moteur ; elle jette des regards de côté."""
    cx, cy, z, r = DC.camera(lt, 2.16, [(0, -60, 0, 1.25, 0), (1, 40, -30, 1.35, 0)], gt, 0.4)
    look = -0.9 if (gt % 1.6) > 0.9 else 0.4

    def scene(c):
        plan(c, [(0.6, lambda c: garage_jour(c, gt), dict(contour=2, flou=4)),
                 (1.0, lambda c: (PS.perso(c, 300, 1900, 950, 'mere', 'neutre', mains=[(420, 1350), (450, 1380)], t=gt, look=look),
                                  PS.perso(c, 820, 1900, 950, 'garagiste', 'neutre', mains=[(650, 1350), (690, 1380)], t=gt, look=-0.5),
                                  voiture(c, 560, 2000, 1.4, '#C96B8A', 1.0)), KW_PERSO)], cx, cy, z, r)
    souvenir(c, scene)


def s_jouer(c, lt, gt):
    """Flashback, par-dessus l'épaule de maman : la mise au point glisse vers les deux enfants qui jouent au ballon."""
    cx, cy, z, r = DC.camera(lt, 2.22, [(0, -40, 0, 1.0, 0), (1, 60, -20, 1.15, 0)], gt, 0.4)
    f = ease(lt / 0.9)
    bx = 540 + math.sin(gt * 3.5) * 170
    by = 1460 - abs(math.cos(gt * 3.5)) * 160

    def scene(c):
        plan(c, [(0.6, lambda c: garage_jour(c, gt), dict(contour=2, flou=lerp(2, 4, f))),
                 (0.9, lambda c: (PS.perso(c, 330, 1700, 430, 'ines_p', 'fier', mains=[(260, 1420), (410, 1380)], t=gt * 1.5, look=0.7),
                                  PS.perso(c, 760, 1710, 440, 'noah_p', 'fier', mains=[(680, 1380), (830, 1420)], t=gt * 1.5 + 1, look=-0.7),
                                  shape(c, oval(bx, by, 34, 34), '#FFFFFF', 5), c.drawCircle(bx, by, 14, P('#C2453A'))), dict(contour=4, ombre=(12, 16, 10, 100), flou=lerp(5, 0, f), anim=True)),
                 (1.4, lambda c: PS.perso(c, 1000, 2700, 1700, 'mere', 'fier', t=gt, back=True, ombre=False, bob=False), dict(contour=4, flou=lerp(0, 7, f), anim=True))],
             cx, cy, z, r)
    souvenir(c, scene)


def s_huit(c, lt, gt):
    """Accéléré : les enfants grandissent devant le mur, un trait de crayon par samedi. « 8 ANS »."""
    u = clamp(lt / 0.95)
    n = 1 + int(u * 7.99)
    hh = lerp(380, 640, u)

    def scene(c):
        mur_brique(c, -300, -300, 1400, 1600, '#C98A6A', 4)
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#6A5A4E'))
        for col, nom in ((0, 'INÈS'), (1, 'NOAH')):
            x0 = 470 + col * 140
            for j in range(n):
                y = 1600 - 380 - j * 34
                c.drawLine(x0 - 40, y, x0 + 40, y, P('#3A3A44', 'stroke', 6))
            text(c, nom, x0, 1560, 34, '#3A3A44')
        PS.perso(c, 280, 1760, hh, 'ines_p', 'fier', t=gt, look=0.3)
        PS.perso(c, 820, 1770, hh, 'noah_p', 'fier', t=gt + 1, look=-0.3)
    souvenir(c, scene)
    etiquette(c, f'{n} AN' + ('S' if n > 1 else ''), SAFE_CX, 320, 110, JAUNE, LINE, 1.0, rot=-3)


def s_expres(c, lt, gt):
    """Flashback, insert sous le capot : la main de maman coupe un fil en douce. « EXPRÈS »."""
    cx, cy, z, r = DC.camera(lt, 1.82, [(0, 40, 160, 1.3, 0), (1, 20, 160, 1.45, 0)], gt, 0.3)
    tc = wt('CASSÉ', 38.5)
    cut = gt > tc

    def moteur(c):
        vgrad(c, skia.Rect.MakeLTRB(-400, -400, W + 400, H + 400), ['#4A4A55', '#2A2A33'])
        shape(c, rrect(200, 700, 680, 520, 30), '#7A7A88', 8)
        for k in range(4):
            shape(c, rrect(260 + k * 150, 760, 110, 160, 16), '#9A9AA8', 5)
        shape(c, oval(300, 1350, 120, 120), '#5A5A66', 7)
        if cut:
            c.drawLine(120, 1100, 470, 1080, P('#C2453A', 'stroke', 16)); c.drawLine(560, 1080, 960, 1060, P('#C2453A', 'stroke', 16))
            for k in range(6):
                a = k * 1.05 + gt * 9
                c.drawLine(515, 1080, 515 + math.cos(a) * 60, 1080 + math.sin(a) * 60, P('#FFE58A', 'stroke', 6))
        else:
            c.drawLine(120, 1100, 960, 1060, P('#C2453A', 'stroke', 16))

    def main(c):
        o = 0 if cut else 20 * math.sin(gt * 10)
        c.save(); c.translate(520, 1090 + o)
        c.drawLine(0, 0, 230, 380, P('#E0A243', 'stroke', 30)); c.drawLine(0, 0, 330, 300, P('#E0A243', 'stroke', 30))
        c.drawLine(0, 0, 230, 380, P(LINE, 'stroke', 6)); c.drawLine(0, 0, 330, 300, P(LINE, 'stroke', 6))
        shape(c, oval(330, 420, 120, 90), '#F1D2BC', 7)
        shape(c, rrect(380, 440, 400, 170, 60), '#C96B8A', 7)
        c.restore()
    souvenir(c, lambda c: plan(c, [(0.8, moteur, dict(contour=2, anim=True)), (1.0, main, dict(contour=3, ombre=(16, 22, 10, 110), anim=True))], cx, cy, z, r))
    te = wt('EXPRÈS', 39.2)
    if gt > te - 0.1:
        titre(c, 'EXPRÈS', 330, 160, JAUNE, te, gt, rot=-4)


def s_sourire(c, lt, gt):
    """Flashback, gros plan : maman regarde ses deux enfants et sourit, une larme de joie."""
    cx, cy, z, r = DC.camera(lt, 1.02, [(0, 0, 0, 1.0, 0), (1, 0, -30, 1.08, 0)], gt, 0.3)

    def scene(c):
        plan(c, [(0.05, lambda c: vgrad(c, skia.Rect.MakeLTRB(-3000, -3000, 4000, 3000), ['#8FC8F0', '#FFE6B8']), None), (0.6, lambda c: garage_jour(c, gt), dict(contour=2, flou=6)),
                 (1.0, lambda c: PS.perso(c, 540, 2600, 1900, 'mere', 'fier', t=gt, look=-0.5, ombre=False, bob=False), KW_PERSO)], cx, cy, z, r)
        halo(c, 300, 900, 600, '#FFE7A0', 120)
    souvenir(c, scene)


def s_seul(c, lt, gt):
    """Vue aérienne : toute la ville s'éteint, seul le garage reste en lumière."""
    u = lt / 2.54
    m = HM.matrice_vue(1500, -1500, lerp(0.55, 0.8, ease(u)), lerp(-25, 15, u), lerp(0.7, 0.9, u), 540, 1050)
    ville_ciel(c, m, gt, 'seul2')
    sx, sy, k = HM.projette(m, 1500, -1500)
    sh = skia.Paint(AntiAlias=True)
    sh.setShader(skia.GradientShader.MakeRadial((sx, sy - 40), 520, [K.col('#000000', 0), K.col('#140A20', 190)], [0.35, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), sh)
    halo(c, sx, sy - 40, 300, '#FFE7A0', 200)
    titre(c, 'LE SEUL ENDROIT', 300, 110, '#FFFFFF')
    tt = wt('TOUS', 42.9)
    if gt > tt - 0.1:
        titre(c, 'OÙ ELLE NOUS AVAIT', 1300, 90, '#FFFFFF', tt, gt)
        titre(c, 'TOUS LES DEUX', 1410, 110, JAUNE, tt, gt)


def s_apparue(c, lt, gt):
    """Retour au présent : grue qui descend sur Inès et Noah de dos, côte à côte ; l'ombre apparaît sur le mur."""
    cx, cy, z, r = DC.camera(lt, 2.22, [(0, 0, -260, 1.0, 0), (1, 0, 40, 1.12, 0)], gt, 0.4)
    a = apparition(lt, 0.5, 1.2)
    plan(c, [(1.0, lambda c: (mur_couchant(c), mains_ombre(c, gt, a, 0, 0)), dict(contour=0, anim=True)),
             (1.0, lambda c: (PS.perso(c, 380, 1880, 560, 'ines', 'triste', t=gt, back=True), PS.perso(c, 700, 1880, 560, 'noah', 'triste', t=gt, back=True)), KW_PERSO)],
         cx, cy, z, r)


def s_mains(c, lt, gt):
    """Le plan de l'affiche : l'ombre tend une main vers Inès, puis l'autre vers Noah ; lumière là où elles se touchent."""
    cx, cy, z, r = DC.camera(lt, 3.34, [(0, 0, 0, 1.0, 0), (1, 0, -40, 1.08, 0)], gt, 0.3)
    d1 = ease((gt - wt('MOI', 47.6) + 0.5) / 0.6)
    d2 = ease((gt - wt('LUI', 48.6) + 0.5) / 0.6)
    plan(c, [(1.0, lambda c: (mur_couchant(c), mains_ombre(c, gt, 1.0, d1, d2)), dict(contour=0, anim=True)),
             (1.0, lambda c: enfants_mains(c, gt, d1, d2), KW_PERSO),
             (1.0, lambda c: lueurs(c, d1, d2), None)], cx, cy, z, r)
    tu = wt('UNE', 47.2)
    if gt > tu - 0.1:
        titre(c, 'UNE VERS MOI', 300, 110, '#FFFFFF', tu, gt)
    tl = wt('UNE', 48.2)
    if gt > tl - 0.1:
        titre(c, 'UNE VERS LUI', 430, 110, JAUNE, tl, gt)


def s_fin(c, lt, gt):
    """Fin : le tableau se fige et s'assombrit, la question."""
    z = 1.08 + lt * 0.015
    plan(c, [(1.0, lambda c: (mur_couchant(c), mains_ombre(c, gt, 1.0, 1.0, 1.0)), dict(contour=0, anim=True)),
             (1.0, lambda c: enfants_mains(c, gt, 1.0, 1.0), KW_PERSO),
             (1.0, lambda c: lueurs(c, 1.0, 1.0), None)], 0, -40, z, 0)
    sh = skia.Paint(); sh.setColor(skia.Color(20, 10, 30, 140)); c.drawRect(skia.Rect.MakeWH(W, H), sh)
    titre(c, 'À SA PLACE…', 460, 120, '#FFFFFF')
    if gt > wt("T'AURAIS", 49.9) - 0.1:
        titre(c, "T'AURAIS FAIT QUOI ?", 600, 110, JAUNE, wt("T'AURAIS", 49.9), gt)
    if gt > wt('DIS-LE', 50.7) - 0.1:
        text(c, 'DIS-LE EN COMMENTAIRE', SAFE_CX, 820, 60, '#FFFFFF', LINE, 10, scale=back_out((gt - wt('DIS-LE', 50.7) + 0.1) / 0.25))


def _c(word, after=0, nth=1, d=0.05):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'left', False),
    (_c('CELLE', 4.6), s_carte, 'left', True),
    (_c('VOUS', 7.4), s_parle, 'left', True),
    (_c('IL', 9.5), s_noah, 'left', True),
    (_c('IL', 10.5), s_naissance, 'left', True),
    (_c('NOAH', 12), s_jumeau, 'left', True),
    (_c('MAMAN', 14.5), s_19ans, 'left', True),
    (_c('SANS', 16.8), s_argent, 'left', True),
    (_c('ELLE', 18.7), s_choisir, 'left', True),
    (_c('ELLE', 21.6), s_gardee, 'left', True),
    (_c('ELLE', 22.7), s_confie, 'left', True),
    (_c('ELLE', 26.3), s_promesse, 'left', True),
    (_c('MAIS', 28.1), s_samedi, 'left', True),
    (_c('TOUJOURS', 31.4), s_meme, 'left', True),
    (_c('ET', 32.9), s_moteur, 'left', True),
    (_c('ELLE', 35.1), s_jouer, 'left', True),
    (_c('PENDANT', 37.3), s_huit, 'left', True),
    (_c('ELLE', 38.3), s_expres, 'left', True),
    (_c('RIEN', 40.1), s_sourire, 'left', True),
    (_c("C'ÉTAIT", 41.1), s_seul, 'left', True),
    (_c('CE', 43.7), s_apparue, 'left', True),
    (_c('ELLE', 45.9), s_mains, 'left', True),
    (_c('À', 49.1), s_fin, 'left', True),
]


class Final(HZ.Final):
    pass


def build():
    ep = Final(HERE, V, PLAN, END, name='ombres_p2', cap_y=1280,
               key_y={'OMBRE', 'NOAH', 'FRÈRE', 'JUMEAU', 'GARAGE', 'SAMEDI', 'EXPRÈS', 'DEUX', 'MAINS', 'ENSEMBLE'},
               key_r={'ARGENT', 'PERSONNE', 'CHOISIR', 'JAMAIS', 'PANNE'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.05), (wt('UNE', 47.2) - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); cu = ep.cuts
    return [(0.0, L['wind'](4), 0.3), (0.3, 'sparkle', 0.5), (cu[1], 'whoosh', 0.3), (wt('CHOISI', 7.5), 'pop', 0.5),
            (cu[4], 'ting', 0.3), (wt('FRÈRE', 13), 'impact', 0.6), (wt('JUMEAU', 13.8), 'impact', 0.5),
            (cu[6], 'heartbeat', 0.3), (cu[8], 'heartbeat', 0.4), (cu[10], L['wind'](3.5), 0.35),
            (wt('PANNE', 30.7), L['thud'](), 0.4), (cu[15] + 0.2, 'pop', 0.3), (cu[16], 'scrub', 0.3), (wt('CASSÉ', 38.5), 'ding', 0.4),
            (cu[19], 'hum', 0.3), (cu[20] + 0.4, 'sparkle', 0.6), (wt('MOI', 47.6), 'sparkle', 0.5), (wt('LUI', 48.6), 'sparkle', 0.5),
            (wt("T'AURAIS", 49.9), 'ting', 0.5)]


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        n = len(PLAN)
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < n else END - 0.8 for i in range(n)]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        ep.apercu(ts)
        from PIL import Image
        cols, rows = 6, (len(ts) + 5) // 6
        s = Image.new('RGB', (cols * 220, rows * 391), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((220, 391)), ((i % cols) * 220, (i // cols) * 391))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
