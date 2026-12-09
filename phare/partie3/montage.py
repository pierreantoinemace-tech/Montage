"""LE PHARE — Épisode 3 : le journal de bord. Version « très travaillée » (plans de cinéma, profondeur, lumière).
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
E2 = _load('phare2', 'partie2/montage.py')
titre = E1.titre
JAUNE = '#FFD23F'
CREME = '#EFE2C2'
ENCRE = '#2A1E14'


def _fix(words):
    out = []
    for w in words:
        if w['t'] == '':
            if out:
                out[-1]['brk'] = True
            continue
        out.append(w)
    # dates mal calées par la transcription : recalées sur l'énergie de la voix
    dates = {'1952': (16.70, 17.70), '1971': (17.90, 19.00)}
    seen94 = False
    for w in out:
        if w['t'] in dates:
            w['s'], w['e'] = dates[w['t']]
        elif w['t'] == '1994' and not seen94:
            w['s'], w['e'] = 19.25, 20.50; seen94 = True
    words[:] = out


V = S.Voix(HERE, fix={'TA': "T'A", 'LANGUE': 'LAMPE'}, fix_fn=_fix)
V.words[2]['t'] = "T'A"
for w in V.words[3:]:
    if w['t'] == "T'A":
        w['t'] = 'TA'
wt = V.wt
END = round(V.end + 3.0, 2)


# ------------------------------------------------------------------ outils cinéma
def camera(c, cx, cy, z, dx=0.0, dy=0.0, rot=0.0):
    c.translate(cx + dx, cy + dy); c.rotate(rot); c.scale(z, z); c.translate(-cx, -cy)


def rayons(c, x, y, ang, spread, length, colr='#FFF3C4', a=120):
    """Faisceau volumétrique (dégradé + bords doux)."""
    for k, (sp, aa) in enumerate(((spread * 1.8, a * 0.25), (spread, a * 0.6), (spread * 0.45, a))):
        pth = poly([(x, y), (x + math.cos(ang - sp) * length, y + math.sin(ang - sp) * length),
                    (x + math.cos(ang + sp) * length, y + math.sin(ang + sp) * length)])
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial((x, y), length, [L.col(colr, int(aa)), L.col(colr, 0)]))
        p.setBlendMode(skia.BlendMode.kScreen)
        c.drawPath(pth, p)


def flare(c, x, y, a=1.0):
    halo(c, x, y, 420, '#FFF3C4', 200 * a)
    halo(c, x, y, 120, '#FFFFFF', 255 * a)
    for k, (t, r, colr) in enumerate(((0.35, 60, '#FFB45C'), (0.6, 30, '#7FD3FF'), (0.85, 90, '#FF9A3C'), (1.2, 40, '#FFFFFF'))):
        fx, fy = lerp(x, 540, t * 2), lerp(y, 960, t * 2)
        halo(c, fx, fy, r, colr, 90 * a)
    c.drawRect(skia.Rect.MakeLTRB(-200, y - 3, W + 200, y + 3), P('#FFF3C4', a=int(90 * a)))  # trait anamorphique


def poussiere(c, gt, n=60, seed=1, colr='#FFF3C4', zone=(0, 0, W, H)):
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(zone[0], zone[2]) + math.sin(gt * 0.6 + rnd.random() * 6) * 30
        y = (rnd.uniform(zone[1], zone[3]) - gt * rnd.uniform(10, 40)) % (zone[3] - zone[1]) + zone[1]
        c.drawCircle(x, y, rnd.uniform(1.5, 4), P(colr, a=rnd.randint(40, 160)))


def froid(c, a=70):
    p = skia.Paint(Color=skia.Color(20, 40, 90, a)); c.drawRect(skia.Rect.MakeWH(W, H), p)


def chaud(c, a=40):
    p = skia.Paint(Color=skia.Color(255, 170, 80, a)); c.drawRect(skia.Rect.MakeWH(W, H), p)


def chapeau(c, info, kind):
    x, hy, r = info
    if kind == 'bonnet':
        c.drawPath(rrect(x - r * 1.05, hy - r * 0.95, r * 2.1, r * 0.7, r * 0.3), P(NOIR))
        c.drawCircle(x, hy - r * 1.05, r * 0.25, P(NOIR))
    elif kind == 'casquette':
        c.drawPath(rrect(x - r * 1.0, hy - r * 0.9, r * 2.0, r * 0.55, r * 0.25), P(NOIR))
        c.drawPath(rrect(x - r * 0.2, hy - r * 0.5, r * 1.5, r * 0.18, r * 0.09), P(NOIR))
    elif kind == 'feutre':
        c.drawPath(rrect(x - r * 1.5, hy - r * 0.7, r * 3.0, r * 0.2, r * 0.1), P(NOIR))
        c.drawPath(rrect(x - r * 0.75, hy - r * 1.5, r * 1.5, r * 0.85, r * 0.2), P(NOIR))


def salle_lanterne(c, gt, ang, lamp=1.0, cam=(1.0, 0, 0)):
    """La lanterne vue de l'intérieur : vitrage, lentille qui tourne, faisceau qui balaie."""
    vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), ['#0B0A18', '#15132A', '#07060E'])
    c.save(); camera(c, 540, 900, cam[0], cam[1], cam[2])
    ciel(c, 'nuit', 1300)
    for k in range(7):  # montants du vitrage
        x = -150 + k * 230
        c.drawRect(skia.Rect.MakeLTRB(x - 16, -300, x + 16, 1500), P(NOIR))
    c.drawRect(skia.Rect.MakeLTRB(-300, 1300, W + 300, H + 300), P('#1B1828'))
    halo(c, 540, 1500, 700, '#FFF3C4', 70 * lamp)
    c.drawLine(-300, 1300, W + 300, 1300, P(NOIR, 'stroke', 10))
    if lamp > 0:
        rayons(c, 540, 820, ang, 0.16, 2600, a=180 * lamp)
        rayons(c, 540, 820, ang + math.pi, 0.16, 2600, a=120 * lamp)
    # lentille de Fresnel
    for k in range(8):
        rr = 90 + k * 34
        c.drawPath(rrect(540 - rr, 820 - rr * 1.3, rr * 2, rr * 2.6, rr), P(mixc('#2A2440', '#FFF3C4', lamp), 'stroke', 7, a=int(70 + 150 * lamp)))
    halo(c, 540, 820, 380 * (0.3 + lamp), '#FFF3C4', 230 * lamp)
    c.drawCircle(540, 820, 70, P(mixc('#2A2440', '#FFFFFF', lamp)))
    c.restore()


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    ang = -1.2 + gt * 2.4
    salle_lanterne(c, gt, ang, 1.0, (1.15 + 0.05 * lt, 0, 0))
    # le père en très gros plan, de profil, balayé par la lumière
    c.save(); camera(c, 540, 1100, 1.0, math.sin(gt * 0.8) * 10, 0)
    info = silhouette(c, 820, 2900, 2300, 'pere', 'debout', t=0, face=-1, rim='#FFF3C4')
    c.restore()
    swept = abs(math.sin(ang))
    if swept > 0.92:
        flare(c, 540, 820, (swept - 0.92) / 0.08)
    poussiere(c, gt, 70, 3)
    titre(c, "IL T'A MENTI", 300, 160, '#FFFFFF', glow='#FFB45C')
    titre(c, 'PENDANT 10 ANS', 460, 120, JAUNE, glow='#FF9A3C')


def s_rappel_mer(c, lt, gt):
    tf = gt - lt
    E1.mer_flash(c, gt, tf, 12, 0.55, 7)
    stamp_p = clamp(lt / 0.2)
    c.save(); c.translate(540, 300); c.rotate(-6); c.scale(back_out(stamp_p), back_out(stamp_p))
    c.drawPath(rrect(-230, -90, 460, 130, 14), P('#FFFFFF', 'stroke', 10))
    text(c, 'RAPPEL', 0, 20, 110, '#FFFFFF')
    c.restore()


def s_rappel_hublot(c, lt, gt):
    knock = [gt - lt + 0.25, gt - lt + 0.7, gt - lt + 1.15]
    shake = sum(clamp(1 - (gt - k) / 0.15) for k in knock if gt >= k) * 14

    def inside(cc, wl):
        E2.mere_eau(cc, 540, wl, 900, gt, 1.0)
        E2.main_plaquee(cc, 770, 1050, 1.2, '#05060C')
    c.save(); camera(c, 540, 900, 1.05 + 0.08 * lt)
    E2.hublot(c, gt, 540, 900, 400, inside=inside, shake=shake)
    c.restore()
    for i, k in enumerate(knock):
        if gt >= k:
            text(c, 'TOC', 240 + i * 300, 1270 - i * 40, 110, '#FFFFFF', LINE, 12, rot=-8 + i * 8, scale=back_out((gt - k) / 0.15),
                 alpha=int(255 * clamp(1 - (gt - k - 0.4) / 0.5)))


def s_rallume(c, lt, gt):
    on = ease((lt - 0.35) / 0.35)
    salle_lanterne(c, gt, -0.4 + gt * 2.0 if on > 0 else -0.4, on, (1.0 + 0.1 * lt, 0, 0))
    # ta main sur le levier
    pull = ease_out(lt / 0.35)
    c.save(); c.translate(780, 1250); c.rotate(lerp(-30, 25, pull))
    c.drawRect(skia.Rect.MakeLTRB(-14, -320, 14, 0), P('#2A2A30'))
    c.drawCircle(0, -320, 36, P('#B8321E'))
    c.restore()
    hx, hy = 780 + math.sin(math.radians(lerp(-30, 25, pull))) * 320, 1250 - math.cos(math.radians(lerp(-30, 25, pull))) * 320
    c.drawLine(1300, 1900, hx + 40, hy + 40, P(NOIR, 'stroke', 150))
    c.drawPath(oval(hx + 10, hy + 10, 85, 70), P(NOIR))
    c.drawRect(skia.Rect.MakeLTRB(600, 1230, 960, 1310), P('#3A3448'))
    if 0 < on < 1:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#FFF3C4', a=int(150 * (1 - abs(on - 0.5) * 2))))
    if lt > 0.35:
        titre(c, 'LUMIÈRE.', 320, 160, JAUNE, gt - lt + 0.45, gt, glow='#FFB45C')


def s_glisse(c, lt, gt):
    slide = ease((lt - 0.4) / 1.4)
    sink = ease((lt - 1.2) / 1.2)
    sweep = (gt * 1.3) % 2.4

    def inside(cc, wl):
        E2.mere_eau(cc, 540, wl + sink * 700, 900, gt, 1.0 - sink)
        E2.main_plaquee(cc, 760, 1040 + slide * 420, 1.2, '#05060C')
        for k in range(5):  # traînée d'eau laissée par sa main
            cc.drawLine(700 + k * 30, 1000, 700 + k * 30, 1000 + slide * 420, P('#9FB4E0', 'stroke', 5, a=int(110 * slide)))
        if sweep < 0.6:  # le faisceau du phare balaie la mer derrière
            rayons(cc, -400, 400, 0.3, 0.12, 2000, a=140 * (1 - abs(sweep - 0.3) / 0.3))
    c.save(); camera(c, 540, 900, 1.15 - 0.05 * lt)
    E2.hublot(c, gt, 540, 900, 420, inside=inside)
    c.restore()
    froid(c, 50)
    td = wt('DISPARU')
    if gt > td - 0.1:
        titre(c, 'DISPARUE.', 300, 150, '#CFE3FF', td, gt, glow='#5B7BB0')


def carnet_fermé(c, x, y, s, gt):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-5)
    c.drawPath(rrect(-300, -400, 600, 800, 26), P('#4A2A1A'))
    c.drawPath(rrect(-280, -380, 560, 760, 20), P('#5A3420', 'stroke', 6))
    c.drawRect(skia.Rect.MakeLTRB(-300, -400, -250, 400), P('#2E1A10'))
    text(c, 'JOURNAL DE BORD', 20, -180, 56, '#C9A24A')
    text(c, 'PHARE DU RAZ-NOIR', 20, -110, 34, '#C9A24A')
    c.drawCircle(20, 60, 90, P('#C9A24A', 'stroke', 6))
    c.drawLine(20, -10, 20, 130, P('#C9A24A', 'stroke', 6)); c.drawLine(-50, 60, 90, 60, P('#C9A24A', 'stroke', 6))
    c.restore()


def s_carnet(c, lt, gt):
    E2.cave(c, gt)
    lift = ease((lt - 0.2) / 0.9)
    carnet_fermé(c, 520, 1250, 0.9, gt)
    c.save(); c.translate(0, -lift * 650)  # la lampe de secours qu'on soulève
    c.drawPath(rrect(380, 900, 300, 380, 40), P('#B8321E'))
    c.drawPath(rrect(420, 950, 220, 190, 80), P('#FFE6A6'))
    c.drawPath(rrect(470, 760, 120, 120, 30), P(NOIR, 'stroke', 22))
    halo(c, 530, 1040, 600, '#FFB45C', 200)
    c.restore()
    E2.lampe_tel(c, 900, 1900, 520, 1250, 420, a=0.5)
    poussiere(c, gt, 40, 8, zone=(300, 900, 800, 1600))
    tj = wt('JOURNAL')
    if gt > tj - 0.1:
        titre(c, 'LE JOURNAL DE BORD', 320, 100, '#FFFFFF', tj, gt, glow='#FFB45C')


ENTREES = [('12 NOV. 1952', "« L'ALBATROS »", '9 HOMMES PERDUS'),
           ('3 FÉV. 1971', '« SAINT-YVES »', '6 HOMMES PERDUS'),
           ('14 MARS 1994', '« MARIE-JEANNE »', '12 HOMMES PERDUS')]


def page(c, x0, y0, w, h, entries, hl=None, gt=0.0):
    c.drawPath(rrect(x0, y0, w, h, 10), P(CREME))
    rnd = random.Random(int(x0))
    for _ in range(250):
        c.drawCircle(rnd.uniform(x0, x0 + w), rnd.uniform(y0, y0 + h), rnd.uniform(1, 3.5), P('#8A6A3A', a=rnd.randint(10, 45)))
    for k in range(22):
        c.drawLine(x0 + 30, y0 + 90 + k * 62, x0 + w - 30, y0 + 90 + k * 62, P('#9FB4C8', 'stroke', 2, a=110))
    c.drawLine(x0 + 90, y0, x0 + 90, y0 + h, P('#C2413A', 'stroke', 3, a=150))
    for i, (d, nom, pertes) in enumerate(entries):
        y = y0 + 170 + i * 380
        if hl == i:
            c.drawPath(rrect(x0 + 60, y - 90, w - 100, 300, 16), P(JAUNE, a=70))
        text(c, d, x0 + 105, y, 40, ENCRE, font='marker', align='left')
        text(c, nom, x0 + 105, y + 70, 40, ENCRE, font='marker', align='left')
        text(c, pertes, x0 + 105, y + 140, 34, '#8A1E12', font='marker', align='left')


def s_pages(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#120E0A'))
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#3A2416'))  # table en bois
    for k in range(14):
        c.drawLine(-200, k * 150 + 40, W + 200, k * 150 + 70, P('#2A1A10', 'stroke', 8))
    halo(c, 540, 1000, 1000, '#FFB45C', 150)
    c.save(); camera(c, 540, 1000, 1.0 + 0.06 * lt, 0, 0, -2)
    c.drawPath(rrect(20, 260, 1040, 1520, 20), P('#4A2A1A'))
    hl = None
    for i, key in enumerate(('1952', '1971', '1994')):
        if gt >= wt(key) - 0.1:
            hl = i
    page(c, 60, 290, 470, 1460, ENTREES[:2] if hl is None or hl < 2 else ENTREES[:2], hl if hl is not None and hl < 2 else None, gt)
    page(c, 550, 290, 470, 1460, ENTREES[2:], 0 if hl == 2 else None, gt)
    c.drawRect(skia.Rect.MakeLTRB(528, 270, 552, 1770), P('#1A0E08'))  # reliure
    # page qui tourne au début du plan
    u = ease(lt / 0.6)
    if u < 1:
        c.save(); c.translate(540, 0); c.scale(1 - 2 * u, 1); c.translate(-540, 0)
        page(c, 550, 290, 470, 1460, [], None, gt)
        c.restore()
    c.restore()
    poussiere(c, gt, 40, 12)
    if hl is not None:
        d = ('1952', '1971', '1994')[hl]
        titre(c, d, 300, 190, JAUNE if hl < 2 else '#FF5A3C', wt(d), gt, glow='#FF9A3C')


def s_ecriture(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#3A2416'))
    halo(c, 540, 900, 900, '#FFB45C', 160)
    z = 1.15 + 0.3 * ease(lt / 4.4)
    c.save(); camera(c, 540, 820, z, 0, 0, -3)
    page(c, 140, 400, 800, 1100, [], None, gt)
    text(c, '14 MARS 1994', 200, 560, 70, ENCRE, font='marker', align='left')
    text(c, '« MARIE-JEANNE »', 200, 660, 70, ENCRE, font='marker', align='left')
    text(c, '12 HOMMES PERDUS', 200, 760, 60, '#8A1E12', font='marker', align='left')
    tj = wt('JE', 23.5)
    msg = 'Je me suis endormi.'
    if gt > tj - 0.15:
        n = int(clamp((gt - tj + 0.15) / 0.9) * len(msg))
        jit = math.sin(gt * 40) * 1.5  # l'écriture tremble
        text(c, msg[:n], 200 + jit, 950, 66, '#6A0E08', font='marker', align='left')
        c.drawLine(190, 980, 190 + clamp((gt - tj) / 0.9) * 560, 985, P('#6A0E08', 'stroke', 4))
    c.restore()
    vg = skia.Paint(AntiAlias=True)
    vg.setShader(skia.GradientShader.MakeRadial((540, 900), 900, [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 220)], [0.4, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), vg)


def s_roilion(c, lt, gt):
    vgrad(c, skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), ['#0A0812', '#120E1C'])
    fl = 0.8 + 0.2 * math.sin(gt * 9) * math.sin(gt * 4.3)
    halo(c, 540, 700, 900 * fl, '#FF9A3C', 150)  # lueur de la télé
    c.drawPath(rrect(240, 420, 600, 400, 20), P('#111111'))
    vgrad(c, skia.Rect.MakeLTRB(260, 440, 820, 800), ['#FF7A3C', '#FFD27A'])
    c.drawCircle(540, 720, 70, P('#FFE6A6'))
    c.drawRect(skia.Rect.MakeLTRB(260, 740, 820, 800), P('#3A1E10'))
    c.drawRect(skia.Rect.MakeLTRB(500, 820, 580, 900), P(NOIR))
    # le père dans son fauteuil, impassible
    c.drawPath(rrect(250, 1350, 560, 520, 80), P(NOIR))
    silhouette(c, 540, 1800, 1050, 'pere', 'debout', t=0, face=0, rim='#FF9A3C', feet=[(470, 1820), (610, 1820)],
               hands=[(380, 1500), (700, 1500)], body_y=-0)
    c.drawPath(rrect(820, 1550, 140, 110, 10), P('#E9E4F5'))  # boîte de mouchoirs… pleine
    c.drawPath(poly([(870, 1550), (890, 1480), (910, 1550)]), P('#FFFFFF'))
    tl = wt('LION')
    if gt > tl - 0.1:
        c.save(); c.translate(540, 300); c.rotate(-5); s = back_out((gt - tl + 0.1) / 0.2); c.scale(s, s)
        c.drawPath(rrect(-300, -80, 600, 120, 14), P('#FFFFFF', 'stroke', 8))
        text(c, '0 LARME', 0, 15, 90, '#FFFFFF')
        c.restore()


def s_effondre(c, lt, gt):
    ang = -0.6 + gt * 2.2
    salle_lanterne(c, gt, ang, 1.0, (1.0, 0, 0))
    u = ease_out(lt / 0.55)
    floor = 1700
    h = 1000
    hip = lerp(floor - h * 0.46, floor - h * 0.24, u)
    fy = hip + h * 0.46
    x = 540
    feet = [(lerp(500, x - 280, u), lerp(floor, floor - 10, u)), (lerp(580, x - 200, u), floor)]
    hands = [(lerp(380, 430, u), lerp(1420, floor - 30, u)), (lerp(700, 650, u), lerp(1420, floor - 30, u))]
    silhouette(c, x, fy, h, 'pere', 'debout', t=0, face=1, rim='#FFF3C4', feet=feet, hands=hands)
    poussiere(c, gt, 50, 21)


def s_ames(c, lt, gt):
    c.save(); camera(c, 540, 1100, 1.0 + 0.06 * lt, -lt * 30, 0)
    ciel(c, 'nuit', 1150)
    mer(c, gt, 1150, 'nuit')
    halo(c, 820, 1150, 900, '#8FA6C8', 90)
    for k, (x, ang, hh) in enumerate(((150, -12, 700), (420, 8, 560), (880, -20, 800))):  # mâts d'épaves
        c.save(); c.translate(x, 1200); c.rotate(ang)
        c.drawRect(skia.Rect.MakeLTRB(-8, -hh, 8, 0), P('#05060E'))
        c.drawLine(-120, -hh * 0.7, 120, -hh * 0.7, P('#05060E', 'stroke', 6))
        c.drawPath(poly([(-110, -hh * 0.68), (100, -hh * 0.68), (60, -hh * 0.35), (-80, -hh * 0.4)]), P('#0A0C18'))
        c.restore()
    rnd = random.Random(31)
    hats = ['bonnet', 'casquette', 'feutre', None]
    for k in range(26):
        d = rnd.uniform(0.0, 1.0)
        x = rnd.uniform(-60, 1140)
        h = lerp(160, 900, d ** 1.4)
        fy = lerp(1200, 2050, d ** 1.4)
        wl = fy - h * 0.36
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, -400, W + 400, wl))
        info = silhouette(c, x, fy, h, 'ombre', 'debout', yeux=0.25 + 0.5 * d)
        hat = hats[k % 4]
        if hat:
            chapeau(c, info, hat)
        c.restore()
        c.drawPath(oval(x, wl, h * 0.22, h * 0.03), P('#8FA6C8', 'stroke', 2 + d * 3, a=120))
    c.restore()
    froid(c, 40)
    tg = wt('GARDE')
    if gt > tg - 0.1:
        titre(c, 'TOUS CEUX', 260, 140, '#FFFFFF', tg, gt, glow='#5B7BB0')
        titre(c, "QU'ELLE PREND", 400, 120, '#CFE3FF', tg + 0.3, gt, glow='#5B7BB0')
    tn = wt('NOIR')
    if gt > tn - 0.1:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(120 * clamp((gt - tn) / 0.5))))


def s_mere_souvenir(c, lt, gt):
    """Souvenir flou et froid : elle descend les rochers vers l'eau. Rien n'est montré explicitement."""
    c.save(); camera(c, 540, 1100, 1.0 + 0.05 * lt, lt * 12, 0)
    ciel(c, 'nuit', 1150, seed=8)
    mer(c, gt, 1150, 'nuit')
    halo(c, 760, 1100, 800, '#AFC2E8', 170)  # lune basse derrière elle
    c.drawCircle(760, 1060, 110, P('#E8ECFF'))
    for k in range(18):
        c.drawPath(rrect(760 - 60 - k * 6, 1170 + k * 22, 120 + k * 12, 6, 3), P('#CFD8FF', a=max(0, 170 - k * 9)))
    c.drawPath(poly([(-200, 1400), (300, 1320), (620, 1480), (820, 1620), (900, 1780), (1300, 1800), (1300, H + 300), (-200, H + 300)]), P(NOIR))
    td = wt('DESCENDUE')
    tj = wt('JAMAIS', 37)
    walk = clamp((gt - (gt - lt) - 0.3) / max(0.5, td + 0.8 - (gt - lt)))
    x = lerp(260, 820, ease(walk))
    y = lerp(1330, 1640, ease(walk))
    if gt < tj:
        silhouette(c, x, y, 560, 'mere', 'marche', t=gt * 0.8, face=1, vent=0.5, rim='#E8ECFF')
    else:  # il ne reste que des ronds dans l'eau et son écharpe
        for k in range(3):
            u = ((gt - tj) * 0.6 + k / 3) % 1
            c.drawPath(oval(860, 1700, 40 + u * 200, (40 + u * 200) * 0.18), P('#8FA6C8', 'stroke', 4, a=int(180 * (1 - u))))
        c.drawPath(poly([(900, 1690), (980, 1680), (1010, 1700), (930, 1712)]), P('#B05A6A'))
    c.restore()
    froid(c, 60)
    rnd = random.Random(int(gt * 18))  # grain plus fort : souvenir
    for _ in range(900):
        c.drawRect(skia.Rect.MakeXYWH(rnd.uniform(0, W), rnd.uniform(0, H), 2, 2), P('#FFFFFF', a=rnd.randint(10, 40)))
    vg = skia.Paint(AntiAlias=True)
    vg.setShader(skia.GradientShader.MakeRadial((540, 1200), 1000, [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 240)], [0.35, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), vg)
    tp = wt('PRISE')
    if gt > tp - 0.1 and gt < td:
        titre(c, '« PERSONNE NE', 260, 100, '#FFFFFF', tp, gt)
        titre(c, "L'A PRISE. »", 380, 110, '#FFFFFF', tp + 0.2, gt)


def s_choix(c, lt, gt):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, 540, H))
    c.translate(-270, 0)
    salle_lanterne(c, gt, -0.6 + gt * 2.2, 1.0)
    silhouette(c, 540, 1700 + 1000 * 0.22, 1000, 'pere', 'debout', t=0, face=1, rim='#FFF3C4',
               feet=[(260, 1690), (340, 1700)], hands=[(430, 1670), (650, 1670)])
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(540, 0, W, H))
    c.translate(270, 0)
    ciel(c, 'nuit', 1150); mer(c, gt, 1150, 'nuit')
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, -400, W + 400, 1260))
    silhouette(c, 540, 1420, 450, 'mere', 'debout', t=gt, yeux=0.6, vent=0.4)
    c.restore()
    c.restore()
    c.drawLine(540, 0, 540, H, P('#FFFFFF', 'stroke', 6, a=120))
    S.choice_buttons(c, gt, wt('PARDONNES') - 0.05, wt('ÉTEINS') - 0.05, 'PARDONNER ?', 'ÉTEINDRE ?', V.end + 0.2)


def _c(word, after=0, nth=1, d=0.08):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'cut', False),
    (_c('RAPPEL'), s_rappel_mer, 'flash', True),
    (_c('ET', 6.5), s_rappel_hublot, 'cut', True),
    (_c('TU', 8.5), s_rallume, 'wipe', True),
    (_c('SA', 9.5), s_glisse, 'fade', True),
    (_c('SOUS', 12), s_carnet, 'wipe', True),
    (_c('DES', 14.8), s_pages, 'up', True),
    (_c('ET', 20.6), s_ecriture, 'fade', True),
    (_c('TON', 25), s_roilion, 'cut', True),
    (_c("S'EFFONDRE", d=0.15), s_effondre, 'flash', True),
    (_c('ICI'), s_ames, 'fade', True),
    (_c('TA', 32.4), s_mere_souvenir, 'fade', True),
    (_c('TU', 38.5), s_choix, 'wipe', True),
]


class Final(L.Ombres):
    def frame(self, c, t):
        super().frame(c, t)
        S.subscribe_cta(c, t, V.end + 0.4)


def build():
    ep = Final(HERE, V, PLAN, END, name='phare_p3',
               key_y={'PHARE', 'HUBLOT', 'RALLUMÉ', 'LAMPE', 'SECOURS', 'JOURNAL', 'BORD', 'NAUFRAGES', '1952', '1971', 'ROI', 'LION', 'MER', 'NOIR', 'PARDONNES'},
               key_r={'MENTI', 'DIX', 'ANS', 'MORT', 'SILHOUETTES', 'DISPARU', '1994', 'ENDORMI', "S'EFFONDRE", 'PRISE', 'JAMAIS', 'REMONTÉE', 'ÉTEINS'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (cu[12] - 0.1, END + 1)]
    return ep


def events(ep):
    Lb = S.sfx_lib(); sfx = Lb['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(END)
    drone = (np.sin(2 * np.pi * 46 * t) + 0.4 * np.sin(2 * np.pi * 69 * t) + 0.2 * np.sin(2 * np.pi * 92.5 * t)) * 0.15 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.09 * t))
    vagues = sfx._lp(sfx.rng.standard_normal(len(t)), 350) * 1.8 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t))
    moteur = (np.sin(2 * np.pi * 60 * sfx._t(1.2)) * 0.3 + sfx._lp(sfx.rng.standard_normal(int(1.2 * SR)), 200)) * sfx._env(int(1.2 * SR), 0.2, 0.4)
    tv = sfx._bp(sfx.rng.standard_normal(int(2.2 * SR)), 300, 3000) * 0.25
    page_t = lambda: sfx._bp(sfx.rng.standard_normal(int(0.25 * SR)), 1500, 6000) * np.exp(-sfx._t(0.25) * 12) * 1.5
    ev = [(0.0, drone, 0.5), (0.0, vagues, 0.35), (0.0, 'impact', 0.9), (0.05, sfx.whoosh(0.6, 200, 2000), 0.6),
          (cu[1], 'impact', 0.6), (cu[1] + 0.05, sfx.click(0.05), 1.0)]
    for k in range(3):
        ev.append((cu[2] + 0.25 + k * 0.45 - 0.02, Lb['knock'](), 1.0))
    ev += [(cu[3] + 0.05, sfx.click(0.05), 1.0), (cu[3] + 0.35, moteur, 0.7), (cu[3] + 0.4, 'impact', 0.7),
           (cu[4] + 0.3, 'scrub', 0.4), (wt('DISPARU') - 0.1, 'heartbeat', 0.6),
           (cu[5] + 0.2, sfx.whoosh(0.5, 300, 1500), 0.5), (cu[6], page_t(), 1.0), (cu[6] + 0.3, page_t(), 0.6)]
    for d in ('1952', '1971'):
        ev.append((wt(d) - 0.05, 'pop', 0.4))
    ev += [(wt('1994') - 0.05, 'impact', 0.7), (wt('JE', 23.5) - 0.1, 'heartbeat', 0.8),
           (cu[8], tv, 0.35), (wt('LION'), 'ding', 0.3), (cu[9], 'impact', 1.0), (cu[9] + 0.1, Lb['thud'](), 0.9),
           (cu[10] + 0.2, sfx.whoosh(2.0, 80, 400), 0.5), (wt('NOIR') - 0.05, 'heartbeat', 0.6),
           (wt('PRISE') - 0.1, 'impact', 0.5), (wt('JAMAIS', 37) - 0.05, sfx.whoosh(1.0, 100, 600), 0.5),
           (wt('PARDONNES'), 'pop', 0.6), (wt('ÉTEINS'), 'pop', 0.6), (V.end + 0.2, 'ding', 0.4), (V.end + 0.4, 'pop', 0.6), (V.end + 0.5, 'ting', 0.5)]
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
        cols, rows = 7, (len(ts) + 6) // 7
        s = Image.new('RGB', (cols * 240, rows * 427), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((240, 427)), ((i % cols) * 240, (i // cols) * 427))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
