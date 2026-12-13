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

P1 = HZ.P1
titre, etiquette, plan, horloge_txt = P1.titre, P1.etiquette, P1.plan, HZ.horloge_txt
JAUNE, ROUGE, SAFE_CX, KW_PERSO = P1.JAUNE, P1.ROUGE, P1.SAFE_CX, P1.KW_PERSO
COUCHANT = ['#4A3F7A', '#E8807A', '#FFC98A']
OMBRE = '#2A1E3A'

PS.CAST['ines'] = dict(peau='#E9C3A6', cheveux=('#4A2A1A', 'boucles'), haut=('#E8553E', 'bomber', '#FFF3C4'), bas=('#34466E', 'jean'),
                       chaussures='#F4F4F4', taches=True, largeur=0.35, tete=0.2, cils=True)
PS.CAST['noah'] = dict(peau='#E9C3A6', cheveux=('#4A2A1A', 'court'), haut=('#3D6FA8', 'cire', '#2F5A8A'), bas=('#2F3E5C', 'jean'),
                       chaussures='#5A3A28', taches=True, largeur=0.35, tete=0.2)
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


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    """Un mur au coucher du soleil : une ombre apparaît… sans personne pour la projeter."""
    z = lerp(1.0, 1.1, lt / 4.0)
    a = apparition(lt, 0.0, 1.4)
    plan(c, [(0.05, lambda c: ciel(c, soleil=(880, 760)), None),
             (0.6, lambda c: rue(c, gt, seed=8, y=1500), dict(contour=2, ombre=(14, 20, 10, 90))),
             (1.0, lambda c: (mur_brique(c, -200, 200, 1300, 1600, '#D9A07A', 1), c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#6A5A4E'))), dict(contour=2)),
             (1.0, lambda c: silhouette(c, lambda cc: PS.perso(cc, 560, 1600, 900, 'oncle', 'fier', mains=[(420, 950), (760, 900)], t=gt, ombre=False, bob=False), a=int(170 * a)), None)],
         0, 0, z)
    chaud(c, 100)
    titre(c, 'LES MORTS', 260, 120)
    titre(c, 'REVIENNENT', 390, 130, JAUNE)


def s_couchant(c, lt, gt):
    """Vue du ciel : le soleil se couche, des ombres apparaissent sur les murs de toute la ville."""
    u = lt / 1.9
    m = HM.matrice_vue(0, 0, lerp(0.75, 0.6, u), lerp(-10, 0, u), 0.8, 540, 1100)
    ville_ciel(c, m, gt, 'ciel1', ombres=ease(u * 1.5))
    sec = max(0, 600 - int(lt * 40))
    horloge_txt(c, f'{sec // 60}:{sec % 60:02d}', 300, 110, JAUNE)


def s_couple(c, lt, gt):
    """Sur le mur d'un café : l'ombre d'un vieux monsieur danse ; sa femme, vivante, sourit."""
    z = lerp(1.05, 1.15, lt / 2.3)

    def decor(c):
        mur_brique(c, -300, -600, 1400, 1600, '#E0B48A', 5)
        shape(c, rrect(180, 340, 720, 130, 14), '#3F7D5A', 7)
        text(c, 'CAFÉ DU PORT', 540, 430, 70, '#FFF3C4')
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#6A5A4E'))
    sway = math.sin(gt * 3) * 6

    def ombre(c):
        silhouette(c, lambda cc: (cc.save(), cc.rotate(sway), PS.perso(cc, 620, 1600, 900, 'oncle', 'fier', mains=[(470, 1000), (760, 880)], t=gt, ombre=False, bob=False), cc.restore()), a=170)

    def mamie(c):
        PS.perso(c, 250, 1900, 1050, 'mamie2', 'fier', mains=[(170, 1360), (330, 1360)], t=gt, look=0.6, back=False)
    plan(c, [(0.6, decor, dict(contour=2)), (0.6, ombre, None), (1.0, mamie, KW_PERSO)], 0, 0, z)
    chaud(c, 90)


def s_boulangerie(c, lt, gt):
    z = lerp(1.0, 1.08, lt / 2.7)

    def decor(c):
        mur_brique(c, -300, -600, 1400, 1600, '#E8C8A0', 6)
        shape(c, rrect(120, 300, 840, 150, 14), '#8C4A3C', 7)
        text(c, 'BOULANGERIE', 540, 410, 80, '#FFE7A0')
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#6A5A4E'))

    def file(c):
        for k in range(9):
            x = 80 + k * 125 + (k % 2) * 20
            hh = 560 + (k * 37 % 120)
            silhouette(c, lambda cc, x=x, hh=hh, k=k: PS.perso(cc, x, 1600 - (k % 3) * 60, hh, ['voisin', 'mamie2', 'oncle', 'client'][k % 4], 'fier', t=gt + k, ombre=False, bob=False), a=140, flou=2)

    def boulanger(c):
        PS.perso(c, 900, 1950, 1000, 'boulanger', 'fier', mains=[(740, 1450), (1040, 1450)], t=gt, look=-0.6)
    plan(c, [(0.6, decor, dict(contour=2)), (0.6, file, None), (1.0, boulanger, KW_PERSO)], 0, 0, z)
    chaud(c, 90)
    etiquette(c, '30 CLIENTS FIDÈLES', SAFE_CX, 280, 64, JAUNE, LINE, clamp(lt / 0.3), rot=-3)


def s_stade(c, lt, gt):
    """Plongée : bouchon de voitures devant le mur du stade couvert d'ombres de supporters."""
    u = lt / 2.6
    vgrad(c, skia.Rect.MakeLTRB(0, 0, W, H), COUCHANT)
    c.save(); c.translate(540, 960); c.scale(lerp(1.15, 1.0, u), lerp(1.15, 1.0, u)); c.translate(-540, -960)
    mur_brique(c, -200, 180, 1300, 900, '#B8A090', 7)
    text(c, 'STADE', 540, 330, 120, '#FFFFFF', LINE, 10)
    for k in range(12):  # supporters en ombre, bras levés
        x = -40 + k * 100
        silhouette(c, lambda cc, x=x, k=k: PS.perso(cc, x, 900, 400 + (k % 3) * 40, 'voisin', 'fier', mains=[(x - 60, 520 - math.sin(gt * 8 + k) * 30), (x + 60, 520 - math.cos(gt * 8 + k) * 30)], t=gt, ombre=False, bob=False), a=150, flou=1.5)
    c.drawRect(skia.Rect.MakeLTRB(-200, 900, 1300, 2200), P('#5A5A66'))
    for row in range(4):  # embouteillage
        for k in range(6):
            x = -80 + k * 230 + (row % 2) * 110 + (math.sin(gt * 0.5 + row) * 6)
            y = 1020 + row * 240
            coul = HM.TOITS[(k + row) % 6]
            shape(c, rrect(x, y, 190, 110, 30), coul, 6)
            shape(c, rrect(x + 40, y - 50, 110, 70, 20), K.teinte(coul, -0.2), 5)
            c.drawCircle(x + 175, y + 40, 12, P('#FFE7A0'))
    c.restore()
    chaud(c, 80)


def s_casino(c, lt, gt):
    z = lerp(1.0, 1.1, lt / 2.4)

    def decor(c):
        vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), ['#1E1440', '#4A2A6A'])
        mur_brique(c, -200, 400, 1300, 1600, '#6A3E6A', 8)
        shape(c, rrect(160, 200, 760, 180, 30), '#1A1030', 7)
        k = 0.6 + 0.4 * abs(math.sin(gt * 5))
        text(c, 'CASINO', 540, 340, 140, '#FF6FB1')
        halo(c, 540, 300, 500, '#FF6FB1', int(120 * k))
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1600, 4000, 3000), P('#3A2A3A'))

    def ombre(c):
        silhouette(c, lambda cc: PS.perso(cc, 540, 1600, 1000, 'maire', 'fier', mains=[(380, 1000), (720, 820 + math.sin(gt * 6) * 40)], t=gt, ombre=False, bob=False), a=180)
        for j in range(4):  # jetons lancés
            x = 720 + j * 60; y = 700 - ((gt * 300 + j * 80) % 300)
            c.drawCircle(x, y, 22, P(OMBRE, a=170))
    plan(c, [(0.6, decor, dict(contour=2)), (0.6, ombre, None)], 0, 0, z)
    etiquette(c, "L'OMBRE DU MAIRE", SAFE_CX, 1120, 60, '#FF6FB1', LINE, clamp(lt / 0.3), rot=4)


def chambre(c, gt, neige=True):
    vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), ['#F2DDB8', '#E2C496'])
    shape(c, rrect(560, 380, 420, 560, 10), '#9FC8E8', 7)
    if neige:
        for k in range(30):
            x = 570 + (k * 53) % 400; y = 390 + ((gt * 60 + k * 37) % 540)
            c.drawCircle(x, y, 7, P('#FFFFFF'))
    c.drawLine(770, 380, 770, 940, P(LINE, 'stroke', 6)); c.drawLine(560, 660, 980, 660, P(LINE, 'stroke', 6))
    c.drawRect(skia.Rect.MakeLTRB(-300, 1500, W + 300, H + 300), P('#B8875A'))


def s_ines(c, lt, gt):
    z = lerp(1.08, 1.0, ease(lt / 1.5))

    def perso(c):
        PS.perso(c, 380, 1800, 1050, 'ines', 'fier', t=gt, look=0.4)
    plan(c, [(0.6, lambda c: chambre(c, gt, False), dict(contour=2)), (1.0, perso, KW_PERSO)], 0, 0, z)
    chaud(c, 70)
    ti = wt('INÈS', 16.5)
    if gt > ti - 0.1:
        etiquette(c, 'INÈS', SAFE_CX, 280, 80, JAUNE, LINE, (gt - ti + 0.1) / 0.25, rot=-3)


def s_photo(c, lt, gt):
    """Gros plan : la photo de maman sur l'étagère, la neige dehors (l'hiver dernier)."""
    z = lerp(1.0, 1.15, ease(lt / 1.6))

    def cadre(c):
        shape(c, rrect(270, 560, 540, 700, 20), '#C9A06A', 10)
        c.drawRect(skia.Rect.MakeXYWH(320, 610, 440, 600), P('#FFE6A6'))
        clip = skia.Path(); clip.addRect(skia.Rect.MakeXYWH(320, 610, 440, 600))
        c.save(); c.clipPath(clip, doAntiAlias=True)
        PS.perso(c, 540, 1700, 1100, 'mere', 'fier', t=0.6, look=0.0, ombre=False, bob=False)
        c.restore()
        c.drawRect(skia.Rect.MakeXYWH(320, 610, 440, 600), P(LINE, 'stroke', 6))
        shape(c, rrect(-100, 1260, 1300, 60, 6), '#8C5A3C', 6)
        c.drawCircle(860, 1220, 40, P('#F7EEDC')); c.drawCircle(860, 1220, 40, P(LINE, 'stroke', 5))  # bougie
        c.drawRect(skia.Rect.MakeXYWH(840, 1110, 40, 120), P('#F7EEDC'))
        halo(c, 860, 1090, 160, '#FFD27A', 200); c.drawPath(oval(860, 1090, 12, 22), P('#FFC94A'))
    plan(c, [(0.6, lambda c: chambre(c, gt), dict(contour=2)), (1.0, cadre, dict(contour=3, ombre=(18, 26, 14, 120)))], 0, 0, z)


def s_maison(c, lt, gt):
    """Le salon au coucher du soleil : Inès attend devant le mur. Rien n'apparaît."""
    z = lerp(1.0, 1.06, lt / 2)

    def salon(c):
        vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), ['#E8C8A0', '#D9A87A'])
        for k in range(3):
            shape(c, rrect(100 + k * 300, 420, 200, 260, 8), ['#BFE3F2', '#FFE6A6', '#F2C9A0'][k], 6)
        p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
        p.setShader(skia.GradientShader.MakeLinear([(1000, 300), (300, 1500)], [K.col('#FFC98A', 160), K.col('#FFC98A', 0)]))
        c.drawPath(poly([(1100, 200), (1300, 200), (600, 1600), (200, 1600)]), p)
        shape(c, rrect(560, 1180, 520, 300, 60), '#8C4A5A', 7)
        c.drawRect(skia.Rect.MakeLTRB(-300, 1500, W + 300, H + 300), P('#B8875A'))

    def perso(c):
        PS.perso(c, 300, 1900, 1050, 'ines', 'triste', mains=[(220, 1400), (380, 1400)], t=gt, back=True)
    plan(c, [(0.6, salon, dict(contour=2)), (1.0, perso, KW_PERSO)], 0, 0, z)
    chaud(c, 80)


def s_plage(c, lt, gt):
    z = lerp(1.0, 1.08, lt / 1.9)

    def decor(c):
        ciel(c, soleil=(700, 1050), r=170)
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1100, 4000, 1400), P('#4A6A9A'))
        for k in range(6):
            c.drawLine(-200, 1140 + k * 40, 1300, 1140 + k * 40, P('#FFC98A', 'stroke', 4, a=120))
        c.drawRect(skia.Rect.MakeLTRB(-3000, 1400, 4000, 3000), P('#E8C890'))
        shape(c, rrect(60, 760, 360, 660, 10), '#E8E0D0', 7)  # cabine de plage
        for k in range(5):
            c.drawRect(skia.Rect.MakeXYWH(60 + k * 72, 780, 36, 640), P('#5FA0D0'))
        shape(c, poly([(40, 770), (440, 770), (240, 660)]), '#C2453A', 7)

    def perso(c):
        PS.perso(c, 700, 1820, 820, 'ines', 'triste', mains=[(620, 1400), (780, 1400)], t=gt, look=-0.6)
    plan(c, [(0.6, decor, dict(contour=2)), (1.0, perso, KW_PERSO)], 0, 0, z)
    chaud(c, 60)


def s_garage(c, lt, gt):
    """Révélation : sur le mur d'un vieux garage, l'ombre de maman apparaît."""
    z = lerp(1.25, 1.0, ease(lt / 3.2))
    a = apparition(lt, 0.4, 1.2)
    plan(c, [(0.05, lambda c: ciel(c, soleil=(980, 500)), None), (1.0, lambda c: garage(c, gt, a), dict(contour=2, ombre=(14, 20, 10, 90)))], 0, 0, z)
    chaud(c, 90)
    tg = wt('GARAGE', 25)
    if gt > tg - 0.1:
        titre(c, 'UN VIEUX GARAGE', 300, 110, '#FFFFFF', tg, gt)


def s_trajet(c, lt, gt):
    """Vue du ciel : de la maison d'Inès jusqu'au garage, à l'autre bout de la ville."""
    u = ease(lt / 1.0)
    a, b = (-1200, 1800), (1500, -1500)
    m = HM.matrice_vue(lerp(a[0], b[0], u), lerp(a[1], b[1], u), 0.5, 0, 0.6, 540, 1000)
    ville_ciel(c, m, gt, 'trajet', chemin=[a, (a[0], 150), (b[0], 150), b], marque=[(a[0], a[1], 'MAISON', '#FFFFFF'), (b[0], b[1], 'GARAGE', JAUNE)])


def s_colere(c, lt, gt):
    z = lerp(1.0, 1.15, ease(lt / 4.2))

    def perso(c):
        PS.perso(c, 540, 2700, 2100, 'ines', 'colere' if lt < 2.5 else 'triste', t=gt, look=0.0, ombre=False, bob=False)
    plan(c, [(0.6, lambda c: chambre(c, gt, False), dict(contour=2, flou=4)), (1.0, perso, KW_PERSO)], 0, 0, z)
    chaud(c, 70)
    tm = wt('MOI', 30.5)
    if gt > tm - 0.1:
        titre(c, "QU'AVEC MOI ?", 330, 120, ROUGE, tm, gt)


def s_route(c, lt, gt):
    """Travelling de profil : Inès traverse la ville à vélo au coucher du soleil."""
    cam = lt * 700
    plan(c, [(0.05, lambda c: ciel(c, soleil=(760, 900)), None),
             (0.4, lambda c: rue(c, gt, seed=12, y=1300), dict(contour=2, voile=('#E8807A', 0.3))),
             (0.8, lambda c: rue(c, gt, seed=13, y=1600), dict(contour=2, ombre=(14, 20, 10, 90)))], cam, 0, 1.0)

    def velo(c):
        x = 540 + cam
        for s in (-1, 1):
            c.drawCircle(x + s * 150, 1700, 110, P(LINE, 'stroke', 12))
            c.save(); c.translate(x + s * 150, 1700); c.rotate(gt * 400)
            c.drawLine(-100, 0, 100, 0, P(LINE, 'stroke', 4)); c.drawLine(0, -100, 0, 100, P(LINE, 'stroke', 4)); c.restore()
        c.drawPath(poly([(x - 150, 1700), (x - 20, 1560), (x + 150, 1700), (x + 60, 1560)], close=False), P('#E8553E', 'stroke', 16))
        ph = gt * 8
        PS.perso(c, x - 10, 1740 - 120, 760, 'ines', 'decide', mains=[(x + 60, 1300), (x + 80, 1310)], t=gt, look=0.8, ombre=False, bob=False)
    plan(c, [(1.0, velo, KW_PERSO)], cam, 0, 1.0)
    chaud(c, 100)


def s_garcon(c, lt, gt):
    """Plan par-dessus l'épaule : au coin de la rue, Inès voit un garçon qui pleure devant l'ombre de sa mère."""
    z = lerp(1.0, 1.12, ease(lt / 5.6))

    def scene(c):
        PS.perso(c, 700, 1600, 560, 'noah', 'triste', t=gt, back=True, ombre=False)
    plan(c, [(0.05, lambda c: ciel(c, soleil=(980, 500)), None), (0.8, lambda c: garage(c, gt, 1.0), dict(contour=2, ombre=(14, 20, 10, 90))),
             (0.8, scene, dict(contour=4, ombre=(12, 16, 10, 100), anim=True)),
             (1.4, lambda c: (mur_brique(c, -300, -200, 260, 2400, '#A87A5A', 9), PS.perso(c, 380, 2500, 1500, 'ines', 'choc', t=gt, back=True, ombre=False, bob=False)), dict(contour=4, ombre=(20, 28, 14, 120), anim=True))],
         lerp(0, 60, lt / 5.6), 0, z)
    chaud(c, 90)
    tp = wt('PLEURANT', 37.5)
    if gt > tp - 0.1:
        for k in range(2):  # larmes
            y = 1300 + ((gt * 300 + k * 80) % 200)
            c.drawPath(oval(720 + k * 30, y, 8, 14), P('#9FD0E8'))


def s_traits(c, lt, gt):
    """Gros plan : la caméra remonte le long du mur, des traits au crayon apparaissent à côté de l'ombre."""
    u = ease(lt / 4.0)
    c.save(); c.translate(540, 960); c.scale(2.6, 2.6); c.translate(-330, lerp(-1250, -1450, u))
    garage(c, gt, 1.0, traits=True)
    c.restore()
    chaud(c, 90)


def s_colonnes(c, lt, gt):
    """Très gros plan sur les deux colonnes : INÈS… et NOAH."""
    z = lerp(1.0, 1.25, ease(lt / 3.2))
    tn = wt('SIEN', 45)
    c.save(); c.translate(540, 960); c.scale(z, z); c.translate(-540, -960)
    mur_brique(c, -200, -200, 1300, 2200, '#C98A6A', 4)
    for col, nom in ((0, 'INÈS'), (1, 'NOAH')):
        if col == 1 and gt < tn - 0.4:
            continue
        cx = 360 + col * 360
        for j in range(8):
            y = 1500 - j * 140
            c.drawLine(cx - 70, y, cx + 70, y, P('#3A3A44', 'stroke', 7))
            text(c, f'{12 + j}/0{(j % 9) + 1}', cx + 90, y + 14, 34, '#3A3A44', align='left')
        text(c, nom, cx, 1650, 90, '#3A3A44')
    c.restore()
    chaud(c, 90)


def s_choix(c, lt, gt):
    plan(c, [(0.05, lambda c: ciel(c, soleil=(980, 500)), None), (0.8, lambda c: garage(c, gt, 1.0, traits=True), dict(contour=2)),
             (0.8, lambda c: PS.perso(c, 760, 1600, 560, 'noah', 'triste', t=gt, back=True, ombre=False), dict(contour=4, anim=True))], 0, 0, 1.0)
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
