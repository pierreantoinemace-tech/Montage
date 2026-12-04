"""SURVIE — Partie 4 : la Marraine (la mamie vole l'hélico de l'armée).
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


def _fix(words):
    words[:] = [w for w in words if not (w['t'] == 'QUI' and 29.9 < w['s'] < 30.5)]


V = S.Voix(HERE, fix={'ZOMBIE': 'ZOMBIES', 'COINCÉE': 'COINCÉ', 'MORROW': 'MOREAU', 'TAUX': 'TALKIE'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 2.3, 2)
GOLD = '#F2C14E'


# ------------------------------------------------------------------ éléments
def sunglasses(c, info):
    x, hcy, r = info['head']
    cy = hcy + r * 0.12
    for side in (-1, 1):
        shape(c, rrect(x + side * r * 0.34 - r * 0.24, cy - r * 0.15, r * 0.48, r * 0.3, r * 0.1), '#111111', 4)
        c.drawLine(x + side * r * 0.34 - r * 0.14, cy - r * 0.08, x + side * r * 0.34, cy - r * 0.08, P('#FFFFFF', 'stroke', 4, a=150))
    c.drawLine(x - r * 0.1, cy - r * 0.05, x + r * 0.1, cy - r * 0.05, P(LINE, 'stroke', 6))


def headset(c, info):
    x, hcy, r = info['head']
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r * 1.05, hcy - r * 1.2, x + r * 1.05, hcy + r * 0.6), 190, 160)
    c.drawPath(p, P(LINE, 'stroke', r * 0.16)); c.drawPath(p, P('#333333', 'stroke', r * 0.1))
    for side in (-1, 1):
        shape(c, rrect(x + side * r * 1.0 - r * 0.16, hcy - r * 0.2, r * 0.32, r * 0.5, r * 0.12), '#333333', 4)
    c.drawLine(x - r * 1.0, hcy + r * 0.2, x - r * 0.45, hcy + r * 0.75, P('#333333', 'stroke', r * 0.06))


def finger(c, x, y, s, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    sk = ST['skin']
    shape(c, rrect(-34, -220, 68, 230, 34), sk)          # majeur
    shape(c, rrect(-110, -40, 220, 170, 60), sk)          # poing
    for k in (-1, 1):
        c.drawLine(-70 * k, -40, -70 * k, 30, P(LINE, 'stroke', 4))
    shape(c, rrect(-140, -10, 80, 110, 40), sk)           # pouce
    shape(c, rrect(-90, 120, 180, 120, 20), ST['mamie'])  # manche
    c.restore()


def cockpit(c, gt, info_cb=None, sky_mode='jour', tilt=0.0, dy=0.0, bg=True):
    if bg:
        D.sky(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), sky_mode)
    for k in range(5):  # nuages qui défilent
        x = (k * 330 - gt * 400) % 1600 - 300
        c.drawPath(oval(x, 300 + k * 260, 160, 50), P('#FFFFFF', a=110))
    c.save(); c.translate(0, dy); c.rotate(tilt, 540, 1100)
    shape(c, rrect(40, 380, 1000, 1500, 260), '#4E5B3A', 10)
    glass = rrect(120, 470, 840, 1050, 220)
    c.drawPath(glass, P('#BFE3F2'))
    c.save(); c.clipPath(glass, doAntiAlias=True)
    D.sky(c, skia.Rect.MakeLTRB(120, 470, 960, 1520), sky_mode)
    info = D.person(c, 540, 2350, 1700, 'mamie', 'decide', 'bas', t=gt, blink=False)
    headset(c, info)
    sunglasses(c, info)
    if info_cb:
        info_cb(info)
    c.drawPath(poly([(200, 1520), (330, 1520), (700, 470), (570, 470)]), P('#FFFFFF', a=45))
    c.restore()
    shape(c, glass, None, 10)
    text(c, 'ARMÉE', 540, 1680, 110, '#E9E4DA', LINE, 8)
    c.drawLine(540, 380, 540, 250, P(LINE, 'stroke', 30))
    L = 700 * abs(math.cos(gt * 22))
    c.drawLine(540 - L, 240, 540 + L, 240, P(LINE, 'stroke', 26))
    c.restore()
    return info


def helico_side(c, x, y, s, gt, rot=0):
    c.save(); c.rotate(rot, x, y)
    p3.helico(c, x, y, s, gt)
    c.restore()


def brawl(c, gt, lt):
    rnd = random.Random(int(gt * 14))
    cx, cy = 540, 1300
    for k in range(10):
        a = k * 0.63
        r = 170 + 30 * math.sin(gt * 9 + k)
        c.drawCircle(cx + math.cos(a) * r * 0.9, cy + math.sin(a) * r * 0.6, 170, P('#D9D4C8'))
    c.drawCircle(cx, cy, 260, P('#D9D4C8'))
    for k in range(6):  # membres qui dépassent
        a = rnd.uniform(0, 2 * math.pi)
        x0, y0 = cx + math.cos(a) * 260, cy + math.sin(a) * 180
        D.limb(c, x0, y0, x0 + math.cos(a) * 120, y0 + math.sin(a) * 90, 40, '#5A6B3E' if k % 3 else ST['mamie'])
    for k, (w, x, y, r) in enumerate((('POW !', 250, 900, -14), ('BAM !', 820, 1000, 12), ('PAF !', 330, 1700, 8), ('BOUM !', 800, 1650, -10))):
        if lt > k * 0.18:
            text(c, w, x, y, 120, ST['key'], LINE, 14, rot=r, scale=back_out((lt - k * 0.18) / 0.15))


def stars(c, x, y, gt, r=70):
    for k in range(4):
        a = gt * 6 + k * math.pi / 2
        sx, sy = x + math.cos(a) * r, y + math.sin(a) * r * 0.35
        p = skia.Path()
        for i in range(10):
            rr = 22 if i % 2 == 0 else 9
            q = (sx + math.cos(i * math.pi / 5 - math.pi / 2) * rr, sy + math.sin(i * math.pi / 5 - math.pi / 2) * rr)
            p.moveTo(*q) if i == 0 else p.lineTo(*q)
        p.close()
        shape(c, p, ST['key'], 3)


def parking(c, sky='jour'):
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1250), sky)
    shape(c, rrect(40, 560, 1000, 560, 6), '#E9D9B6', 6)
    shape(c, rrect(20, 490, 1040, 120, 10), '#3D6FA8', 6)
    text(c, 'SUPERMARCHÉ', 540, 585, 92, '#FFFFFF', LINE, 10)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1120, W + 200, H + 300), P('#6A6270'))
    for i in range(-6, 8):
        c.drawLine(540 + i * 120, 1120, 540 + i * 300, H + 100, P('#E9E4DA', 'stroke', 8, a=200))
    c.drawLine(-200, 1120, W + 200, 1120, P(LINE, 'stroke', 6))


def young_ginette(c, cx, cy, r):
    shape(c, oval(cx, cy - r * 0.2, r * 1.25, r * 1.2), '#3A2418')  # cheveux
    shape(c, oval(cx, cy, r * 0.95, r * 1.05), ST['skin'])
    shape(c, oval(cx, cy - r * 0.95, r * 0.5, r * 0.4), '#3A2418')
    info = dict(head=(cx, cy - r * 0.12, r))
    sunglasses(c, info)
    shape(c, oval(cx, cy + r * 0.52, r * 0.2, r * 0.08), '#C0283A', 3)


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    D.sky(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), 'jour')
    c.save(); c.translate(0, 330); c.scale(0.92, 0.92, 540, 0) if False else None
    cockpit(c, gt, tilt=math.sin(gt * 2) * 3, bg=False)
    c.restore()
    text(c, 'UNE MAMIE DE 82 ANS', 540, 170, 100, '#FFFFFF', LINE, 14)
    text(c, 'A VOLÉ UN HÉLICO', 540, 300, 120, '#FFFFFF', LINE, 16)
    text(c, "DE L'ARMÉE", 540, 450, 140, ST['key'], LINE, 18)


def s_rappel(c, lt, gt):
    tm = wt('MORSURE')
    zp = 1.0 + (0.1 * ease_out((gt - tm) / 0.2) if gt > tm else 0)
    c.save(); c.translate(540, 1300); c.scale(zp, zp); c.translate(-540, -1300)
    p2.exterieur_nuit(c, lt, gt)
    c.restore()
    c.save(); c.translate(540, 300); c.rotate(-5)
    shape(c, rrect(-280, -80, 560, 140, 14), ST['key'], 6)
    text(c, 'RAPPEL', 0, 45, 120, LINE)
    c.restore()
    if gt > tm - 0.1:
        u = back_out((gt - tm + 0.1) / 0.2)
        c.save(); c.translate(800, 760); c.scale(u * 0.55, u * 0.55)
        shape(c, oval(0, 0, 260, 260), '#FFFFFF', 10)
        p3.bite_mark(c, 0, 0, 1.6, denture=True)
        c.restore()


def s_balance(c, lt, gt):
    parking(c)
    p3.helico(c, 760, 900, 0.8, gt)
    info = D.person(c, 330, 1800, 640, 'toi', 'gene', 'tend', t=gt)
    D.person(c, 760, 1790, 660, 'soldat', 'neutre', 'bas', t=gt, look=-1)
    D.label(c, 'TOI', 330, info['top'] - 15, (gt - wt('TOI')) / 0.25, size=70)
    for k in range(3):
        if lt > 0.4 + k * 0.15:
            text(c, ['BLA', 'BLA', 'BLA'][k], 470 + k * 60, 1050 - k * 70, 70, '#FFFFFF', LINE, 8, rot=-10)


def s_8h(c, lt, gt):
    parking(c)
    p3.helico(c, 520, 1000, 1.1, gt)
    p2.clock(c, 540, 330, 0.9, '08:00', glow=False)


def s_attrapent(c, lt, gt):
    parking(c)
    pos = ((230, 'soldat', 640), (850, 'soldat', 640))
    for (x, k, h) in pos:
        D.person(c, lerp(x, 540 + (x - 540) * 0.45, ease_out(lt / 0.4)), 1800, h, k, 'decide', 'tend' if x < 540 else 'bas', t=gt, look=0)
    D.person(c, 540, 1820, 540, 'mamie', 'decide', 'hanches', t=gt)
    D.person(c, 540, 2250, 700, 'soldat', 'decide', 'bas', back=True, t=gt)


def s_bagarre(c, lt, gt):
    parking(c)
    brawl(c, gt, lt)
    text(c, '+10 SECONDES', 540, 330, 100, '#FFFFFF', LINE, 12)


def s_par_terre(c, lt, gt):
    parking(c)
    for (x, y, rot) in ((720, 1640, -88), (330, 1760, 92), (760, 1880, -92)):
        c.save(); c.rotate(rot, x, y)
        info = D.person(c, x, y, 560, 'soldat', 'peur', 'bas', t=0, blink=True, bob=False)
        c.restore()
        hx = x + (-1 if rot < 0 else 1) * 560 * 0.85
        stars(c, hx, y - 40, gt)
    info = D.person(c, 540, 1560, 520, 'mamie', 'fier', 'hanches', t=gt)
    if lt > 0.4:
        text(c, 'TCHAC TCHAC', 540, 900, 90, '#FFFFFF', LINE, 12, rot=-6, scale=back_out((lt - 0.4) / 0.2))


def s_saute(c, lt, gt):
    parking(c)
    p3.helico(c, 640, 1350, 1.3, gt)
    u = ease_out(lt / 0.6)
    x = lerp(100, 520, u)
    y = 1850 - math.sin(clamp(lt / 0.6) * math.pi) * 350
    D.person(c, x, y, 480, 'mamie', 'decide', 'peur', t=gt * 3)


def s_cles(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#2E3522'))
    shape(c, rrect(120, 500, 840, 700, 40), '#3B4530', 8)
    for k in range(5):
        c.drawCircle(260 + k * 140, 700, 50, P('#1E2416'))
        c.drawCircle(260 + k * 140, 700, 50, P(LINE, 'stroke', 5))
        c.drawLine(260 + k * 140, 700, 260 + k * 140 + 30 * math.cos(gt * 3 + k), 700 - 30 * abs(math.sin(gt * 3 + k)), P('#FF3B30', 'stroke', 5))
    for k, colr in enumerate(('#E8452C', '#3D6FA8', '#FFD23F')):
        p = skia.Path(); p.moveTo(300 + k * 30, 1500); p.cubicTo(380 + k * 60, 1250, 560 - k * 40, 1300, 600 + k * 20, 1050)
        c.drawPath(p, P(LINE, 'stroke', 26)); c.drawPath(p, P(colr, 'stroke', 16))
    finger_hand = ST['skin']
    shape(c, rrect(560, 1000, 200, 120, 50), finger_hand)
    if int(gt * 12) % 2 == 0:
        for k in range(8):
            a = k * math.pi / 4
            c.drawLine(620 + math.cos(a) * 30, 1040 + math.sin(a) * 30, 620 + math.cos(a) * 90, 1040 + math.sin(a) * 90, P('#FFD23F', 'stroke', 8))
    text(c, 'PAS DE CLÉS ?', 540, 380, 120, '#FFFFFF', LINE, 14, rot=-4)
    text(c, 'PAS DE PROBLÈME.', 540, 1750, 100, ST['key'], LINE, 12, rot=3)


def s_doigt(c, lt, gt):
    td = wt('DÉCOLLE')
    dy = -ease((gt - td) / 0.5) * 1400 if gt > td else 0
    def add_finger(info):
        tf = wt('DOIGT') - 0.1
        if gt > tf:
            u = back_out((gt - tf) / 0.25)
            finger(c, 760, lerp(1700, 1150, u), 1.25, rot=8)
    cockpit(c, gt, info_cb=add_finger, dy=dy, tilt=math.sin(gt * 3) * 2)
    if gt > wt('COLONEL', 15):
        text(c, 'POUR TOI, COLONEL', 540, 260 + dy, 90, '#FFFFFF', LINE, 12, rot=-3)


def s_pilote(c, lt, gt):
    D.sky(c, skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), 'jour')
    for k in range(6):
        x = (k * 300 - gt * 600) % 1600 - 300
        c.drawPath(oval(x, 400 + k * 230, 170, 55), P('#FFFFFF', a=130))
    a = lt * 3.2
    x, y = 540 + math.cos(a) * 260, 1000 + math.sin(a) * 380
    for k in range(12):  # traînée
        aa = a - k * 0.12
        c.drawCircle(540 + math.cos(aa) * 260, 1000 + math.sin(aa) * 380, 26 - k * 2, P('#FFFFFF', a=180 - k * 14))
    helico_side(c, x, y, 0.9, gt, rot=math.degrees(a) + 90)
    text(c, 'LOOPING !', 540, 1750, 130, ST['key'], LINE, 14, rot=-5)


def s_trop_pro(c, lt, gt):
    z = 1.0 + 0.25 * ease_out(lt / 0.9)
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
    cockpit(c, gt)
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#000000', a=60))
    text(c, 'TROP PRO…', 540, 1750, 150, '#FF5A3C', LINE, 16)


def bureau(c):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#3A4552'))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1450, W + 200, H + 300), P('#6B4E2E'))
    c.drawLine(-200, 1450, W + 200, 1450, P(LINE, 'stroke', 8))


def laptop(c, x, y, s, screen_cb=None):
    shape(c, rrect(x - 330 * s, y - 440 * s, 660 * s, 420 * s, 20 * s), '#2B2B30', 8)
    scr = skia.Rect.MakeXYWH(x - 300 * s, y - 410 * s, 600 * s, 360 * s)
    c.drawRect(scr, P('#0E2A4A'))
    if screen_cb:
        c.save(); c.clipRect(scr); screen_cb(scr); c.restore()
    shape(c, poly([(x - 380 * s, y), (x + 380 * s, y), (x + 330 * s, y - 20 * s), (x - 330 * s, y - 20 * s)]), '#55555C', 6)


def s_colonel_ordi(c, lt, gt):
    bureau(c)
    D.person(c, 540, 2080, 1400, 'colonel', 'decide', 'tend', t=gt, look=0)
    def scr(r):
        for k in range(6):
            c.drawLine(r.left() + 30, r.top() + 50 + k * 50, r.left() + 30 + (220 + 40 * ((k * 7 + int(gt * 8)) % 5)), r.top() + 50 + k * 50, P('#4FA3E0', 'stroke', 10))
    laptop(c, 540, 1700, 1.15, scr)
    if int(gt * 10) % 2:
        text(c, 'TAC TAC TAC', 540, 420, 90, '#FFFFFF', LINE, 10, rot=-5)


def s_nom(c, lt, gt):
    bureau(c)
    def scr(r):
        txt = 'GINETTE MOREAU'
        n = int(clamp((gt - wt('GINETTE') + 0.1) / 0.55) * len(txt))
        text(c, txt[:n] + ('_' if int(gt * 6) % 2 else ''), r.left() + 30, r.top() + 220, 64, '#FFFFFF', align='left')
        text(c, 'RECHERCHE…', r.left() + 30, r.top() + 90, 44, '#4FA3E0', align='left')
    c.save(); c.translate(540, 1100); c.scale(1.6, 1.6); c.translate(-540, -1100)
    laptop(c, 540, 1350, 1.0, scr)
    c.restore()


def s_interpol(c, lt, gt):
    bureau(c)
    shape(c, rrect(90, 330, 900, 1300, 20), '#E9D9B6', 8)
    shape(c, rrect(90, 330, 900, 150, 20), '#1F3A6B', 8)
    text(c, 'INTERPOL', 540, 440, 100, '#FFFFFF')
    shape(c, rrect(160, 560, 360, 450, 10), '#BFC4CA', 6)
    young_ginette(c, 340, 780, 120)
    text(c, 'GINETTE', 560, 640, 70, LINE, align='left')
    text(c, 'MOREAU', 560, 720, 70, LINE, align='left')
    text(c, 'NÉE EN 1944', 560, 800, 44, '#4A4F58', align='left')
    td = wt('1987')
    if gt > td - 0.05:
        text(c, 'DEPUIS 1987', 540, 1290, 110, ST['accent'], scale=back_out((gt - td + 0.05) / 0.2))
    tr = wt('RECHERCHÉE')
    if gt > tr:
        u = back_out((gt - tr) / 0.2)
        c.save(); c.translate(540, 1080); c.rotate(-10); c.scale(u, u)
        shape(c, rrect(-400, -100, 800, 190, 18), None, 14, ST['accent'])
        text(c, 'RECHERCHÉE', 0, 50, 140, ST['accent'])
        c.restore()


def s_marraine(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#120E0A'))
    gl = skia.Paint(AntiAlias=True)
    gl.setShader(skia.GradientShader.MakeRadial((540, 1000), 800, [D.col('#5A3E12'), D.col('#120E0A')]))
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), gl)
    z = 1 + 0.06 * lt
    c.save(); c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    info = D.person(c, 540, 2400, 1600, 'mamie', 'decide', 'bas', t=gt, blink=False)
    sunglasses(c, info)
    c.restore()
    tm = wt('MARRAINE')
    if gt > tm - 0.1:
        u = back_out((gt - tm + 0.1) / 0.25)
        text(c, 'LA', 540, 300, 110, GOLD, LINE, 12, scale=u)
        text(c, 'MARRAINE', 540, 480, 200, GOLD, LINE, 20, scale=u)


def s_colonel_offre(c, lt, gt):
    parking(c)
    D.person(c, 540, 2500, 1600, 'colonel', 'decide', 'bas', t=gt, look=0)
    ta = wt('AIDE-NOUS')
    bp = (gt - ta + 0.1) / 0.2
    if bp > 0:
        D.bubble(c, 70, 170, 940, 380, (540, 700), bp)
        text(c, "AIDE-NOUS À L'ATTRAPER", 540, 320, 76, LINE)
        te = wt("T'ÉVACUE")
        if gt > te - 0.3:
            text(c, "ET ON T'ÉVACUE.", 540, 460, 96, '#2E7D32', scale=back_out((gt - te + 0.3) / 0.15))


def s_talkie(c, lt, gt):
    p3.s_talkie(c, lt, gt)


def s_menace(c, lt, gt):
    def none(info):
        pass
    cockpit(c, gt, tilt=math.sin(gt * 2) * 2)
    tr = wt('REJOINS-MOI')
    bp = (gt - tr + 0.1) / 0.2
    if bp > 0:
        D.bubble(c, 60, 110, 960, 470, (540, 640), bp, '#1A1A1A')
        text(c, 'REJOINS-MOI.', 540, 250, 100, GOLD)
        ts = wt('SINON')
        if gt > ts:
            text(c, 'SINON… LES BALANCES,', 540, 380, 74, '#FFFFFF', scale=back_out((gt - ts) / 0.15))
        to = wt('OUBLIE')
        if gt > to - 0.2:
            text(c, 'ON LES OUBLIE JAMAIS.', 540, 500, 74, ST['accent'], scale=back_out((gt - to + 0.2) / 0.15))


def s_choix(c, lt, gt):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, 540, H))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, 540, H), P('#4E5B3A'))
    D.person(c, 270, 2150, 1100, 'colonel', 'decide', 'bas', t=gt)
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(540, 0, W, H))
    c.drawRect(skia.Rect.MakeLTRB(540, 0, W, H), P('#1A140C'))
    info = D.person(c, 810, 2150, 1050, 'mamie', 'decide', 'bas', t=gt, blink=False)
    sunglasses(c, info)
    c.restore()
    c.drawLine(540, 0, 540, H, P(LINE, 'stroke', 12))
    ta = wt('ALORS')
    if gt > ta - 0.05:
        text(c, 'ALORS…', 540, 330, 150, '#FFFFFF', LINE, 18, scale=back_out((gt - ta + 0.05) / 0.2))
    S.choice_buttons(c, gt, wt("L'ARMÉE", 35), wt('MAFIA') - 0.1, "L'ARMÉE ?", 'LA MAFIA ?', V.end + 0.2)


PLAN = [
    (0.0, s_hook, 'left', False),
    (3.1, s_rappel, 'up', True),
    (6.6, s_balance, 'left', True),
    (8.01, s_8h, 'up', True),
    (8.7, s_attrapent, 'left', True),
    (9.86, s_bagarre, 'up', True),
    (10.85, s_par_terre, 'left', True),
    (12.12, s_saute, 'left', True),
    (13.3, s_cles, 'up', True),
    (14.42, s_doigt, 'left', True),
    (16.76, s_pilote, 'up', True),
    (18.2, s_trop_pro, 'left', True),
    (19.25, s_colonel_ordi, 'up', True),
    (21.15, s_nom, 'left', True),
    (22.1, s_interpol, 'up', True),
    (24.55, s_marraine, 'up', True),
    (26.12, s_colonel_offre, 'left', True),
    (28.98, s_talkie, 'up', True),
    (31.48, s_menace, 'left', True),
    (34.69, s_choix, 'left', True),
]


def build():
    ep = S.Episode(HERE, V, PLAN, END, name='survie_p4',
                   key_y={'HÉLICOPTÈRE', "L'ARMÉE", 'ZOMBIES', 'CARREFOUR', 'MAMIE', 'TOI', 'HEURES', 'SOLDATS', 'TERRE',
                          "L'HÉLICO", 'CLÉS', 'COLONEL', 'PRO', "L'ORDINATEUR", 'GINETTE', 'MOREAU', 'INTERPOL', '1987',
                          'MARRAINE', 'TALKIE', 'MAFIA'},
                   key_r={'MORSURE', "D'HONNEUR", 'RECHERCHÉE', 'BALANCES'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1]), (wt('AIDE-NOUS') - 0.1, cu[17]), (cu[18] - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts
    def chop(d):
        t = sfx._t(d)
        return np.sin(2 * np.pi * 70 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 11 * t))) * 0.5 * sfx._env(len(t), 0.1, 0.3)
    ev = [(0.0, 'impact', 1.0), (0.0, chop(3.0), 0.5), (cu[1], sfx.whoosh(0.4, 400, 3000), 0.5), (wt('MORSURE'), 'pop', 0.6),
          (wt('TOI'), 'pop', 0.6), (cu[3] + 0.05, 'ding', 0.5), (cu[3], chop(0.8), 0.4), (wt("L'ATTRAPENT") - 0.1, L['thud'](), 0.7)]
    rnd = random.Random(4)
    for k in range(9):
        ev.append((cu[5] + 0.05 + k * 0.1, L['thud']() if k % 2 else sfx.pop(rnd.uniform(400, 900), 150, 0.08), 0.8))
    ev += [(cu[6] + 0.1, 'sparkle', 0.5), (cu[6] + 0.45, 'click', 0.6), (cu[6] + 0.55, 'click', 0.6),
           (cu[7] + 0.05, sfx.whoosh(0.5, 300, 2000), 0.6), (cu[7] + 0.6, L['thud'](), 0.6)]
    crack = sfx._bp(sfx.rng.standard_normal(int(0.9 * sfx.SR)), 2000, 7000) * (sfx.rng.random(int(0.9 * sfx.SR)) > 0.85) * 2
    t = sfx._t(0.9); f = 40 + 120 * t / 0.9
    eng = (((np.cumsum(f) / sfx.SR) % 1) * 2 - 1) * 0.4 * sfx._env(len(t), 0.05, 0.1)
    ev += [(cu[8] + 0.05, crack, 0.6), (cu[8] + 0.4, eng, 0.7),
           (wt('DOIGT') - 0.1, 'boing', 0.6), (wt('DOIGT'), 'ting', 0.5), (wt('DÉCOLLE') - 0.1, chop(1.5), 0.7), (wt('DÉCOLLE'), 'rise', 0.5),
           (cu[10], sfx.whoosh(1.2, 300, 3000), 0.6), (cu[11] + 0.05, 'impact', 0.5), (cu[11] + 0.1, 'heartbeat', 0.5)]
    for k in range(14):
        ev.append((cu[12] + 0.1 + k * 0.12, L['tick'](), 0.8))
    for k in range(14):
        ev.append((wt('GINETTE') - 0.1 + k * 0.04, L['tick'](), 0.6))
    ev += [(wt('RECHERCHÉE'), 'impact', 0.8), (wt('1987'), 'pop', 0.5), (wt('MARRAINE') - 0.1, 'impact', 1.0), (wt('MARRAINE') - 0.3, 'rise', 0.5),
           (wt('AIDE-NOUS') - 0.1, 'pop', 0.4),
           (cu[17] + 0.05, sfx._bp(sfx.rng.standard_normal(int(1.4 * sfx.SR)), 700, 3500) * 0.45, 0.8),
           (wt('REJOINS-MOI') - 0.1, 'pop', 0.5), (wt('OUBLIE'), 'heartbeat', 0.6),
           (wt("L'ARMÉE", 35), 'pop', 0.7), (wt('MAFIA') - 0.1, 'pop', 0.7), (V.end + 0.2, 'ding', 0.5)]
    return ev


def couvertures(ep):
    from PIL import Image
    surf = skia.Surface(W, H); c = surf.getCanvas()
    def add(info):
        finger(c, 760, 1150, 1.25, rot=8)
    cockpit(c, 0.3, info_cb=add)
    S.pill(c, 'PARTIE 4', 120)
    text(c, 'UNE MAMIE A VOLÉ', 540, 300, 115, '#FFFFFF', LINE, 16)
    text(c, "L'HÉLICO DE L'ARMÉE", 540, 1880, 110, ST['key'], LINE, 16)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 30, 1080, 1470)).save(os.path.join(HERE, 'couverture_3x4.png'))
    s2 = skia.Surface(1920, 1080); c2 = s2.getCanvas()
    D.sky(c2, skia.Rect.MakeLTRB(0, 0, 1920, 1080), 'jour')
    c2.save(); c2.translate(1280, 0); c2.scale(1080 / 1920, 1080 / 1920); c2.drawImage(img, 0, 0); c2.restore()
    c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
    shape(c2, rrect(120, 160, 330, 90, 45), ST['accent'], 5)
    text(c2, 'PARTIE 4', 285, 225, 62, '#FFFFFF')
    text(c2, 'UNE MAMIE', 120, 460, 170, '#FFFFFF', LINE, 18, align='left')
    text(c2, 'A VOLÉ', 120, 640, 170, '#FFFFFF', LINE, 18, align='left')
    text(c2, "L'HÉLICO", 120, 840, 190, ST['key'], LINE, 20, align='left')
    s2.makeImageSnapshot().save(os.path.join(HERE, 'couverture_16x9.png'), skia.kPNG)


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < len(PLAN) else END - 0.5 for i in range(len(PLAN))]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        ep.apercu(ts)
        from PIL import Image
        s = Image.new('RGB', (7 * 240, 3 * 427), 'white')
        for i, t in enumerate(ts[:21]):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((240, 427)), ((i % 7) * 240, (i // 7) * 427))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
    elif cmd == 'couvertures':
        couvertures(ep)
