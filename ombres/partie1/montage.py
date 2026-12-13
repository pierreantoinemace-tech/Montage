"""LES OMBRES DU SOIR — Partie 1. Coupes franches, coucher de soleil, ombres des morts sur les murs.
python3 montage.py apercu [t...] | rendu
"""
import importlib.util, math, os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
ROOT = os.path.dirname(SERIE)
_argv = sys.argv
sys.argv = sys.argv[:1]
_spec = importlib.util.spec_from_file_location('horl1', os.path.join(ROOT, 'horloge', 'partie1', 'montage.py'))
HZ = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(HZ)
sys.argv = _argv
sys.path.insert(0, os.path.join(ROOT, 'horloge'))
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, back_out, LINE, ST
import persos as PS
import couches as K
from couches import calque, halo, vgrad
import monde as HM
sys.path.insert(0, SERIE)
import decor as DC

P1 = HZ.P1
titre, etiquette, plan, horloge_txt = P1.titre, P1.etiquette, P1.plan, HZ.horloge_txt
JAUNE, ROUGE, SAFE_CX, KW_PERSO = P1.JAUNE, P1.ROUGE, P1.SAFE_CX, P1.KW_PERSO
COUCHANT = ['#4A3F7A', '#E8807A', '#FFC98A']
OMBRE = '#2A1E3A'

PS.EXPRESSIF = True
PS.CAST['ines'] = dict(peau='#E9C3A6', cheveux=('#4A2A1A', 'longs'), haut=('#E8553E', 'bomber', '#FFF3C4'), bas=('#34466E', 'jean'),
                       chaussures='#F4F4F4', taches=True, largeur=0.35, tete=0.2, cils=True, iris='#3A7A5A')
PS.CAST['noah'] = dict(peau='#E9C3A6', cheveux=('#4A2A1A', 'court'), haut=('#3D6FA8', 'cire', '#2F5A8A'), bas=('#2F3E5C', 'jean'),
                       chaussures='#5A3A28', taches=True, largeur=0.35, tete=0.2, iris='#3A7A5A')
PS.CAST['mere'] = dict(peau='#F1D2BC', cheveux=('#4A2A1A', 'chignon'), haut=('#C96B8A', 'gilet', '#F7EEDC'), bas=('#2F5D5C', 'jupe'),
                       chaussures='#5A2E22', boucles='#F4F1E8', levres='#B8475A', cils=True, largeur=0.31)
PS.CAST['boulanger'] = dict(peau='#F0C7A8', cheveux=('#F4F1E8', 'chauve'), haut=('#FFFFFF', 'gilet', '#F7EEDC'), bas=('#C9B48A', 'pantalon'),
                            chaussures='#6B4226', moustache='#8A6A4A', ventre=True, largeur=0.42, joues=True)


def _fix(words):
    out = []
    skip = False
    for i, w in enumerate(words):
        if skip:
            skip = False
            continue
        if w['t'] == 'MA' and 27.0 < w['s'] < 27.5:  # « Un garage ! Ma mère… » : le « Un garage » a été avalé
            w['t'] = 'UN GARAGE !'; w['brk'] = True
            out.append(w)
            nx = words[i + 1]
            nx['t'] = 'MA MÈRE'
            out.append(nx); skip = True
            continue
        out.append(w)
    for w in out:
        if w['t'] == 'MA' and 8.2 < w['s'] < 8.5:
            w['t'] = 'LA'
    words[:] = out


V = S.Voix(HERE, fix={'MER': 'MAIRE', 'ALLÉ': 'ALLÉE', "D'ENFANTS": "D'ENFANT"}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 1.5, 2)


# ------------------------------------------------------------------ outils
def ciel(c, cols=COUCHANT, soleil=(800, 1150), r=150):
    vgrad(c, skia.Rect.MakeLTRB(-3000, -3000, 4000, 3000), cols)
    if soleil:
        halo(c, soleil[0], soleil[1], 900, '#FFC98A', 230)
        c.drawCircle(soleil[0], soleil[1], r, P('#FFE2A8'))


def chaud(c, a=90):
    p = skia.Paint(); p.setBlendMode(skia.BlendMode.kSoftLight); p.setColor(skia.Color(255, 150, 80, a))
    c.drawRect(skia.Rect.MakeWH(W, H), p)


def silhouette(c, fn, a=170, flou=2.5):
    """Ombre d'un mort sur un mur : la forme du perso, aplatie en violet sombre, légèrement floue."""
    p = skia.Paint()
    p.setColorFilter(skia.ColorFilters.Blend(K.col(OMBRE, a), skia.BlendMode.kSrcIn))
    p.setImageFilter(skia.ImageFilters.Blur(flou, flou))
    c.saveLayer(None, p); fn(c); c.restore()


def apparition(lt, t0=0.0, d=0.8):
    return ease((lt - t0) / d)


def mur_brique(c, x0, y0, x1, y1, coul='#C98A6A', seed=0):
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P(coul))
    rnd = random.Random(seed)
    y = y0; row = 0
    while y < y1:
        x = x0 - (row % 2) * 60
        while x < x1:
            c.drawPath(rrect(x + 3, y + 3, 114, 44, 4), P(K.teinte(coul, rnd.uniform(-0.1, 0.08))))
            x += 120
        y += 50; row += 1
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P(LINE, 'stroke', 6))


def facade(c, x, y, w, h, coul, toit, fen='#FFE7A0', seed=0):
    shape(c, poly([(x + w, y), (x + w + 40, y - 20), (x + w + 40, y - h - 20), (x + w, y - h)]), K.teinte(coul, -0.25), 6)
    shape(c, rrect(x, y - h, w, h, 6), coul, 6)
    shape(c, poly([(x - 14, y - h), (x + w + 14, y - h), (x + w + 44, y - h - 20), (x + w / 2 + 20, y - h - 140), (x + w / 2, y - h - 120)]), toit, 6)
    rnd = random.Random(seed)
    for k in range(int(h // 190)):
        for j in range(2):
            shape(c, rrect(x + w * (0.15 + j * 0.45), y - h + 50 + k * 190, w * 0.3, 110, 6), fen if rnd.random() < 0.5 else '#5A6A8A', 4)


def rue(c, gt, seed=3, y=1500):
    rnd = random.Random(seed)
    x = -600
    while x < 1700:
        w = rnd.uniform(260, 360); h = rnd.uniform(560, 900)
        facade(c, x, y, w, h, rnd.choice(HM.COUL_Q), rnd.choice(HM.TOITS), seed=int(x))
        x += w + 60
    c.drawRect(skia.Rect.MakeLTRB(-3000, y, 4000, 3000), P('#8C7A6A')); c.drawLine(-3000, y, 4000, y, P(LINE, 'stroke', 6))
    c.drawRect(skia.Rect.MakeLTRB(-3000, y + 90, 4000, y + 110), P('#E9E2D6'))


def garage(c, gt, ombre_mere=1.0, traits=False, noah=False, lt=0.0):
    """Le vieux garage : grand mur de briques, rideau de fer, enseigne, pneus, bidons."""
    mur_brique(c, -200, 300, 1300, 1600, '#C98A6A', seed=4)
    shape(c, rrect(620, 820, 520, 780, 6), '#8C8C9C', 7)  # rideau de fer
    for y in range(840, 1600, 46):
        c.drawLine(620, y, 1140, y, P('#6A6A7A', 'stroke', 5))
    shape(c, rrect(560, 640, 640, 140, 14), '#2E3550', 7)
    text(c, 'GARAGE', 880, 740, 100, '#FFC94A')
    for k in range(3):  # pneus
        shape(c, oval(150, 1540 - k * 70, 110, 40), '#2A2A2A', 6); c.drawPath(oval(150, 1540 - k * 70, 50, 16), P('#5A5A5A'))
    for k, x in enumerate((360, 440)):  # bidons
        shape(c, rrect(x, 1450, 70, 110, 8), ['#C2453A', '#3D6FA8'][k], 5)
    c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#6A5A4E')); c.drawLine(-3000, 1600, 4000, 1600, P(LINE, 'stroke', 6))
    if traits:
        traits_taille(c, 250, 1600, 1.0)
    if ombre_mere > 0:
        silhouette(c, lambda cc: PS.perso(cc, 430, 1600, 760, 'mere', 'fier', mains=[(330, 1130), (560, 1140)], t=0, ombre=False, bob=False), a=int(170 * ombre_mere))


def traits_taille(c, x, ysol, k=1.0, noms=True, zoom=1.0):
    """Deux colonnes de traits au crayon : INÈS et NOAH, mêmes dates, même taille."""
    for col, nom in ((0, 'INÈS'), (1, 'NOAH')):
        cx = x + col * 70 * k
        for j in range(8):
            y = ysol - 380 * k - j * 46 * k
            c.drawLine(cx - 22 * k, y, cx + 22 * k, y, P('#3A3A44', 'stroke', 3 * k))
        if noms:
            c.save(); c.translate(cx, ysol - 300 * k); c.rotate(-90)
            text(c, nom, 0, 0, 26 * k, '#3A3A44', align='left')
            c.restore()


# ------------------------------------------------------------------ la ville vue du ciel (2,5D)
_VILLE = None


def _ville_items():
    global _VILLE
    if _VILLE is None:
        rnd = random.Random(21)
        _VILLE = []
        for bx in range(-6, 7):
            for by in range(-9, 10):
                if (bx, by) in ((0, 0),):
                    continue
                for k in range(4):
                    x = bx * 300 + rnd.uniform(-80, 80)
                    y = by * 300 + rnd.uniform(-80, 80)
                    if rnd.random() < 0.18:
                        _VILLE.append(('arbre', x, y, rnd.uniform(20, 34)))
                    else:
                        _VILLE.append(('maison', x, y, rnd.uniform(46, 70), rnd.choice(HM.TOITS), rnd.choice(HM.COUL_Q)))
    return _VILLE


def sol_ville(c):
    c.drawRect(skia.Rect.MakeLTRB(-3000, -4000, 3000, 4000), P('#9CC47A'))
    for k in range(-10, 11):
        c.drawRect(skia.Rect.MakeLTRB(k * 300 + 120, -4000, k * 300 + 180, 4000), P('#D9CBB4'))
        c.drawRect(skia.Rect.MakeLTRB(-3000, k * 300 + 120, 3000, k * 300 + 180), P('#D9CBB4'))


def ville_ciel(c, m, gt, cle, chemin=None, ombres=0.0, marque=None):
    vgrad(c, skia.Rect.MakeLTRB(0, 0, W, H), COUCHANT)
    halo(c, 800, 300, 700, '#FFC98A', 200)
    c.save(); c.concat(m)
    K.calque_fixe(c, cle, sol_ville, contour=0, borne=skia.Rect.MakeLTRB(-3000, -4000, 3000, 4000))
    if chemin:
        pth = skia.Path(); pth.moveTo(*chemin[0])
        for q in chemin[1:]:
            pth.lineTo(*q)
        c.drawPath(pth, P('#FFC94A', 'stroke', 26))
        c.drawPath(pth, P(LINE, 'stroke', 6))
    c.restore()
    items = []
    for it in _ville_items():
        sx, sy, k = HM.projette(m, it[1], it[2])
        if k <= 0 or k > 3 or sx < -200 or sx > W + 200 or sy < -100 or sy > H + 400:
            continue
        items.append((sy, sx, k, it))
    items.sort(key=lambda e: e[0])
    rnd = random.Random(2)
    for sy, sx, k, it in items:
        if it[0] == 'arbre':
            HM._arbre_vol(c, sx, sy, it[3] * k * 1.6)
        else:
            HM._maison_vol(c, sx, sy, it[3] * k * 1.25, it[4], K.teinte(it[5], 0.1), 0.0)
            if ombres and rnd.random() < 0.35:  # petites ombres de morts sur les murs
                s = it[3] * k * 1.25
                c.save(); c.translate(sx - s * 0.15, sy - s * 0.15); c.scale(s / 300, s / 300)
                c.drawPath(oval(0, -150, 40, 40), P(OMBRE, a=int(160 * ombres)))
                c.drawPath(rrect(-50, -110, 100, 120, 30), P(OMBRE, a=int(160 * ombres)))
                c.restore()
    if marque:
        for (x, y, lab, colr) in marque:
            sx, sy, k = HM.projette(m, x, y)
            etiquette(c, lab, sx, sy - 120, 44, colr, LINE)
    chaud(c, 70)


# ------------------------------------------------------------------ décors enrichis
def rue_vivante(c, gt, seed=3, y=1500, lampes=True):
    rue(c, gt, seed, y)
    rnd = random.Random(seed + 50)
    for k, x in enumerate((-300, 420, 1150)):
        if lampes:
            DC.lampadaire(c, x, y + 40, 880)
    DC.pot(c, 230, y, 1.0, '#FF8FB1'); DC.pot(c, 820, y, 0.9, '#FFC94A')
    DC.chat(c, 640, y - 4, 0.7, gt)


def garage_complet(c, gt, ombre_mere=1.0, traits=False):
    garage(c, gt, ombre_mere, traits)
    DC.velo(c, 980, 1590, 0.8, '#3FA06B')
    DC.pot(c, 560, 1600, 0.8, '#FFC94A')
    shape(c, rrect(-150, 1420, 160, 180, 10), '#C2453A', 6)  # boîte à outils
    c.drawLine(-110, 1420, -60, 1380, P(LINE, 'stroke', 8)); c.drawLine(-60, 1380, -10, 1420, P(LINE, 'stroke', 8))
    DC.lampadaire(c, 1180, 1640, 1100)
    c.drawLine(-200, 560, 1300, 520, P(LINE, 'stroke', 5))  # fil électrique
    DC.affiche_mur(c, 120, 520, 160, 220, '#3D6FA8', -4, 1)


def ciel_vivant(c, gt, soleil=(880, 760), r=150):
    ciel(c, soleil=soleil, r=r)
    DC.nuages(c, gt, 420, 2)
    DC.oiseaux(c, gt, 5, 300, 3)


# ------------------------------------------------------------------ plans (caméra en mouvement, cadrages de cinéma)
def s_hook(c, lt, gt):
    """Travelling latéral lent le long d'une rue au couchant, puis poussée vers un mur où une ombre apparaît… sans personne."""
    cx, cy, z, r = DC.camera(lt, 4.0, [(0, -260, 40, 1.0, 0), (0.55, 40, 0, 1.08, 0), (1, 80, -40, 1.32, 0)], gt, 0.6)
    a = apparition(lt, 0.9, 1.4)

    def mur(c):
        mur_brique(c, -260, 200, 1360, 1600, '#D9A07A', 1)
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#6A5A4E')); c.drawLine(-3000, 1600, 4000, 1600, P(LINE, 'stroke', 6))
        DC.banc(c, 640, 1600, 460)
        DC.pot(c, 1180, 1600, 1.1, '#FF8FB1')
        DC.affiche_mur(c, 120, 640, 170, 230, '#E0A243', 5, 0)
    plan(c, [(0.05, lambda c: ciel_vivant(c, gt), None),
             (0.4, lambda c: rue_vivante(c, gt, seed=8, y=1300), dict(contour=2, voile=('#E8807A', 0.3))),
             (1.0, mur, dict(contour=2, ombre=(16, 22, 10, 100))),
             (1.0, lambda c: silhouette(c, lambda cc: PS.perso(cc, 420, 1600, 900, 'oncle', 'fier', mains=[(280, 950), (620, 900)], t=gt, ombre=False, bob=False), a=int(170 * a)), None),
             (1.8, lambda c: DC.lampadaire(c, 1500 - lt * 140, 1900, 1900, True), dict(contour=3, flou=6, anim=True))],
         cx, cy, z, r)
    chaud(c, 100)
    titre(c, 'LES MORTS', 260, 120)
    titre(c, 'REVIENNENT', 390, 130, JAUNE)


def s_couchant(c, lt, gt):
    """Plan drone : descente en orbite au-dessus de la ville, les ombres apparaissent sur les murs."""
    u = lt / 1.9
    m = HM.matrice_vue(0, lerp(300, 0, u), lerp(0.5, 0.75, ease(u)), lerp(-25, 5, u), lerp(0.5, 0.95, u), 540, 1100)
    ville_ciel(c, m, gt, 'ciel1', ombres=ease(u * 1.5))
    DC.oiseaux(c, gt, 4, 260, 9)
    sec = max(0, 600 - int(lt * 40))
    horloge_txt(c, f'{sec // 60}:{sec % 60:02d}', 300, 110, JAUNE)


def s_couple(c, lt, gt):
    """Gros plan sur la vieille dame émue… puis la caméra recule et révèle l'ombre de son mari qui danse sur le mur du café."""
    cx, cy, z, r = DC.camera(lt, 2.36, [(0, -230, -180, 2.3, 0), (0.35, -200, -150, 2.1, 0), (1, 0, 0, 1.0, 0)], gt, 0.4)

    def decor(c):
        mur_brique(c, -300, -600, 1400, 1600, '#E0B48A', 5)
        shape(c, rrect(180, 340, 720, 130, 14), '#3F7D5A', 7)
        text(c, 'CAFÉ DU PORT', 540, 430, 70, '#FFF3C4')
        DC.auvent(c, 120, 480, 840, '#3F7D5A', '#F7EEDC')
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#6A5A4E'))
        DC.table_cafe(c, 860, 1600)
        DC.guirlande(c, -200, 1300, 300, gt)
        DC.plante(c, 1150, 1600, 1.0)
    sway = math.sin(gt * 3) * 6

    def ombre(c):
        silhouette(c, lambda cc: (cc.save(), cc.rotate(sway), PS.perso(cc, 620, 1600, 900, 'oncle', 'fier', mains=[(470, 1000), (760, 880)], t=gt, ombre=False, bob=False), cc.restore()), a=170)

    def mamie(c):
        PS.perso(c, 250, 1900, 1050, 'mamie2', 'triste' if lt < 1.0 else 'fier', mains=[(170, 1360), (330, 1360)], t=gt, look=0.6)
    plan(c, [(0.6, decor, dict(contour=2)), (0.6, ombre, None), (1.0, mamie, KW_PERSO)], cx, cy, z, r)
    chaud(c, 90)


def s_boulangerie(c, lt, gt):
    """Panoramique rapide le long de la file d'ombres, qui finit sur le boulanger blasé."""
    cx, cy, z, r = DC.camera(lt, 2.68, [(0, -420, 0, 1.15, 0), (0.7, 160, 0, 1.15, 0), (1, 260, 60, 1.35, 0)], gt, 0.5)

    def decor(c):
        mur_brique(c, -800, -600, 1900, 1600, '#E8C8A0', 6)
        shape(c, rrect(120, 300, 840, 150, 14), '#8C4A3C', 7)
        text(c, 'BOULANGERIE', 540, 410, 80, '#FFE7A0')
        DC.auvent(c, 60, 450, 980, '#C2453A', '#F7EEDC')
        DC.vitrine_pain(c, -700, 700, 640, 520)
        DC.vitrine_pain(c, 1180, 700, 560, 520)
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#6A5A4E'))
        DC.velo(c, -350, 1590, 0.8, '#E0A243')

    def file(c):
        for k in range(13):
            x = -620 + k * 125 + (k % 2) * 20
            hh = 560 + (k * 37 % 120)
            silhouette(c, lambda cc, x=x, hh=hh, k=k: PS.perso(cc, x, 1600 - (k % 3) * 60, hh, ['voisin', 'mamie2', 'oncle', 'client'][k % 4], 'fier', t=gt + k, ombre=False, bob=False), a=140, flou=2)

    def boulanger(c):
        PS.perso(c, 900, 1950, 1000, 'boulanger', 'decide', mains=[(760, 1500), (1040, 1500)], t=gt, look=-0.6, blink=int(gt * 2) % 5 == 0)
    plan(c, [(0.6, decor, dict(contour=2)), (0.6, file, None), (1.0, boulanger, KW_PERSO)], cx, cy, z, r)
    chaud(c, 90)
    etiquette(c, '30 CLIENTS FIDÈLES', SAFE_CX, 280, 64, JAUNE, LINE, clamp(lt / 0.3), rot=-3)


def s_stade(c, lt, gt):
    """Grue : on descend de l'enseigne du stade jusqu'au bouchon de voitures (plongée)."""
    cx, cy, z, r = DC.camera(lt, 2.54, [(0, 0, -520, 1.25, 0), (1, 0, 200, 1.0, 0)], gt, 0.3)

    def stade(c):
        vgrad(c, skia.Rect.MakeLTRB(-600, -1200, W + 600, 900), COUCHANT)
        for x in (-80, 1160):  # projecteurs
            c.drawLine(x, 900, x, -700, P(LINE, 'stroke', 20))
            shape(c, rrect(x - 110, -800, 220, 120, 10), '#2E3550', 6)
            for j in range(3):
                c.drawCircle(x - 60 + j * 60, -740, 22, P('#FFF3C4'))
            halo(c, x, -740, 300, '#FFF3C4', 120)
        mur_brique(c, -300, 180, 1400, 900, '#B8A090', 7)
        text(c, 'STADE', 540, 330, 120, '#FFFFFF', LINE, 10)
        for k in range(14):
            x = -200 + k * 100
            silhouette(c, lambda cc, x=x, k=k: PS.perso(cc, x, 900, 400 + (k % 3) * 40, 'voisin', 'fier', mains=[(x - 60, 520 - math.sin(gt * 8 + k) * 30), (x + 60, 520 - math.cos(gt * 8 + k) * 30)], t=gt, ombre=False, bob=False), a=150, flou=1.5)
        c.drawRect(skia.Rect.MakeLTRB(-300, 900, 1400, 2600), P('#5A5A66'))
        for k in range(8):
            c.drawRect(skia.Rect.MakeXYWH(-300 + k * 240, 1490, 120, 16), P('#E9E2D6'))
        for row in range(5):
            for k in range(7):
                x = -260 + k * 230 + (row % 2) * 110 + math.sin(gt * 0.5 + row) * 6
                y = 1000 + row * 240
                coul = HM.TOITS[(k + row) % 6]
                shape(c, rrect(x, y, 190, 110, 30), coul, 6)
                shape(c, rrect(x + 40, y - 50, 110, 70, 20), K.teinte(coul, -0.2), 5)
                c.drawCircle(x + 175, y + 40, 12, P('#FFE7A0'))
                c.drawCircle(x + 10, y + 40, 10, P('#FF5A3C'))
    plan(c, [(1.0, stade, dict(contour=0))], cx, cy, z, r)
    chaud(c, 80)


def s_casino(c, lt, gt):
    """Plan penché (dutch angle) qui pivote et zoome sur l'ombre du maire, néons qui clignotent ; le portier est choqué."""
    cx, cy, z, r = DC.camera(lt, 2.42, [(0, 120, 0, 1.0, -9), (1, 0, -60, 1.22, 7)], gt, 0.4)

    def decor(c):
        vgrad(c, skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), ['#1E1440', '#4A2A6A'])
        mur_brique(c, -400, 400, 1500, 1600, '#6A3E6A', 8)
        shape(c, rrect(160, 200, 760, 180, 30), '#1A1030', 7)
        k = 0.5 + 0.5 * abs(math.sin(gt * 5))
        text(c, 'CASINO', 540, 340, 140, '#FF6FB1')
        halo(c, 540, 300, 520, '#FF6FB1', int(130 * k))
        for j in range(14):
            c.drawCircle(180 + j * 55, 400, 10, P('#FFE58A' if (j + int(gt * 6)) % 2 else '#8A6A3A'))
        shape(c, rrect(380, 1560, 320, 50, 6), '#C2453A', 5)  # tapis rouge
        for x in (-150, 1130):  # palmiers en pot
            DC.plante(c, x, 1600, 1.4)
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#3A2A3A'))

    def ombre(c):
        silhouette(c, lambda cc: PS.perso(cc, 540, 1600, 1000, 'maire', 'fier', mains=[(380, 1000), (720, 820 + math.sin(gt * 6) * 40)], t=gt, ombre=False, bob=False), a=180)
        for j in range(4):
            x = 720 + j * 60; y = 700 - ((gt * 300 + j * 80) % 300)
            c.drawCircle(x, y, 22, P(OMBRE, a=170))

    def portier(c):
        PS.perso(c, 960, 1980, 900, 'client', 'choc', t=gt, look=-0.8)
    plan(c, [(0.6, decor, dict(contour=2)), (0.6, ombre, None), (1.0, portier, KW_PERSO)], cx, cy, z, r)
    etiquette(c, "L'OMBRE DU MAIRE", SAFE_CX, 1120, 60, '#FF6FB1', LINE, clamp(lt / 0.3), rot=4)


def chambre(c, gt, neige=True, sombre=False):
    vgrad(c, skia.Rect.MakeLTRB(-500, -500, W + 500, H + 500), ['#F2DDB8', '#E2C496'])
    shape(c, rrect(560, 380, 420, 560, 10), '#9FC8E8' if not sombre else '#4A5A8A', 7)
    if neige:
        for k in range(30):
            x = 570 + (k * 53) % 400; y = 390 + ((gt * 60 + k * 37) % 540)
            c.drawCircle(x, y, 7, P('#FFFFFF'))
    c.drawLine(770, 380, 770, 940, P(LINE, 'stroke', 6)); c.drawLine(560, 660, 980, 660, P(LINE, 'stroke', 6))
    shape(c, rrect(520, 340, 500, 60, 10), '#C2453A', 6)  # rideau
    DC.affiche_mur(c, 160, 520, 200, 280, '#6A3E8C', -6, 0)
    DC.affiche_mur(c, 380, 470, 150, 200, '#3FA06B', 4, 1)
    DC.etagere(c, 60, 860, 420, gt)
    DC.guirlande(c, -100, 1180, 220, gt, 12)
    c.drawRect(skia.Rect.MakeLTRB(-500, 1500, W + 500, H + 500), P('#B8875A'))
    for x in range(-500, W + 500, 140):
        c.drawLine(x, 1500, x - 60, H + 500, P('#A0764A', 'stroke', 4))
    DC.lit(c, 300, 1520, 720)
    DC.lampe_bureau(c, 960, 1240)
    DC.plante(c, 1020, 1500, 0.9)


def s_ines(c, lt, gt):
    """Plan d'ensemble qui pousse lentement vers Inès (plan taille), petite respiration caméra."""
    cx, cy, z, r = DC.camera(lt, 1.52, [(0, 120, 100, 1.0, 0), (1, -60, -120, 1.35, 0)], gt, 0.5)

    def perso(c):
        PS.perso(c, 380, 1800, 1050, 'ines', 'fier', t=gt, look=0.4, blink=lt % 1.3 > 1.2)
    plan(c, [(0.6, lambda c: chambre(c, gt, False), dict(contour=2)), (1.0, perso, KW_PERSO)], cx, cy, z, r)
    chaud(c, 70)
    ti = wt('INÈS', 16.5)
    if gt > ti - 0.1:
        etiquette(c, 'INÈS', SAFE_CX, 280, 80, JAUNE, LINE, (gt - ti + 0.1) / 0.25, rot=-3)


def s_photo(c, lt, gt):
    """Plan d'insert : mise au point qui glisse de la bougie (premier plan) à la photo de maman."""
    cx, cy, z, r = DC.camera(lt, 1.58, [(0, 80, 40, 1.2, 0), (1, 0, 0, 1.45, 0)], gt, 0.3)
    f = lerp(0.0, 9.0, ease(lt / 1.2))  # la photo devient nette, la bougie devient floue

    def cadre(c):
        shape(c, rrect(270, 560, 540, 700, 20), '#C9A06A', 10)
        c.drawRect(skia.Rect.MakeXYWH(320, 610, 440, 600), P('#FFE6A6'))
        clip = skia.Path(); clip.addRect(skia.Rect.MakeXYWH(320, 610, 440, 600))
        c.save(); c.clipPath(clip, doAntiAlias=True)
        PS.perso(c, 540, 1700, 1100, 'mere', 'fier', t=0.6, look=0.0, ombre=False, bob=False)
        c.restore()
        c.drawRect(skia.Rect.MakeXYWH(320, 610, 440, 600), P(LINE, 'stroke', 6))
        shape(c, rrect(-200, 1260, 1500, 60, 6), '#8C5A3C', 6)

    def bougie(c):
        c.drawRect(skia.Rect.MakeXYWH(800, 1060, 80, 220), P('#F7EEDC')); c.drawRect(skia.Rect.MakeXYWH(800, 1060, 80, 220), P(LINE, 'stroke', 5))
        halo(c, 840, 1020, 240, '#FFD27A', 220); c.drawPath(oval(840 + math.sin(gt * 9) * 3, 1020, 16, 34), P('#FFC94A'))
        shape(c, oval(150, 1240, 120, 40), '#E8B4B8', 5)  # fleurs séchées
    plan(c, [(0.6, lambda c: chambre(c, gt), dict(contour=2, flou=6)), (1.0, cadre, dict(contour=3, ombre=(18, 26, 14, 120), flou=max(0.0, 9 - f), anim=True)),
             (1.4, bougie, dict(contour=3, flou=f, anim=True))], cx, cy, z, r)


def s_maison(c, lt, gt):
    """Plan fixe large et lent, comme au cinéma : le salon, le mur vide, Inès de dos qui attend. Seule la lumière bouge."""
    cx, cy, z, r = DC.camera(lt, 2.02, [(0, 0, 0, 1.0, 0), (1, 0, 0, 1.05, 0)], gt, 0.15)

    def salon(c):
        vgrad(c, skia.Rect.MakeLTRB(-400, -400, W + 400, H + 400), ['#E8C8A0', '#D9A87A'])
        for k in range(3):
            shape(c, rrect(100 + k * 300, 420, 200, 260, 8), ['#BFE3F2', '#FFE6A6', '#F2C9A0'][k], 6)
        DC.horloge_murale(c, 880, 300, 90, gt)
        dx = lt * 60
        p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
        p.setShader(skia.GradientShader.MakeLinear([(1000, 300), (300, 1500)], [K.col('#FFC98A', 160), K.col('#FFC98A', 0)]))
        c.drawPath(poly([(1100 - dx, 200), (1300 - dx, 200), (600 - dx, 1600), (200 - dx, 1600)]), p)
        shape(c, rrect(560, 1180, 520, 300, 60), '#8C4A5A', 7)
        shape(c, rrect(600, 1080, 440, 160, 60), '#A85A6E', 7)
        DC.plante(c, 80, 1500, 1.1)
        c.drawRect(skia.Rect.MakeLTRB(-400, 1500, W + 400, H + 400), P('#B8875A'))
        shape(c, oval(540, 1700, 380, 60), '#C96B6B', 5)  # tapis
        DC.chat(c, 860, 1180, 0.6, gt, '#E0A243')

    def perso(c):
        PS.perso(c, 300, 1900, 1050, 'ines', 'triste', mains=[(220, 1400), (380, 1400)], t=gt, back=True)
    plan(c, [(0.6, salon, dict(contour=2)), (1.0, perso, KW_PERSO)], cx, cy, z, r)
    chaud(c, 80)


def s_plage(c, lt, gt):
    """Panoramique de la mer jusqu'à Inès, seule sur la plage : aucune ombre."""
    cx, cy, z, r = DC.camera(lt, 1.76, [(0, -260, -60, 1.1, 0), (1, 120, 40, 1.05, 0)], gt, 0.4)

    def decor(c):
        ciel(c, soleil=(560, 1050), r=170)
        DC.nuages(c, gt, 500, 5)
        DC.mouettes(c, gt)
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1100, 4000, 1400), P('#4A6A9A'))
        for k in range(6):
            c.drawLine(-600, 1140 + k * 40, 1700, 1140 + k * 40, P('#FFC98A', 'stroke', 4, a=120))
        DC.ponton(c, 1150, gt)
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1400, 4000, 3000), P('#E8C890'))
        shape(c, rrect(-340, 760, 360, 660, 10), '#E8E0D0', 7)
        for k in range(5):
            c.drawRect(skia.Rect.MakeXYWH(-340 + k * 72, 780, 36, 640), P('#5FA0D0'))
        shape(c, poly([(-360, 770), (40, 770), (-160, 660)]), '#C2453A', 7)
        DC.parasol_ferme(c, 260, 1500, '#E0A243'); DC.parasol_ferme(c, 1150, 1520, '#3D6FA8')
        for k in range(6):
            c.drawPath(oval(100 + k * 200, 1700 + (k % 2) * 60, 26, 10), P('#C9A06A'))

    def perso(c):
        PS.perso(c, 700, 1820, 820, 'ines', 'triste', mains=[(620, 1400), (780, 1400)], t=gt, look=-0.6)
    plan(c, [(0.6, decor, dict(contour=2)), (1.0, perso, KW_PERSO)], cx, cy, z, r)
    chaud(c, 60)


def s_garage(c, lt, gt):
    """Révélation en « vertigo » (travelling compensé) : le mur ne bouge pas, le décor derrière se dilate ; l'ombre de maman apparaît."""
    u = ease(lt / 3.42)
    a = apparition(lt, 0.4, 1.2)
    zb = lerp(1.0, 1.7, u)  # arrière-plan qui grossit pendant que le sujet reste fixe
    c.save(); c.translate(540, 400); c.scale(zb, zb); c.translate(-540, -400)
    ciel_vivant(c, gt, soleil=(980, 420))
    calque(c, lambda c: rue_vivante(c, gt, seed=21, y=560, lampes=False), contour=2, voile=('#E8807A', 0.35))
    c.restore()
    zs = lerp(1.12, 1.0, u)
    c.save(); c.translate(540, 1100); c.scale(zs, zs); c.translate(-540, -1100)
    calque(c, lambda c: garage_complet(c, gt, a), contour=2, ombre=(14, 20, 10, 90))
    c.restore()
    chaud(c, 90)
    tg = wt('GARAGE', 25)
    if gt > tg - 0.1:
        titre(c, 'UN VIEUX GARAGE', 300, 110, '#FFFFFF', tg, gt)


def s_trajet(c, lt, gt):
    u = ease(lt / 1.0)
    a, b = (-1200, 1800), (1500, -1500)
    m = HM.matrice_vue(lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(0.45, 0.6, u), lerp(-10, 10, u), 0.6, 540, 1000)
    ville_ciel(c, m, gt, 'trajet', chemin=[a, (a[0], 150), (b[0], 150), b], marque=[(a[0], a[1], 'MAISON', '#FFFFFF'), (b[0], b[1], 'GARAGE', JAUNE)])


def s_colere(c, lt, gt):
    """Très gros plan sur les yeux d'Inès, plan penché qui se redresse ; la colère devient tristesse."""
    cx, cy, z, r = DC.camera(lt, 4.04, [(0, 0, 0, 1.0, -6), (0.6, 0, -40, 1.25, 3), (1, 0, -120, 1.6, 0)], gt, 0.8)
    emo = 'colere' if gt < wt('MOI', 30.5) - 0.3 else 'triste'

    def perso(c):
        PS.perso(c, 540, 2700, 2100, 'ines', emo, t=gt, look=0.0, ombre=False, bob=False, blink=False)
    plan(c, [(0.6, lambda c: chambre(c, gt, False, True), dict(contour=2, flou=5)), (1.0, perso, KW_PERSO)], cx, cy, z, r)
    chaud(c, 70)
    tm = wt('MOI', 30.5)
    if gt > tm - 0.1:
        titre(c, "QU'AVEC MOI ?", 330, 120, ROUGE, tm, gt)


def s_route(c, lt, gt):
    """Travelling d'accompagnement : la caméra suit Inès à vélo, des lampadaires flous filent au premier plan."""
    cam = lt * 760
    plan(c, [(0.05, lambda c: ciel_vivant(c, gt, soleil=(760, 900)), None),
             (0.4, lambda c: rue(c, gt, seed=12, y=1300), dict(contour=2, voile=('#E8807A', 0.3))),
             (0.8, lambda c: rue_vivante(c, gt, seed=13, y=1600), dict(contour=2, ombre=(14, 20, 10, 90)))], cam, 0, 1.0)

    def velo_ines(c):
        x = 540 + cam
        DC.velo(c, x, 1720, 1.0, '#E8553E', gt, roule=True)
        PS.perso(c, x - 10, 1620, 760, 'ines', 'decide', mains=[(x + 60, 1300), (x + 80, 1310)], t=gt, look=0.8, ombre=False, bob=False)
    plan(c, [(1.0, velo_ines, KW_PERSO)], cam, math.sin(gt * 8) * 4, 1.0)
    for k in range(3):  # lampadaires au premier plan qui défilent vite (flous)
        x = (k * 900 - lt * 2200) % 2700 - 600
        calque(c, lambda c, x=x: DC.lampadaire(c, x, 2100, 2200, False), contour=3, flou=8)
    chaud(c, 100)


def s_garcon(c, lt, gt):
    """Par-dessus l'épaule : Inès cachée au coin du mur, la mise au point glisse d'elle (net) au garçon qui pleure (net)."""
    cx, cy, z, r = DC.camera(lt, 5.58, [(0, -40, 40, 1.0, 0), (1, 80, -20, 1.2, 0)], gt, 0.5)
    tg = wt('GARÇON', 35)
    f = ease((gt - tg + 0.3) / 0.8)  # bascule de point
    plan(c, [(0.05, lambda c: ciel_vivant(c, gt, soleil=(980, 500)), None),
             (0.8, lambda c: garage_complet(c, gt, 1.0), dict(contour=2, ombre=(14, 20, 10, 90), flou=lerp(5, 0, f), anim=True)),
             (0.8, lambda c: PS.perso(c, 700, 1600, 560, 'noah', 'triste', t=gt, back=True, ombre=False), dict(contour=4, ombre=(12, 16, 10, 100), flou=lerp(5, 0, f), anim=True)),
             (1.4, lambda c: (mur_brique(c, -300, -200, 260, 2400, '#A87A5A', 9), PS.perso(c, 380, 2500, 1500, 'ines', 'choc', t=gt, back=True, ombre=False, bob=False)), dict(contour=4, ombre=(20, 28, 14, 120), flou=lerp(0, 7, f), anim=True))],
         cx, cy, z, r)
    chaud(c, 90)
    tp = wt('PLEURANT', 37.5)
    if gt > tp - 0.1:
        for k in range(2):
            y = 1280 + ((gt * 300 + k * 80) % 200)
            c.drawPath(oval(720 + k * 30, y, 8, 14), P('#9FD0E8'))


def s_traits(c, lt, gt):
    """Panoramique vertical (tilt) le long du mur, du sol jusqu'aux traits au crayon à côté de l'ombre."""
    u = ease(lt / 3.92)
    c.save(); c.translate(540, 960); c.scale(lerp(2.2, 2.8, u), lerp(2.2, 2.8, u)); c.translate(-330, lerp(-1520, -1260, u))
    calque(c, lambda c: garage_complet(c, gt, 1.0, traits=True), contour=2)
    c.restore()
    chaud(c, 90)


def s_colonnes(c, lt, gt):
    """Très gros plan : la caméra glisse de la colonne INÈS à la colonne NOAH et pousse sur le prénom."""
    tn = wt('SIEN', 45)
    k = ease((gt - (tn - 0.6)) / 0.9)
    cx = lerp(-180, 180, k)
    z = lerp(1.1, 1.45, ease(lt / 3.4))
    c.save(); c.translate(540, 960); c.scale(z, z); c.translate(-540 - cx, -960)
    mur_brique(c, -400, -400, 1500, 2400, '#C98A6A', 4)
    for col, nom in ((0, 'INÈS'), (1, 'NOAH')):
        x0 = 360 + col * 360
        for j in range(8):
            y = 1500 - j * 140
            c.drawLine(x0 - 70, y, x0 + 70, y, P('#3A3A44', 'stroke', 7))
            text(c, f'{12 + j}/0{(j % 9) + 1}', x0 + 90, y + 14, 34, '#3A3A44', align='left')
        text(c, nom, x0, 1650, 90, '#3A3A44')
    c.restore()
    chaud(c, 90)


def s_choix(c, lt, gt):
    cx, cy, z, r = DC.camera(lt, 5.1, [(0, 0, 0, 1.0, 0), (1, 0, -40, 1.1, 0)], gt, 0.3)
    plan(c, [(0.05, lambda c: ciel_vivant(c, gt, soleil=(980, 500)), None), (0.8, lambda c: garage_complet(c, gt, 1.0, traits=True), dict(contour=2)),
             (0.8, lambda c: PS.perso(c, 760, 1600, 560, 'noah', 'triste', t=gt, back=True, ombre=False), dict(contour=4, anim=True))], cx, cy, z, r)
    chaud(c, 90)
    sh = skia.Paint(); sh.setColor(skia.Color(20, 10, 30, 110)); c.drawRect(skia.Rect.MakeWH(W, H), sh)
    pulse = lambda ph: 1 + 0.03 * math.sin(gt * 6 + ph)
    for (t0, y, colr, txt, ph) in ((wt('PARLE', 46) - 0.1, 620, '#3FB950', 'JE LUI PARLE', 0), (wt('REPARS', 47) - 0.1, 900, ROUGE, 'JE REPARS', 2)):
        if gt > t0:
            sc = back_out((gt - t0) / 0.22) * pulse(ph)
            c.save(); c.translate(SAFE_CX, y); c.scale(sc, sc)
            shape(c, rrect(-360, -115, 720, 210, 56), colr, 10)
            text(c, txt, 0, 36, 110, '#FFFFFF', LINE, 12)
            c.restore()
    tr = wt('RÉPONDS', 48.5)
    if gt > tr - 0.1:
        text(c, 'RÉPONDS EN COMMENTAIRE', SAFE_CX, 1100, 60, JAUNE, LINE, 10, scale=back_out((gt - tr + 0.1) / 0.25))


def _c(word, after=0, nth=1, d=0.05):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'left', False),
    (_c('10', 3.9), s_couchant, 'left', True),
    (_c('SUR', 5.8), s_couple, 'left', True),
    (_c('LA', 8.2), s_boulangerie, 'left', True),
    (_c('DEVANT', 10.8), s_stade, 'left', True),
    (_c('ET', 13.4), s_casino, 'left', True),
    (_c('MOI', 15.8), s_ines, 'left', True),
    (_c('MA', 17.3), s_photo, 'left', True),
    (_c('JE', 18.9), s_maison, 'left', True),
    (_c('OU', 20.9), s_plage, 'left', True),
    (_c('MAIS', 22.8), s_garage, 'left', True),
    (_c('À', 26), s_trajet, 'left', True),
    (_c('UN GARAGE !', 27), s_colere, 'left', True),
    (_c('ALORS', 31.3), s_route, 'left', True),
    (_c('DEVANT', 33.1), s_garcon, 'left', True),
    (_c('ET', 38.7), s_traits, 'left', True),
    (_c('DEUX', 42.7), s_colonnes, 'left', True),
    (_c('JE', 46), s_choix, 'left', True),
]


class Final(HZ.Final):
    pass


def build():
    ep = Final(HERE, V, PLAN, END, name='ombres_p1', cap_y=1280,
               key_y={'OMBRE', 'OMBRES', 'SOLEIL', 'HEUREUX', 'INÈS', 'GARAGE', 'GARÇON', 'CRAYON', 'PRÉNOM', 'SIEN', 'COLONNES'},
               key_r={'MEURT', 'MORTE', 'MOI', 'PLEURANT', 'CASINO'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.05), (cu[17], END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); cu = ep.cuts
    return [(0.0, L['wind'](4), 0.3), (0.4, 'sparkle', 0.5), (cu[1], 'hum', 0.3), (cu[3] + 0.3, 'pop', 0.3), (cu[4], L['crickets'](1.5), 0.3),
            (cu[5] + 0.2, 'ding', 0.3), (cu[7], 'ting', 0.3), (cu[10] + 0.4, 'sparkle', 0.6), (wt('GARAGE', 25), 'impact', 0.5),
            (cu[11], 'whoosh', 0.4), (cu[12], 'heartbeat', 0.4), (cu[13], L['wind'](2), 0.3), (cu[14] + 0.3, 'heartbeat', 0.5),
            (cu[15], 'scrub', 0.3), (wt('SIEN', 45) - 0.3, 'impact', 0.6), (wt('PARLE', 46) - 0.1, 'pop', 0.6), (wt('REPARS', 47) - 0.1, 'pop', 0.6),
            (wt('RÉPONDS', 48.5), 'ting', 0.5)]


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
