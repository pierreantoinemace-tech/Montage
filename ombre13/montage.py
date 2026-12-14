"""LES OMBRES DE 13 ANS — vidéo unique. Ton ombre se réveille à 13 ans et devient ton combattant.
python3 montage.py apercu [t...] | rendu
"""
import importlib.util, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
_argv = sys.argv
sys.argv = sys.argv[:1]
_spec = importlib.util.spec_from_file_location('nuit1', os.path.join(ROOT, 'nuit', 'partie1', 'montage.py'))
NT = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(NT)
sys.argv = _argv
sys.path.insert(0, HERE)
import skia
import serie as S
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, back_out, LINE
import persos as PS
import couches as K
from couches import calque, halo, vgrad
import decor as DC
import betes as B

O1, HZ = NT.O1, NT.HZ
titre, etiquette, plan = O1.titre, O1.etiquette, O1.plan
JAUNE, ROUGE, SAFE_CX, KW_PERSO = O1.JAUNE, O1.ROUGE, O1.SAFE_CX, O1.KW_PERSO
souvenir, chaud, mur_brique = NT.souvenir, O1.chaud, O1.mur_brique
ORANGE = '#FF8A3C'
RANGS = {'C': '#9AA3B5', 'B': '#3D8BFF', 'A': '#A35BFF', 'S': '#FFC23A'}

PS.CAST['sami'] = dict(peau='#C68E6A', cheveux=('#1E1410', 'court'), haut=('#3F7D5A', 'cire', '#2F6648'), bas=('#4A4A5A', 'pantalon'),
                       chaussures='#E9E2D6', largeur=0.35, tete=0.2, iris='#5A3A22', taches=False)
PS.CAST['enzo'] = dict(peau='#F1D2BC', cheveux=('#E8C060', 'court'), haut=('#C2453A', 'bomber', '#FFFFFF'), bas=('#2E3550', 'jean'),
                       chaussures='#FFFFFF', largeur=0.37, tete=0.2, iris='#3A6AA8')
PS.CAST['lea'] = dict(peau='#F0C7A8', cheveux=('#6B3B24', 'longs'), haut=('#F2B33D', 'gilet', '#FFF3C4'), bas=('#34466E', 'jean'),
                      chaussures='#F4F4F4', largeur=0.33, tete=0.2, cils=True, iris='#3A7A5A', levres='#C2566A')
PS.CAST['mere_s'] = dict(peau='#C68E6A', cheveux=('#1E1410', 'chignon'), haut=('#B85A7A', 'gilet', '#F7EEDC'), bas=('#4A5A7A', 'jupe'),
                         chaussures='#5A2E22', largeur=0.31, cils=True, iris='#5A3A22', levres='#9A4A5A')
PS.CAST['kid1'] = dict(PS.CAST['enfant'], haut=('#3D8BFF', 'rayures', '#FFFFFF'), tete=0.2)
PS.CAST['kid2'] = dict(PS.CAST['ines_p'], tete=0.2) if 'ines_p' in PS.CAST else dict(PS.CAST['lea'], haut=('#E8553E', 'rayures', '#FFFFFF'))
PS.CAST['kid3'] = dict(PS.CAST['client'], tete=0.2, largeur=0.36)
PS.CAST['heraut'] = dict(PS.CAST['maire'], haut=('#7A2E8C', 'gilet', '#FFC23A'))


def _fix(words):
    m = {'NOMBRE': 'OMBRE', 'RENDS': 'RANG', 'REND': 'RANG', 'BAIES': 'B', 'SANNY': 'SAMI', 'BALAIS': 'BALAIE', 'BOUGAIENT': 'BOUGEAIENT',
         "D'AIL": "D'AILE", 'REINE': 'ARÈNE', 'CELLE': 'CELLES', "S'ÉRANCÉES": 'RANG C', 'LOUPS': 'LOUP', 'S': 'S', 'FORT': 'FORFAIT'}
    out = []
    for w in words:
        w['t'] = m.get(w['t'], w['t'])
        if w['t'] == 'FAIT' and out and out[-1]['t'] == 'FORFAIT':
            out[-1]['e'] = w['e']; continue
        if w['t'] == "N'A" and 85.9 < w['s'] < 86.3:
            w['t'] = 'A'
        if w['t'].strip(' «»"') == '':
            continue  # guillemets et ponctuation isolés : pas de mot vide dans les sous-titres
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix_fn=_fix)
wt = V.wt
END = round(V.end + 1.6, 2)


# ------------------------------------------------------------------ décors
def ciel_jour(c, gt, soleil=(820, 260)):
    vgrad(c, skia.Rect.MakeLTRB(-3000, -3000, 4000, 3000), ['#5FA8E8', '#9FD0F2', '#E8F4FA'])
    halo(c, soleil[0], soleil[1], 380, '#FFF3C4', 200)
    c.drawCircle(soleil[0], soleil[1], 90, P('#FFF8D8'))
    DC.nuages(c, gt, 420, 3, '#FFFFFF')


def facade_pierre(c, x, y, w, h, coul, toit, seed=0):
    rnd = random.Random(seed)
    shape(c, rrect(x, y - h, w, h, 4), coul, 6)
    for k in range(int(h // 60)):
        for j in range(int(w // 110) + 1):
            c.drawRect(skia.Rect.MakeXYWH(x + j * 110 + (k % 2) * 55, y - h + k * 60, 100, 52), P(K.teinte(coul, rnd.uniform(-0.06, 0.05))))
    c.drawRect(skia.Rect.MakeXYWH(x, y - h, w, h), P(LINE, 'stroke', 6))
    shape(c, poly([(x - 20, y - h), (x + w + 20, y - h), (x + w / 2, y - h - 160)]), toit, 6)
    for k in range(int((h - 200) // 210)):
        for j in range(2):
            fx, fy = x + w * (0.18 + j * 0.44), y - h + 60 + k * 210
            shape(c, rrect(fx, fy, w * 0.26, 130, 40), '#3A4A6A', 5)
            shape(c, rrect(fx - 8, fy + 120, w * 0.26 + 16, 18, 4), K.teinte(coul, -0.2), 4)
            if rnd.random() < 0.5:
                DC.pot(c, fx + w * 0.13, fy + 120, 0.5, rnd.choice(('#FF8FB1', '#FFC94A', '#E8553E')))


def place(c, gt, estrade=True, banniere=True):
    """La grande place de la cérémonie : façades de pierre, fanions, estrade, bannière."""
    ciel_jour(c, gt)
    rnd = random.Random(3)
    x = -700
    while x < 1800:
        w = rnd.uniform(300, 400); hh = rnd.uniform(900, 1200)
        facade_pierre(c, x, 1400, w, hh, rnd.choice(('#E8D8B8', '#D8C0A0', '#E0C8A8', '#C8B8A0')), rnd.choice(('#8C4A3C', '#6A4A5A', '#4A5A7A')), int(x))
        x += w + 10
    for k in range(3):
        DC.guirlande(c, -400 + k * 700, 300 + k * 700, 420 + k * 40, gt, 9)
    c.drawRect(skia.Rect.MakeLTRB(-3000, 1400, 4000, 3000), P('#C9B08A'))
    for k in range(-10, 20):
        c.drawLine(k * 120, 1400, k * 160 - 600, 3000, P('#B89C78', 'stroke', 4))
    if estrade:
        shape(c, rrect(140, 1300, 800, 160, 10), '#8C5A3C', 7)
        for k in range(6):
            c.drawLine(140 + k * 160, 1300, 140 + k * 160, 1460, P('#6E4430', 'stroke', 5))
        shape(c, rrect(180, 1290, 720, 26, 6), '#C2453A', 5)
    if banniere:
        shape(c, rrect(170, 520, 740, 150, 14), '#2E3550', 7)
        text(c, 'CÉRÉMONIE DES OMBRES', 540, 620, 66, '#FFC23A')


def foule(c, gt, y, n=9, emo='fier', seed=1, h=520, x0=-200, x1=1280, dos=False, bras=0.0):
    rnd = random.Random(seed)
    qui = ['voisin', 'client', 'mamie2', 'oncle', 'kid1', 'kid3', 'boulanger', 'vendeuse']
    pts = sorted([(x0 + (x1 - x0) * (k + rnd.uniform(-0.2, 0.2)) / max(1, n - 1), rnd.uniform(-30, 30)) for k in range(n)], key=lambda p: p[1])
    for k, (x, dy) in enumerate(pts):
        q = qui[(k + seed) % len(qui)]
        if q not in PS.CAST:
            q = 'voisin'
        hh = h * rnd.uniform(0.85, 1.05)
        m = None
        if bras > 0:
            up = abs(math.sin(gt * 7 + k)) * 60
            m = [(x - hh * 0.25, y + dy - hh * 0.75 - up * bras), (x + hh * 0.25, y + dy - hh * 0.78 - (60 - up) * bras)]
        PS.perso(c, x, y + dy, hh, q, emo, mains=m, t=gt + k, look=rnd.uniform(-0.5, 0.5), back=dos, ombre=False)


def marche(c, gt):
    """Le marché couvert au crépuscule : étals, auvents, cageots, lanternes."""
    vgrad(c, skia.Rect.MakeLTRB(-1000, -1000, W + 1000, H + 1000), ['#5A3A5A', '#C9705A', '#F2A060'])
    c.drawRect(skia.Rect.MakeLTRB(-1000, -1000, W + 1000, 260), P('#3A2A3A'))
    for x in range(-900, 2000, 220):
        c.drawLine(x, -1000, x + 120, 260, P('#2A1E2A', 'stroke', 18))
    for k, x in enumerate((-300, 300, 900)):
        DC.auvent(c, x - 40, 700, 520, ['#C2453A', '#3F7D5A', '#3D6FA8'][k], '#F7EEDC')
        shape(c, rrect(x, 1100, 440, 260, 10), '#8C5A3C', 7)
        for j in range(5):
            coul = ['#E8553E', '#FFC94A', '#7AC25A', '#FF8FB1', '#F2B33D'][(j + k) % 5]
            for i in range(4):
                c.drawCircle(x + 50 + j * 80 + (i % 2) * 20, 1090 - i * 22, 24, P(coul)); c.drawCircle(x + 50 + j * 80 + (i % 2) * 20, 1090 - i * 22, 24, P(LINE, 'stroke', 4))
    for lx in (0, 600):
        c.drawLine(lx + 150, 260, lx + 150, 520, P(LINE, 'stroke', 5))
        shape(c, rrect(lx + 115, 520, 70, 100, 20), '#FFC94A', 5)
        halo(c, lx + 150, 570, 260, '#FFD27A', 160)
    c.drawRect(skia.Rect.MakeLTRB(-1000, 1360, W + 1000, H + 1000), P('#8C7A6A'))
    for k in range(9):
        c.drawPath(oval(-100 + k * 160, 1600 + (k % 3) * 90, 40, 12), P('#5A4A3A', a=120))  # feuilles / déchets


def balai(c, x0, y0, x1, y1):
    c.drawLine(x0, y0, x1, y1, P('#8C5A3C', 'stroke', 16)); c.drawLine(x0, y0, x1, y1, P(LINE, 'stroke', 4))
    dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy) or 1
    shape(c, poly([(x1 - 50, y1), (x1 + 50, y1), (x1 + 70 + dx / n * 120, y1 + dy / n * 120), (x1 - 70 + dx / n * 120, y1 + dy / n * 120)]), '#E0C060', 5)


def arene(c, gt, soleil=True, ombres_a=1.0):
    """L'arène du tournoi : gradins en arc, foule colorée, piliers, oriflammes, sable."""
    ciel_jour(c, gt, (860, 200))
    for k in range(7):  # gradins
        y = 380 + k * 120
        shape(c, poly([(-800, y + 40), (1880, y + 40), (1880, y + 140), (-800, y + 140)]), K.teinte('#C8B090', -0.04 * k), 5)
        rnd = random.Random(k)
        for j in range(34):
            x = -760 + j * 80 + rnd.uniform(-10, 10)
            col = rnd.choice(('#E8553E', '#3D6FA8', '#FFC94A', '#7AC25A', '#B85A7A', '#F4F4F4', '#2E3550'))
            hy = y + 20 + math.sin(gt * 6 + j + k) * 4 * soleil
            c.drawCircle(x, hy, 22, P('#E2B592' if j % 3 else '#C68E6A'))
            shape(c, rrect(x - 26, hy + 18, 52, 48, 16), col, 4)
    for x in (-120, 360, 820, 1300):  # piliers
        shape(c, rrect(x - 50, 300, 100, 1200, 6), '#D8C8A8', 7)
        shape(c, rrect(x - 70, 280, 140, 50, 6), '#C8B898', 6)
        shape(c, poly([(x - 40, 340), (x + 40, 340), (x + 40, 600), (x, 560), (x - 40, 600)]), '#C2453A' if x % 2 else '#2E3550', 5)
    shape(c, rrect(-800, 1240, 2680, 260, 6), '#A8906C', 7)  # mur de l'arène
    c.drawRect(skia.Rect.MakeLTRB(-3000, 1500, 4000, 4000), P('#E2C890'))
    for k in range(-8, 18):
        c.drawLine(k * 140, 1500, k * 190 - 500, 4000, P('#D2B880', 'stroke', 4))
    if ombres_a > 0:  # ombres portées des piliers et des gradins sur le sable
        for x in (-120, 360, 820, 1300):
            c.drawPath(poly([(x - 50, 1500), (x + 50, 1500), (x - 260, 2600), (x - 420, 2600)]), P('#5A4060', a=int(90 * ombres_a)))
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1500, 4000, 1580), P('#5A4060', a=int(80 * ombres_a)))


def fiche(c, x, y, rang_txt, barre=0.0, ecrit=0.0, tampon=1.0):
    """La fiche du maire : parchemin, photo de Sami, tampon du rang."""
    c.save(); c.translate(x, y); c.rotate(-3)
    shape(c, rrect(-330, -420, 660, 840, 14), '#F4EAD0', 8)
    for k in range(8):
        c.drawLine(-280, -200 + k * 60, 280, -200 + k * 60, P('#D8C8A0', 'stroke', 3))
    text(c, 'FICHE D\'OMBRE', 0, -330, 56, '#5A3A26')
    text(c, 'NOM : SAMI', -270, -240, 44, '#3A2A20', align='left')
    text(c, 'ÂGE : 13 ANS', -270, -170, 44, '#3A2A20', align='left')
    if tampon > 0:
        c.save(); c.translate(0, 80); c.rotate(-8); sc = back_out(tampon); c.scale(sc, sc)
        shape(c, rrect(-250, -80, 500, 160, 20), None, 0)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-250, -80, 250, 80), 20, 20), P('#C2453A', 'stroke', 10))
        text(c, rang_txt, 0, 26, 64, '#C2453A')
        if barre > 0:
            c.drawLine(-200, 4, -200 + 400 * barre, -10, P('#1A1A2A', 'stroke', 14))
        c.restore()
    if ecrit > 0:
        clip = skia.Path(); clip.addRect(skia.Rect.MakeLTRB(-300, 170, -300 + 640 * ecrit, 330)); c.save(); c.clipPath(clip)
        text(c, 'RANG : AU-DESSUS DE S', 0, 280, 52, '#1A1A6A', font='anton')
        c.restore()
    c.restore()


def chambre_nuit(c, gt, coins=0.0):
    O1.chambre(c, gt, False, True)
    NT.nuit_voile(c, 0.55)
    if coins > 0:  # les coins de la chambre respirent… deux yeux s'ouvrent dans le noir
        for (x, y) in ((-60, 420), (1120, 1450)):
            k = 0.5 + 0.5 * math.sin(gt * 1.3)
            p = skia.Paint(AntiAlias=True)
            p.setShader(skia.GradientShader.MakeRadial((x, y), 380 + 60 * k, [K.col('#05030A', int(230 * coins)), K.col('#05030A', 0)]))
            c.drawCircle(x, y, 440, p)
        if (gt % 3.0) > 1.2:
            B.yeux(c, [(40, 520), (90, 520)], 8, '#FF6A3C', int(200 * coins))


# ------------------------------------------------------------------ plans
def enfant_ombre(c, x, fy, h, qui, bete, gt, rang, emo='fier', lt=0.0, cle='C'):
    """Un enfant de 13 ans et l'ombre qui se lève derrière lui."""
    u = ease(clamp(lt / 0.6))
    B.pied(c, x + 40, fy - 5, 260 * (0.6 + 0.4 * u))
    bete(c, x + 120, fy - 10, 1.25 * (0.4 + 0.6 * u), gt, int(235 * u))
    PS.perso(c, x - 100, fy, h, qui, emo, t=gt, look=0.6)


def s_hook(c, lt, gt):
    """Accroche : un ado sur la place, son ombre se décolle du sol et devient un loup aux yeux bleus. Poussée lente."""
    cx, cy, z, r = DC.camera(lt, 5.4, [(0, 0, 80, 1.0, 0), (1, 40, -60, 1.25, 0)], gt, 0.5)
    u = ease(clamp((lt - 0.2) / 1.6))

    def scene(c):
        PS.perso(c, 330, 1860, 900, 'sami', 'choc', t=gt, look=0.8, blink=False)
    plan(c, [(0.6, lambda c: place(c, gt, False, False), dict(contour=2)),
             (1.0, lambda c: (B.pied(c, 520, 1850, 300), B.loup(c, 650, 1840, 1.9 * (0.3 + 0.7 * u), gt, int(240 * u))), None),
             (1.0, scene, KW_PERSO)], cx, cy, z, r)
    titre(c, 'À 13 ANS', 300, 110)
    titre(c, 'TON OMBRE SE RÉVEILLE', 420, 100, JAUNE)


def _rang(c, lettre, lt, gt):
    col = RANGS[lettre]
    sc = back_out(clamp(lt / 0.25))
    c.save(); c.translate(SAFE_CX, 330); c.scale(sc, sc); c.rotate(-4)
    shape(c, rrect(-200, -110, 400, 220, 40), col, 10)
    text(c, f'RANG {lettre}', 0, 40, 120, '#FFFFFF', LINE, 12)
    c.restore()


def s_rang(lettre, bete, qui, decor_k):
    def f(c, lt, gt):
        cx, cy, z, r = DC.camera(lt, 1.5, [(0, -40, 0, 1.0, 0), (1, 40, -30, 1.12, 0)], gt, 0.4)
        plan(c, [(0.6, lambda c: place(c, gt, True, False), dict(contour=2, flou=3)),
                 (1.0, lambda c: enfant_ombre(c, 420, 1900, 820, qui, bete, gt, lettre, lt=lt), dict(contour=4, anim=True))], cx, cy, z, r)
        _rang(c, lettre, lt, gt)
    return f


s_rangC = s_rang('C', B.loup, 'kid1', 0)
s_rangB = s_rang('B', B.lion, 'kid3', 1)
s_rangA = s_rang('A', lambda c, x, y, s, t, a: B.dragon(c, x + 60, y, s * 0.55, t, a, 0.8, '#A35BFF', '#D8A0FF'), 'kid2', 2)


def s_rangS(c, lt, gt):
    """Le plus grand dragon : contre-plongée, ailes immenses qui couvrent le ciel."""
    cx, cy, z, r = DC.camera(lt, 2.08, [(0, 0, 120, 1.15, -3), (1, 0, -40, 1.0, 2)], gt, 0.5)
    u = ease(clamp(lt / 0.8))
    plan(c, [(0.4, lambda c: ciel_jour(c, gt), None),
             (1.0, lambda c: B.dragon(c, 480, 1950, 1.55, gt, int(240 * u), u, '#FFC23A', '#FFE07A'), None),
             (1.0, lambda c: PS.perso(c, 300, 2000, 700, 'kid1', 'fier', t=gt, look=0.5), KW_PERSO)], cx, cy, z, r)
    _rang(c, 'S', lt, gt)


def s_etmoi(c, lt, gt):
    """« Et moi ? » : Sami de dos, minuscule au milieu de la place vide ; arrêt sur image, il se retourne vers nous."""
    cx, cy, z, r = DC.camera(lt, 1.24, [(0, 0, 0, 1.0, 0), (1, 0, -40, 1.15, 0)], gt, 0.3)
    plan(c, [(0.6, lambda c: place(c, gt, True), dict(contour=2)),
             (1.0, lambda c: PS.perso(c, 540, 1900, 760, 'sami', 'choc', t=gt, look=0.0, back=lt < 0.6), KW_PERSO)], cx, cy, z, r)
    titre(c, 'ET MOI ?', 330, 140, JAUNE)


def s_sami(c, lt, gt):
    """Sami se présente, plan taille, rue de son quartier."""
    cx, cy, z, r = DC.camera(lt, 0.88, [(0, 0, 0, 1.05, 0), (1, 0, -30, 1.12, 0)], gt, 0.3)
    plan(c, [(0.6, lambda c: place(c, gt, False, False), dict(contour=2, flou=4)),
             (1.0, lambda c: PS.perso(c, 540, 2250, 1300, 'sami', 'fier', t=gt, look=0.0), KW_PERSO)], cx, cy, z, r)
    etiquette(c, 'SAMI, 13 ANS', SAFE_CX, 300, 80, JAUNE, LINE, clamp((gt - wt('SAMI', 12.8) + 0.1) / 0.25), rot=-3)


def s_mere(c, lt, gt):
    """Maman malade au lit ; la caméra glisse sur les boîtes de médicaments."""
    cx, cy, z, r = DC.camera(lt, 1.2, [(0, -80, 0, 1.1, 0), (1, 40, -20, 1.18, 0)], gt, 0.3)

    def lit(c):
        O1.chambre(c, gt, False, True)
        DC.lit(c, 300, 1520, 760)
    plan(c, [(0.7, lit, dict(contour=2)),
             (1.0, lambda c: (PS.perso(c, 560, 2400, 1300, 'mere_s', 'triste', t=gt, look=0.3, blink=True, ombre=False, bob=False),
                              shape(c, rrect(-100, 1560, 1300, 600, 40), '#F4EEE0', 7)), dict(contour=3, anim=True))], cx, cy, z, r)
    for k, x in enumerate((820, 900, 970)):
        shape(c, rrect(x, 1180 - k * 10, 60, 110, 8), ['#FFFFFF', '#E8F4FA', '#FFE7E0'][k], 4)
    NT.nuit_voile(c, 0.15)


def s_balai(c, lt, gt):
    """Sami balaie le marché au crépuscule, travelling latéral, feuilles qui volent."""
    cx, cy, z, r = DC.camera(lt, 2.46, [(0, -120, 0, 1.05, 0), (1, 80, -20, 1.1, 0)], gt, 0.4)
    sw = math.sin(gt * 5) * 60

    def sami(c):
        PS.perso(c, 520, 1900, 900, 'sami', 'triste', mains=[(470 + sw * 0.3, 1450), (560 + sw * 0.5, 1560)], t=gt, look=0.3)
        balai(c, 470 + sw * 0.3, 1440, 640 + sw, 1830)
    plan(c, [(0.7, lambda c: marche(c, gt), dict(contour=2)), (1.0, sami, KW_PERSO)], cx, cy, z, r)
    for k in range(5):
        u = (gt * 0.7 + k / 5) % 1
        c.drawPath(oval(lerp(560, 1100, u), 1800 - math.sin(u * 3.14) * 300, 18, 8), P('#C9A050', a=int(200 * (1 - u))))


def s_ceremonie(c, lt, gt):
    """Grue qui descend sur la place pleine à craquer ; Enzo monte sur l'estrade, sûr de lui."""
    cx, cy, z, r = DC.camera(lt, 2.3, [(0, 0, -300, 1.0, 0), (1, 0, 40, 1.05, 0)], gt, 0.4)
    plan(c, [(0.6, lambda c: place(c, gt), dict(contour=2)),
             (0.9, lambda c: PS.perso(c, 560, 1300, 640, 'enzo', 'fier', t=gt, look=-0.3), KW_PERSO),
             (1.2, lambda c: foule(c, gt, 2050, 8, 'fier', 2, 640, dos=True), dict(contour=3, flou=2))], cx, cy, z, r)
    etiquette(c, 'ENZO', SAFE_CX, 300, 80, ROUGE, LINE, clamp((gt - wt('ENZO', 18.3) + 0.1) / 0.25), rot=3)


def s_maternelle(c, lt, gt):
    """Flashback sépia : la cour de maternelle, petit Enzo qui se moque de petit Sami."""
    cx, cy, z, r = DC.camera(lt, 2.0, [(0, 0, 0, 1.0, 0), (1, 0, -30, 1.12, 0)], gt, 0.3)

    def scene(c):
        def cour(c):
            ciel_jour(c, gt)
            mur_brique(c, -400, 700, 1500, 1500, '#E0B48A', 3)
            shape(c, rrect(220, 760, 640, 130, 14), '#3D6FA8', 7); text(c, 'ÉCOLE MATERNELLE', 540, 850, 56, '#FFFFFF')
            for k, colr in enumerate(('#E8553E', '#FFC94A', '#7AC25A', '#3D8BFF')):
                DC.affiche_mur(c, 120 + k * 230, 1020, 150, 180, colr, (-6, 4, -3, 5)[k], k % 2)
            c.drawRect(skia.Rect.MakeLTRB(-3000, 1500, 4000, 3000), P('#C9B08A'))
            shape(c, poly([(820, 1500), (1100, 1180), (1160, 1180), (1160, 1500)]), '#E8553E', 6)  # toboggan
            c.drawLine(1160, 1180, 1160, 1600, P(LINE, 'stroke', 10)); c.drawLine(1260, 1180, 1260, 1600, P(LINE, 'stroke', 10))
            for k in range(4):
                c.drawLine(1160, 1260 + k * 90, 1260, 1260 + k * 90, P(LINE, 'stroke', 8))
            shape(c, oval(560, 1720, 40, 40), '#E8553E', 5)  # ballon
        plan(c, [(0.6, cour, dict(contour=2)),
                 (1.0, lambda c: (PS.perso(c, 300, 1800, 460, 'enzo', 'fier', mains=[(430, 1480), (200, 1600)], t=gt * 2, look=0.8),
                                  PS.perso(c, 760, 1810, 440, 'sami', 'triste', t=gt, look=-0.6)), KW_PERSO)], cx, cy, z, r)
    souvenir(c, scene)
    etiquette(c, 'MATERNELLE', SAFE_CX, 300, 64, '#FFFFFF', LINE, clamp(lt / 0.3), rot=-3)


def s_dragon_enzo(c, lt, gt):
    """Contre-plongée : l'ombre d'Enzo se lève derrière lui, déploie des ailes immenses. RANG S."""
    cx, cy, z, r = DC.camera(lt, 3.8, [(0, 0, 160, 1.1, 0), (0.5, 0, 0, 1.0, -2), (1, 30, -60, 1.08, 2)], gt, 0.6)
    u = ease(clamp(lt / 1.0)); ail = ease(clamp((lt - 0.6) / 1.0))
    plan(c, [(0.4, lambda c: place(c, gt, True), dict(contour=2, flou=2)),
             (1.0, lambda c: (B.pied(c, 560, 1960, 360), B.dragon(c, 460, 1960, 1.5 * (0.4 + 0.6 * u), gt, int(240 * u), ail, '#FF4A3C', '#FF5A3C', gueule=ail * (0.5 + 0.5 * math.sin(gt * 3)))), None),
             (1.0, lambda c: PS.perso(c, 300, 2050, 800, 'enzo', 'fier', t=gt, look=0.6), KW_PERSO)], cx, cy, z, r)
    ts = wt('S', 24.4)
    if gt > wt('RANG', 23.9) - 0.1:
        _rang(c, 'S', gt - wt('RANG', 23.9) + 0.1, gt)


def s_hurle(c, lt, gt):
    """La foule explose de joie, bras levés, confettis."""
    cx, cy, z, r = DC.camera(lt, 1.12, [(0, 0, 0, 1.0, -2), (1, 0, -20, 1.06, 2)], gt, 1.0)
    plan(c, [(0.6, lambda c: place(c, gt, False), dict(contour=2, flou=3)),
             (1.0, lambda c: foule(c, gt, 2000, 7, 'fier', 5, 760, bras=1.0), KW_PERSO)], cx, cy, z, r)
    rnd = random.Random(9)
    for k in range(40):
        x = rnd.uniform(0, W); y = (rnd.uniform(0, H) + gt * 600) % H
        c.save(); c.translate(x, y); c.rotate(gt * 200 + k * 30)
        c.drawRect(skia.Rect.MakeXYWH(-10, -5, 20, 10), P(rnd.choice(('#FFC23A', '#E8553E', '#3D8BFF', '#7AC25A'))))
        c.restore()


def s_lea(c, lt, gt):
    """Léa applaudit, gros plan, mise au point qui bascule sur Sami au premier plan qui la regarde."""
    cx, cy, z, r = DC.camera(lt, 2.74, [(0, 40, 0, 1.0, 0), (1, -40, -30, 1.12, 0)], gt, 0.4)
    f = ease(clamp((gt - wt('AMOUREUX', 28.5) + 0.4) / 0.6))
    cl = abs(math.sin(gt * 9))
    plan(c, [(0.6, lambda c: place(c, gt, False), dict(contour=2, flou=5)),
             (1.0, lambda c: PS.perso(c, 700, 2300, 1300, 'lea', 'fier', mains=[(640 - cl * 30, 1560), (760 + cl * 30, 1560)], t=gt, look=-0.3), dict(contour=4, flou=lerp(0, 6, f), anim=True)),
             (1.4, lambda c: PS.perso(c, 120, 2700, 1700, 'sami', 'fier', t=gt, look=0.8, back=False, ombre=False, bob=False), dict(contour=4, flou=lerp(7, 0, f), anim=True))], cx, cy, z, r)
    etiquette(c, 'LÉA', SAFE_CX, 300, 80, '#FF8FB1', LINE, clamp((gt - wt('LÉA', 26.6) + 0.1) / 0.25), rot=-3)
    if f > 0.3:
        for k in range(3):
            u = (gt * 0.8 + k / 3) % 1
            hx, hy = 300 + k * 60, 1100 - u * 400
            c.drawPath(_coeur(hx, hy, 30 * (1 - u * 0.3)), P('#FF5A7A', a=int(230 * (1 - u))))


def _coeur(x, y, s):
    p = skia.Path(); p.moveTo(x, y + s * 0.9)
    p.cubicTo(x - s * 1.6, y - s * 0.2, x - s * 0.6, y - s * 1.3, x, y - s * 0.4)
    p.cubicTo(x + s * 0.6, y - s * 1.3, x + s * 1.6, y - s * 0.2, x, y + s * 0.9); p.close()
    return p


def s_chaussette(c, lt, gt):
    """Le tour de Sami : plan serré au sol, son ombre se décolle… un petit bout noir qui remue, puis tombe."""
    t0 = wt('BOUGE', 30.4)
    if gt < t0 - 0.05:
        cx, cy, z, r = DC.camera(lt, 1.0, [(0, 0, 0, 1.0, 0), (1, 0, -30, 1.08, 0)], gt, 0.4)
        plan(c, [(0.6, lambda c: place(c, gt, True), dict(contour=2)),
                 (1.0, lambda c: PS.perso(c, 540, 1300, 620, 'sami', 'peur', t=gt, look=0.0, blink=False), KW_PERSO),
                 (1.2, lambda c: foule(c, gt, 2050, 7, 'neutre', 4, 640, dos=True), dict(contour=3, flou=2))], cx, cy, z, r)
        return
    l2 = gt - t0
    cx, cy, z, r = DC.camera(l2, 4.8, [(0, 0, 0, 1.0, 0), (1, 0, 0, 1.15, 0)], gt, 0.2)
    u = ease(clamp(l2 / 0.8))
    tombe = clamp((gt - wt('TOMBE', 34.3) + 0.1) / 0.3)

    def sol(c):
        c.drawRect(skia.Rect.MakeLTRB(-800, -800, W + 800, H + 800), P('#C9B08A'))
        shape(c, rrect(-200, 300, 1500, 1500, 0), '#8C5A3C', 0)
        for k in range(14):
            c.drawLine(-200, 360 + k * 110, 1300, 360 + k * 110, P('#6E4430', 'stroke', 6))
        for x in (330, 760):
            shape(c, rrect(x - 80, -200, 160, 650, 40), '#4A4A5A', 7)  # jambes de Sami
            shape(c, rrect(x - 110, 380, 220, 110, 50), '#E9E2D6', 7)  # baskets
    plan(c, [(1.0, sol, dict(contour=0)),
             (1.0, lambda c: (B.pied(c, 540, 1050, 200), c.save(), c.translate(540, 1050), c.rotate(85 * ease(tombe)), c.translate(-540, -1050),
                              B.chaussette(c, 540, 1050, 2.4 * (0.4 + 0.6 * u), gt, int(240 * u)), c.restore()), None)], cx, cy, z, r)
    titre(c, 'GROS COMME UNE CHAUSSETTE', 300, 80, '#FFFFFF') if gt > wt('CHAUSSETTE', 32.8) - 0.1 else None


def s_rire(c, lt, gt):
    """Toute la ville rit : plan penché, Enzo plié en deux au premier plan."""
    cx, cy, z, r = DC.camera(lt, 1.34, [(0, 0, 0, 1.0, -5), (1, 0, -20, 1.08, 4)], gt, 0.8)
    plan(c, [(0.6, lambda c: place(c, gt, True), dict(contour=2, flou=3)),
             (0.9, lambda c: foule(c, gt, 1900, 6, 'fier', 7, 600, x0=0, x1=1080, bras=0.3), dict(contour=3, flou=2)),
             (1.3, lambda c: PS.perso(c, 300, 2500, 1300, 'enzo', 'fier', mains=[(220, 1900), (400, 1850)], t=gt * 3, look=0.5, ombre=False), KW_PERSO)], cx, cy, z, r)
    for k in range(4):
        text(c, 'HA', 620 + (k % 2) * 220, 700 + k * 150, 90, '#FFFFFF', LINE, 9, rot=(-10, 8, -4, 12)[k], scale=0.8 + 0.2 * abs(math.sin(gt * 8 + k)))


def s_fiche(c, lt, gt):
    """Insert : la main du maire tamponne la fiche de Sami. « RANG : AUCUN »."""
    cx, cy, z, r = DC.camera(lt, 2.76, [(0, 0, 0, 1.0, 0), (1, 0, 0, 1.1, 0)], gt, 0.2)
    tp = clamp((gt - wt('AUCUN', 38.2) + 0.15) / 0.25)
    plan(c, [(1.0, lambda c: (c.drawRect(skia.Rect.MakeLTRB(-800, -800, W + 800, H + 800), P('#6E4A34')),
                              [c.drawLine(-800, y, W + 800, y + 60, P('#5E3E2A', 'stroke', 8)) for y in range(-800, H + 800, 90)],
                              fiche(c, 540, 780, 'RANG : AUCUN', tampon=tp)), dict(contour=0, anim=True))], cx, cy, z, r)


def s_entrainement(c, lt, gt):
    """Montage rapide sur un an : les saisons défilent derrière ; l'ombre fuit dans le coin du mur à chaque ordre."""
    cx, cy, z, r = DC.camera(lt, 4.66, [(0, 0, 0, 1.0, 0), (1, 0, -30, 1.08, 0)], gt, 0.3)
    sais = min(3, int(lt / 1.15))
    ciel_c = [['#7AC0F0', '#D8F0FA'], ['#F2B060', '#FFE0B0'], ['#B8C8D8', '#F4F7FA'], ['#8FD08A', '#E8F8D8']][sais]
    arbre = ['#5FA84A', '#E0883A', '#FFFFFF', '#7AC25A'][sais]

    def decor(c):
        vgrad(c, skia.Rect.MakeLTRB(-800, -800, W + 800, H + 800), ciel_c)
        mur_brique(c, 600, 500, 1600, 1600, '#B8906A', 2)
        shape(c, poly([(-200, 1600), (150, 900), (500, 1600)]), K.teinte(arbre, -0.2), 0)
        c.drawLine(150, 1600, 150, 1100, P('#6E4430', 'stroke', 40))
        c.drawCircle(150, 950, 260, P(arbre)); c.drawCircle(150, 950, 260, P(LINE, 'stroke', 6))
        c.drawRect(skia.Rect.MakeLTRB(-800, 1600, W + 800, H + 800), P('#FFFFFF' if sais == 2 else '#8CB86A'))
    ph = (gt * 1.7) % 1
    bx = lerp(420, 640, ease(clamp(ph * 2)))
    plan(c, [(0.7, decor, dict(contour=2, anim=True)),
             (1.0, lambda c: (B.chaussette(c, bx, 1820 - 20 * math.sin(ph * 6.28), 1.2 * (1 - 0.8 * clamp(ph * 2 - 1)), gt), PS.perso(c, 300, 1900, 820, 'sami', 'decide', mains=[(240, 1500), (480, 1380)], t=gt, look=0.7)), KW_PERSO)],
         cx, cy, z, r)
    etiquette(c, ['ÉTÉ', 'AUTOMNE', 'HIVER', 'PRINTEMPS'][sais], SAFE_CX, 300, 70, '#FFFFFF', LINE, 1.0, rot=-3)


def s_coins(c, lt, gt):
    """La nuit, la chambre : Sami dort ; dans les coins, le noir respire… deux yeux de braise s'ouvrent."""
    cx, cy, z, r = DC.camera(lt, 3.32, [(0, 0, 0, 1.0, 0), (1, -60, -40, 1.15, 0)], gt, 0.2)
    plan(c, [(1.0, lambda c: (chambre_nuit(c, gt, clamp(lt / 1.0)), DC.lit(c, 300, 1520, 720)), dict(contour=2, anim=True)),
             (1.0, lambda c: PS.perso(c, 480, 2300, 900, 'sami', 'neutre', t=gt, blink=True, ombre=False, bob=False), KW_PERSO),
             (1.0, lambda c: shape(c, rrect(-60, 1540, 1000, 500, 40), '#3D6FA8', 7), dict(contour=0))], cx, cy, z, r)
    NT.nuit_voile(c, 0.2)


def s_tournoi(c, lt, gt):
    """Le héraut du roi déroule le parchemin sur la place ; affiche du Grand Tournoi."""
    cx, cy, z, r = DC.camera(lt, 5.4, [(0, -60, 0, 1.0, 0), (0.5, 0, -20, 1.08, 0), (1, 60, -40, 1.15, 0)], gt, 0.3)

    def affiche(c):
        shape(c, rrect(620, 700, 420, 560, 10), '#F4EAD0', 8)
        text(c, 'GRAND', 830, 790, 60, '#7A2E8C'); text(c, 'TOURNOI', 830, 860, 60, '#7A2E8C'); text(c, 'DES OMBRES', 830, 930, 52, '#1A1A2A')
        B.dragon(c, 800, 1200, 0.42, gt, 230, 1.0, None, '#FF5A3C')
        text(c, 'PRIX : LE MÉDECIN', 830, 1230, 32, '#C2453A')
    plan(c, [(0.6, lambda c: place(c, gt, False, False), dict(contour=2)),
             (0.8, affiche, dict(contour=2)),
             (1.0, lambda c: PS.perso(c, 300, 2000, 1000, 'heraut', 'decide', mains=[(200, 1350), (440, 1330)], t=gt, look=0.3), KW_PERSO),
             (1.0, lambda c: (shape(c, rrect(190, 1300, 270, 360, 10), '#F4EAD0', 6), text(c, 'PAR ORDRE', 325, 1380, 34, '#5A3A26'), text(c, 'DU ROI', 325, 1430, 34, '#5A3A26')), dict(contour=0))],
         cx, cy, z, r)
    tm = wt('MÈRE', 51.9)
    if gt > tm - 0.1:
        titre(c, 'SAUVER MA MÈRE', 330, 110, JAUNE, tm, gt)


def s_forfait(c, lt, gt):
    """L'arène : ses adversaires se tordent de rire et jettent l'éponge ; le tableau des matchs se remplit."""
    cx, cy, z, r = DC.camera(lt, 4.32, [(0, 0, 0, 1.05, 0), (1, 0, -30, 1.12, 0)], gt, 0.5)
    plan(c, [(0.6, lambda c: arene(c, gt), dict(contour=2)),
             (1.0, lambda c: (PS.perso(c, 760, 2000, 760, 'kid3', 'fier', mains=[(680, 1500), (860, 1480)], t=gt * 3, look=-0.6),
                              PS.perso(c, 280, 2000, 700, 'sami', 'choc', t=gt, look=0.6), B.chaussette(c, 420, 2000, 0.8, gt)), KW_PERSO)], cx, cy, z, r)
    # tableau du tournoi
    c.save(); c.translate(540, 520)
    shape(c, rrect(-400, -150, 800, 320, 20), '#2E3550', 7)
    n = 1 + int(clamp(lt / 3.6) * 3)
    for k, lab in enumerate(('1/4', '1/2', 'FINALE')):
        col = VERT if k < n else '#5A6080'
        shape(c, rrect(-370 + k * 250, -60, 220, 120, 16), col, 5)
        text(c, lab, -260 + k * 250, 20, 46, '#FFFFFF')
    c.restore()
    if gt > wt('FORFAIT', 55.1) - 0.1:
        etiquette(c, 'FORFAIT', SAFE_CX, 860, 70, ROUGE, LINE, clamp((gt - wt('FORFAIT', 55.1) + 0.1) / 0.25), rot=-6)


VERT = '#3FB950'


def s_face(c, lt, gt):
    """Plan large de western : l'arène, Sami minuscule face à Enzo et son dragon immense."""
    cx, cy, z, r = DC.camera(lt, 2.08, [(0, 0, 0, 1.0, 0), (1, 0, -20, 1.06, 0)], gt, 0.3)
    plan(c, [(0.6, lambda c: arene(c, gt), dict(contour=2)),
             (1.0, lambda c: (B.pied(c, 820, 1920, 260), B.dragon(c, 900, 1900, 1.1, gt, 240, 1.0, '#FF4A3C', '#FF5A3C')), None),
             (1.0, lambda c: (PS.perso(c, 860, 1920, 640, 'enzo', 'fier', t=gt, look=-0.8), PS.perso(c, 200, 1960, 620, 'sami', 'decide', t=gt, look=0.8, poids=1)), KW_PERSO)],
         cx, cy, z, r)


def s_coup(c, lt, gt):
    """Le coup d'aile : tremblement, Sami projeté contre le mur, il glisse au sol."""
    tc = wt("D'AILE", 59.7)
    vol = ease(clamp((gt - tc + 0.1) / 0.35))
    sh = 30 * max(0, 1 - (gt - tc) / 0.5) if gt > tc else 0
    cx, cy, z, r = DC.camera(lt, 3.48, [(0, 0, 0, 1.0, 0), (1, -60, 0, 1.15, 0)], gt, 0.4)
    cx += math.sin(gt * 70) * sh; cy += math.cos(gt * 60) * sh
    x = lerp(540, 120, vol); y = lerp(1950, 1900, vol)

    def sami(c):
        c.save(); c.translate(x, y); c.rotate(lerp(0, -25, vol) if vol < 1 else -8); c.translate(-x, -y)
        PS.perso(c, x, y, 700, 'sami', 'peur' if vol < 1 else 'triste', mains=[(x - 200, y - 600), (x + 120, y - 650)] if vol < 1 else [(x - 160, y - 200), (x + 200, y - 180)], t=gt, look=0.6, blink=vol >= 1 and (gt % 2) < 1.6, ombre=False)
        c.restore()
    plan(c, [(0.6, lambda c: arene(c, gt), dict(contour=2)),
             (0.9, lambda c: B.dragon(c, 1100, 1900, 1.2, gt, 240, 1.0, '#FF4A3C', '#FF5A3C', gueule=1.0), None),
             (1.0, sami, KW_PERSO)], cx, cy, z, r)
    if 0 < vol < 1:
        for k in range(6):
            c.drawLine(x + 100 + k * 40, y - 700 + k * 90, x + 400 + k * 60, y - 700 + k * 90, P('#FFFFFF', 'stroke', 8, a=160))


def s_sors(c, lt, gt):
    """Très gros plan : Sami au sol, il pense à sa mère (surimpression), il murmure « Sors. »"""
    cx, cy, z, r = DC.camera(lt, 3.42, [(0, 0, 0, 1.0, 0), (1, 0, -80, 1.25, 0)], gt, 0.3)
    ts = wt('SORS', 65.0)
    plan(c, [(0.6, lambda c: arene(c, gt), dict(contour=2, flou=6)),
             (1.0, lambda c: PS.perso(c, 540, 2900, 2200, 'sami', 'triste' if gt < ts - 0.3 else 'colere', t=gt, look=0.0, blink=gt < wt('DIS', 63.5), ombre=False, bob=False), KW_PERSO)], cx, cy, z, r)
    mm = clamp((gt - wt('MÈRE', 62.8)) / 0.4) * clamp((wt('DIS', 63.5) + 0.3 - gt) / 0.3)
    if mm > 0:
        p = skia.Paint(); p.setAlphaf(0.45 * mm)
        c.saveLayer(None, p)
        PS.perso(c, 780, 1200, 700, 'mere_s', 'fier', t=gt, look=-0.5, ombre=False)
        c.restore()
    if gt > ts - 0.1:
        sh = skia.Paint(); sh.setColor(skia.Color(10, 6, 20, int(120 * clamp((gt - ts) / 0.3)))); c.drawRect(skia.Rect.MakeWH(W, H), sh)
        titre(c, '« SORS. »', 420, 170, '#FFFFFF', ts, gt)


def s_glisse(c, lt, gt):
    """Les ombres des gradins, des piliers, de la foule se décollent et rampent sur le sable vers Sami (yeux de braise)."""
    cx, cy, z, r = DC.camera(lt, 3.54, [(0, 0, 120, 1.0, 0), (1, 0, 60, 1.06, 0)], gt, 0.6)
    u = ease(clamp(lt / 3.3))
    src = ((-120, 1520), (360, 1520), (820, 1520), (1300, 1520), (100, 1560), (1000, 1560), (560, 1540))
    tx, ty = 540, 1840

    def ombres(c):
        for k, (x0, y0) in enumerate(src):
            v = clamp(u * 1.3 - k * 0.06)
            x = lerp(x0, tx, v); y = lerp(y0, ty, v)
            L = lerp(260, 120, v)
            ang = math.atan2(ty - y0, tx - x0)
            c.save(); c.translate(x, y); c.rotate(math.degrees(ang)); c.scale(1, 0.32)
            p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(-L * 1.6, -L * 0.7, L * 0.6, L * 0.7))
            B._fill(c, p, 225, flou=10)
            c.restore()
            if k % 2 == 0:
                B.yeux(c, [(x + 20, y - 6)], 6, '#FF6A3C', int(220 * v))
    plan(c, [(0.6, lambda c: arene(c, gt, ombres_a=1 - u), dict(contour=2, anim=True)),
             (1.0, ombres, None),
             (1.0, lambda c: PS.perso(c, 540, 1860, 420, 'sami', 'triste', mains=[(420, 1760), (660, 1770)], t=gt, look=0.0, ombre=False), KW_PERSO)], cx, cy, z, r)
    sh = skia.Paint(); sh.setColor(skia.Color(20, 10, 40, int(80 * u))); c.drawRect(skia.Rect.MakeWH(W, H), sh)



def s_aerien(c, lt, gt):
    """Plongée totale au-dessus de l'arène : toutes les ombres convergent en spirale vers le petit point qu'est Sami."""
    rot = lt * 18
    u = ease(clamp(lt / 2.0))
    c.save(); c.translate(540, 960); c.rotate(rot); c.scale(lerp(1.0, 1.25, u), lerp(1.0, 1.25, u)); c.translate(-540, -960)
    c.drawRect(skia.Rect.MakeLTRB(-1200, -1200, 2300, 3100), P('#B8A07A'))
    for k in range(8):
        rr = 1300 - k * 70
        c.drawCircle(540, 960, rr, P(K.teinte('#C8B090', -0.05 * k), 'stroke', 60))
        rnd = random.Random(k)
        for j in range(60):
            a = j / 60 * 6.283
            c.drawCircle(540 + math.cos(a) * rr, 960 + math.sin(a) * rr, 16, P(rnd.choice(('#E8553E', '#3D6FA8', '#FFC94A', '#7AC25A'))))
    c.drawCircle(540, 960, 700, P('#E2C890'))
    for k in range(10):
        a = k / 10 * 6.283 + u * 2.5
        d = lerp(680, 60, u)
        x, y = 540 + math.cos(a) * d, 960 + math.sin(a) * d
        p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(x - 90, y - 40, x + 90, y + 40))
        B._fill(c, p, 230, flou=10)
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(540 - 260 * u, 960 - 260 * u, 540 + 260 * u, 960 + 260 * u)); B._fill(c, p, int(230 * u), flou=20)
    c.drawCircle(540, 960, 16, P('#3F7D5A')); c.drawCircle(540, 948, 12, P('#C68E6A'))
    c.restore()


def s_tous(c, lt, gt):
    """Sami se relève au milieu d'un lac d'ombre ; ses yeux reflètent des braises. « Il était dans tous les coins. »"""
    cx, cy, z, r = DC.camera(lt, 2.96, [(0, 0, 60, 1.0, 0), (1, 0, -80, 1.2, 0)], gt, 0.5)
    u = ease(clamp(lt / 1.6))
    plan(c, [(0.6, lambda c: (arene(c, gt, ombres_a=0), NT.nuit_voile(c, 0.45)), dict(contour=2)),
             (1.0, lambda c: (B._fill(c, (lambda p: (p.addOval(skia.Rect.MakeLTRB(-300, 1750, 1380, 2250)), p)[1])(skia.Path()), 240, flou=18),
                              [B.yeux(c, [(x, y)], 7, '#FF6A3C', 220) for (x, y) in ((120, 1900), (900, 1880), (300, 2100), (760, 2150))]), None),
             (1.0, lambda c: PS.perso(c, 540, 2050, lerp(700, 900, u), 'sami', 'decide', t=gt, look=0.0, blink=False, ombre=False), KW_PERSO)], cx, cy, z, r)
    tt = wt('TOUS', 73.4)
    if gt > tt - 0.1:
        titre(c, 'DANS TOUS LES COINS', 330, 100, ORANGE, tt, gt)


def s_leve(c, lt, gt):
    """Le dragon noir se lève, silhouette sur un ciel de feu : il monte, déploie les ailes, ouvre des yeux de braise. Braises qui montent."""
    u = ease(clamp(lt / 2.2))
    ail = ease(clamp((lt - 1.3) / 1.5))
    cx, cy, z, r = DC.camera(lt, 5.74, [(0, 0, 200, 1.05, 0), (0.45, 0, 0, 1.0, -2), (1, 0, -40, 0.95, 2)], gt, 0.8)

    def ciel_feu(c):
        vgrad(c, skia.Rect.MakeLTRB(-3000, -3000, 4000, 3000), ['#3A1030', '#C2402A', '#FF9A3C', '#FFD27A'])
        halo(c, 600, 900, 900, '#FFE0A0', 200)
    s_ = 2.1
    plan(c, [(0.3, ciel_feu, None),
             (1.0, lambda c: B.dragon(c, 240, lerp(3300, 1780, u), s_, gt, 250, ail, '#FF8A20', '#FFB020', gueule=ail * 0.7), None),
             (0.9, lambda c: (arene(c, gt, ombres_a=0, soleil=False), NT.nuit_voile(c, 0.55)) if False else None, None),
             (1.2, lambda c: (PS.perso(c, 560, 2300, 640, 'sami', 'decide', t=gt, back=True, ombre=False)), KW_PERSO)], cx, cy, z, r)
    rnd = random.Random(3)
    for k in range(36):  # braises
        x = rnd.uniform(-100, W + 100); sp = rnd.uniform(150, 400)
        y = H + 50 - ((gt * sp + rnd.uniform(0, H)) % (H + 100))
        c.drawCircle(x + math.sin(gt * 2 + k) * 20, y, rnd.uniform(3, 7), P(rnd.choice(('#FFB020', '#FF6A20', '#FFE07A')), a=int(220 * u)))
    tf = wt('FEU', 79.6)
    if gt > tf - 0.2:
        titre(c, 'DES YEUX DE FEU', 300, 100, '#FFFFFF', tf - 0.1, gt)



def s_couche(c, lt, gt):
    """Le dragon d'Enzo se couche ; Enzo à genoux, bouche bée ; l'arène muette."""
    cx, cy, z, r = DC.camera(lt, 2.74, [(0, 0, 0, 1.0, 0), (1, 0, -30, 1.1, 0)], gt, 0.3)
    u = ease(clamp(lt / 1.0))

    def drag(c):
        c.save(); c.translate(700, 1950); c.scale(1, lerp(1, 0.55, u)); c.translate(-700, -1950)
        B.dragon(c, 700, 1950, 1.0, gt, 240, lerp(1, 0, u), '#FF4A3C', '#FF5A3C')
        c.restore()
    plan(c, [(0.6, lambda c: (arene(c, gt), NT.nuit_voile(c, 0.35)), dict(contour=2)),
             (0.9, drag, None),
             (1.0, lambda c: PS.perso(c, 380, lerp(1950, 2050, u), 760, 'enzo', 'choc', t=gt, look=-0.2, blink=False), KW_PERSO)], cx, cy, z, r)
    sh = skia.Paint(); sh.setColor(skia.Color(20, 10, 30, 60)); c.drawRect(skia.Rect.MakeWH(W, H), sh)


def s_soignee(c, lt, gt):
    """Le lendemain : maman debout, en pleine forme, serre Sami dans ses bras devant la fenêtre ensoleillée."""
    cx, cy, z, r = DC.camera(lt, 1.62, [(0, 0, 0, 1.05, 0), (1, 0, -30, 1.12, 0)], gt, 0.3)
    plan(c, [(0.6, lambda c: O1.chambre(c, gt, False, False), dict(contour=2, flou=3)),
             (1.0, lambda c: (PS.perso(c, 640, 2150, 1150, 'mere_s', 'fier', mains=[(420, 1500), (520, 1600)], t=gt, look=-0.6),
                              PS.perso(c, 380, 2200, 900, 'sami', 'fier', t=gt, look=0.7, blink=True)), KW_PERSO)], cx, cy, z, r)
    halo(c, 860, 500, 700, '#FFF3C4', 100)


def s_fiche2(c, lt, gt):
    """La fiche, de nouveau : la plume barre « AUCUN » et écrit « RANG : AU-DESSUS DE S »."""
    cx, cy, z, r = DC.camera(lt, 5.04, [(0, 0, 0, 1.0, 0), (1, 0, 0, 1.12, 0)], gt, 0.2)
    b = clamp((gt - wt('BARRÉ', 86.1) + 0.1) / 0.4)
    e = clamp((gt - wt('ÉCRIT', 87.4)) / 1.4)
    plan(c, [(1.0, lambda c: (c.drawRect(skia.Rect.MakeLTRB(-800, -800, W + 800, H + 800), P('#6E4A34')),
                              [c.drawLine(-800, y, W + 800, y + 60, P('#5E3E2A', 'stroke', 8)) for y in range(-800, H + 800, 90)],
                              fiche(c, 540, 780, 'RANG : AUCUN', barre=b, ecrit=e)), dict(contour=0, anim=True))], cx, cy, z, r)
    if e >= 1:
        halo(c, 540, 1060, 500, '#FFC23A', int(120 * clamp((gt - wt('ÉCRIT', 87.4) - 1.4) / 0.4)))


def s_fin(c, lt, gt):
    """Fin : Sami de face, derrière lui son ombre-dragon immense sur le mur de l'arène au couchant. La question."""
    cx, cy, z, r = DC.camera(lt, 4.6, [(0, 0, 0, 1.0, 0), (1, 0, -40, 1.08, 0)], gt, 0.3)
    plan(c, [(0.6, lambda c: (arene(c, gt, ombres_a=0), NT.nuit_voile(c, 0.3)), dict(contour=2)),
             (0.9, lambda c: B.dragon(c, 380, 2000, 2.2, gt, 240, 1.0, '#FF6A20', '#FF8A20'), None),
             (1.0, lambda c: PS.perso(c, 540, 2000, 800, 'sami', 'fier', t=gt, look=0.0), KW_PERSO)], cx, cy, z, r)
    sh = skia.Paint(); sh.setColor(skia.Color(10, 6, 20, 110)); c.drawRect(skia.Rect.MakeWH(W, H), sh)
    titre(c, 'ET TOI ?', 420, 140, '#FFFFFF')
    titre(c, 'TON OMBRE, CE SERAIT QUOI ?', 560, 80, JAUNE)
    td = wt('DIS-LE', 91.4)
    if gt > td - 0.1:
        text(c, 'DIS-LE EN COMMENTAIRE', SAFE_CX, 740, 60, '#FFFFFF', LINE, 10, scale=back_out((gt - td + 0.1) / 0.25))


def _c(word, after=0, nth=1, d=0.05):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'left', False),
    (_c('LES', 5.3), s_rangC, 'left', True),
    (_c('LES', 6.9), s_rangB, 'left', True),
    (_c('LES', 8.1), s_rangA, 'left', True),
    (_c('ET', 9.3), s_rangS, 'left', True),
    (_c('ET', 11.4), s_etmoi, 'left', True),
    (_c('JE', 12.6), s_sami, 'left', True),
    (_c('MA', 13.5), s_mere, 'left', True),
    (_c('ET', 14.3), s_balai, 'left', True),
    (_c('LE', 17.2), s_ceremonie, 'left', True),
    (_c('CELUI', 19.5), s_maternelle, 'left', True),
    (_c('SON', 21.5), s_dragon_enzo, 'left', True),
    (_c('TOUTE', 25.3), s_hurle, 'left', True),
    (_c('MÊME', 26.4), s_lea, 'left', True),
    (_c('MON', 29.2), s_chaussette, 'left', True),
    (_c('TOUTE', 35.0), s_rire, 'left', True),
    (_c('SUR', 36.3), s_fiche, 'left', True),
    (_c('ALORS', 39.1), s_entrainement, 'left', True),
    (_c('ET', 43.7), s_coins, 'left', True),
    (_c('PUIS', 47.0), s_tournoi, 'left', True),
    (_c('MES', 52.4), s_forfait, 'left', True),
    (_c('EN', 56.8), s_face, 'left', True),
    (_c('UN', 58.9), s_coup, 'left', True),
    (_c('JE', 62.3), s_sors, 'left', True),
    (_c('LES', 65.7), s_glisse, 'left', True),
    (_c('TOUTES', 69.3), s_aerien, 'left', True),
    (_c('IL', 71.4), s_tous, 'left', True),
    (_c('ELLE', 74.4), s_leve, 'left', True),
    (_c('LE', 80.1), s_couche, 'left', True),
    (_c('MA', 82.8), s_soignee, 'left', True),
    (_c('ET', 84.5), s_fiche2, 'left', True),
    (_c('ET', 89.5), s_fin, 'left', True),
]


class Final(HZ.Final):
    pass


def build():
    ep = Final(HERE, V, PLAN, END, name='ombre13', cap_y=1280,
               key_y={'OMBRE', 'DRAGON', 'DRAGONS', 'SAMI', 'LÉA', 'ENZO', 'CHAUSSETTE', 'COINS', 'FINALE', 'FEU', 'S'},
               key_r={'MALADE', 'AUCUN', 'RIGOLÉ', 'MUR', 'SORS', 'NOIR', 'TOMBE'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.05), (cu[len(PLAN) - 1] - 0.05, END + 1)]
    return ep


def events(ep):
    return []  # pas de bruitages : la musique sera ajoutée sur TikTok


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
