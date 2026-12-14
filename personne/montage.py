"""PERSONNE — tu ne vis que tant qu'on dit ton prénom. Style Hilda (aplats, contour brun, yeux ronds).
python3 montage.py apercu [t...] | debut [t0 t1 nom] | rendu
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
from dessin import text, measure, lerp, clamp, ease, back_out
import decor as DC
import hilda as Hd
import decors_h as D
from hilda import fill, trait, forme, courbe, ovale, mix, LINE

O1, HZ = NT.O1, NT.HZ
titre = O1.titre
JAUNE, ROUGE = O1.JAUNE, O1.ROUGE


def _fix(words):
    m = {"S'ENVISITENT": 'SANS VISITE', 'BRODÉE': 'BRODÉ'}
    out = []
    for w in words:
        w['t'] = m.get(w['t'], w['t'])
        if w['t'].strip(' «»"!?') == '':
            continue
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix_fn=_fix)
wt = V.wt
END = round(V.end + 2.2, 2)

# figurants supplémentaires (variantes)
Hd.CAST['pass2_h'] = dict(Hd.CAST['passant2'])
Hd.CAST['passant3_h'] = dict(Hd.CAST['passant2'], peau='#E8BC98', cheveux='#6A5A4A', haut='#5A6A7A', haut2='#4A5866')


# ------------------------------------------------------------------ outils
def plan(c, couches, cx=0.0, cy=0.0, z=1.0, r=0.0):
    """Couches en parallaxe (p, fn) : tout est dessiné directement (aplats nets, pas de cache)."""
    for p, fn in couches:
        c.save(); c.translate(540, 960)
        zz = 1 + (z - 1) * p
        c.scale(zz, zz)
        if r:
            c.rotate(r * p)
        c.translate(-540 - cx * p, -960 - cy * p)
        fn(c)
        c.restore()


def cam(lt, dur, a, b, gt, ep=0.4):
    return DC.camera(lt, dur, [(0,) + a, (1,) + b], gt, ep)


def clign(gt, seed=0):
    return ((gt + seed * 1.37) % 3.9) < 0.12


def pers(c, x, fy, h, qui, emo='neutre', pose='bas', gt=0.0, seed=0, **kw):
    blink = kw.pop('blink', clign(gt, seed))
    Hd.perso(c, x, fy, h, qui, emo, pose, t=gt + seed, blink=blink, **kw)


def gros_plan(c, x, hc, h, qui, emo='neutre', pose='bas', gt=0.0, **kw):
    """Plan rapproché : place le centre de la tête en hc."""
    ad = Hd.CAST[qui].get('adulte', True)
    fy = hc + h * (0.902 if ad else 0.875)
    pers(c, x, fy, h, qui, emo, pose, gt, **kw)


def sepia(c):
    m = [0.393, 0.769, 0.189, 0, 0, 0.349, 0.686, 0.168, 0, 0, 0.272, 0.534, 0.131, 0, 0, 0, 0, 0, 1, 0]
    p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Matrix(m))
    c.saveLayer(None, p)


def pop(gt, t0, d=0.25):
    return back_out(clamp((gt - t0) / d)) if gt >= t0 else 0.0


def vignette(c, a=110):
    sh = skia.GradientShader.MakeRadial((540, 900), 1250, [skia.Color(0, 0, 0, 0), skia.Color(20, 10, 4, a)], [0.55, 1.0])
    c.drawRect(skia.Rect.MakeWH(1080, 1920), skia.Paint(Shader=sh))


def couverture_tenue(c, x, y, h):
    forme(c, D.rrect(x - 130, y - 40, 260, 130, 26), '#9CC0D0', D.LW)


# ------------------------------------------------------------------ décors composés
def rue(c, gt, mode='soir', seed=4, nuit=False):
    D.ciel(c, mode, soleil=(760, 520, 120) if mode != 'jour' else (820, 360, 90), etoiles=nuit)
    D.montagnes(c, 950, ('#B9A2A8', '#9E8B98') if not nuit else ('#3A3A60', '#323256'))
    D.ville(c, 1300, seed, nuit=nuit)
    D.paves(c, 1300, nuit=nuit)


def mansarde(c, gt, nuit=True):
    D.interieur(c, '#C9A47E', '#BC966E', '#7A5236', 1420)
    forme(c, D.poly([(-400, -300), (1500, -300), (1500, 100), (-400, 560)]), '#6A4A36', D.LW)
    for k in range(6):
        c.drawLine(-400 + k * 380, -300, -400 + k * 380 + 60, 560 - k * 92, trait(D.LW))
    D.fenetre(c, 640, 600, 300, 380, 'nuit' if nuit else 'soir', rideaux='#8A5A6A')


def ecole(c, gt):
    D.ciel(c, 'jour', soleil=(880, 300, 90))
    D.montagnes(c, 900)
    forme(c, D.rect(-200, 560, 1480, 760), '#C8826A', D.LW)
    forme(c, D.poly([(-240, 560), (540, 300), (1320, 560)]), '#4A3A44', D.LW)
    forme(c, ovale(540, 470, 80, 80), '#F3E9D2', D.LW)
    c.drawLine(540, 470, 540, 420, trait(6)); c.drawLine(540, 470, 575, 470, trait(6))
    for k in range(-1, 6):
        for j in range(2):
            forme(c, D.rect(20 + k * 220, 640 + j * 260, 120, 170), '#FBE7A8', 4)
            c.drawLine(80 + k * 220, 640 + j * 260, 80 + k * 220, 810 + j * 260, trait(3))
    text(c, 'ÉCOLE', 540, 625, 56, '#F3E9D2', LINE, 8)
    D.paves(c, 1320, '#C8B08A')


# ------------------------------------------------------------------ plans  (c, lt, gt, t0)
def s_hook(c, lt, gt, t0):
    """Un vieil inconnu s'efface au milieu de la foule qui lui tourne le dos ; compteur 3 → 0."""
    cx, cy, z, r = cam(lt, 3.3, (0, 40, 1.04, 0), (0, -50, 1.22, 0), gt, 0.5)
    n = 3 if lt < 0.7 else 2 if lt < 1.3 else 1 if lt < 1.9 else 0
    u = ease(clamp((lt - 1.9) / 1.1))

    def foule(c):
        for x, q in ((120, 'passant1'), (310, 'passant2'), (790, 'passant2'), (970, 'passant1')):
            pers(c, x, 1560, 640, q, dos=True, gt=gt, seed=x)

    def lui(c):
        pers(c, 540, 1840, 1000, 'inconnu', 'choc', gt=gt, blink=False, a=int(255 * (1 - u * 0.97)))
        D.particules(c, 540, 1840, 900, max(u, 0.15), gt)
    plan(c, [(0.4, lambda c: rue(c, gt)), (0.8, foule), (1.0, lui)], cx, cy, z, r)
    k = int(lt / 0.6)
    sc = 1.5 * (1 + 0.25 * (1 - pop(lt, k * 0.6 + 0.1, 0.2))) if 0.6 < lt < 2.0 else 1.5
    D.compteur(c, 540, 600, n, sc, int(255 * (1 - clamp((lt - 2.7) / 0.4))), rouge=n <= 1)
    titre(c, 'SI PLUS PERSONNE NE DIT', 250, 84, '#FFFFFF')
    titre(c, 'TON PRÉNOM… TU DISPARAIS', 350, 84, JAUNE)


def s_regle(c, lt, gt, t0):
    """« Chaque fois qu'on le prononce… » : on appelle Léa, son compteur gagne +1 à chaque fois."""
    cx, cy, z, r = cam(lt, 2.2, (40, 0, 1.0, 0), (-20, -30, 1.1, 0), gt)
    appels = [t0 + 0.25, t0 + 1.1]
    k = sum(1 for a in appels if gt >= a + 0.2)

    def scene(c):
        pers(c, 260, 1760, 980, 'pass2_h', 'content', 'tendre', gt=gt, look=0.6)
        pers(c, 800, 1760, 1000, 'lea', 'content', gt=gt, look=-0.6, seed=3)
    plan(c, [(0.4, lambda c: rue(c, gt, 'jour', seed=11)), (1.0, scene)], cx, cy, z, r)
    for i, a in enumerate(appels):
        if gt >= a:
            D.bulle(c, 330, 600 + i * 150, 'LÉA !' if i == 0 else 'LÉA, ATTENDS !', 56, queue=(0, 1), scale=pop(gt, a))
    D.compteur(c, 800, 600, 41 + k, 1.2)
    for a in appels:
        D.plus_un(c, 980, 540, (gt - a - 0.2) / 0.9)


def s_oubli(c, lt, gt, t0):
    """« Quand plus personne ne le dit, tu disparais. » Un homme seul dans une chambre vide, 1 → 0."""
    cx, cy, z, r = cam(lt, 2.1, (0, 0, 1.0, 0), (0, -40, 1.15, 0), gt)
    u = ease(clamp((lt - 0.8) / 1.1))

    def piece(c):
        D.interieur(c, '#8A8AA0', '#7E7E96', '#5A4A44', 1450)
        D.fenetre(c, 120, 420, 300, 420, 'nuit', rideaux='#5A5A78')

    def lui(c):
        pers(c, 640, 1800, 980, 'passant3_h', 'triste', gt=gt, a=int(255 * (1 - u * 0.97)))
        D.particules(c, 640, 1800, 880, max(u, 0.05), gt, seed=3)
    plan(c, [(0.6, piece), (1.0, lui)], cx, cy, z, r)
    c.drawRect(skia.Rect.MakeWH(1080, 1920), fill('#1E2440', 70))
    D.compteur(c, 640, 640, 1 if lt < 0.8 else 0, 1.2, int(255 * (1 - u)), rouge=True)


def s_stars(c, lt, gt, t0):
    """« Les stars vivent 500 ans » : tapis rouge, la foule crie son nom, le compteur s'envole."""
    cx, cy, z, r = cam(lt, 1.4, (0, 0, 1.08, 0), (0, -40, 1.18, 0), gt, 0.6)

    def fond(c):
        D.interieur(c, '#8A2A3A', '#7A2232', '#5A1A22', 1500)
        forme(c, D.poly([(380, 1500), (700, 1500), (1100, 2400), (-20, 2400)]), '#C8382E', D.LW)
        rnd = random.Random(int(gt * 12))
        for k in range(5):
            if rnd.random() < 0.4:
                x, y = rnd.uniform(0, 1080), rnd.uniform(500, 1300)
                c.drawCircle(x, y, 120, fill('#FFFFFF', 60)); c.drawCircle(x, y, 40, fill('#FFFFFF', 200))

    def scene(c):
        pers(c, 540, 1720, 1060, 'star', 'content', gt=gt)
        for x, q in ((60, 'passant1'), (260, 'passant2'), (840, 'passant3_h'), (1040, 'lea')):
            pers(c, x, 2250, 900, q, dos=True, gt=gt, seed=x)
    plan(c, [(0.5, fond), (1.0, scene)], cx, cy, z, r)
    rnd = random.Random(5)
    for k in range(6):
        a = t0 + 0.08 + k * 0.18
        x, y = rnd.choice([210, 300, 780, 870]), rnd.uniform(1000, 1450)
        if gt >= a:
            D.bulle(c, x, y, 'MAYA !', 46, queue=(0, 1), scale=pop(gt, a))
    D.compteur(c, 540, 520, 182000 + int(clamp(lt / 1.3) * 500), 1.25)


def s_vieux(c, lt, gt, t0):
    """« Les vieux sans visite s'effacent » : une vieille dame à moitié transparente près d'une fenêtre."""
    cx, cy, z, r = cam(lt, 1.5, (0, 0, 1.06, 0), (-20, -20, 1.14, 0), gt)

    def piece(c):
        D.interieur(c, '#B8A890', '#AC9C84', '#6A5040', 1450)
        D.fenetre(c, 620, 380, 340, 460, 'aube', rideaux='#9A88B0')
        D.table_bois(c, 60, 1300, 300)
        forme(c, D.rrect(120, 1230, 160, 70, 20), '#3A3A44', D.LW)   # téléphone muet
        c.drawLine(200, 1230, 200, 1200, trait(D.LW))

    def elle(c):
        pers(c, 600, 1800, 960, 'vieille', 'triste', gt=gt, a=110)
    plan(c, [(0.6, piece), (1.0, elle)], cx, cy, z, r)
    D.compteur(c, 600, 680, 2, 1.1, 200, rouge=True)


def s_riches(c, lt, gt, t0):
    """« Les riches achètent les plus beaux prénoms » : vente aux enchères d'un prénom doré."""
    cx, cy, z, r = cam(lt, 2.0, (0, 0, 1.0, 0), (0, -30, 1.1, 0), gt)
    k = min(3, int(clamp(lt / 1.6) * 4))

    def salle(c):
        D.interieur(c, '#7A2A3A', '#6A2232', '#4A2A22', 1400)
        for xx in (-60, 1000):   # rideaux de velours
            forme(c, D.rect(xx, -100, 140, 1500), '#A82A3A', D.LW)
        pers(c, 540, 1500, 1000, 'riche', 'content', 'tendre', gt=gt)
        forme(c, D.rect(330, 1000, 420, 420), '#6A4A36', D.LW)   # pupitre
        forme(c, D.rect(170, 330, 740, 230), '#E0B040', D.LW * 1.4)
        forme(c, D.rect(200, 360, 680, 170), '#F3E9D2', D.LW)
        text(c, 'ALEXANDRE', 540, 478, 100, LINE, font='marker')

    def public(c):
        for i, (x, q) in enumerate(((150, 'riche'), (420, 'star'), (700, 'riche'), (950, 'vieille'))):
            pers(c, x, 2350, 1000, q, dos=True, gt=gt, seed=i)
            if i <= k:
                y = 1350 - 40 * math.sin(gt * 3 + i)
                c.drawLine(x + 80, 1700, x + 80, y + 60, trait(10))
                forme(c, ovale(x + 80, y, 60, 70), '#F3E9D2', D.LW)
                text(c, str(10 + i * 7), x + 80, y + 18, 50, LINE)
    plan(c, [(1.0, salle), (1.3, public)], cx, cy, z, r)
    text(c, ['500 000 €', '900 000 €', '1 500 000 €', '2 000 000 €'][k], 540, 700, 96, '#E0B040', LINE, 12)


def s_lucie(c, lt, gt, t0):
    """« Lucie était pauvre. » Mansarde, bougie, elle raccommode."""
    cx, cy, z, r = cam(lt, 1.2, (0, 0, 1.0, 0), (0, -30, 1.12, 0), gt)

    def scene(c):
        D.table_bois(c, 40, 1330, 340)
        D.bougie(c, 190, 1330, gt, 1.2)
        pers(c, 620, 1800, 1050, 'lucie', 'triste', 'mains_jointes', gt=gt, look=-0.4)
    plan(c, [(0.6, lambda c: mansarde(c, gt)), (1.0, scene)], cx, cy, z, r)
    D.compteur(c, 620, 600, 9, 1.1)


def s_naissance(c, lt, gt, t0):
    """« Le jour où son fils est né, il lui restait un seul jour. » Elle berce le bébé ; compteur 1 JOUR rouge."""
    cx, cy, z, r = cam(lt, 2.7, (0, 0, 1.0, 0), (0, -80, 1.2, 0), gt)
    t1 = wt('SEUL', 15.0)

    def scene(c):
        D.lit(c, -60, 1500, 560)
        D.bougie(c, 980, 1350, gt, 1.0)
        pers(c, 560, 1820, 1060, 'lucie', 'content' if gt < t1 else 'triste', 'bercer', gt=gt, look=0.3,
             objet=lambda c, x, y, h: D.bebe(c, x, y + h * 0.02, h / 1000 * 0.95, gt))
    plan(c, [(0.6, lambda c: mansarde(c, gt)), (1.0, scene)], cx, cy, z, r)
    D.compteur(c, 560, 600, 1, 1.25 * (1 + 0.3 * (1 - pop(gt, t1))), rouge=gt >= t1)


def s_mairie(c, lt, gt, t0):
    """« À la mairie, il ne restait qu'un prénom gratuit. » Guichet, tableau des prénoms et leurs prix."""
    cx, cy, z, r = cam(lt, 2.3, (60, 40, 1.0, 0), (60, -40, 1.12, 0), gt)
    tg = wt('GRATUIT', 17.5)

    def salle(c):
        D.interieur(c, '#B8C4A8', '#ACB89C', '#6A5A44', 1450)
        D.tableau_prenoms(c, 470, 220, 560, 600, gt, gratuit_u=pop(gt, tg))
        text(c, 'MAIRIE', 230, 330, 80, '#F3E9D2', LINE, 10)
        pers(c, 760, 1700, 900, 'employe', 'neutre', gt=gt, look=-0.5)
        forme(c, D.rect(420, 1180, 800, 520), '#8A5A3A', D.LW)   # guichet
        forme(c, D.rect(400, 1150, 840, 50), '#6A4430', D.LW)

    def lucie(c):
        pers(c, 200, 1900, 1100, 'lucie', 'triste', 'bercer', gt=gt, look=0.6,
             objet=lambda c, x, y, h: D.bebe(c, x, y + h * 0.02, h / 1000 * 0.95, gt))
    plan(c, [(1.0, salle), (1.15, lucie)], cx, cy, z, r)


def s_celui(c, lt, gt, t0):
    """« Celui-là, personne n'en veut. » L'employé, méprisant, pose une fiche retournée."""
    cx, cy, z, r = cam(lt, 1.6, (0, 0, 1.0, 0), (0, -20, 1.08, 0), gt)

    def scene(c):
        D.interieur(c, '#B8C4A8', '#ACB89C', '#6A5A44', 1450)
        gros_plan(c, 540, 760, 2000, 'employe', 'mepris', gt=gt, look=0.3)
        forme(c, D.rect(-50, 1480, 1200, 600), '#8A5A3A', D.LW)
        forme(c, D.rect(400, 1360, 300, 200), '#F3E9D2', D.LW)
        text(c, '?', 550, 1500, 110, '#C8B898')
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_moi(c, lt, gt, t0):
    """« Moi, je le veux. » Lucie, déterminée, serre son bébé."""
    cx, cy, z, r = cam(lt, 1.0, (0, 0, 1.0, 0), (0, -30, 1.1, 0), gt)

    def scene(c):
        D.interieur(c, '#B8C4A8', '#ACB89C', '#6A5A44', 1450)
        gros_plan(c, 540, 700, 2000, 'lucie', 'determine', 'bercer', gt=gt, blink=False,
                  objet=lambda c, x, y, h: D.bebe(c, x, y + h * 0.02, h / 1000 * 0.95, gt))
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_broder(c, lt, gt, t0):
    """« Elle l'a brodé sur sa couverture. » L'envers de la broderie : fil rouge, aiguille — le prénom reste caché."""
    cx, cy, z, r = cam(lt, 1.6, (0, 0, 1.1, -3), (0, 0, 1.25, 2), gt)

    def scene(c):
        c.drawRect(skia.Rect.MakeLTRB(-500, -500, 1600, 2500), fill('#7A5236'))
        D.couverture(c, 540, 960, 1300, 1500, texte=None)
        rnd = random.Random(3)
        pts = [(rnd.uniform(200, 880), rnd.uniform(700, 1250)) for _ in range(14)]
        c.drawPath(courbe(pts, ferme=False, tension=0.6), trait(7, '#C8382E'))
        ax, ay = 640 + 40 * math.sin(gt * 4), 860 + 60 * math.sin(gt * 4)
        c.drawLine(ax, ay, ax + 260, ay - 300, trait(10, '#B8B8C0')); c.drawLine(ax, ay, ax + 260, ay - 300, trait(3))
        c.drawPath(courbe([(ax + 250, ay - 290), (ax + 400, ay - 380), (ax + 520, ay - 300), (ax + 700, ay - 420)], ferme=False), trait(6, '#C8382E'))
        forme(c, D.rect(ax + 170, ay + 170, 420, 260), '#D9A441', D.LW)          # manche moutarde
        forme(c, ovale(ax + 110, ay + 110, 120, 90), '#F2CDAE', D.LW)              # main
        forme(c, ovale(ax + 20, ay + 40, 45, 30), '#F2CDAE', D.LW)                 # pouce et index qui pincent l'aiguille
    plan(c, [(1.0, scene)], cx, cy, z, r)
    vignette(c)


def s_nuit(c, lt, gt, t0):
    """« Et cette nuit-là, elle a disparu. » Au-dessus du berceau, Lucie s'efface en paillettes."""
    cx, cy, z, r = cam(lt, 1.7, (0, 0, 1.0, 0), (0, -60, 1.15, 0), gt)
    u = ease(clamp((lt - 0.4) / 1.2))

    def scene(c):
        D.berceau(c, 330, 1600, 460)
        D.bebe(c, 330, 1480, 0.9, gt)
        pers(c, 720, 1800, 1050, 'lucie', 'pleure', gt=gt, look=-0.6, a=int(255 * (1 - u * 0.97)))
        D.particules(c, 720, 1800, 800, max(u, 0.05), gt, seed=7)
    plan(c, [(0.6, lambda c: mansarde(c, gt)), (1.0, scene)], cx, cy, z, r)
    c.drawRect(skia.Rect.MakeWH(1080, 1920), fill('#1E2440', 80))
    D.compteur(c, 720, 600, 0, 1.2, int(255 * (1 - u)), rouge=True)


def s_ecole(c, lt, gt, t0):
    """« À l'école, Enzo, un fils de riche, lui répétait… » La cour : Enzo et sa bande se moquent du petit."""
    cx, cy, z, r = cam(lt, 2.9, (-40, 0, 1.0, 0), (40, -30, 1.08, 0), gt)

    def scene(c):
        pers(c, 160, 1760, 760, 'petit', 'triste', gt=gt, look=0.6)
        pers(c, 600, 1740, 780, 'kid1', 'content', gt=gt, look=-0.6, seed=1)
        pers(c, 960, 1740, 770, 'kid2', 'content', gt=gt, look=-0.6, seed=2)
        pers(c, 780, 1800, 820, 'enzo', 'mepris', 'tendre', gt=gt, look=-0.8, seed=3)
    plan(c, [(0.5, lambda c: ecole(c, gt)), (1.0, scene)], cx, cy, z, r)
    D.compteur(c, 160, 900, 30, 0.9)
    D.compteur(c, 780, 860, 41000, 0.9)


def s_toi(c, lt, gt, t0):
    """« Toi, personne ne se souviendra jamais de toi. » Gros plan Enzo qui pointe du doigt."""
    cx, cy, z, r = cam(lt, 2.0, (0, 0, 1.0, 0), (0, -20, 1.08, 0), gt, 0.6)

    def scene(c):
        ecole(c, gt)
        gros_plan(c, 480, 760, 1700, 'enzo', 'mepris', 'tendre', gt=gt, look=0.5)
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_seul(c, lt, gt, t0):
    """« Le petit aurait dû disparaître dans le mois. » Seul sous la pluie, le compteur descend."""
    cx, cy, z, r = cam(lt, 2.3, (0, 0, 1.0, 0), (0, -40, 1.12, 0), gt)

    def scene(c):
        ecole(c, gt)
        c.drawRect(skia.Rect.MakeLTRB(-500, -500, 1600, 2500), fill('#3A4A6A', 90))
        pers(c, 540, 1800, 900, 'petit', 'triste', gt=gt)
        rnd = random.Random(int(gt * 20))
        for k in range(90):
            x, y = rnd.uniform(-100, 1180), rnd.uniform(-100, 2000)
            c.drawLine(x, y, x - 10, y + 50, trait(3, '#C8D8E8', 150))
    plan(c, [(1.0, scene)], cx, cy, z, r)
    D.compteur(c, 540, 700, max(1, 30 - int(lt * 12)), 1.1)


def s_monte(c, lt, gt, t0):
    """« Mais le chiffre au-dessus de sa tête ne faisait que monter. » Il lève les yeux : le compteur grimpe."""
    cx, cy, z, r = cam(lt, 2.5, (0, 80, 1.05, 0), (0, -60, 1.15, 0), gt)
    n = int(3 + (lt / 2.4) ** 3 * 30000)

    def scene(c):
        ecole(c, gt)
        gros_plan(c, 540, 1530, 1500, 'petit', 'choc', gt=gt, blink=False)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    D.compteur(c, 540, 520, n, 1.4)
    for k in range(8):
        D.plus_un(c, 540 + (k % 2 * 2 - 1) * 260, 470, ((gt - t0 - k * 0.3) % 2.4) / 0.9)


def s_photo(c, lt, gt, t0):
    """« 80 ans plus tard, toute sa classe avait disparu. Sauf lui. » La photo de classe : les visages s'effacent un à un."""
    t_sauf = wt('SAUF', 36.3) - 0.05
    if gt < t_sauf:
        cx, cy, z, r = cam(lt, t_sauf - t0, (0, 0, 1.0, 0), (0, 0, 1.06, 0), gt, 0.2)
    else:
        cx, cy, z, r = cam(gt - t_sauf, 0.7, (0, 0, 1.06, 0), (-200, -60, 1.8, 0), gt, 0.2)
    eleves = ['kid1', 'kid3', 'kid2', 'enzo', 'kid2', 'petit', 'kid3', 'kid1']
    ordre = [3, 0, 6, 2, 7, 4, 1]

    def scene(c):
        D.interieur(c, '#C9B08A', '#BCA27C', '#7A5236', 1600)
        forme(c, D.rect(110, 430, 860, 900), '#6A4A36', D.LW)
        forme(c, D.rect(150, 470, 780, 820), '#E8DCC0', D.LW)
        sepia(c)
        c.save(); c.clipRect(skia.Rect.MakeXYWH(150, 470, 780, 820))
        c.drawRect(skia.Rect.MakeXYWH(150, 470, 780, 820), fill('#9CC8D8'))
        c.drawRect(skia.Rect.MakeXYWH(150, 1000, 780, 300), fill('#C8B08A'))
        for i, q in enumerate(eleves):
            row = i // 4
            x = 250 + (i % 4) * 195 + row * 30; fy = 1080 + row * 240
            k = ordre.index(i) if i in ordre else 99
            a = 1 - clamp((gt - (t0 + 0.3 + k * 0.3)) / 0.35)
            if a > 0:
                Hd.perso(c, x, fy, 440, q, 'content', a=int(255 * a))
        c.restore(); c.restore()
        text(c, 'CLASSE DE 1946', 540, 1250, 44, LINE, font='marker')
    plan(c, [(1.0, scene)], cx, cy, z, r)
    if gt < t_sauf:
        titre(c, '80 ANS PLUS TARD', 300, 90, '#FFFFFF')


def s_porte(c, lt, gt, t0):
    """« Enzo, presque transparent, a frappé à sa porte. » Nuit, Enzo vieux et fantomatique frappe."""
    cx, cy, z, r = cam(lt, 2.7, (60, 0, 1.0, 0), (40, -40, 1.1, 0), gt)
    frappe = math.sin(gt * 9) > 0.3 and lt < 2.0

    def scene(c):
        D.ciel(c, 'nuit', soleil=(880, 260, 70), etoiles=True)
        forme(c, D.rect(380, 300, 900, 1200), '#5E6A8A', D.LW)
        D.porte(c, 660, 1500, 300, 600)
        forme(c, D.rect(450, 700, 150, 200), '#FBE7A8', 4)
        c.drawCircle(525, 800, 140, fill('#FFE8A0', 40))
        D.paves(c, 1500, nuit=True)
        pers(c, 380 + (12 if frappe else 0), 1800, 1060, 'enzo_v', 'triste', 'tendre', gt=gt, look=0.8, a=120)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    D.compteur(c, 380, 640, 1, 1.1, 200, rouge=True)
    if frappe:
        text(c, 'TOC', 830, 1080, 60, '#F3E9D2', LINE, 8, rot=-8)


def s_secret(c, lt, gt, t0):
    """« C'est quoi ton secret ? » Gros plan d'Enzo, transparent, désespéré."""
    cx, cy, z, r = cam(lt, 1.1, (0, 0, 1.0, 0), (0, -20, 1.08, 0), gt, 0.5)

    def scene(c):
        D.ciel(c, 'nuit', etoiles=True)
        forme(c, D.rect(-100, 200, 1300, 1800), '#5E6A8A', D.LW)
        gros_plan(c, 540, 780, 2100, 'enzo_v', 'pleure', gt=gt, a=150, blink=False)
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_montre(c, lt, gt, t0):
    """« Le vieil homme lui a montré sa couverture. » Dans l'encadrement lumineux, il tend la vieille couverture."""
    cx, cy, z, r = cam(lt, 1.8, (0, 0, 1.0, 0), (0, -40, 1.1, 0), gt)

    def scene(c):
        D.ciel(c, 'nuit', etoiles=True)
        forme(c, D.rect(-100, 200, 1300, 1400), '#5E6A8A', D.LW)
        D.porte(c, 330, 1500, 420, 900, ouv=1.0, lumiere=True)
        c.drawCircle(540, 1050, 600, fill('#FFE8A0', 40))
        pers(c, 540, 1520, 900, 'vieux', 'content', 'bercer', gt=gt, objet=couverture_tenue)
        D.paves(c, 1500, nuit=True)
        pers(c, 160, 2400, 1300, 'enzo_v', dos=True, gt=gt, a=120)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    D.compteur(c, 540, 520, 1204330, 1.1)


def s_reveal(c, lt, gt, t0):
    """« Le prénom brodé dessus, c'était… PERSONNE. » La couverture se déplie, le prénom apparaît."""
    tp = wt('PERSONNE', 44.3)
    cx, cy, z, r = cam(lt, tp - t0, (0, 0, 1.25, -2), (0, 0, 1.05, 0), gt, 0.2)
    rev = clamp((gt - (tp - 0.9)) / 0.9)

    def scene(c):
        c.drawRect(skia.Rect.MakeLTRB(-500, -500, 1600, 2500), fill('#3A2A30'))
        c.drawCircle(540, 900, 700, fill('#FFE8A0', 50))
        D.couverture(c, 540, 900, 1000, 760, 'PERSONNE', revele=rev)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    if gt >= tp:
        c.drawRect(skia.Rect.MakeWH(1080, 1920), fill('#FFFFFF', int(160 * (1 - clamp((gt - tp) / 0.3)))))
    vignette(c, 140)


def s_appel(texte, decor):
    def s(c, lt, gt, t0):
        """Le monde dit « personne » sans le savoir : chaque phrase lui donne +1."""
        cx, cy, z, r = cam(lt, 1.0, (0, 0, 1.0, 0), (0, -30, 1.1, 0), gt)
        plan(c, [(1.0, lambda c: decor(c, gt))], cx, cy, z, r)
        a = t0 + 0.15
        D.bulle(c, 560, 560, texte, 52, queue=(0.3, 1), scale=pop(gt, a))
        D.compteur(c, 760, 200, 1204331 + (gt > a + 0.3), 0.8)
        D.plus_un(c, 960, 170, (gt - a - 0.3) / 0.8)
    return s


def deco_bureau(c, gt):
    D.interieur(c, '#A8B8C8', '#9CACBC', '#5A5A6A', 1450)
    pers(c, 380, 1800, 1000, 'lea', 'neutre', gt=gt, look=0.4)
    D.table_bois(c, 80, 1400, 920, coul='#7A5A44')
    forme(c, D.rrect(640, 1320, 180, 80, 20), '#C8382E', D.LW)


def deco_porte(c, gt):
    rue(c, gt, 'jour', seed=21)
    D.porte(c, 600, 1560, 320, 600)
    pers(c, 330, 1800, 1000, 'pass2_h', 'neutre', 'tendre', gt=gt, look=0.6)


def s_monde(c, lt, gt, t0):
    """« Le monde entier disait son prénom. » La planète, couverte de bulles « PERSONNE » qui éclosent partout."""
    cx, cy, z, r = cam(lt, 1.6, (0, 0, 0.9, 0), (0, 0, 1.05, 0), gt)

    def scene(c):
        c.drawRect(skia.Rect.MakeLTRB(-1000, -1000, 2200, 3000), fill('#1E2440'))
        rnd = random.Random(2)
        for k in range(80):
            c.drawCircle(rnd.uniform(-200, 1300), rnd.uniform(-200, 2100), rnd.uniform(1.5, 3.5), fill('#F4EED8', 180))
        forme(c, ovale(540, 1000, 420, 420), '#5E8CB8', D.LW)
        c.save(); c.clipPath(ovale(540, 1000, 420, 420), doAntiAlias=True)
        for (x, y, rx, ry) in ((420, 860, 200, 140), (700, 1120, 170, 230), (380, 1200, 120, 90), (700, 780, 110, 70)):
            forme(c, courbe([(x - rx, y), (x - rx * 0.3, y - ry), (x + rx, y - ry * 0.6), (x + rx * 0.8, y + ry), (x - rx * 0.5, y + ry * 0.7)], tension=0.9), '#7CB46A', 4)
        c.restore()
    plan(c, [(1.0, scene)], cx, cy, z, r)
    rnd = random.Random(9)
    for k in range(14):
        a = t0 + 0.05 + k * 0.1
        ang = rnd.uniform(0, 6.28)
        x, y = 540 + math.cos(ang) * rnd.uniform(200, 380), 1000 + math.sin(ang) * rnd.uniform(250, 520)
        if gt >= a:
            D.bulle(c, x, y, 'PERSONNE', 34, scale=pop(gt, a) * 0.9, couleur_txt='#C8382E')
    D.compteur(c, 540, 330, 1204332 + int(clamp(lt / 1.5) * 4000), 1.0)


def s_tous(c, lt, gt, t0):
    """« Tous les jours, sans le savoir. » Le vieil homme chez lui, le compteur file vers le haut."""
    cx, cy, z, r = cam(lt, 1.5, (0, 0, 1.0, 0), (0, -40, 1.12, 0), gt)

    def scene(c):
        D.interieur(c, '#D8B894', '#C9A47E', '#8A6244', 1450)
        D.fenetre(c, 560, 380, 380, 520, 'jour', rideaux='#C8624A')
        pers(c, 380, 1800, 1000, 'vieux', 'content', gt=gt, look=0.6)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    D.compteur(c, 380, 620, 1210000 + int(lt * 300000), 1.0)
    for k in range(6):
        D.plus_un(c, 380 + (k % 3 - 1) * 200, 560, ((gt - t0 - k * 0.2) % 1.2) / 0.8)


def s_meme(c, lt, gt, t0):
    """« Même Enzo. À chaque “personne ne se souviendra de toi”… » Souvenir sépia : chaque insulte lui donnait +1."""
    cx, cy, z, r = cam(lt, 2.9, (0, 0, 1.0, 0), (0, -30, 1.1, 0), gt)
    tp = wt('PERSONNE', 51.4)

    def scene(c):
        ecole(c, gt)
        pers(c, 260, 1780, 800, 'petit', 'triste', gt=gt, look=0.6)
        pers(c, 760, 1780, 840, 'enzo', 'mepris', 'tendre', gt=gt, look=-0.8)
    sepia(c)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    c.restore()
    vignette(c, 150)
    if gt >= tp - 0.1:
        D.bulle(c, 600, 640, 'PERSONNE NE SE SOUVIENDRA DE TOI !', 38, queue=(0.6, 1), scale=pop(gt, tp - 0.1))
    D.compteur(c, 260, 860, 30 + (gt > tp + 0.2), 0.9)
    D.plus_un(c, 430, 820, (gt - tp - 0.2) / 0.9)


def s_offrait(c, lt, gt, t0):
    """« Il lui offrait un jour de plus. » Enzo comprend, et s'efface sur le seuil."""
    cx, cy, z, r = cam(lt, 1.4, (0, 0, 1.0, 0), (0, -40, 1.12, 0), gt)
    u = ease(clamp((lt - 0.3) / 1.1))

    def scene(c):
        D.ciel(c, 'nuit', etoiles=True)
        forme(c, D.rect(-100, 200, 1300, 1400), '#5E6A8A', D.LW)
        D.porte(c, 560, 1500, 420, 900, ouv=1.0, lumiere=True)
        pers(c, 770, 1520, 880, 'vieux', 'triste', 'bercer', gt=gt, look=-0.6, objet=couverture_tenue)
        D.paves(c, 1500, nuit=True)
        pers(c, 330, 1820, 1060, 'enzo_v', 'pleure', gt=gt, look=0.7, a=int(120 * (1 - u)))
        D.particules(c, 330, 1820, 800, max(u, 0.1), gt, seed=11)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    D.compteur(c, 770, 560, 1214001 + (lt > 0.5), 0.9)
    D.plus_un(c, 960, 520, (lt - 0.5) / 0.9)


def s_eternel(c, lt, gt, t0):
    """« On dit que personne ne vit éternellement. » Aube sur la ville, le vieil homme et son compteur infini."""
    cx, cy, z, r = cam(lt, 2.0, (0, -40, 1.12, 0), (0, 20, 1.0, 0), gt)

    def scene(c):
        D.ciel(c, 'aube', soleil=(760, 640, 150))
        D.montagnes(c, 1000)
        D.ville(c, 1350, seed=6, echelle=0.7)
        D.paves(c, 1350, '#A8B88A')
        pers(c, 540, 1800, 1000, 'vieux', 'content', gt=gt)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    D.compteur(c, 540, 620, 0, 1.2, txt='∞ JOURS')


def s_fin(c, lt, gt, t0):
    """« Et c'est vrai. Personne. » La couverture, puis la question finale."""
    cx, cy, z, r = cam(lt, END - t0, (0, 0, 1.0, 0), (0, 0, 1.12, 0), gt)

    def scene(c):
        c.drawRect(skia.Rect.MakeLTRB(-500, -500, 1600, 2500), fill('#3A2A30'))
        c.drawCircle(540, 1000, 700, fill('#FFE8A0', 50))
        D.couverture(c, 540, 1000, 1000, 760, 'PERSONNE', revele=1.0)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    vignette(c, 150)
    tq = V.end + 0.15
    if gt >= tq:
        titre(c, 'TON PRÉNOM TE FERAIT', 330, 84, '#FFFFFF', t0=tq, gt=gt)
        titre(c, 'VIVRE COMBIEN DE TEMPS ?', 440, 84, JAUNE, t0=tq + 0.15, gt=gt)


def _c(word, after=0, nth=1, d=0.05):
    return wt(word, after, nth) - d


_PLANS = [
    (0.0, s_hook),
    (_c('CHAQUE', 3.0), s_regle),
    (_c('QUAND', 5.2), s_oubli),
    (_c('LES', 7.3), s_stars),
    (_c('LES', 8.8), s_vieux),
    (_c('ALORS', 10.2), s_riches),
    (_c('LUCIE', 12.2), s_lucie),
    (_c('LE', 13.4), s_naissance),
    (_c('À', 16.2), s_mairie),
    (_c('CELUI-LÀ', 18.4), s_celui),
    (_c('MOI', 20.0), s_moi),
    (_c('ELLE', 21.0), s_broder),
    (_c('ET', 22.6), s_nuit),
    (_c('À', 24.3), s_ecole),
    (_c('TOI', 27.1), s_toi),
    (_c('LE', 29.2), s_seul),
    (_c('MAIS', 31.4), s_monte),
    (_c('80', 33.9), s_photo),
    (_c('ENZO', 37.1), s_porte),
    (_c("C'EST", 39.9), s_secret),
    (_c('LE', 40.9), s_montre),
    (_c('LE', 42.7), s_reveal),
    (_c('PERSONNE', 45.5), s_appel('PERSONNE NE RÉPOND.', deco_bureau)),
    (_c('IL', 46.4), s_appel("IL N'Y A PERSONNE.", deco_porte)),
    (_c('LE', 47.3), s_monde),
    (_c('TOUS', 48.9), s_tous),
    (_c('MÊME', 50.4), s_meme),
    (_c('IL', 53.3), s_offrait),
    (_c('ON', 54.7), s_eternel),
    (_c('ET', 56.7), s_fin),
]
PLAN = [(t, (lambda c, lt, gt, _f=f, _t=t: _f(c, lt, gt, _t)), 'left', i > 0) for i, (t, f) in enumerate(_PLANS)]


class Final(HZ.Final):
    pass


def build():
    ep = Final(HERE, V, PLAN, END, name='personne', cap_y=1280,
               key_y={'PERSONNE', 'PRÉNOM', 'PRÉNOMS', 'LUCIE', 'ENZO', 'VIE', 'JOUR', 'GRATUIT', 'ÉTERNELLEMENT'},
               key_r={'DISPARAIS', 'DISPARU', 'DISPARAÎTRE', 'PAUVRE', 'JAMAIS', 'SECRET', "S'EFFACENT"})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.05), (V.end + 0.1, END + 1)]
    return ep


def events(ep):
    return []  # aucun bruitage : la musique sera ajoutée sur TikTok


def debut(ep, t0=0.0, t1=3.3, nom='debut.mp4', echelle=1):
    import subprocess
    from multiprocessing import Pool
    S._EP = ep
    ep.mix([])
    k0, k1 = int(t0 * S.FPS), int(t1 * S.FPS)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{1080 * echelle}x{1920 * echelle}', '-r', str(S.FPS), '-i', '-',
                            '-ss', str(t0), '-i', os.path.join(HERE, 'mix.wav'), '-t', str(t1 - t0), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p',
                            '-c:a', 'aac', '-movflags', '+faststart', os.path.join(HERE, nom)], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(S._raw_global, [(k / S.FPS, echelle) for k in range(k0, k1)], chunksize=2):
            enc.stdin.write(b)
    enc.stdin.close(); enc.wait()


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        n = len(PLAN)
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < n else END - 0.8 for i in range(n)]
        print('coupes:', [round(x, 2) for x in ep.cuts[:-1]], 'fin', END)
        os.makedirs(os.path.join(HERE, 'apercu'), exist_ok=True)
        ep.apercu(ts)
        from PIL import Image
        cols, rows = 6, (len(ts) + 5) // 6
        s = Image.new('RGB', (cols * 220, rows * 391), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((220, 391)), ((i % cols) * 220, (i // cols) * 391))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'debut':
        debut(ep, float(sys.argv[2]) if len(sys.argv) > 2 else 0.0, float(sys.argv[3]) if len(sys.argv) > 3 else 3.3,
              sys.argv[4] if len(sys.argv) > 4 else 'debut.mp4')
    elif cmd == 'rendu':
        ep.rendu(events(ep))
