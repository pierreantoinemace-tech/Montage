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
                         chaussures='#4A2E22', moustache='#3A2418', largeur=0.38, iris='#6A4A2A')


V = S.Voix(HERE, fix={'SIRENE': 'SIRÈNE', 'A': 'À', 'OÙ': 'OU'})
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
            DC.lampadaire(c, lx, y + 60, 900, nuit > 0.3)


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
    c.drawRect(skia.Rect.MakeXYWH(x - 120, y - 556, 240, 38 * (1 - fente * 0.8)), P('#B8B8C0'))
    c.drawCircle(x + w / 2 - 70, y - 520, 22, P('#E0C060')); c.drawCircle(x + w / 2 - 70, y - 520, 22, P(LINE, 'stroke', 5))
    for k, vy in enumerate((y - h + 180, y - 700, y - 260)):  # verrous
        v = clamp(verrou * 3 - k)
        shape(c, rrect(x + w / 2 - 40, vy - 40, 120, 80, 10), '#5A6070', 6)
        bx = lerp(x + w / 2 + 120, x + w / 2 - 170, ease(v))
        shape(c, rrect(bx - 60, vy - 18, 200, 36, 10), '#AEB4C2', 6)
        if 0 < v < 1:
            for j in range(4):
                a = j * 1.6 + gt * 20
                c.drawLine(x + w / 2 - 40, vy, x + w / 2 - 40 + math.cos(a) * 50, vy + math.sin(a) * 50, P('#FFE58A', 'stroke', 5))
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
        PS.perso(c, 980, 1150, 600, 'papa_n', 'fier', t=0.6, ombre=False, bob=False)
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


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    """Plan fixe qui pousse lentement : un vélo oublié dans la rue ; le soleil tombe en accéléré, la nuit arrive… le vélo disparaît."""
    cx, cy, z, r = DC.camera(lt, 3.86, [(0, -40, 60, 1.0, 0), (1, 20, -40, 1.22, 0)], gt, 0.4)
    u = clamp(lt / 2.6)
    disp = clamp((lt - 2.7) / 0.35)
    plan(c, [(0.05, lambda c: ciel(c, u), None),
             (0.5, lambda c: (rue(c, gt, clamp(u * 1.4), u, seed=8, y=1300), nuit_voile(c, u * 0.6)), dict(contour=2, anim=True)),
             (1.0, lambda c: (c.drawRect(skia.Rect.MakeLTRB(-3000, 1640, 4000, 3000), P('#6A5E52')), nuit_voile(c, u * 0.6)), dict(contour=0, anim=True)),
             (1.0, lambda c: (DC.velo(c, 560, 1720, 1.1, '#E8553E') if disp < 1 else None), dict(contour=3, ombre=(14, 20, 10, int(100 * (1 - disp))), anim=True, voile=('#FFFFFF', disp) if disp > 0 else None))],
         cx, cy, z, r)
    if 0 < disp < 1:
        halo(c, 560, 1600, 300 * (1 - disp), '#CFE0FF', int(200 * (1 - disp)))
    titre(c, 'CE QUI RESTE DEHORS', 300, 100)
    titre(c, 'LA NUIT LE GARDE', 420, 120, JAUNE)


def s_sirene(c, lt, gt):
    """Contre-plongée sur la tour de la sirène qui hurle, puis panoramique vers les gens qui courent rentrer."""
    cx, cy, z, r = DC.camera(lt, 2.46, [(0, 0, -200, 1.15, -4), (1, 0, 60, 1.0, 3)], gt, 0.9)
    plan(c, [(0.05, lambda c: ciel(c, 0.15), None),
             (0.5, lambda c: rue(c, gt, 0.2, 0.0, seed=11, y=1500), dict(contour=2, voile=('#E8807A', 0.25))),
             (0.8, lambda c: sirene(c, 540, 1300, gt, True, 1.3), dict(contour=2, anim=True)),
             (1.0, lambda c: [PS.perso(c, (x + lt * 500) % 1700 - 300, 1900 + k * 30, 640, q, 'choc', t=gt * 2 + k, look=0.9) for k, (x, q) in enumerate(((0, 'client'), (500, 'mamie2'), (950, 'voisin')))], KW_PERSO)],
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
    tf = wt('FRAPPER', 9.7)
    if gt > tf - 0.3:
        for k, (x, y) in enumerate(((240, 1150), (760, 900), (470, 1450))):
            tk = tf - 0.3 + k * 0.28
            if gt > tk:
                text(c, 'TOC', x, y, 90, '#CFE0FF', LINE, 9, rot=(-8, 6, -4)[k], scale=back_out(clamp((gt - tk) / 0.18)))


def s_disparus(c, lt, gt):
    """Dans une maison voisine : une famille figée à table, la porte tremble sous les coups ; personne ne bouge."""
    cx, cy, z, r = DC.camera(lt, 2.64, [(0, 0, 0, 1.0, 0), (1, 0, -60, 1.15, 0)], gt, 0.3)

    def salle(c):
        entree(c, gt, 1.0, photo=False)
        porte(c, 860, 1500, w=380, h=900, verrou=1.0, sec=1.0 if (gt * 2.2) % 1 < 0.25 else 0.0, gt=gt)
        shape(c, rrect(-200, 1360, 900, 70, 10), '#8C5A3C', 7)
        c.drawRect(skia.Rect.MakeLTRB(-150, 1430, 650, 1450), P(LINE))
    plan(c, [(0.8, salle, dict(contour=2, anim=True)),
             (1.0, lambda c: (PS.perso(c, 80, 1700, 780, 'mamie2', 'triste', mains=[(10, 1130), (150, 1130)], t=gt, look=0.6),
                              PS.perso(c, 420, 1720, 820, 'voisin', 'choc', t=gt, look=0.8, blink=False)), KW_PERSO)], cx, cy, z, r)
    nuit_voile(c, 0.25)
    if (gt * 2.2) % 1 < 0.25:
        text(c, 'TOC', 760, 700, 90, '#FFFFFF', LINE, 9, rot=6)
    ts = wt('SUPPLIENT', 11.6)
    if gt > ts - 0.1:
        titre(c, 'OUVREZ-NOUS…', 300, 100, '#CFE0FF', ts, gt)


def s_regle(c, lt, gt):
    """La règle en image : une porte s'ouvre sur la nuit — une silhouette entre, celui qui a ouvert est aspiré dehors."""
    cx, cy, z, r = DC.camera(lt, 4.76, [(0, 0, 0, 1.0, 0), (1, 0, -30, 1.1, 0)], gt, 0.3)
    tr = wt('RENTRER', 15.3)
    u = ease((gt - tr) / 1.6)

    def scene(c):
        vgrad(c, skia.Rect.MakeLTRB(-800, -800, W + 800, H + 800), ['#2A2238', '#3A3048'])
        shape(c, rrect(290, 500, 500, 1000, 6), '#0C1230', 8)  # embrasure : la nuit
        halo(c, 540, 1000, 500, LUNE, 90)
        c.drawRect(skia.Rect.MakeLTRB(-800, 1500, W + 800, H + 800), P('#3A2E2A'))
        c.drawLine(-800, 1500, W + 800, 1500, P(LINE, 'stroke', 6))
        c.save(); c.translate(790, 0); c.scale(lerp(1, 0.25, ease(min(1, lt / 0.6))), 1); c.translate(-790, 0)
        shape(c, rrect(290, 500, 500, 1000, 6), '#8C5A3C', 7)
        c.restore()

    def gens(c):
        if u < 1:
            O1.silhouette(c, lambda cc: PS.perso(cc, lerp(540, 540, u), lerp(1500, 1500, u), lerp(620, 900, u), 'voisin', 'fier', t=gt, ombre=False, bob=False), a=int(200 * (1 - u * 0.2)), flou=2)
        PS.perso(c, lerp(400, 560, u), lerp(1900, 1500, u), lerp(880, 560, u), 'client', 'choc', t=gt, look=lerp(0.6, 0, u), back=u > 0.5, ombre=u < 0.5)
    plan(c, [(0.8, scene, dict(contour=0, anim=True)), (1.0, gens, KW_PERSO)], cx, cy, z, r)
    if u > 0.3:
        titre(c, 'UN QUI ENTRE', 280, 100, '#FFFFFF')
        titre(c, 'UN QUI SORT', 390, 100, ROUGE)


def s_papa(c, lt, gt):
    """Flashback sépia : papa dehors, au couchant, la porte qui se referme devant lui."""
    cx, cy, z, r = DC.camera(lt, 1.92, [(0, 0, 0, 1.15, 0), (1, 0, -40, 1.05, 0)], gt, 0.4)

    def scene(c):
        plan(c, [(0.05, lambda c: ciel(c, 0.5), None),
                 (0.7, lambda c: (maison(c, 200, 1600, 700, 1100, '#E8C8A0', '#8C4A3C', 1.0, 0.5), nuit_voile(c, 0.3)), dict(contour=2)),
                 (1.0, lambda c: PS.perso(c, 760, 1950, 900, 'papa_n', 'triste', mains=[(620, 1400), (900, 1450)], t=gt, back=True), KW_PERSO)], cx, cy, z, r)
    souvenir(c, scene)
    etiquette(c, 'IL Y A 3 ANS', SAFE_CX, 300, 70, '#FFFFFF', LINE, clamp(lt / 0.3), rot=-3)


def s_promesse(c, lt, gt):
    """Très gros plan : maman tient le visage de son fils entre ses mains. « JAMAIS. »"""
    cx, cy, z, r = DC.camera(lt, 4.52, [(0, -80, 0, 1.0, 0), (0.6, 60, -20, 1.12, 0), (1, 120, -40, 1.25, 2)], gt, 0.5)
    tj = wt('JAMAIS', 23.5)

    def gens(c):
        PS.perso(c, 300, 2500, 1500, 'nathan', 'triste', t=gt, look=0.6, ombre=False, bob=False)
        PS.perso(c, 840, 2700, 1900, 'maman_n', 'decide' if gt > tj - 0.2 else 'triste', mains=[(500, 1400), (560, 1600)], t=gt, look=-0.7, ombre=False, bob=False)
    plan(c, [(0.6, lambda c: O1.chambre(c, gt, False, True), dict(contour=2, flou=6)), (1.0, gens, KW_PERSO)], cx, cy, z, r)
    nuit_voile(c, 0.2)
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
    """Plongée depuis la fenêtre : Tom court après le chat dans la rue, la sirène hurle, le ciel s'assombrit."""
    cx, cy, z, r = DC.camera(lt, 2.54, [(0, 0, -60, 1.0, 0), (1, 160, 0, 1.1, 0)], gt, 0.6)
    xt = lerp(200, 820, clamp(lt / 2.4))
    plan(c, [(0.05, lambda c: ciel(c, 0.4), None),
             (0.6, lambda c: (rue(c, gt, 0.6, 0.3, seed=21, y=1300), nuit_voile(c, 0.2)), dict(contour=2)),
             (1.0, lambda c: (c.drawRect(skia.Rect.MakeLTRB(-3000, 1500, 4000, 3000), P('#7A6E62')), DC.chat(c, xt + 260, 1700, 0.9, gt * 3, '#E0A243'),
                              PS.perso(c, xt, 1760, 520, 'tom', 'fier', mains=[(xt + 60, 1420), (xt + 90, 1440)], t=gt * 3, look=0.9)), KW_PERSO)],
         cx, cy, z, r)
    nuit_voile(c, 0.2)
    sirene(c, 960, 700, gt, True, 0.45)
    etiquette(c, 'TOM, 7 ANS', SAFE_CX, 300, 70, JAUNE, LINE, clamp((gt - wt('TOM', 27.9) + 0.1) / 0.25), rot=-3)


def s_verrouillee(c, lt, gt):
    """Contrechamp : Tom se retourne, la porte de la maison se referme et se verrouille ; le ciel devient nuit."""
    cx, cy, z, r = DC.camera(lt, 1.64, [(0, 0, 0, 1.0, 0), (1, 0, -60, 1.18, 0)], gt, 0.5)
    u = clamp(lt / 1.4)
    plan(c, [(0.05, lambda c: ciel(c, 0.6 + 0.4 * u), None),
             (0.8, lambda c: (maison(c, 190, 1600, 700, 1100, '#E8C8A0', '#8C4A3C', 1.0, 1.0), nuit_voile(c, 0.4 + 0.3 * u)), dict(contour=2, anim=True)),
             (1.0, lambda c: (PS.perso(c, 540, 1960, 700, 'tom', 'choc', t=gt, look=0.0), nuit_voile(c, 0.3 * u)), KW_PERSO)], cx, cy, z, r)
    if lt > 0.3:
        text(c, 'CLAC', 760, 1000, 110, '#FFFFFF', LINE, 10, rot=-6, scale=back_out(clamp((lt - 0.3) / 0.15)))


def s_toc(c, lt, gt):
    """Intérieur, plan fixe sur la porte : elle tremble sous les coups. TOC TOC TOC."""
    cx, cy, z, r = DC.camera(lt, 1.1, [(0, 0, 0, 1.1, 0), (1, 0, 0, 1.2, 0)], gt, 0.6)
    k = (gt * 3) % 1 < 0.2
    plan(c, [(1.0, lambda c: (entree(c, gt), porte(c, 540, 1500, verrou=1.0, sec=1.0 if k else 0.0, gt=gt)), dict(contour=0, anim=True))], cx, cy, z, r)
    nuit_voile(c, 0.15)
    toc(c, gt, wt('FRAPPÉ', 31) - 0.1, 540, 700)


def s_peur(c, lt, gt):
    """Dehors, la nuit : Tom, tout petit devant l'immense porte, frappe en pleurant."""
    cx, cy, z, r = DC.camera(lt, 1.5, [(0, 0, 60, 1.0, 0), (1, 0, -60, 1.25, 0)], gt, 0.5)
    plan(c, [(0.05, lambda c: ciel(c, 1.0), None),
             (0.8, lambda c: (maison(c, -40, 1700, 1160, 1500, '#E8C8A0', '#8C4A3C', 1.0, 1.0), nuit_voile(c, 0.6)), dict(contour=2)),
             (1.0, lambda c: (PS.perso(c, 560, 1900, 560, 'tom', 'triste', mains=[(560, 1420), (640, 1440 + 20 * math.sin(gt * 18))], t=gt, back=False, look=0.2), nuit_voile(c, 0.35)), KW_PERSO)],
         cx, cy, z, r)
    halo(c, 230, 300, 400, LUNE, 60)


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
        if d > 0:
            yy = lerp(-560, -380, d * d) + 1500
            shape(c, oval(540, yy, 34, 34), '#E0C060', 5); c.drawCircle(540, yy, 22, P('#F4F1E8'))
            c.drawLine(540, yy - 34, 540, yy - 70, P('#5A3A26', 'stroke', 12))
    plan(c, [(1.0, scene, dict(contour=0, anim=True))], cx, cy - 560 + 1500 - 960 + 20, z, r)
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
    L = S.sfx_lib(); cu = ep.cuts
    return [(0.0, L['wind'](4), 0.3), (2.7, 'sparkle', 0.5), (cu[1], 'hum', 0.5), (wt('VERROUILLENT', 7.9) - 0.1, 'impact', 0.5),
            (wt('VERROUILLENT', 7.9) + 0.15, 'impact', 0.4), (wt('VERROUILLENT', 7.9) + 0.4, 'impact', 0.4),
            (wt('FRAPPER', 9.7) - 0.2, L['thud'](), 0.5), (cu[4], 'heartbeat', 0.3), (cu[5], L['wind'](3), 0.3),
            (cu[6], 'ting', 0.3), (wt('JAMAIS', 23.5), 'impact', 0.6), (cu[9], 'hum', 0.4), (cu[10] + 0.3, 'impact', 0.6),
            (wt('FRAPPÉ', 31) - 0.1, L['thud'](), 0.6), (wt('FRAPPÉ', 31) + 0.22, L['thud'](), 0.6), (wt('FRAPPÉ', 31) + 0.54, L['thud'](), 0.6),
            (cu[13], 'heartbeat', 0.5), (wt('GLISSÉ', 37.2), 'scrub', 0.4), (wt('GLISSÉ', 37.2) + 0.5, 'ting', 0.5), (cu[15], 'impact', 0.5),
            (wt("J'OUVRE", 39.5) - 0.1, 'pop', 0.6), (wt('TIENS', 41.5) - 0.1, 'pop', 0.6), (wt('RÉPONDS', 42.6), 'ting', 0.5)]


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
