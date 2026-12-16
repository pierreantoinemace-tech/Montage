"""L'ANGE GARDIEN — dans cette ville, chacun a un ange gardien. Style Hilda.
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
sys.path.insert(1, os.path.join(ROOT, 'personne'))
import skia
import serie as S
from dessin import text, measure, lerp, clamp, ease, back_out
import decor as DC
import hilda as Hd
import decors_h as D
import decors_a as A
from hilda import fill, trait, forme, courbe, ovale, mix, LINE

O1, HZ = NT.O1, NT.HZ
titre = O1.titre
JAUNE = O1.JAUNE
OR = A.OR


def _fix(words):
    m = {'SOEUR': 'SŒUR', 'N°12': 'DOUZE', 'POUSSÉ': 'POUSSÉE', 'SORTI': 'SORTIE'}
    out = []
    for w in words:
        w['t'] = m.get(w['t'], w['t'])
        if w['t'].strip(' «»"!?') == '':
            continue
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix_fn=_fix)
wt = V.wt
END = round(V.end + 2.4, 2)

Hd.CAST['lina_p'] = dict(Hd.CAST['lina'], sac=None)          # Lina à 4 ans (souvenir)
Hd.CAST['papi'] = dict(Hd.CAST['vieux'], echarpe=None)
Hd.CAST['voisine'] = dict(Hd.CAST['lea'])
Hd.CAST['voisin'] = dict(Hd.CAST['passant2'])


# ------------------------------------------------------------------ outils
def plan(c, couches, cx=0.0, cy=0.0, z=1.0, r=0.0):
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
    ad = Hd.CAST[qui].get('adulte', True)
    pers(c, x, hc + h * (0.902 if ad else 0.875), h, qui, emo, pose, gt, **kw)


def sepia(c):
    m = [0.393, 0.769, 0.189, 0, 0, 0.349, 0.686, 0.168, 0, 0, 0.272, 0.534, 0.131, 0, 0, 0, 0, 0, 1, 0]
    p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Matrix(m))
    c.saveLayer(None, p)


def froid(c):
    m = [0.75, 0.1, 0.1, 0, 0, 0.05, 0.8, 0.15, 0, 0, 0.1, 0.15, 0.95, 0, 0.02, 0, 0, 0, 1, 0]
    p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Matrix(m))
    c.saveLayer(None, p)


def pop(gt, t0, d=0.25):
    return back_out(clamp((gt - t0) / d)) if gt >= t0 else 0.0


def vignette(c, a=110):
    sh = skia.GradientShader.MakeRadial((540, 900), 1250, [skia.Color(0, 0, 0, 0), skia.Color(20, 10, 4, a)], [0.55, 1.0])
    c.drawRect(skia.Rect.MakeWH(1080, 1920), skia.Paint(Shader=sh))


def ailes(c, x, y, s=1.0, a=255, ouv=1.0):
    """Ailes dorées translucides dans le dos (style aplat, plumes en écailles)."""
    for sg in (-1, 1):
        c.save(); c.translate(x, y); c.scale(sg * s, s); c.rotate(-20 * (1 - ouv))
        for k in range(4):
            p = courbe([(30, 0), (220 - k * 30, -160 + k * 70), (340 - k * 50, -60 + k * 80), (260 - k * 40, 60 + k * 50), (60, 60)], tension=0.8)
            c.drawPath(p, fill(mix('#FFF4C0', OR, k * 0.25), int(a * 0.85))); c.drawPath(p, trait(4, a=a))
        c.restore()


def plume_tombe(c, x0, y0, y1, u, s=1.0):
    """Plume qui descend en se balançant."""
    if u <= 0:
        return
    u = min(u, 1.0)
    y = lerp(y0, y1, ease(u))
    x = x0 + math.sin(u * 9) * 60 * (1 - u)
    A.plume(c, x, y, s, math.sin(u * 9) * 30)


def immeuble(c, gt):
    D.ciel(c, 'jour', soleil=(860, 300, 90))
    D.montagnes(c, 950)
    forme(c, D.rect(140, 200, 560, 1200), '#C8826A', D.LW)
    for i in range(7):
        for j in range(3):
            forme(c, D.rect(190 + j * 170, 260 + i * 160, 90, 110), '#FBE7A8', 4)
    # échafaudage
    for k in range(5):
        c.drawLine(720 + k * 0, 180 + k * 250, 980, 180 + k * 250, trait(10, '#8A8A96')); c.drawLine(720, 180 + k * 250, 980, 180 + k * 250, trait(3))
    for xx in (720, 980):
        c.drawLine(xx, 180, xx, 1400, trait(12, '#8A8A96')); c.drawLine(xx, 180, xx, 1400, trait(3))
    D.paves(c, 1400)


# ------------------------------------------------------------------ plans (c, lt, gt, t0)
def lignes_chute(c, gt, n=16, a=150):
    rnd = random.Random(int(gt * 24))
    for k in range(n):
        x = rnd.uniform(0, 1080); y = rnd.uniform(-200, 1920)
        c.drawLine(x, y, x, y + rnd.uniform(160, 380), trait(6, '#FFFFFF', a))


def ouvrier_tombe(c, x, y, h, rot, gt):
    c.save(); c.translate(x, y); c.rotate(rot)
    pers(c, 0, h * 0.5, h, 'ouvrier', 'choc', 'tendre', gt=gt, blink=False)
    c.restore()


def s_hook(c, lt, gt, t0):
    """Dès la première image : un ouvrier tombe de l'échafaudage, l'immeuble défile vers le haut derrière lui."""
    u = lt / 2.6
    plan(c, [(0.6, lambda c: immeuble(c, gt))], 0, -900 + 420 * u, 1.5, 0)
    lignes_chute(c, gt)
    ouvrier_tombe(c, 540 + 30 * math.sin(gt * 2), 1050, 900, 160 + 25 * math.sin(gt * 1.7), gt)
    titre(c, 'SI TU VAS MOURIR…', 300, 96, '#FFFFFF')
    titre(c, 'TON ANGE GARDIEN TE SAUVE', 410, 80, JAUNE)


def s_chute(c, lt, gt, t0):
    """« Mais la seconde où tu vas mourir… il te sauve. » Le sol arrive ; l'éclair le rattrape au dernier moment."""
    ts = wt('SAUVE', 5.2) - 0.1
    u = clamp((gt - t0) / (ts - t0))
    if gt < ts:
        plan(c, [(0.6, lambda c: immeuble(c, gt))], 0, -480 + 900 * u ** 1.4, 1.5 - 0.35 * u, 0)
        lignes_chute(c, gt)
        ouvrier_tombe(c, 540 + 30 * math.sin(gt * 2), 1000, 900 - 300 * u, 175 + 40 * math.sin(gt * 1.7), gt)
    else:
        plan(c, [(1.0, lambda c: immeuble(c, gt))], 0, 330, 1.15, 0)
        pers(c, 540, 1780, 900, 'ouvrier', 'choc', gt=gt, blink=False)
    A.eclair_dore(c, 540, 1250, (gt - ts) / 0.7)


def s_eclair(c, lt, gt, t0):
    """« Un éclair de lumière. » Il est debout, sonné, dans la lumière qui retombe."""
    cx, cy, z, r = cam(lt, 1.4, (0, 0, 1.1, 0), (0, -20, 1.2, 0), gt)

    def scene(c):
        immeuble(c, gt)
        c.drawCircle(540, 1100, 700, fill('#FFF4C0', int(160 * (1 - clamp(lt / 1.4)))))
        pers(c, 540, 1780, 1000, 'ouvrier', 'choc', gt=gt)
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_plume(c, lt, gt, t0):
    """« Et il reste toujours une plume dorée. » La plume descend dans sa main ouverte."""
    cx, cy, z, r = cam(lt, 1.9, (0, 0, 1.0, 0), (0, -40, 1.12, 0), gt)

    def scene(c):
        immeuble(c, gt)
        gros_plan(c, 540, 1560, 1900, 'ouvrier', 'choc', 'tendre', gt=gt, look=0.4)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    plume_tombe(c, 640, -100, 900, clamp(lt / 1.6), 1.6)


def s_une(c, lt, gt, t0):
    """« La plupart des gens n'en ont qu'une. » Une vieille dame et l'unique plume de sa vie, sous cadre."""
    cx, cy, z, r = cam(lt, 1.5, (0, 0, 1.0, 0), (0, -30, 1.1, 0), gt)

    def scene(c):
        D.interieur(c, '#B8A890', '#AC9C84', '#6A5040', 1450)
        forme(c, D.rect(560, 420, 300, 380), '#8A5A3A', D.LW)
        forme(c, D.rect(590, 450, 240, 320), '#F3E9D2', D.LW)
        A.plume(c, 710, 610, 0.9, 15)
        pers(c, 330, 1800, 1000, 'vieille', 'content', gt=gt, look=0.7)
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_onze(c, lt, gt, t0):
    """« Ma petite sœur Lina en a déjà onze. » Le bocal se remplit sous ses yeux fiers."""
    cx, cy, z, r = cam(lt, 2.0, (0, 0, 1.0, 0), (0, -40, 1.1, 0), gt)
    n = min(11, int(1 + clamp((gt - t0) / 1.4) * 10))

    def scene(c):
        A.chambre(c, gt, nuit=False)
        A.bocal(c, 770, 1050, n, 1.0)
        pers(c, 320, 1800, 820, 'lina', 'content', gt=gt, look=0.7)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    text(c, str(n), 770, 700, 110, OR, LINE, 12, scale=1 + 0.2 * (1 - pop(gt, t0 + (n - 1) * 0.14, 0.12)))


def s_traverse(c, lt, gt, t0):
    """« Elle a sept ans. Et elle traverse sans regarder. » Elle file entre deux voitures, une voiture pile."""
    cx, cy, z, r = cam(lt, 2.5, (0, 0, 1.0, 0), (0, -20, 1.06, 0), gt, 0.5)
    u = clamp((gt - t0) / 2.4)

    def scene(c):
        D.ciel(c, 'jour', soleil=(860, 320, 90))
        D.montagnes(c, 950)
        D.ville(c, 1200, seed=17)
        c.drawRect(skia.Rect.MakeLTRB(-500, 1200, 1600, 2500), fill('#7A7280'))
        for k in range(8):
            c.drawRect(skia.Rect.MakeXYWH(-400 + k * 260, 1560, 150, 20), fill('#F3E9D2'))
        # voiture qui freine
        vx = lerp(-700, 80, ease(clamp(u * 1.6)))
        forme(c, D.rrect(vx, 1380, 560, 200, 60), '#5E8C8A', D.LW)
        forme(c, D.rrect(vx + 110, 1270, 320, 140, 50), '#5E8C8A', D.LW)
        forme(c, D.rrect(vx + 140, 1290, 120, 90, 20), '#BFD8E8', 4); forme(c, D.rrect(vx + 290, 1290, 120, 90, 20), '#BFD8E8', 4)
        for wx in (vx + 120, vx + 440):
            forme(c, ovale(wx, 1580, 62, 62), '#2A2A30', D.LW); forme(c, ovale(wx, 1580, 26, 26), '#B8B8C0', 3)
        pers(c, lerp(1250, 720, ease(u)), 1700, 700, 'lina', 'content', gt=gt, look=-0.8)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    if u > 0.55:
        text(c, '!', 380, 1180, 140, '#E8553E', LINE, 12, scale=pop(gt, t0 + 1.35))


def s_copie(c, lt, gt, t0):
    """« Elle me copie en tout. » Même pose, même écharpe moutarde nouée pareil."""
    cx, cy, z, r = cam(lt, 1.3, (0, 0, 1.0, 0), (0, -30, 1.1, 0), gt)
    sp = dict(Hd.CAST['lina'], echarpe='#E0A458')

    def scene(c):
        D.ciel(c, 'jour', soleil=(860, 320, 90)); D.montagnes(c, 950); D.ville(c, 1300, seed=17); D.paves(c, 1300)
        pose = 'mains_jointes' if lt > 0.5 else 'bas'
        pers(c, 330, 1800, 1000, 'frere', 'content', pose, gt=gt, look=0.6)
        Hd.perso(c, 760, 1800, 760, sp, 'content', pose if lt > 0.7 else 'bas', look=-0.6, t=gt, blink=clign(gt, 2))
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_grande(c, lt, gt, t0):
    """« Et elle jure qu'un jour, elle sera plus grande que moi. » Sur la pointe des pieds, la main au-dessus de sa tête."""
    cx, cy, z, r = cam(lt, 2.6, (0, 0, 1.0, 0), (0, -50, 1.12, 0), gt)
    hop = abs(math.sin(gt * 5)) * 40

    def scene(c):
        D.ciel(c, 'jour', soleil=(860, 320, 90)); D.montagnes(c, 950); D.ville(c, 1300, seed=17); D.paves(c, 1300)
        pers(c, 380, 1800, 1000, 'frere', 'content', gt=gt, look=0.6)
        pers(c, 720, 1800 - hop, 760, 'lina', 'determine', 'tendre', gt=gt, look=-0.6, blink=False)
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_voisins(c, lt, gt, t0):
    """« Tout le monde se demande qui est son ange. » Les voisins chuchotent en regardant Lina et sa plume."""
    cx, cy, z, r = cam(lt, 1.8, (0, 0, 1.0, 0), (0, -30, 1.1, 0), gt)

    def scene(c):
        D.ciel(c, 'soir', soleil=(820, 480, 110)); D.montagnes(c, 950); D.ville(c, 1300, seed=23); D.paves(c, 1300)
        pers(c, 180, 1760, 980, 'voisine', 'neutre', gt=gt, look=0.7)
        pers(c, 400, 1780, 1000, 'voisin', 'neutre', gt=gt, look=0.7, seed=2)
        pers(c, 820, 1800, 760, 'lina', 'content', gt=gt, look=-0.4, seed=4)
        A.plume(c, 900, 1290, 0.6, 30)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    for i, x in enumerate((190, 410)):
        a = t0 + 0.2 + i * 0.3
        if gt >= a:
            D.bulle(c, x, 640 + i * 60, '?', 70, scale=pop(gt, a))


def s_papi(c, lt, gt, t0):
    """« Moi, je parie que c'est Papi. » Le frère, malin, montre la photo de Papi au mur."""
    cx, cy, z, r = cam(lt, 1.9, (0, 0, 1.0, 0), (0, -30, 1.1, 0), gt)

    def scene(c):
        D.interieur(c, '#D8B894', '#C9A47E', '#8A6244', 1450)
        forme(c, D.rect(560, 380, 360, 440), '#8A5A3A', D.LW)
        c.save(); c.clipRect(skia.Rect.MakeXYWH(590, 410, 300, 380))
        c.drawRect(skia.Rect.MakeXYWH(590, 410, 300, 380), fill('#E8DCC0'))
        Hd.tete(c, 740, 600, 110, 125, Hd.CAST['papi'], 'content', 0.0, 4)
        c.restore()
        c.drawLine(700, 380, 740, 320, trait(4)); c.drawLine(780, 380, 740, 320, trait(4))
        pers(c, 330, 1800, 1000, 'frere', 'content', 'tendre', gt=gt, look=0.6)
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_samedi(c, lt, gt, t0):
    """« Samedi, au passage à niveau, son sac s'est coincé dans la barrière. » La barrière s'abaisse sur son cartable."""
    cx, cy, z, r = cam(lt, 3.2, (0, 0, 1.0, 0), (0, 0, 1.12, 0), gt)
    tb = wt('COINCÉ', 25.0)
    bar = clamp((gt - (tb - 0.8)) / 0.8)

    def scene(c):
        A.passage_niveau(c, gt, barriere=bar, train_u=None)
        pers(c, 300, 1650, 520, 'lina', 'content' if gt < tb else 'choc', dos=(gt < tb - 0.4), gt=gt, look=0.4)
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_train(c, lt, gt, t0):
    """« Un train arrivait. » Il fonce, phares allumés, droit sur elle."""
    cx, cy, z, r = cam(lt, 1.0, (0, -60, 1.0, 0), (0, -60, 1.25, 0), gt, 1.0)

    def scene(c):
        A.passage_niveau(c, gt, barriere=1.0, train_u=0.45 + 0.4 * clamp(lt / 1.0))
        pers(c, 300, 1650, 520, 'lina', 'pleure', gt=gt, look=0.6, blink=False)
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_couru(c, lt, gt, t0):
    """« J'ai couru. » Le frère s'élance, caméra secouée, lignes de vitesse."""
    cx, cy, z, r = cam(lt, 0.6, (0, 0, 1.05, -3), (0, 0, 1.2, 3), gt, 2.0)

    def scene(c):
        A.passage_niveau(c, gt, barriere=1.0, train_u=0.85)
        gros_plan(c, 540, 760, 1800, 'frere', 'determine', 'tendre', gt=gt, blink=False)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    rnd = random.Random(int(gt * 30))
    for k in range(14):
        y = rnd.uniform(0, 1920); x = rnd.uniform(-200, 1080)
        c.drawLine(x, y, x + 300, y, trait(6, '#FFFFFF', 160))


def s_flash(c, lt, gt, t0):
    """« Un éclair. » Tout l'écran devient or."""
    def scene(c):
        A.passage_niveau(c, gt, barriere=1.0, train_u=0.95)
    plan(c, [(1.0, scene)], 0, 0, 1.25, 0)
    A.eclair_dore(c, 540, 1300, lt / 1.1 * 0.6)
    c.drawRect(skia.Rect.MakeWH(1080, 1920), fill('#FFF4C0', int(255 * (1 - clamp(lt / 1.1)) ** 0.5)))


def s_sauvee(c, lt, gt, t0):
    """« Lina, sauvée. » Sur le trottoir, le train défile derrière elle."""
    cx, cy, z, r = cam(lt, 1.3, (0, 0, 1.0, 0), (0, -30, 1.1, 0), gt)

    def scene(c):
        D.ciel(c, 'soir', soleil=(820, 480, 110)); D.montagnes(c, 980)
        off = (gt * 2600) % 700
        for k in range(-1, 4):
            x = k * 700 - off
            forme(c, D.rrect(x, 900, 680, 380, 30), '#C8382E', D.LW)
            for j in range(3):
                forme(c, D.rrect(x + 40 + j * 210, 960, 170, 130, 16), '#3A4A6A', 4)
        c.drawRect(skia.Rect.MakeLTRB(-500, 1280, 1600, 1340), fill('#8A8A96'))
        D.paves(c, 1340, '#A8988A')
        pers(c, 540, 1800, 820, 'lina', 'choc', gt=gt, blink=False)
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_douze(c, lt, gt, t0):
    """« Plume numéro douze. » Elle tombe dans ses mains."""
    cx, cy, z, r = cam(lt, 1.2, (0, 0, 1.0, 0), (0, -40, 1.12, 0), gt)

    def scene(c):
        D.ciel(c, 'soir', soleil=(820, 480, 110)); D.montagnes(c, 980); D.paves(c, 1340, '#A8988A')
        gros_plan(c, 540, 1200, 1700, 'lina', 'choc', 'bercer', gt=gt, blink=False)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    plume_tombe(c, 560, -100, 1450, clamp(lt / 1.0), 1.4)
    text(c, '12', 540, 600, 150, OR, LINE, 14, scale=pop(gt, t0 + 0.4))


def s_regarde_pas(c, lt, gt, t0):
    """« Mais elle ne me regardait pas. » Il est à côté d'elle, elle regarde ailleurs."""
    cx, cy, z, r = cam(lt, 1.3, (0, 0, 1.0, 0), (0, -30, 1.08, 0), gt)

    def scene(c):
        A.passage_niveau(c, gt, barriere=0.0, feux=False)
        pers(c, 380, 1800, 1000, 'frere', 'content', gt=gt, look=0.6)
        pers(c, 740, 1800, 760, 'lina', 'triste', gt=gt, look=0.9)
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_rails(c, lt, gt, t0):
    """« Elle fixait les rails en pleurant. » / « Je savais que c'était toi. » Gros plan, larmes, la plume serrée."""
    cx, cy, z, r = cam(lt, 3.3, (0, 0, 1.0, 0), (0, -60, 1.15, 0), gt)

    def scene(c):
        A.passage_niveau(c, gt, barriere=0.0, feux=False)
        gros_plan(c, 540, 820, 2000, 'lina', 'pleure', 'bercer', gt=gt, look=0.3,
                  objet=lambda c, x, y, h: A.plume(c, x, y, h / 1000 * 0.7, 20, lueur=False))
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_cote(c, lt, gt, t0):
    """« J'étais juste à côté d'elle. » Plan large, froid : elle ne le voit pas ; lui commence à pâlir."""
    cx, cy, z, r = cam(lt, 1.4, (0, -20, 1.12, 0), (0, 0, 1.0, 0), gt, 0.2)
    froid(c)

    def scene(c):
        A.passage_niveau(c, gt, barriere=0.0, feux=False)
        pers(c, 460, 1800, 1000, 'frere', 'triste', gt=gt, look=0.6, a=int(255 - 70 * clamp(lt / 1.3)))
        pers(c, 720, 1800, 760, 'lina', 'pleure', gt=gt, look=-0.2)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    c.restore()


def s_souvenu(c, lt, gt, t0):
    """« Et je me suis souvenu. » Gros plan, ses yeux s'ouvrent ; fondu vers le souvenir."""
    cx, cy, z, r = cam(lt, 1.0, (0, 0, 1.0, 0), (0, 0, 1.3, 0), gt)
    froid(c)

    def scene(c):
        A.passage_niveau(c, gt, barriere=0.0, feux=False)
        gros_plan(c, 540, 820, 2200, 'frere', 'choc', gt=gt, blink=False, a=185)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    c.restore()
    c.drawRect(skia.Rect.MakeWH(1080, 1920), fill('#F3E9D2', int(200 * clamp((lt - 0.6) / 0.35))))


def s_pousse(c, lt, gt, t0):
    """« Il y a trois ans, sur ces mêmes rails, je l'ai poussée. » Souvenir sépia : il la pousse hors des rails."""
    tp = wt("L'AI", 40.2)
    cx, cy, z, r = cam(lt, 3.0, (0, 0, 1.0, 0), (0, -30, 1.1, 0), gt, 0.6)
    u = clamp((gt - tp) / 0.4)
    sepia(c)

    def scene(c):
        A.passage_niveau(c, gt, barriere=1.0, train_u=0.5 + 0.3 * clamp(lt / 3.0))
        pers(c, lerp(560, 260, ease(u)), 1700 + 40 * u, 480, 'lina_p', 'pleure', gt=gt)
        pers(c, 720 - 80 * u, 1760, 820, 'frere', 'determine', 'tendre' if gt > tp - 0.3 else 'bas', gt=gt, look=-0.8, blink=False)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    c.restore()
    vignette(c, 160)
    titre(c, 'IL Y A 3 ANS', 300, 80, '#F3E9D2')


def s_sortie(c, lt, gt, t0):
    """« Elle s'en est sortie. » Souvenir sépia : petite Lina dans l'herbe, saine et sauve, en larmes."""
    cx, cy, z, r = cam(lt, 1.0, (0, 0, 1.0, 0), (0, -20, 1.08, 0), gt)
    sepia(c)

    def scene(c):
        D.ciel(c, 'soir'); D.montagnes(c, 980)
        c.drawRect(skia.Rect.MakeLTRB(-500, 1300, 1600, 2500), fill('#9AAA7A'))
        pers(c, 540, 1760, 620, 'lina_p', 'pleure', gt=gt)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    c.restore()
    vignette(c, 160)


def s_pasmoi(c, lt, gt, t0):
    """« Pas moi. » Les rails vides ; son écharpe moutarde abandonnée sur le ballast."""
    cx, cy, z, r = cam(lt, 0.7, (0, 0, 1.15, 0), (0, 0, 1.2, 0), gt, 0.1)
    sepia(c)

    def scene(c):
        A.passage_niveau(c, gt, barriere=0.0, feux=False, nuit=True)
        forme(c, courbe([(380, 1880), (560, 1840), (720, 1890), (700, 1930), (540, 1900), (390, 1930)], tension=0.7), '#E0A458', D.LW)
        for k in range(4):
            c.drawLine(700 + k * 10, 1915, 706 + k * 10, 1960, trait(5, '#E0A458'))
    plan(c, [(1.0, scene)], cx, cy, z, r)
    c.restore()
    vignette(c, 200)


def s_ange(c, lt, gt, t0):
    """« Tout le monde se demandait qui était son ange. » Retour au présent : il se tient derrière elle, lumineux, des ailes s'ouvrent."""
    cx, cy, z, r = cam(lt, 2.0, (0, 0, 1.0, 0), (0, -40, 1.1, 0), gt)
    o = ease(clamp(lt / 1.6))

    def scene(c):
        A.passage_niveau(c, gt, barriere=0.0, feux=False)
        c.drawCircle(460, 1100, 600, fill('#FFF4C0', int(90 * o)))
        ailes(c, 460, 1080, 1.4, int(200 * o), o)
        pers(c, 460, 1800, 1000, 'frere', 'content', gt=gt, look=0.6, a=200)
        pers(c, 720, 1800, 760, 'lina', 'triste', gt=gt, look=-0.2)
    plan(c, [(1.0, scene)], cx, cy, z, r)


def s_cetaitmoi(c, lt, gt, t0):
    """« C'était moi. » Gros plan : il sourit, une plume se détache de son aile."""
    cx, cy, z, r = cam(lt, 0.9, (0, 0, 1.0, 0), (0, -20, 1.08, 0), gt)

    def scene(c):
        D.ciel(c, 'soir', soleil=(820, 480, 110))
        c.drawCircle(540, 900, 800, fill('#FFF4C0', 120))
        ailes(c, 540, 1150, 2.6, 210)
        gros_plan(c, 540, 780, 2100, 'frere', 'content', gt=gt, a=215)
    plan(c, [(1.0, scene)], cx, cy, z, r)
    plume_tombe(c, 820, 1000, 1800, clamp(lt / 0.9), 1.0)


def s_bocal(c, lt, gt, t0):
    """« Ce soir-là, sur le couvercle du bocal, elle a écrit : Mon grand frère. » La nuit, Lina écrit au feutre ; gros plan sur le couvercle."""
    tm = wt('MON', 48.4)
    if gt < tm - 0.3:
        cx, cy, z, r = cam(lt, tm - 0.3 - t0, (0, 0, 1.0, 0), (230, -40, 1.25, 0), gt)
    else:
        cx, cy, z, r = cam(gt - (tm - 0.3), 0.6, (230, -40, 1.25, 0), (230, 0, 1.7, 0), gt, 0.2)
    rev = clamp((gt - (tm - 0.3)) / 1.0)
    txt = 'MON GRAND FRÈRE'

    def scene(c):
        A.chambre(c, gt, nuit=True)
        D.bougie(c, 980, 1250, gt, 1.0)
        A.bocal(c, 770, 1020, 12, 1.0, couvercle=txt[:int(len(txt) * rev)] if rev > 0 else None)
        pers(c, 330, 1800, 820, 'lina', 'content', 'tendre', gt=gt, look=0.7)
        # la main de Lina tient un feutre sur le couvercle
        fx = 640 + 260 * rev
        if 0 < rev < 1:
            c.drawLine(fx, 700, fx + 70, 600, trait(14, '#2E4A8A')); c.drawLine(fx, 700, fx + 70, 600, trait(3)) if 0 < rev < 1 else None
    plan(c, [(1.0, scene)], cx, cy, z, r)
    vignette(c, 120)
    tq = V.end + 0.2
    if gt >= tq:
        titre(c, 'ET TOI, QUI SERAIT', 300, 92, '#FFFFFF', t0=tq, gt=gt)
        titre(c, 'TON ANGE GARDIEN ?', 410, 92, JAUNE, t0=tq + 0.15, gt=gt)


def _c(word, after=0, nth=1, d=0.05):
    return wt(word, after, nth) - d


_PLANS = [
    (0.0, s_hook),
    (_c('MAIS', 3.0), s_chute),
    (_c('UN', 6.0), s_eclair),
    (_c('ET', 7.4), s_plume),
    (_c('LA', 9.3), s_une),
    (_c('MA', 10.9), s_onze),
    (_c('ELLE', 12.9), s_traverse),
    (_c('ELLE', 15.4), s_copie),
    (_c('ET', 16.7), s_grande),
    (_c('TOUT', 19.3), s_voisins),
    (_c('MOI', 21.1), s_papi),
    (_c('SAMEDI', 23.0), s_samedi),
    (_c('UN', 26.2), s_train),
    (_c("J'AI", 27.2), s_couru),
    (_c('UN', 27.7), s_flash),
    (_c('LINA', 28.8), s_sauvee),
    (_c('PLUME', 30.0), s_douze),
    (_c('MAIS', 31.2), s_regarde_pas),
    (_c('ELLE', 32.5), s_rails),
    (_c("J'ÉTAIS", 35.7), s_cote),
    (_c('ET', 37.2), s_souvenu),
    (_c('IL', 38.1), s_pousse),
    (_c('ELLE', 41.1), s_sortie),
    (_c('PAS', 42.1), s_pasmoi),
    (_c('TOUT', 42.8), s_ange),
    (_c("C'ÉTAIT", 44.8), s_cetaitmoi),
    (_c('CE', 45.6), s_bocal),
]
PLAN = [(t, (lambda c, lt, gt, _f=f, _t=t: _f(c, lt, gt, _t)), 'left', i > 0) for i, (t, f) in enumerate(_PLANS)]


class Final(HZ.Final):
    pass


def build():
    ep = Final(HERE, V, PLAN, END, name='ange', cap_y=1280,
               key_y={'ANGE', 'GARDIEN', 'PLUME', 'DORÉE', 'LINA', 'ONZE', 'DOUZE', 'PAPI', 'FRÈRE', 'MOI', 'ÉCLAIR'},
               key_r={'MOURIR', 'TRAIN', 'PLEURANT', 'POUSSÉE', 'PAS'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.05), (V.end + 0.1, END + 1)]
    return ep


def events(ep):
    return []  # aucun bruitage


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
