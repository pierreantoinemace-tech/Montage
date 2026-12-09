"""LE PHARE — Épisode final : on éteint le phare.
python3 montage.py apercu [t...] | rendu
"""
import importlib.util, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
sys.path.insert(0, SERIE)
sys.path.insert(0, os.path.join(os.path.dirname(SERIE), 'survie'))
import skia
import serie as S
import dessin as D
import sil as L
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE
from sil import NOIR, OR, halo, blurred, silhouette, phare, ciel, mer, vgrad, mixc


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SERIE, rel))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


E1 = _load('phare1', 'partie1/montage.py')
E3 = _load('phare3', 'partie3/montage.py')
titre, camera, rayons, poussiere, froid, chaud, chapeau = E3.titre, E3.camera, E3.rayons, E3.poussiere, E3.froid, E3.chaud, E3.chapeau
JAUNE = '#FFD23F'
LUNE = '#CFD8FF'


def _fix(words):
    out = []
    for w in words:
        if w['t'] == '':
            if out:
                out[-1]['brk'] = True
            continue
        if w['t'] == 'MÈRE' and 5.5 < w['s'] < 6.5:
            w['t'] = 'MER'
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix={'RAPPELLES': 'RAPPEL', 'DROITS': 'DROIT', 'SERT': 'SERRE', 'PREND': 'PRENDS', 'PARDON': '« PARDON… »'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 3.2, 2)


# ------------------------------------------------------------------ éléments
def rochers(c, top=1450):
    c.drawPath(poly([(-200, top + 80), (150, top), (380, top + 60), (560, top - 30), (760, top + 40), (980, top - 10), (1300, top + 60),
                     (1300, H + 300), (-200, H + 300)]), P(NOIR))


def ames(c, gt, n, approach, seed=31, base=1150, deep=1700, hmax=700):
    rnd = random.Random(seed)
    hats = ['bonnet', 'casquette', 'feutre', None]
    for k in range(n):
        d = clamp(rnd.uniform(0.0, 1.0) * 0.6 + approach * 0.45)
        x = rnd.uniform(-60, 1140)
        h = lerp(140, hmax, d ** 1.3)
        fy = lerp(base + 30, deep, d ** 1.3)
        wl = fy - h * 0.36 * (1 - approach)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, -400, W + 400, wl))
        info = silhouette(c, x, fy, h, 'ombre', 'debout', yeux=0.3 + 0.4 * d)
        if hats[k % 4]:
            chapeau(c, info, hats[k % 4])
        c.restore()


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    te = wt('ÉTEINS')
    on = 1.0 if gt < te + 0.15 else clamp(1 - (gt - te - 0.15) / 0.3)
    flick = on if on in (0.0, 1.0) else (on if int(gt * 30) % 2 else 0.2)
    c.save(); camera(c, 540, 1100, 1.0 + 0.06 * lt)
    ciel(c, 'crepuscule', 1250, soleil=False)
    mer(c, gt, 1250, 'crepuscule', sx=700)
    halo(c, 760, 1180, 700, '#E9875A', 120)
    phare(c, 300, 1500, 1000, gt, beam=(gt * 1.8 + 0.4) if flick > 0 else None, lamp=flick)
    tm = wt('MÈRE')
    if gt > tm - 0.3:  # elle apparaît dans la mer quand la lumière meurt
        u = ease((gt - tm + 0.3) / 0.6)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, -400, W + 400, 1330))
        silhouette(c, 780, 1330 + (1 - u) * 260, 380, 'mere', 'debout', t=gt, vent=0.5, yeux=0.8 * u, rim='#E9875A')
        c.restore()
    c.restore()
    titre(c, 'TU ÉTEINS', 250, 150, '#FFFFFF', glow='#FFB45C')
    titre(c, 'LE PHARE', 410, 150, JAUNE, glow='#FF9A3C')
    if gt > tm - 0.1:
        titre(c, 'POUR REVOIR TA MÈRE', 1450, 80, '#FFFFFF', tm, gt, glow='#E9875A')


def s_rappel(c, lt, gt):
    E1.mer_flash(c, gt, gt - lt, 12, 0.5, 9)
    sp = clamp(lt / 0.2)
    c.save(); c.translate(540, 300); c.rotate(-6); c.scale(back_out(sp), back_out(sp))
    c.drawPath(rrect(-230, -90, 460, 130, 14), P('#FFFFFF', 'stroke', 10))
    text(c, 'RAPPEL', 0, 20, 110, '#FFFFFF')
    c.restore()


def s_levier(c, lt, gt):
    tl = wt('LEVIER')
    pull = ease_out((gt - tl + 0.3) / 0.4)
    lamp = 1.0 - clamp((gt - tl - 0.05) / 0.25)
    E3.salle_lanterne(c, gt, -0.5 + gt * 2.0, lamp, (1.05 + 0.08 * lt, 0, 0))
    ang = math.radians(lerp(25, -35, pull))
    c.save(); c.translate(760, 1250); c.rotate(math.degrees(ang))
    c.drawRect(skia.Rect.MakeLTRB(-14, -320, 14, 0), P('#2A2A30'))
    c.drawCircle(0, -320, 36, P('#B8321E'))
    c.restore()
    hx, hy = 760 + math.sin(ang) * 320, 1250 - math.cos(ang) * 320
    c.drawLine(1300, 1900, hx + 40, hy + 40, P(NOIR, 'stroke', 150))
    c.drawPath(oval(hx + 10, hy + 10, 85, 70), P(NOIR))
    c.drawRect(skia.Rect.MakeLTRB(580, 1230, 940, 1310), P('#3A3448'))
    if lamp < 1:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(200 * (1 - lamp))))
    tn = wt('NOIR', 7)
    if gt > tn - 0.1:
        titre(c, 'NOIR TOTAL.', 320, 150, '#FFFFFF', tn, gt)


def s_montent(c, lt, gt):
    c.save(); camera(c, 540, 1300, 1.0 + 0.05 * lt, 0, -lt * 20)
    ciel(c, 'nuit', 1150, seed=4)
    mer(c, gt, 1150, 'nuit')
    halo(c, 700, 1150, 900, LUNE, 120)
    ames(c, gt, 18, 0.3 + 0.6 * ease(lt / 2.0), seed=41, hmax=1000, deep=1900)
    rochers(c, 1650)
    # ton père au premier plan, de dos, devant la porte du phare
    silhouette(c, 200, 2350, 1250, 'pere', 'debout', t=gt, face=0, rim='#FFFFFF')
    c.restore()
    froid(c, 50)
    tr = wt('ROCHERS')
    if gt > tr - 0.1:
        titre(c, 'DROIT VERS TON PÈRE', 300, 100, '#FFFFFF', tr, gt, glow='#5B7BB0')


def s_pardon(c, lt, gt):
    c.save(); camera(c, 540, 1000, 1.1 + 0.08 * lt)
    ciel(c, 'nuit', 1300, seed=5)
    halo(c, 540, 700, 600, LUNE, 90)
    rochers(c, 1500)
    floor = 1560
    h = 1000
    hip = floor - h * 0.24
    silhouette(c, 540, hip + h * 0.46, h, 'pere', 'debout', t=0, face=1, rim=LUNE,
               feet=[(300, floor - 5), (360, floor)], hands=[(600, floor - 40), (700, floor - 30)])
    for x in (130, 950):  # des jambes d'âmes autour de lui
        c.drawRect(skia.Rect.MakeLTRB(x - 40, 900, x - 5, floor), P(NOIR)); c.drawRect(skia.Rect.MakeLTRB(x + 10, 900, x + 45, floor), P(NOIR))
    c.restore()
    froid(c, 40)
    tp = wt('« PARDON… »')
    if gt > tp - 0.1:
        titre(c, '« PARDON… »', 330, 150, '#FFFFFF', tp, gt, glow='#5B7BB0')


def s_epaule(c, lt, gt):
    c.save(); camera(c, 540, 1100, 1.05 + 0.06 * lt)
    ciel(c, 'nuit', 1300, seed=6)
    halo(c, 560, 650, 700, LUNE, 110)
    rochers(c, 1650)
    tm = wt('MAIN')
    tb = wt('BONNET')
    reach = ease((gt - tm + 0.5) / 0.6)
    # le père à genoux, de profil (vers la droite)
    floor = 1700
    hp = 950
    pere = silhouette(c, 380, floor - hp * 0.24 + hp * 0.46, hp, 'pere', 'debout', t=0, face=1, rim=LUNE,
                      feet=[(150, floor), (210, floor)], hands=[(430, floor - 260), (470, floor - 250)])
    px, phy, pr = pere
    # le vieux pêcheur (chapeau, barbe) debout à droite
    give = ease((gt - tb + 0.6) / 0.5)
    hand1 = (lerp(760, px + pr * 0.8, reach), lerp(1350, phy + pr * 1.6, reach))
    hand2 = (lerp(820, px, give), lerp(1250, phy - pr * 1.0, give))
    vieux = silhouette(c, 820, 1700, 1050, 'ombre', 'debout', t=0, face=-1, rim=LUNE, hands=[hand1, hand2], yeux=0.6)
    chapeau(c, vieux, 'feutre')
    vx, vhy, vr = vieux
    c.drawPath(poly([(vx - vr * 0.7, vhy + vr * 0.3), (vx + vr * 0.5, vhy + vr * 0.3), (vx - vr * 0.1, vhy + vr * 1.4)]), P(NOIR))  # barbe
    # le bonnet qui passe de sa main à la tête de ton père
    if give > 0:
        bx, by = hand2
        c.drawPath(rrect(bx - pr * 1.0, by - pr * 0.35, pr * 2.0, pr * 0.6, pr * 0.25), P('#3A3448'))
        c.drawCircle(bx, by - pr * 0.4, pr * 0.22, P('#3A3448'))
    c.restore()
    froid(c, 30)
    if gt > tb - 0.1:
        titre(c, 'SON BONNET.', 300, 140, JAUNE, tb, gt, glow='#FF9A3C')
    t9 = wt('1994')
    if gt > t9 - 0.1:
        titre(c, 'PERDU EN 1994', 440, 90, '#FFFFFF', t9, gt)


def s_etreinte(c, lt, gt):
    c.save(); camera(c, 540, 1100, 1.0 + 0.1 * ease(lt / 3.5))
    ciel(c, 'nuit', 1250, seed=7)
    mer(c, gt, 1250, 'nuit')
    halo(c, 540, 1000, 900, '#FFD9B0', 120)  # lumière chaude autour d'eux
    rochers(c, 1700)
    hug = ease(lt / 0.8)
    toi = silhouette(c, 600, 1720, 620, 'toi', 'debout', t=gt, face=-1, rim='#FFD9B0',
                     hands=[(lerp(640, 470, hug), lerp(1450, 1250, hug)), (lerp(560, 520, hug), lerp(1450, 1300, hug))])
    mere = silhouette(c, 470, 1720, 820, 'mere', 'debout', t=gt, face=1, vent=0.4, rim='#FFD9B0',
                      hands=[(lerp(520, 650, hug), lerp(1400, 1250, hug)), (lerp(420, 640, hug), lerp(1450, 1350, hug))])
    c.restore()
    poussiere(c, gt, 60, 33, '#FFE6C8')
    chaud(c, 25)
    tp = wt('PRENDS')
    if gt > tp - 0.1:
        titre(c, '« PRENDS SOIN', 280, 120, '#FFFFFF', tp, gt, glow='#FFB45C')
        titre(c, 'DE LUI. »', 420, 120, '#FFFFFF', tp + 0.2, gt, glow='#FFB45C')


def s_assiette(c, lt, gt):
    E1.chambre(c, gt, flamme=1.0)
    c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=60))
    # table de dîner, trois couverts dont un vide éclairé par une bougie
    c.drawPath(rrect(60, 1450, 960, 60, 20), P(NOIR))
    c.drawRect(skia.Rect.MakeLTRB(120, 1500, 160, 1900), P(NOIR)); c.drawRect(skia.Rect.MakeLTRB(920, 1500, 960, 1900), P(NOIR))
    silhouette(c, 230, 1900, 900, 'pere', 'debout', t=gt, face=1, rim='#FF9A3C')
    chapeau(c, (230 + 0, 1900 - 900 + 900 * 0.095, 900 * 0.095), 'bonnet')
    silhouette(c, 850, 1900, 700, 'toi', 'debout', t=gt, face=-1, rim='#FF9A3C')
    tp = wt('ASSIETTE')
    for k, x in enumerate((360, 540, 720)):
        a = 255 if k < 2 or gt > tp - 0.2 else int(255 * clamp((gt - tp + 0.4) / 0.3))
        c.drawPath(oval(x, 1440, 80, 18), P('#E9E4F5', a=a))
    c.drawRect(skia.Rect.MakeLTRB(530, 1300, 550, 1430), P('#E9E4F5'))
    c.drawPath(oval(540, 1285 + math.sin(gt * 9) * 2, 10, 22), P('#FFE6A6'))
    halo(c, 540, 1290, 300, '#FFB45C', 180)
    # calendrier
    c.drawPath(rrect(640, 380, 260, 300, 14), P('#E9E4F5'))
    c.drawRect(skia.Rect.MakeLTRB(640, 380, 900, 460), P('#B8321E'))
    text(c, 'MARS', 770, 440, 54, '#FFFFFF')
    text(c, '14', 770, 640, 160, '#2A1E14')
    c.drawCircle(770, 585, 105, P('#B8321E', 'stroke', 8))
    tc = wt('14')
    if gt > tc - 0.1:
        titre(c, 'CHAQUE 14 MARS', 260, 110, '#FFFFFF', tc, gt, glow='#FF9A3C')
    if gt > tp - 0.1:
        titre(c, 'UNE ASSIETTE DE PLUS', 1180, 80, JAUNE, tp, gt, glow='#FF9A3C')


def s_fin(c, lt, gt):
    c.save(); camera(c, 540, 1100, 1.06 - 0.06 * ease(lt / 4))
    ciel(c, 'nuit', 1250, seed=9)
    mer(c, gt, 1250, 'nuit')
    halo(c, 820, 330, 500, LUNE, 70)
    rnd = random.Random(77)
    for k in range(40):  # des dizaines d'yeux doux sur la mer
        x, y = rnd.uniform(0, W), rnd.uniform(1270, 1600)
        tw = 0.5 + 0.5 * math.sin(gt * 2 + k)
        sz = 1 + (y - 1270) / 160
        halo(c, x, y, 26 * sz, '#CFE3FF', 60 * tw)
        for s in (-1, 1):
            c.drawPath(oval(x + s * 9 * sz, y, 4.5 * sz, 2.8 * sz), P('#FFFFFF', a=int(140 + 110 * tw)))
    phare(c, 260, 1550, 900, gt, beam=None, lamp=0.0)
    rochers(c, 1650)
    c.restore()
    tq = wt('QUI')
    if gt > tq - 0.1:
        titre(c, 'QUI TU VOUDRAIS', 300, 110, '#FFFFFF', tq, gt, glow='#5B7BB0')
        titre(c, 'REVOIR ?', 460, 170, JAUNE, tq + 0.2, gt, glow='#FF9A3C')
    tl = wt('LUMIÈRE')
    if gt > tl + 0.2:
        u = back_out((gt - tl - 0.2) / 0.25)
        text(c, 'RÉPONDS EN COMMENTAIRE', 540, 1360, 64, JAUNE, LINE, 10, scale=u)
    tf = V.end + 0.8
    if gt > tf:
        titre(c, 'FIN', 900, 240, '#FFFFFF', tf, gt, glow='#FFB45C')


def _c(word, after=0, nth=1, d=0.08):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'cut', False),
    (_c('RAPPEL'), s_rappel, 'flash', True),
    (_c('TU', 6.3), s_levier, 'wipe', True),
    (_c('ILS', 8.3), s_montent, 'fade', True),
    (_c('« PARDON… »', d=0.25), s_pardon, 'cut', True),
    (_c('UN', 11.7), s_epaule, 'fade', True),
    (_c('DERRIÈRE'), s_etreinte, 'fade', True),
    (_c('DEPUIS'), s_assiette, 'wipe', True),
    (_c('ET', 25.5), s_fin, 'fade', True),
]


class Final(L.Ombres):
    def frame(self, c, t):
        super().frame(c, t)
        S.subscribe_cta(c, t, wt('ABONNE-TOI') - 0.1, y=1560)


def build():
    ep = Final(HERE, V, PLAN, END, name='phare_p4',
               key_y={'PHARE', 'LEVIER', 'BONNET', 'MÈRE', 'BRAS', 'PRENDS', 'LUI', '14', 'MARS', 'ASSIETTE', 'REVOIR', 'LUMIÈRE'},
               key_r={'ÉTEINS', 'ÂMES', 'NOYÉS', 'NOIR', 'TOTAL', 'PÈRE', '« PARDON… »', '1994', 'ÉTEIGNEZ', 'ÉTEIGNAIT'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (cu[4], cu[5] - 0.1), (cu[8] - 0.1, END + 1)]
    return ep


def events(ep):
    Lb = S.sfx_lib(); sfx = Lb['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(END)
    drone = (np.sin(2 * np.pi * 46 * t) + 0.4 * np.sin(2 * np.pi * 69 * t)) * 0.15 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.09 * t))
    drone[int(cu[6] * SR):] *= 0.35  # la peur retombe : place à la douceur
    vagues = sfx._lp(sfx.rng.standard_normal(len(t)), 350) * 1.8 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t))
    tt = sfx._t(4.0)
    douceur = (np.sin(2 * np.pi * 220 * tt) + 0.6 * np.sin(2 * np.pi * 277 * tt) + 0.4 * np.sin(2 * np.pi * 330 * tt)) * 0.05 * sfx._env(len(tt), 1.0, 1.5)
    ev = [(0.0, drone, 0.5), (0.0, vagues, 0.35), (0.0, 'impact', 0.7), (wt('ÉTEINS') + 0.1, 'powerdown', 0.8),
          (wt('MÈRE') - 0.2, 'heartbeat', 0.6), (cu[1], 'impact', 0.6), (cu[1] + 0.05, sfx.click(0.05), 1.0),
          (wt('LEVIER') - 0.1, sfx.click(0.05), 1.0), (wt('LEVIER'), 'powerdown', 0.9), (wt('NOIR', 7), 'impact', 0.8)]
    for k in range(8):
        ev.append((cu[3] + 0.2 + k * 0.25, Lb['thud'](), 0.35))  # pas sur les rochers
    ev += [(wt('« PARDON… »') - 0.1, 'heartbeat', 0.7), (wt('MAIN'), 'ding', 0.25), (wt('BONNET'), 'pop', 0.4),
           (cu[6], douceur, 0.8), (cu[7] + 0.1, 'ting', 0.3), (wt('ASSIETTE'), 'ding', 0.35),
           (wt('QUI') - 0.1, 'impact', 0.4), (wt('ABONNE-TOI') - 0.1, 'pop', 0.6), (wt('ABONNE-TOI') + 0.1, 'ting', 0.5)]
    return ev


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        n = len(PLAN)
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < n else END - 0.6 for i in range(n)]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        ep.apercu(ts)
        from PIL import Image
        cols, rows = 5, (len(ts) + 4) // 5
        s = Image.new('RGB', (cols * 240, rows * 427), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((240, 427)), ((i % cols) * 240, (i // cols) * 427))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
