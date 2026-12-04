"""SURVIE — Partie 5 (FINAL) : le Carrefour explose.
Boucle ouverte : « Dans 30 secondes, ce Carrefour va exploser » -> compte à rebours permanent -> BOUM à la fin.
python3 montage.py apercu [t...] | rendu | couvertures
"""
import importlib.util, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


p2 = _load('p2m', 'partie2/montage.py')
p3 = _load('p3m', 'partie3/montage.py')
p4 = _load('p4m', 'partie4/montage.py')


def _fix(words):
    out = []
    for w in words:
        if w['t'] == 'LES' and 28.4 < w['s'] < 28.8:
            continue
        if w['t'] == 'LICOS':
            w['t'] = "L'HÉLICO"
        if w['t'] == 'RÉCUPÈRENT':
            w['t'] = 'RÉCUPÈRE'
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix={'APOCALIPSE': 'APOCALYPSE', 'VIGIL': 'VIGILE', "L'ATTEND": 'LA TEND', }, fix_fn=_fix)
wt = V.wt
T_BOOM = round(wt('1') + 0.55, 2)
END = round(V.end + 2.6, 2)
GOLD = '#F2C14E'


# ------------------------------------------------------------------ éléments
def remaining(gt):
    return max(0, math.ceil(30 * (1 - gt / T_BOOM)))


def timer(c, gt, y=120, s=0.55):
    r = remaining(gt)
    shape(c, rrect(540 - 230 * s, y - 75 * s, 460 * s, 150 * s, 24 * s), '#15161C', 5)
    blink = r <= 5 and int(gt * 4) % 2 == 0
    text(c, f'00:{r:02d}', 540, y + 45 * s, 125 * s, '#FFFFFF' if blink else '#FF3B30')


def facade(c, y0=560, dark=False):
    shape(c, rrect(40, y0, 1000, 560, 6), '#4B4766' if dark else '#E9D9B6', 6)
    shape(c, rrect(20, y0 - 70, 1040, 120, 10), '#26304F' if dark else '#3D6FA8', 6)
    text(c, 'SUPERMARCHÉ', 540, y0 + 25, 92, '#FFFFFF', LINE, 10)
    c.drawRect(skia.Rect.MakeLTRB(80, y0 + 120, 1000, y0 + 560), P('#FFF1C1' if not dark else '#1A1E33'))
    for xx in range(80, 1001, 115):
        c.drawLine(xx, y0 + 120, xx, y0 + 560, P(ST['caddie'], 'stroke', 12))


def ground(c, y=1120, colr='#6A6270'):
    c.drawRect(skia.Rect.MakeLTRB(-200, y, W + 200, H + 300), P(colr))
    for i in range(-6, 8):
        c.drawLine(540 + i * 120, y, 540 + i * 300, H + 100, P('#E9E4DA', 'stroke', 8, a=160))
    c.drawLine(-200, y, W + 200, y, P(LINE, 'stroke', 6))


def army_row(c, gt, x0, x1, y, h, n):
    for k in range(n):
        x = lerp(x0, x1, (k + 0.5) / n)
        D.person(c, x, y, h, 'soldat', 'decide', 'tend', t=gt + k, look=1, blink=False)


def horde(c, gt, x0, x1, y, s, n, rows=2):
    zr = random.Random(5)
    for r in range(rows):
        for k in range(n):
            x = lerp(x0, x1, (k + 0.5) / n) + zr.uniform(-20, 20)
            D.zombie(c, x, y + r * 140 * s, s * (1 + r * 0.25), gt + k + r, zr, bang=0.6, mouth=0.8)


def tank_caddie(c, x, y, s, gt, riders=False):
    if riders:
        info = D.person(c, x + 120 * s, y - 20 * s, 380 * s, 'mamie', 'decide', 'brandit', t=gt, blink=False)
        p4.sunglasses(c, info)
    shape(c, rrect(x + 200 * s, y + 40 * s, 300 * s, 46 * s, 18 * s), '#555B60', 6)  # canon
    D.caddie(c, x, y, s, fill=False, t=gt)
    for k in range(3):  # plaques de blindage
        shape(c, rrect(x + 10 * s + k * 72 * s, y + 10 * s, 70 * s, 130 * s, 8 * s), '#7D8590', 4)
        for j in range(2):
            c.drawCircle(x + 22 * s + k * 72 * s + j * 46 * s, y + 25 * s, 5 * s, P('#3A3F45'))
    c.drawLine(x - 40 * s, y - 40 * s, x - 40 * s, y - 200 * s, P(LINE, 'stroke', 8))
    shape(c, poly([(x - 40 * s, y - 200 * s), (x + 60 * s, y - 175 * s), (x - 40 * s, y - 150 * s)]), ST['accent'], 4)


def bomb_cheese(c, x, y, r, gt, k=0):
    D.cheese(c, x, y, r, 0)
    p = skia.Path(); p.moveTo(x, y - r * 0.4); p.quadTo(x + r * 0.4, y - r * 1.0, x + r * 0.2, y - r * 1.3)
    c.drawPath(p, P(LINE, 'stroke', max(4, r * 0.08)))
    sx, sy = x + r * 0.2, y - r * 1.3
    f = 0.7 + 0.3 * math.sin(gt * 30 + k)
    for i in range(8):
        a = i * math.pi / 4 + gt * 5
        c.drawLine(sx, sy, sx + math.cos(a) * r * 0.35 * f, sy + math.sin(a) * r * 0.35 * f, P('#FFD23F', 'stroke', max(3, r * 0.06)))
    c.drawCircle(sx, sy, r * 0.12, P('#FF7A1A'))


def remote(c, x, y, s, pressed=False):
    shape(c, rrect(x - 130 * s, y - 230 * s, 260 * s, 460 * s, 50 * s), '#2B2B30', 8)
    c.drawCircle(x, y - 60 * s, 90 * s, P('#7A1A14'))
    shape(c, oval(x, y - 60 * s - (0 if pressed else 14 * s), 80 * s, 80 * s), '#FF3B30', 6)
    c.drawLine(x - 40 * s, y + 80 * s, x + 40 * s, y + 80 * s, P('#555555', 'stroke', 14 * s))
    c.drawLine(x - 40 * s, y + 130 * s, x + 40 * s, y + 130 * s, P('#555555', 'stroke', 14 * s))
    c.drawLine(x + 70 * s, y - 230 * s, x + 90 * s, y - 330 * s, P(LINE, 'stroke', 14 * s))


def explosion(c, lt, gt):
    rnd = random.Random(1)
    u = ease_out(lt / 0.8)
    cx, cy = 540, 1000
    for k in range(14):  # fumée
        a = k / 14 * 2 * math.pi
        d = 300 * u + 80 * math.sin(k * 3)
        c.drawCircle(cx + math.cos(a) * d * 1.2, cy + math.sin(a) * d * 0.8 - lt * 80, 220 * u + 40, P('#4A4545', a=200))
    for (r, colr) in ((620, '#FF5A1A'), (460, '#FF8A1A'), (300, '#FFC94A'), (150, '#FFF3C4')):
        rr = r * u * (1 + 0.04 * math.sin(gt * 20 + r))
        c.drawCircle(cx, cy, rr, P(colr))
    for k in range(18):  # débris + meules qui volent
        a = rnd.uniform(0, 2 * math.pi); v = rnd.uniform(600, 1300)
        x = cx + math.cos(a) * v * lt
        y = cy + math.sin(a) * v * lt + 900 * lt * lt
        c.save(); c.rotate(lt * 400 + k * 40, x, y)
        if k % 3 == 0:
            D.cheese(c, x, y, 40, 0)
        elif k % 3 == 1:
            shape(c, rrect(x - 30, y - 12, 60, 24, 4), '#7D8590', 3)
        else:
            shape(c, poly([(x, y - 30), (x + 26, y + 20), (x - 26, y + 20)]), '#BFE3F2', 3)
        c.restore()


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1300), 'jour')
    facade(c, 820)
    ground(c, 1380)
    army_row(c, gt, -40, 320, 1720, 300, 4)
    horde(c, gt, 760, 1120, 1600, 0.7, 4)
    p3.helico(c, 800, 640, 0.5, gt)
    text(c, 'CE CARREFOUR', 540, 200, 130, '#FFFFFF', LINE, 16)
    text(c, 'VA EXPLOSER', 540, 360, 165, ST['accent'], LINE, 20)
    shape(c, rrect(300, 420, 480, 160, 26), '#15161C', 7)
    text(c, f'00:{remaining(gt):02d}', 540, 548, 140, '#FF3B30')


def s_bouton(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#1C1B26'))
    remote(c, 540, 1050, 2.0)
    fy = 600 + math.sin(gt * 8) * 20
    shape(c, rrect(470, fy - 380, 140, 420, 70), ST['skin'])
    D.label(c, 'TOI', 540, fy - 400, (gt - wt('TOI') + 0.1) / 0.25, size=80)


def s_rappel(c, lt, gt):
    p2.exterieur_nuit(c, lt, gt)
    c.save(); c.translate(540, 300); c.rotate(-5)
    shape(c, rrect(-280, -80, 560, 140, 14), ST['key'], 6)
    text(c, 'RAPPEL', 0, 45, 120, LINE)
    c.restore()


def s_marraine(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#120E0A'))
    gl = skia.Paint(AntiAlias=True)
    gl.setShader(skia.GradientShader.MakeRadial((540, 1000), 800, [D.col('#5A3E12'), D.col('#120E0A')]))
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), gl)
    tm = wt('MARRAINE')
    info = D.person(c, 540, 2400, 1600, 'mamie', 'neutre' if gt < tm else 'decide', 'bas', t=gt, blink=False)
    if gt > tm - 0.05:
        p4.sunglasses(c, info)
        u = back_out((gt - tm + 0.05) / 0.25)
        text(c, 'LA MARRAINE', 540, 420, 170, GOLD, LINE, 18, scale=u)
    tf = wt('MAFIA')
    if gt > tf - 0.1:
        text(c, 'CHEF DE LA MAFIA', 540, 560, 80, '#FFFFFF', LINE, 10, scale=back_out((gt - tf + 0.1) / 0.2))


def s_rejoindre(c, lt, gt):
    p2.store_zoom(c, gt, 1.1)
    it = D.person(c, 330, 1800, 620, 'toi', 'fier', 'tend', t=gt)
    im = D.person(c, 760, 1800, 560, 'mamie', 'fier', 'tend', t=gt)
    p4.sunglasses(c, im)
    tr = wt('REJOINDRE')
    if gt > tr - 0.1:
        p4.sunglasses(c, it)
        text(c, 'BIENVENUE DANS LA FAMILLE', 540, 600, 80, GOLD, LINE, 10, scale=back_out((gt - tr + 0.1) / 0.2))
    shape(c, oval(545, 1420, 50, 40), ST['skin'], 4)


def s_vigile(c, lt, gt):
    p2.store_zoom(c, gt, 1.3, 900)
    u = back_out((lt - 0.05) / 0.3)
    D.person(c, 540, 2250 + (1 - u) * 1100, 1300, 'vigile', 'decide', 'bas', t=gt)
    text(c, '1RE SURPRISE', 540, 420, 120, ST['key'], LINE, 14, rot=-4)


def s_garde(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#120E0A'))
    info = D.person(c, 540, 2300, 1350, 'vigile', 'decide', 'bas', t=gt, blink=False)
    p4.sunglasses(c, info)
    x, hcy, r = info['head']
    c.drawLine(x + r * 0.95, hcy + r * 0.1, x + r * 0.7, hcy + r * 1.2, P('#DDDDDD', 'stroke', 6))  # oreillette
    tg = wt('GARDE')
    if gt > tg - 0.1:
        u = back_out((gt - tg + 0.1) / 0.2)
        c.save(); c.translate(540, 420); c.rotate(-8); c.scale(u, u)
        shape(c, rrect(-440, -110, 880, 220, 20), None, 14, GOLD)
        text(c, 'GARDE DU CORPS', 0, 10, 110, GOLD)
        c.restore()
    td = wt('1987')
    if gt > td - 0.05:
        text(c, 'DEPUIS 1987', 540, 640, 110, '#FFFFFF', LINE, 12, scale=back_out((gt - td + 0.05) / 0.2))


def blueprint_bg(c):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#1F4E8C'))
    for k in range(-2, 40):
        c.drawLine(k * 60, -200, k * 60, H + 300, P('#FFFFFF', 'stroke', 2, a=50))
        c.drawLine(-200, k * 60, W + 200, k * 60, P('#FFFFFF', 'stroke', 2, a=50))


def s_plan(c, lt, gt):
    blueprint_bg(c)
    text(c, '2E SURPRISE : LE PLAN', 540, 300, 90, '#FFFFFF', LINE, 10)
    c.drawRect(skia.Rect.MakeLTRB(240, 700, 840, 1200), P('#FFFFFF', 'stroke', 8))
    text(c, 'CARREFOUR', 540, 980, 70, '#FFFFFF')
    u = ease(lt / 1.4)
    p = skia.Path(); p.moveTo(540, 1150); p.lineTo(540, lerp(1150, 1500, u))
    c.drawPath(p, P(ST['key'], 'stroke', 14))
    if u > 0.9:
        shape(c, poly([(500, 1480), (580, 1480), (540, 1560)]), ST['key'], 4)
    for (x, y) in ((200, 1500), (880, 1500)):
        c.drawLine(x - 40, y - 40, x + 40, y + 40, P(ST['accent'], 'stroke', 12))
        c.drawLine(x + 40, y - 40, x - 40, y + 40, P(ST['accent'], 'stroke', 12))


def s_tank(c, lt, gt):
    blueprint_bg(c)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1450, W + 200, H + 300), P('#333A44'))
    tank_caddie(c, 300, 1150, 1.6, gt)
    if int(gt * 14) % 2:
        for k in range(10):
            a = k * 0.6
            c.drawLine(380, 1230, 380 + math.cos(a) * 90, 1230 + math.sin(a) * 90, P('#FFD23F', 'stroke', 7))
    text(c, 'CADDIE-TANK', 540, 500, 150, ST['key'], LINE, 16, rot=-4, scale=back_out((gt - wt('TANK') + 0.1) / 0.2))


def s_bombes(c, lt, gt):
    blueprint_bg(c)
    for k, (x, y, r) in enumerate(((300, 1100, 150), (760, 1150, 130), (530, 1450, 170))):
        if lt > k * 0.25:
            s = back_out((lt - k * 0.25) / 0.2)
            c.save(); c.translate(x, y); c.scale(s, s); bomb_cheese(c, 0, 0, r, gt, k); c.restore()
    tb = wt('BOMBES')
    if gt > tb - 0.1:
        text(c, 'COMTÉ EXPLOSIF', 540, 520, 130, ST['accent'], LINE, 14, rot=3, scale=back_out((gt - tb + 0.1) / 0.2))


def s_armee(c, lt, gt):
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1150), 'jour')
    ground(c, 1100)
    for r, (y, h, n) in enumerate(((1350, 330, 5), (1650, 420, 4), (2000, 520, 3))):
        army_row(c, gt, -60, 1140, y, h, n)
    text(c, "L'ARMÉE", 540, 450, 170, '#FFFFFF', LINE, 18)


def s_horde(c, lt, gt):
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1150), 'jour')
    ground(c, 1100, '#5B5560')
    horde(c, gt, -100, 1180, 1250, 0.55, 9, rows=1)
    horde(c, gt + 3, -100, 1180, 1480, 0.8, 7, rows=1)
    horde(c, gt + 6, -100, 1180, 1800, 1.15, 5, rows=1)
    text(c, '10 000 ZOMBIES', 540, 450, 150, ST['accent'], LINE, 18)


def s_milieu(c, lt, gt):
    z = 1.25 - 0.25 * ease_out(lt / 1.0)
    c.save(); c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    D.sky(c, skia.Rect.MakeLTRB(-400, -400, W + 400, 1150), 'jour')
    facade(c, 640)
    ground(c, 1200)
    army_row(c, gt, -260, 260, 1650, 360, 4)
    horde(c, gt, 820, 1340, 1500, 0.8, 4)
    for (x, k) in ((440, 'vigile'), (540, 'toi'), (640, 'mamie')):
        D.person(c, x, 1500, 230, k, 'peur', 'bas', t=gt)
    c.restore()
    text(c, 'ET VOUS AU MILIEU', 540, 450, 110, '#FFFFFF', LINE, 14)


def s_foncez(c, lt, gt):
    tf = wt('FONCEZ')
    sh = math.sin(gt * 60) * 14 if gt > tf else 0
    c.save(); c.translate(sh, 0)
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P(ST['accent'] if gt > tf else '#120E0A'))
    for k in range(24):
        a = k * math.pi / 12
        c.drawPath(poly([(540, 1000), (540 + math.cos(a) * 1500, 1000 + math.sin(a) * 1500), (540 + math.cos(a + 0.12) * 1500, 1000 + math.sin(a + 0.12) * 1500)]),
                   P('#FFFFFF', a=30))
    info = D.person(c, 540, 2500, 1700, 'mamie', 'choc' if gt > tf - 0.1 else 'decide', 'brandit', t=gt, blink=False, mouth=1.0 if gt > tf - 0.1 else None)
    p4.sunglasses(c, info)
    c.restore()
    if gt > tf - 0.05:
        text(c, 'FONCEZ !', 540, 460, 260, '#FFFFFF', LINE, 26, rot=-6, scale=back_out((gt - tf + 0.05) / 0.15))


def s_vitrine(c, lt, gt):
    sh = math.sin(gt * 50) * 10
    c.save(); c.translate(sh, 0)
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1150), 'jour')
    facade(c, 640)
    ground(c, 1200)
    u = ease_out(lt / 0.8)
    rnd = random.Random(3)
    for k in range(26):  # éclats de verre
        a = rnd.uniform(-math.pi, 0); v = rnd.uniform(300, 900)
        x, y = 540 + math.cos(a) * v * lt * 1.4, 1050 + math.sin(a) * v * lt + 700 * lt * lt
        shape(c, poly([(x, y - 30), (x + 20, y + 15), (x - 20, y + 15)]), '#BFE3F2', 3)
    tank_caddie(c, lerp(380, 300, u), lerp(1000, 1500, u), lerp(0.9, 1.6, u), gt, riders=True)
    c.restore()
    text(c, 'CRAAASH !', 540, 450, 170, ST['key'], LINE, 18, rot=-5, scale=back_out(lt / 0.2))


def s_volent(c, lt, gt):
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), 'jour')
    ground(c, 1500)
    zr = random.Random(8)
    for k in range(7):
        x0 = zr.uniform(100, 980)
        y = 1500 - math.sin(clamp(lt / 1.6) * math.pi) * zr.uniform(500, 1100)
        c.save(); c.rotate(lt * 500 + k * 50, x0, y)
        D.zombie(c, x0 + lt * zr.uniform(-200, 200), y, 0.8, gt + k, zr, mouth=1.0)
        c.restore()
    ts = wt('SOLDATS', 27)
    if gt > ts - 0.1:
        for k in range(3):
            x = 150 + k * 380
            c.save(); c.rotate(-60 if k % 2 else 60, x, 1750)
            D.person(c, x, 1750, 420, 'soldat', 'choc', 'peur', t=gt)
            c.restore()
    text(c, 'BOING ! BOING !', 540, 420, 110, '#FFFFFF', LINE, 14, rot=6)


def s_toit(c, lt, gt):
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), 'jour')
    shape(c, rrect(-60, 1300, 1200, 900, 6), '#9AA0A8', 8)
    c.drawLine(-60, 1300, 1140, 1300, P(LINE, 'stroke', 10))
    hy = lerp(300, 650, ease_out(lt / 0.8))
    p3.helico(c, 450, hy, 1.4, gt)
    for k in range(9):  # échelle
        c.drawLine(470, hy + 170, 470, hy + 170 + k * 70, P('#C08A4A', 'stroke', 8))
        c.drawLine(560, hy + 170, 560, hy + 170 + k * 70, P('#C08A4A', 'stroke', 8))
        c.drawLine(470, hy + 200 + k * 70, 560, hy + 200 + k * 70, P('#C08A4A', 'stroke', 8))
    for i, (x, k) in enumerate(((330, 'vigile'), (540, 'toi'), (760, 'mamie'))):
        info = D.person(c, x, 1450, 380, k, 'fier', 'peur', t=gt + i)
        if k == 'mamie':
            p4.sunglasses(c, info)


def s_telecommande(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#2E3522'))
    u = back_out((lt - 0.05) / 0.3)
    remote(c, 540, lerp(2200, 1050, u), 1.9)
    if lt > 0.3:
        text(c, 'BIP.', 800, 600, 110, '#FF3B30', LINE, 12, rot=8)


def s_honneur(c, lt, gt):
    p4.cockpit(c, gt)
    remote(c, 820, 1500, 0.8)
    ta = wt("L'HONNEUR") - 0.5
    bp = (gt - ta) / 0.2
    if bp > 0:
        D.bubble(c, 90, 150, 900, 300, (520, 520), bp, '#1A1A1A')
        text(c, "À TOI L'HONNEUR.", 540, 340, 110, GOLD)


def s_decompte(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#120E0A'))
    remote(c, 540, 1350, 1.6)
    fy = 900 + math.sin(gt * 25) * 8
    shape(c, rrect(470, fy - 420, 140, 420, 70), ST['skin'])
    n = None
    for k, wd in ((3, '3'), (2, '2'), (1, '1')):
        if gt >= wt(wd) - 0.05:
            n = k; t0 = wt(wd) - 0.05
    if n:
        s = back_out((gt - t0) / 0.15)
        text(c, str(n), 540, 600, 520, '#FF3B30', LINE, 30, scale=s)


def s_boum(c, lt, gt):
    flash = clamp(1 - lt / 0.15)
    sh = math.sin(gt * 70) * 30 * math.exp(-lt * 3)
    c.save(); c.translate(sh, sh * 0.6)
    D.sky(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), 'jour')
    ground(c, 1300)
    explosion(c, lt, gt)
    if lt > 1.0:  # l'hélico s'en va
        x = lerp(200, 1300, (lt - 1.0) / 1.6)
        p3.helico(c, x, 360, 0.6, gt)
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#FFFFFF', a=255 * flash))
    if lt > 0.05:
        text(c, 'BOUM', 540, 520, 330, ST['key'], LINE, 30, rot=-6, scale=back_out((lt - 0.05) / 0.2))


def s_fin(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#15161C'))
    for k in range(24):
        a = k * math.pi / 12 + gt * 0.2
        c.drawPath(poly([(540, 900), (540 + math.cos(a) * 1500, 900 + math.sin(a) * 1500), (540 + math.cos(a + 0.12) * 1500, 900 + math.sin(a + 0.12) * 1500)]),
                   P('#FFFFFF', a=14))
    text(c, 'FIN', 540, 600, 300, '#FFFFFF', LINE, 26, scale=back_out(lt / 0.2))
    if lt > 0.25:
        u = back_out((lt - 0.25) / 0.25)
        text(c, 'ET TOI, TU VEUX ÊTRE', 540, 900, 95, '#FFFFFF', LINE, 12, scale=u)
        text(c, 'COINCÉ OÙ', 540, 1060, 150, ST['key'], LINE, 16, scale=u)
        text(c, 'LA PROCHAINE FOIS ?', 540, 1190, 95, '#FFFFFF', LINE, 12, scale=u)
        text(c, 'DIS-LE EN COMMENTAIRE', 540, 1400, 70, ST['accent'], LINE, 10, scale=u)
    for i, (x, k) in enumerate(((330, 'vigile'), (540, 'toi'), (760, 'mamie'))):
        info = D.person(c, x, 1980, 360, k, 'fier', 'bas', t=gt + i)
        p4.sunglasses(c, info)


PLAN = [
    (0.0, s_hook, 'left', False),
    (2.4, s_bouton, 'up', True),
    (4.32, s_rappel, 'up', True),
    (5.7, s_marraine, 'left', True),
    (8.22, s_rejoindre, 'left', True),
    (9.73, s_vigile, 'up', True),
    (11.26, s_garde, 'left', True),
    (14.0, s_plan, 'up', True),
    (15.8, s_tank, 'left', True),
    (17.25, s_bombes, 'left', True),
    (19.27, s_armee, 'left', True),
    (20.82, s_horde, 'right', True),
    (22.18, s_milieu, 'up', True),
    (23.3, s_foncez, 'up', True),
    (24.98, s_vitrine, 'left', False),
    (26.68, s_volent, 'up', True),
    (28.45, s_toit, 'up', True),
    (30.24, s_telecommande, 'left', True),
    (31.56, s_honneur, 'left', True),
    (33.15, s_decompte, 'up', True),
]


class Final(S.Episode):
    def frame(self, c, t):
        if abs(t - T_BOOM) < self.tr / 2 + 0.01:  # coupe sèche sur l'explosion
            i = self.shot_index(t)
            self.draw_shot(c, i, t, 0, 0)
            self.captions(c, t)
        else:
            super().frame(c, t)
        if self.cuts[1] - 0.1 < t < T_BOOM - 0.05:
            timer(c, t)


def build():
    plan = PLAN + [(T_BOOM, s_boum, 'up', False), (round(V.end + 0.15, 2), s_fin, 'up', False)]
    ep = Final(HERE, V, plan, END, name='survie_p5', tr=0.2,
               key_y={'CARREFOUR', 'BOUTON', 'TOI', 'MAMIE', 'MARRAINE', 'MAFIA', 'VIGILE', '1987', 'PLAN', 'CADDIE', 'TANK',
                      'COMTÉ', "L'ARMÉE", 'ZOMBIES', 'MILIEU', 'VITRINE', "L'HÉLICO", 'TÉLÉCOMMANDE', "L'HONNEUR", 'SUPERMARCHÉ',
                      'SURPRISE', 'REJOINDRE', '30'},
               key_r={'EXPLOSER', 'BOMBES', 'FONCEZ', 'APOCALYPSE', 'ZOMBIE'})
    # pas de fondu-glisse sur l'explosion : coupe sèche
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (wt('FONCEZ') - 0.1, cu[14]), (wt("L'HONNEUR") - 0.6, cu[19]), (cu[19] - 0.1, wt('BON') - 0.05),
                 (cu[-2] - 0.05, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts; SR = sfx.SR
    def chop(d):
        t = sfx._t(d)
        return np.sin(2 * np.pi * 70 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 11 * t))) * 0.5 * sfx._env(len(t), 0.1, 0.3)
    ev = [(0.0, 'impact', 1.0), (0.0, chop(2.3), 0.4), (0.05, L['growl'](1.2), 0.3)]
    for k in range(int(T_BOOM)):
        ev.append((k + 0.02, L['tick'](), 0.45))
    ev += [(wt('TOI') - 0.1, 'pop', 0.6), (cu[2], sfx.whoosh(0.4, 400, 3000), 0.5),
           (wt('MARRAINE'), 'impact', 0.8), (wt('MARRAINE') - 0.2, 'rise', 0.4), (wt('REJOINDRE'), 'sparkle', 0.5),
           (cu[5] + 0.05, sfx.whoosh(0.4, 300, 2000), 0.5), (wt('GARDE'), 'impact', 0.7), (wt('1987'), 'pop', 0.5),
           (cu[7] + 0.05, 'unroll', 0.6)]
    weld = sfx._bp(sfx.rng.standard_normal(int(1.2 * SR)), 2500, 8000) * (sfx.rng.random(int(1.2 * SR)) > 0.6) * 1.5
    hiss = sfx._bp(sfx.rng.standard_normal(int(1.6 * SR)), 3000, 9000) * 0.6 * sfx._env(int(1.6 * SR), 0.05, 0.3)
    ev += [(cu[8] + 0.05, weld, 0.5), (wt('TANK') - 0.1, 'impact', 0.6), (cu[9] + 0.05, hiss, 0.6), (wt('BOMBES'), 'impact', 0.6)]
    for k in range(6):
        ev.append((cu[10] + 0.05 + k * 0.25, L['thud'](), 0.6))
    ev += [(cu[11] + 0.05, L['growl'](1.3), 0.8), (cu[12] + 0.1, 'heartbeat', 0.6),
           (wt('FONCEZ') - 0.05, 'impact', 1.0)]
    t = sfx._t(1.6); f = 40 + 60 * t / 1.6
    eng = (((np.cumsum(f) / SR) % 1) * 2 - 1) * 0.5 * sfx._env(len(t), 0.05, 0.3)
    shatter = sfx._bp(sfx.rng.standard_normal(int(0.8 * SR)), 3000, 10000) * np.exp(-sfx._t(0.8) * 5) * 3
    ev += [(wt('FONCEZ') + 0.2, eng, 0.7), (cu[14] + 0.05, shatter, 1.0), (cu[14] + 0.05, 'impact', 0.8)]
    for k in range(6):
        ev.append((cu[15] + 0.1 + k * 0.22, 'boing', 0.5))
    ev += [(cu[16], chop(1.8), 0.6), (cu[17] + 0.1, sfx.beep(1200, 0.12), 0.8), (wt("L'HONNEUR") - 0.5, 'pop', 0.4)]
    for wd in ('3', '2', '1'):
        ev.append((wt(wd) - 0.05, sfx.beep(1500, 0.15), 1.0))
        ev.append((wt(wd) - 0.05, 'heartbeat', 0.6))
    t = sfx._t(3.0)
    boom = (np.sin(2 * np.pi * (25 + 60 * np.exp(-t * 1.5)) * t) * np.exp(-t * 1.6) * 1.5
            + sfx._lp(sfx.rng.standard_normal(len(t)), 900) * np.exp(-t * 1.1) * 4)
    ev += [(T_BOOM, boom, 1.0), (T_BOOM, 'impact', 1.0), (T_BOOM + 0.6, L['wind'](2.0), 0.5)]
    for k in range(5):
        ev.append((T_BOOM + 0.7 + k * 0.18, sfx.pop(300, 120, 0.12), 0.4))
    ev += [(cu[-1] + 0.05, 'ding', 0.6)]
    return ev


def couvertures(ep):
    from PIL import Image
    surf = skia.Surface(W, H); c = surf.getCanvas()
    s_hook(c, 0.3, 0.3)
    S.pill(c, 'ÉPISODE FINAL', 700)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 480, 1080, 1920)).save(os.path.join(HERE, 'couverture_3x4.png'))
    s2 = skia.Surface(1920, 1080); c2 = s2.getCanvas()
    D.sky(c2, skia.Rect.MakeLTRB(0, 0, 1920, 1080), 'jour')
    c2.save(); c2.translate(1280, 0); c2.scale(1080 / 1920, 1080 / 1920); c2.drawImage(img, 0, 0); c2.restore()
    c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
    shape(c2, rrect(120, 160, 470, 90, 45), ST['accent'], 5)
    text(c2, 'ÉPISODE FINAL', 355, 225, 62, '#FFFFFF')
    text(c2, 'CE CARREFOUR', 120, 480, 160, '#FFFFFF', LINE, 18, align='left')
    text(c2, 'VA EXPLOSER', 120, 680, 180, ST['accent'], LINE, 20, align='left')
    shape(c2, rrect(120, 760, 420, 150, 24), '#15161C', 6)
    text(c2, '00:30', 330, 880, 130, '#FF3B30')
    s2.makeImageSnapshot().save(os.path.join(HERE, 'couverture_16x9.png'), skia.kPNG)


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        n = len(ep.plan)
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < n else END - 0.6 for i in range(n)]
        print('coupes:', ep.cuts[:-1], 'boum', T_BOOM, 'fin', END)
        ep.apercu(ts)
        from PIL import Image
        s = Image.new('RGB', (8 * 210, 3 * 373), 'white')
        for i, t in enumerate(ts[:24]):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((210, 373)), ((i % 8) * 210, (i // 8) * 373))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
    elif cmd == 'couvertures':
        couvertures(ep)
