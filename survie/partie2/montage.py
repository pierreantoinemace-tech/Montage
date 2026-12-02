"""SURVIE — Partie 2 : la voix de Gérard (suite du Carrefour, on n'a pas ouvert).
python3 montage.py apercu [t...] | rendu | couvertures
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST


def _fix(words):
    for w in words:
        if w['t'] == 'OÙ' and w['s'] > 30:
            w['t'] = 'OU'


V = S.Voix(HERE, fix={'VOIE': 'VOIX', 'VIGIL': 'VIGILE'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 2.4, 2)


# ------------------------------------------------------------------ éléments propres à l'épisode
def clock(c, x, y, s, txt, glow=True):
    shape(c, rrect(x - 260 * s, y - 120 * s, 520 * s, 240 * s, 30 * s), '#15161C', 7)
    if glow:
        c.drawCircle(x, y, 260 * s, P('#FF3B30', a=30))
    text(c, txt, x, y + 70 * s, 190 * s, '#FF3B30')


def gerard(c, cx, cy, r, zombie=False, t=0.0, mouth=0.0):
    """Gérard : béret, grosses lunettes, moustache blanche"""
    skin = ST['zombie'] if zombie else ST['skin']
    for side in (-1, 1):  # touffes blanches
        shape(c, oval(cx + side * r * 0.92, cy - r * 0.05, r * 0.25, r * 0.32), '#EDEDED', 4)
    shape(c, oval(cx, cy, r * 0.95, r * 1.05), skin)
    shape(c, oval(cx + r * 0.1, cy - r * 0.88, r * 0.95, r * 0.32), '#2C3446')  # béret
    shape(c, rrect(cx + r * 0.05, cy - r * 1.32, r * 0.12, r * 0.2, 4), '#2C3446', 3)
    ey = cy - r * 0.05
    for side in (-1, 1):
        ex = cx + side * r * 0.36
        if zombie:
            c.drawCircle(ex, ey, r * 0.17, P('#F4F0C8'))
            c.drawCircle(ex, ey, r * 0.05, P('#FF3B30'))
        else:
            c.drawCircle(ex, ey, r * 0.07, P(LINE))
        c.drawCircle(ex, ey, r * 0.27, P(LINE, 'stroke', 7))
    c.drawLine(cx - r * 0.1, ey, cx + r * 0.1, ey, P(LINE, 'stroke', 7))
    my = cy + r * 0.5
    if zombie or mouth > 0:
        shape(c, oval(cx, my + r * 0.05, r * 0.2, r * (0.1 + 0.15 * (mouth if not zombie else 0.6 + 0.3 * abs(math.sin(t * 8))))), '#2A1A1A', 4)
    else:
        p = skia.Path(); p.moveTo(cx - r * 0.22, my); p.quadTo(cx, my + r * 0.15, cx + r * 0.22, my)
        c.drawPath(p, P(LINE, 'stroke', 6))
    m = skia.Path()
    m.moveTo(cx - r * 0.5, my - r * 0.02)
    m.cubicTo(cx - r * 0.35, my - r * 0.32, cx - r * 0.05, my - r * 0.28, cx, my - r * 0.18)
    m.cubicTo(cx + r * 0.05, my - r * 0.28, cx + r * 0.35, my - r * 0.32, cx + r * 0.5, my - r * 0.02)
    m.cubicTo(cx + r * 0.2, my - r * 0.14, cx, my - r * 0.12, cx, my - r * 0.12)
    m.cubicTo(cx, my - r * 0.12, cx - r * 0.2, my - r * 0.14, cx - r * 0.5, my - r * 0.02)
    shape(c, m, '#F4F4F4', 3)


def photo(c, cx, cy, s):
    shape(c, rrect(cx - 230 * s, cy - 290 * s, 460 * s, 580 * s, 20 * s), '#C9A24A', 8)
    shape(c, rrect(cx - 190 * s, cy - 250 * s, 380 * s, 500 * s, 12 * s), '#EADBC0', 5)
    gerard(c, cx, cy + 20 * s, 150 * s)
    c.drawLine(cx - 190 * s, cy + 200 * s, cx + 190 * s, cy + 200 * s, P('#C9A24A', 'stroke', 6))


def store_zoom(c, gt, z=1.0, cy=1300, light=1.0, zombies=True):
    c.save(); c.translate(540, cy); c.scale(z, z); c.translate(-540, -cy)
    D.store_bg(c, light=light, t=gt, zombies=zombies, outside='nuit')
    c.restore()


def exterieur_nuit(c, lt, gt, n_rows=3):
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1320), 'nuit')
    rnd = random.Random(4)
    for k in range(60):
        c.drawCircle(rnd.uniform(0, W), rnd.uniform(0, 650), rnd.uniform(2, 4), P('#FFFFFF', a=rnd.randint(120, 255)))
    c.drawCircle(860, 560, 150, P('#FFF3C4', a=40))
    shape(c, oval(860, 560, 90, 90), '#FFF3C4', 5)
    shape(c, rrect(40, 760, 1000, 560, 6), '#4B4766', 6)
    shape(c, rrect(20, 690, 1040, 120, 10), '#26304F', 6)
    c.drawRect(skia.Rect.MakeLTRB(24, 790, 1056, 806), P('#7A2A20'))
    text(c, 'SUPERMARCHÉ', 540, 785, 92, '#5A6280', LINE, 10)
    c.drawRect(skia.Rect.MakeLTRB(80, 880, 1000, 1320), P('#1A1E33'))
    for xx in range(80, 1001, 115):
        c.drawLine(xx, 880, xx, 1320, P('#3A3F55', 'stroke', 12))
    c.drawCircle(560, 1160, 46, P('#FFF6B0', a=150))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1320, W + 200, H + 300), P('#2A2838'))
    zr = random.Random(9)
    rows = [(1380, 0.55, 8), (1560, 0.85, 6), (1820, 1.25, 4)][:n_rows]
    for (y, s, n) in rows:
        for k in range(n):
            x = (k + 0.5) * W / n + zr.uniform(-30, 30)
            D.zombie(c, x, y + 30 * lt * s, s * (1 + 0.05 * lt), gt + k * 0.7 + y, zr, bang=0.6, mouth=0.7)
    S.darkness(c, 0.3)


# ------------------------------------------------------------------ plans
def s_rappel(c, lt, gt):
    c.save(); z = 1 + 0.05 * lt; c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    exterieur_nuit(c, lt, gt)
    c.restore()
    S.pill(c, 'PARTIE 2', 190)
    text(c, 'JOUR 8', 540, 520, 290, '#FFFFFF', LINE, 26, scale=lerp(1.2, 1.0, ease_out(lt / 0.18)))
    s = 'APOCALYPSE ZOMBIE · COINCÉ DANS UN CARREFOUR'
    f = min(52, 900 / D.measure(s, 1))
    w = D.measure(s, f)
    shape(c, rrect(540 - w / 2 - 24, 568, w + 48, f * 1.45, 16), '#15161C', 5)
    text(c, s, 540, 568 + f * 1.1, f, ST['key'])


def porte_service(c, gt, knocks=(), shake=True, clock_txt=None):
    sh = sum(math.sin((gt - k) * 80) * 9 * math.exp(-(gt - k) * 12) for k in knocks if gt > k) if shake else 0
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#4A4560'))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1420, W + 200, H + 300), P('#2E2A3A'))
    if clock_txt:
        clock(c, 540, 300, 0.75, clock_txt)
    c.save(); c.translate(sh, 0)
    shape(c, rrect(280, 520, 520, 900, 8), '#6C7A89', 8)
    shape(c, rrect(330, 640, 420, 120, 10), '#E9E4DA', 5)
    text(c, 'RÉSERVÉ AU', 540, 692, 50, LINE)
    text(c, 'PERSONNEL', 540, 745, 50, LINE)
    shape(c, rrect(320, 1020, 440, 50, 20), '#B0B8C2', 5)
    c.restore()
    for i, k in enumerate(knocks):
        if gt > k:
            u = (gt - k) / 0.45
            if u < 1:
                text(c, 'TOC', 540 + (-260 if i % 2 == 0 else 260), 600 + i * 120, 130, '#FFFFFF', LINE, 14,
                     rot=(-12 if i % 2 == 0 else 12), scale=back_out(u * 3), alpha=255 * clamp(2 - 2 * u))
    D.person(c, 150, 2300, 1000, 'vigile', back=True, t=gt)
    D.person(c, 930, 2280, 900, 'mamie', back=True, t=gt)
    D.person(c, 540, 2330, 980, 'toi', back=True, t=gt)
    S.darkness(c, 0.68, [('cone', (250, 1700), (540, 950), 260), ('spot', (540, 300), 260)])
    if clock_txt:
        text(c, clock_txt, 540, 300 + 0.75 * 70, 190 * 0.75, '#FF3B30', alpha=200)


def s_toc(c, lt, gt):
    porte_service(c, gt, [wt('TOC', 0, k) for k in (1, 2, 3)], clock_txt='03:12')


def s_chaque_nuit(c, lt, gt):
    store_zoom(c, gt, light=0.0)
    for k in range(6):  # bâtons des nuits comptées à la craie
        if lt > 0.15 + k * 0.22:
            x = 120 + k * 38
            if k == 4:
                c.drawLine(100, 330, 290, 230, P('#FFFFFF', 'stroke', 10))
            else:
                c.drawLine(x, 220, x - 6, 340, P('#FFFFFF', 'stroke', 10))
    infos = [D.person(c, 270, 1720, 520, 'vigile', 'peur', 'lampe', t=gt, prop='lampe'),
             D.person(c, 560, 1740, 500, 'toi', 'peur', 'bas', t=gt),
             D.person(c, 850, 1720, 470, 'mamie', 'decide', 'hanches', t=gt)]
    S.darkness(c, 0.82, [('cone', (110, 1440), (540, 900), 170), ('spot', (190, 280), 220)])
    for i, inf in enumerate(infos):
        S.eyes_in_dark(c, inf, gt + i)


def s_bulle(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#4A4560'))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1700, W + 200, H + 300), P('#2E2A3A'))
    shape(c, rrect(250, 760, 580, 940, 8), '#6C7A89', 8)
    shape(c, rrect(300, 880, 480, 120, 10), '#E9E4DA', 5)
    text(c, 'RÉSERVÉ AU', 540, 932, 50, LINE)
    text(c, 'PERSONNEL', 540, 985, 50, LINE)
    shape(c, rrect(290, 1270, 500, 50, 20), '#B0B8C2', 5)
    c.drawRect(skia.Rect.MakeLTRB(250, 1690, 830, 1708), P('#FFE9A6'))
    S.darkness(c, 0.6, [('spot', (540, 1300), 700)])
    tv = wt('OUVREZ')
    bp = (gt - (tv - 0.15)) / 0.2
    if bp > 0:
        D.bubble(c, 80, 190, 920, 470, (560, 760), bp)
        if gt > tv:
            text(c, 'OUVREZ…', 540, 340, 120, LINE, scale=back_out((gt - tv) / 0.15))
        line2 = ['JE', 'SUIS', 'PAS', 'MORDU.']
        f = 100
        x = 540 - (sum(D.measure(w, f) for w in line2) + 3 * 24) / 2
        for wd in line2:
            ts = wt(wd.strip('.'), tv)
            ww = D.measure(wd, f)
            if gt > ts:
                text(c, wd, x + ww / 2, 520, f, ST['accent'] if wd.startswith('MORDU') else LINE, scale=back_out((gt - ts) / 0.15))
            x += ww + 24


def s_ecoute(c, lt, gt):
    store_zoom(c, gt, 1.3, 900)
    info = D.person(c, 560, 2200, 1250, 'mamie', 'neutre', 'hanches', t=gt, look=-1.0)
    hx, hy = info['hands'][1]
    D.cheese(c, hx - 40, hy - 10, 110, 0)
    # ondes du talkie qui arrivent par la gauche
    for k in range(3):
        u = ((lt * 1.6) + k / 3) % 1
        r = 60 + u * 260
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(-40 - r, 1000 - r, -40 + r, 1000 + r), -40, 80)
        c.drawPath(p, P('#FFFFFF', 'stroke', 12, a=255 * (1 - u)))
    shape(c, rrect(-30, 930, 90, 150, 14), '#333333', 5)  # talkie
    c.drawLine(10, 930, 10, 860, P(LINE, 'stroke', 10))


def s_lache(c, lt, gt):
    store_zoom(c, gt, 1.3, 900)
    tl = wt('LÂCHE')
    info = D.person(c, 560, 2200, 1250, 'mamie', 'choc' if gt > tl - 0.05 else 'neutre', 'peur' if gt > tl else 'hanches', t=gt)
    hx, hy = 560 + 0.24 * 1250 - 40, info['hands'][1][1] if gt <= tl else 1500
    if gt <= tl:
        hx, hy = info['hands'][1]
        D.cheese(c, hx - 40, hy - 10, 110, 0)
    else:
        u = (gt - tl) / 0.4
        y0, y1 = 1500, 1780
        if u < 1:
            y = lerp(y0, y1, u * u)
            rot = u * 160
        else:
            b = (u - 1) * 0.4 / 0.25
            y = y1 - max(0, math.sin(min(b, 1) * math.pi)) * 80
            rot = 160 + min(b, 1) * 20
        c.save(); c.rotate(rot, 820, y); D.cheese(c, 820, y, 110, 0); c.restore()
        if u >= 1 and u < 2.2:
            text(c, 'BONK', 820, 1650, 110, '#FFFFFF', LINE, 14, rot=-10, scale=back_out((u - 1) * 2))


def s_gerard(c, lt, gt):
    store_zoom(c, gt, 1.3, 900)
    D.person(c, 300, 2250, 1250, 'mamie', 'choc', 'bas', t=gt)
    tg = wt('GÉRARD')
    u = back_out((gt - tg + 0.05) / 0.25)
    if u > 0:
        c.save(); c.translate(780, 640); c.rotate(6); c.scale(u, u)
        photo(c, 0, 0, 0.85)
        c.restore()
    tm = wt('MARI')
    if gt > tm:
        k = back_out((gt - tm) / 0.25)
        c.save(); c.translate(950, 340); c.scale(k, k)
        hp = skia.Path(); hp.moveTo(0, 50); hp.cubicTo(-90, -10, -50, -90, 0, -40); hp.cubicTo(50, -90, 90, -10, 0, 50)
        shape(c, hp, '#FF5A7A', 6)
        c.restore()


def s_silence(c, lt, gt):
    store_zoom(c, gt, 1.12)
    for (x, kind, h) in ((240, 'vigile', 600), (540, 'toi', 560), (840, 'mamie', 520)):
        info = D.person(c, x, 1800, h, kind, 'gene' if kind != 'mamie' else 'triste', 'bas', t=0.3, bob=False, blink=False)
    k = int(lt * 3) % 4
    text(c, '.' * max(1, k), 540, 520, 220, '#FFFFFF', LINE, 18)


def s_hesite(c, lt, gt):
    store_zoom(c, gt, 1.3, 900)
    info = D.person(c, 540, 2200, 1250, 'vigile', 'gene', 'bas', t=gt, look=1.0)
    hx, hcy, r = info['head']
    sy = hcy - r * 0.2 + (lt * 140) % 80
    shape(c, poly([(hx - r * 0.95, sy - 40), (hx - r * 0.95 - 22, sy + 8), (hx - r * 0.95 + 22, sy + 8)]), '#9CD3F0', 4)
    c.drawCircle(hx - r * 0.95, sy + 8, 22, P('#9CD3F0'))


def s_demande(c, lt, gt):
    store_zoom(c, gt, 1.5, 800)
    t0, t1 = wt('ET', 15.5), wt('GÉRARD', 16.5) + 0.3
    m = abs(math.sin(gt * 17)) * 0.8 if t0 <= gt <= t1 else 0
    D.person(c, 540, 2550, 1700, 'vigile', 'gene', 'bas', t=gt, mouth=m, look=1.0)


def s_yeux(c, lt, gt):
    store_zoom(c, gt, 1.3, 900, light=1.0)
    dy = ease((gt - wt('BAISSE')) / 0.4) * 50
    D.person(c, 540, 2200 + dy, 1250, 'mamie', 'triste', 'bas', t=gt)
    S.darkness(c, 0.25)


def s_cimetiere(c, lt, gt):
    c.save(); z = 1 + 0.08 * lt; c.translate(540, 1500); c.scale(z, z); c.translate(-540, -1500)
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1400), 'nuit')
    rnd = random.Random(6)
    for k in range(50):
        c.drawCircle(rnd.uniform(0, W), rnd.uniform(0, 700), rnd.uniform(2, 4), P('#FFFFFF', a=rnd.randint(120, 255)))
    shape(c, oval(230, 380, 110, 110), '#FFF3C4', 5)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1250, W + 200, H + 300), P('#26332B'))
    for (x, y, s) in ((80, 1250, 0.6), (980, 1260, 0.7), (850, 1220, 0.45), (200, 1215, 0.4)):  # croix au loin
        c.drawRect(skia.Rect.MakeXYWH(x - 10 * s * 2, y - 160 * s, 20 * s * 2, 160 * s), P('#3B4048'))
        c.drawRect(skia.Rect.MakeXYWH(x - 50 * s, y - 120 * s, 100 * s, 18 * s * 2), P('#3B4048'))
    # tombe de Gérard
    tomb = skia.Path()
    tomb.moveTo(260, 1500); tomb.lineTo(260, 900); tomb.quadTo(540, 640, 820, 900); tomb.lineTo(820, 1500); tomb.close()
    shape(c, tomb, '#9AA0A8', 8)
    c.drawPath(poly([(760, 920), (800, 980), (800, 1480), (760, 1480)]), P('#000000', a=40))
    text(c, 'ICI REPOSE', 540, 960, 52, '#4A4F58')
    text(c, 'GÉRARD', 540, 1090, 130, '#2F333A')
    text(c, '1941 – 2019', 540, 1185, 70, '#2F333A')
    text(c, 'IL AIMAIT LE FROMAGE', 540, 1290, 44, '#4A4F58')
    # terre retournée : le trou est vide…
    shape(c, oval(540, 1640, 330, 110), '#3A2A1E', 6)
    shape(c, oval(540, 1650, 230, 70), '#120C08', 4)
    for (x, y) in ((260, 1610), (820, 1620), (330, 1720), (760, 1730), (520, 1540)):
        shape(c, oval(x, y, 40, 22), '#4E3826', 4)
    # brume
    for k in range(4):
        x = (lt * 60 + k * 300) % 1400 - 200
        c.drawPath(oval(x, 1450 + k * 40, 260, 40), P('#DDE3EA', a=40))
    S.darkness(c, 0.35, [('spot', (540, 1100), 600)])
    c.restore()


def s_horloge(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#1C1B26'))
    t12 = wt('3H12', 22) + 0.05
    txt = '03:12' if gt >= t12 else '03:11'
    sc = 1.6 * (1 + (0.06 * back_out((gt - t12) / 0.2) if gt >= t12 else 0)) if gt >= t12 else 1.6
    clock(c, 540, 900, sc, txt)


def s_personne(c, lt, gt):
    porte_service(c, gt, (), shake=False, clock_txt='03:12')
    if lt > 0.3:
        text(c, '?', 540, 1320, 260, '#FFFFFF', LINE, 18, scale=back_out((lt - 0.3) / 0.25))


def s_retourne(c, lt, gt):
    store_zoom(c, gt, 1.05, light=0.0)
    ti = wt("L'INTÉRIEUR")
    emo = 'choc' if gt > ti - 0.1 else 'peur'
    infos = [D.person(c, 250, 1760, 560, 'vigile', emo, 'lampe', t=gt, prop='lampe'),
             D.person(c, 560, 1780, 540, 'toi', emo, 'peur', t=gt),
             D.person(c, 860, 1760, 500, 'mamie', emo, 'hanches', t=gt)]
    S.darkness(c, 0.86)
    for i, inf in enumerate(infos):
        S.eyes_in_dark(c, inf, gt + i, big=gt > ti - 0.1)
    if gt > ti - 0.1:
        u = (gt - ti + 0.1) / 0.5
        if u < 1:
            for k in range(10):
                a = k * math.pi / 5
                c.drawLine(540 + math.cos(a) * 300 * (1 + u), 1100 + math.sin(a) * 300 * (1 + u),
                           540 + math.cos(a) * 480 * (1 + u), 1100 + math.sin(a) * 480 * (1 + u), P('#FFFFFF', 'stroke', 8, a=200 * (1 - u)))


def rayon_fromage(c, gt, sweep=0.0):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P(ST['wall']))
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, 560), P(ST['wall2']))
    D.floor(c, 1450)
    for (x0, w) in ((-30, 360), (750, 360)):
        shape(c, rrect(x0, 640, w, 820, 6), ST['wall2'])
        for i in range(4):
            y = 640 + 60 + i * 200
            for k in range(3):
                D.cheese(c, x0 + 70 + k * 110, y + 110, 48, (i + k) % 2)
            c.drawLine(x0, y + 140, x0 + w, y + 140, P(LINE, 'stroke', 5))
    shape(c, rrect(290, 600, 500, 120, 14), '#F2C14E', 6)
    text(c, 'FROMAGES', 540, 690, 90, LINE)
    shape(c, rrect(330, 900, 420, 560, 6), ST['wall2'])  # gondole du fond
    for i in range(3):
        y = 900 + 50 + i * 180
        for k in range(3):
            D.cheese(c, 400 + k * 140, y + 100, 52, k % 2)
        c.drawLine(330, y + 130, 750, y + 130, P(LINE, 'stroke', 5))


def s_rayon(c, lt, gt):
    rayon_fromage(c, gt)
    # deux yeux qui s'allument derrière la gondole
    if lt > 0.6:
        a = clamp((lt - 0.6) / 0.3)
        for side in (-1, 1):
            c.drawCircle(540 + side * 40, 880, 16, P('#F4F0C8', a=255 * a))
        shape(c, oval(560, 845, 95, 30), '#1E2230', 0)  # silhouette du béret
    tx = lerp(150, 540, ease(lt / 1.2))
    S.darkness(c, 0.86, [('cone', (540, 2100), (tx, 1100), 220)])
    if lt > 0.6:
        a = clamp((lt - 0.6) / 0.3)
        for side in (-1, 1):
            c.drawCircle(540 + side * 40, 880, 16, P('#F4F0C8', a=255 * a))
            c.drawCircle(540 + side * 40, 880, 6, P('#FF3B30', a=255 * a))


def s_ginette(c, lt, gt):
    c.save(); c.translate(540, 1100); c.scale(1.5, 1.5); c.translate(-540, -1100)
    rayon_fromage(c, gt)
    rise = ease_out(lt / 0.5)
    gerard(c, 545, lerp(1060, 860, rise), 160, zombie=True, t=gt)
    for side in (-1, 1):  # mains vertes sur la gondole
        shape(c, oval(540 + side * 150, 905, 36, 26), ST['zombie'], 4)
    c.restore()
    S.darkness(c, 0.7, [('spot', (540, 1000), 650)])
    tg = wt('GINETTE')
    bp = (gt - (tg - 0.15)) / 0.2
    if bp > 0:
        D.bubble(c, 90, 150, 900, 400, (520, 640), bp)
        if gt > tg:
            text(c, 'GINETTE…', 540, 310, 130, LINE, scale=back_out((gt - tg) / 0.15))
        tm = wt("C'EST", 29.5)
        if gt > tm:
            text(c, "C'EST MOI.", 540, 470, 120, ST['accent'], scale=back_out((gt - tm) / 0.15))


def s_choix(c, lt, gt):
    rayon_fromage(c, gt)
    gerard(c, 545, 860, 160 / 1.5 * 1.0, zombie=True, t=gt)
    S.darkness(c, 0.78, [('spot', (540, 870), 260)])
    D.person(c, 540, 2000, 480, 'mamie', 'choc', 'peur', t=gt)
    S.darkness(c, 0.25)
    tu = wt('TU', 30.5)
    if gt > tu - 0.05:
        text(c, 'TU VAS VOIR…', 540, 470, 150, '#FFFFFF', LINE, 18, scale=back_out((gt - tu + 0.05) / 0.2))
    S.choice_buttons(c, gt, wt('VOIR', 30.5), wt('MAMIE', 31.5), "J'Y VAIS ?", 'LA MAMIE ?', V.end + 0.2)


PLAN = [
    (0.0, s_rappel, 'left', False),
    (1.75, s_toc, 'left', True),
    (3.45, s_chaque_nuit, 'up', True),
    (5.48, s_bulle, 'left', True),
    (7.6, lambda c, lt, gt: S.jour_card(c, lt, 9), 'up', True),
    (8.78, s_ecoute, 'up', True),
    (9.88, s_lache, 'left', True),
    (11.1, s_gerard, 'left', True),
    (12.8, s_silence, 'up', True),
    (13.95, s_hesite, 'left', True),
    (15.75, s_demande, 'left', True),
    (17.72, s_yeux, 'right', False),
    (19.2, s_cimetiere, 'up', True),
    (21.7, lambda c, lt, gt: S.jour_card(c, lt, 10, True), 'up', True),
    (22.8, s_horloge, 'up', True),
    (23.85, s_personne, 'left', True),
    (25.15, s_retourne, 'left', True),
    (27.35, s_rayon, 'up', True),
    (28.95, s_ginette, 'up', True),
    (30.85, s_choix, 'left', False),
]


def build():
    ep = S.Episode(HERE, V, PLAN, END, name='survie_p2',
                   key_y={'3H12', 'MAMIE', 'FROMAGE', 'GÉRARD', 'MARI', 'VIGILE', 'SILENCE', 'YEUX', '2019', 'GINETTE',
                          'MOI', 'VOIX', 'NUIT', 'RAYON'},
                   key_r={'CIMETIÈRE', 'MORDU', "L'INTÉRIEUR", 'PERSONNE'})
    cu = ep.cuts
    ep.no_cap = [(0, 0.85), (cu[1] - 0.1, cu[2]), (cu[3] - 0.1, cu[5]), (cu[13] - 0.1, cu[14]),
                 (cu[18] - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts
    ev = [(0.0, 'impact', 1.0), (0.05, L['growl'](1.4), 0.5)]
    for k in (1, 2, 3):
        ev.append((wt('TOC', 0, k), L['knock'](), 1.0))
    ev += [(cu[2] + 0.15, 'heartbeat', 0.6), (wt('OUVREZ') - 0.15, 'pop', 0.4),
           (cu[4], 'flip', 0.8), (cu[4] + 0.05, 'impact', 0.7),
           (cu[5] + 0.1, sfx._bp(sfx.rng.standard_normal(int(0.5 * sfx.SR)), 800, 3000) * 0.5, 0.5),
           (wt('LÂCHE'), sfx.whoosh(0.35, 400, 2000), 0.5), (wt('LÂCHE') + 0.4, L['thud'](), 1.0), (wt('LÂCHE') + 0.42, 'boing', 0.6),
           (wt('GÉRARD') - 0.05, 'sparkle', 0.5), (wt('MARI'), 'pop', 0.5),
           (cu[8] + 0.05, L['crickets'](1.1), 0.8),
           (wt('FINIT') , sfx.pop(300, 120, 0.15), 0.6),
           (cu[11] + 0.1, 'hum', 0.5), (cu[12] + 0.05, L['wind'](2.4), 0.8),
           (cu[13], 'flip', 0.8), (cu[13] + 0.05, 'impact', 1.0),
           (wt('3H12', 22) - 0.4, L['tick'](), 1.0), (wt('3H12', 22) + 0.05, 'click', 1.0), (wt('3H12', 22) + 0.05, 'impact', 0.5),
           (cu[15] + 0.1, 'heartbeat', 0.7), (wt('REVIENT') - 0.2, 'rise', 0.6), (wt("L'INTÉRIEUR"), 'impact', 0.8),
           (cu[17] + 0.1, 'heartbeat', 0.7), (wt('GINETTE') - 0.1, L['growl'](0.8), 0.5),
           (wt('VOIR', 30.5), 'pop', 0.7), (wt('MAMIE', 31.5), 'pop', 0.7), (V.end + 0.2, 'ding', 0.5)]
    return ev


def couvertures(ep):
    from PIL import Image
    surf = skia.Surface(W, H); c = surf.getCanvas()
    exterieur_nuit(c, 1.0, 1.0)
    S.pill(c, 'PARTIE 2', 190)
    text(c, 'JOUR 8', 540, 520, 290, '#FFFFFF', LINE, 26)
    clock(c, 540, 820, 0.8, '03:12')
    text(c, 'QUI FRAPPE', 540, 1430, 130, '#FFFFFF', LINE, 18)
    text(c, 'À 3H12 ?', 540, 1590, 160, ST['key'], LINE, 20)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 100, 1080, 1540)).save(os.path.join(HERE, 'couverture_3x4.png'))
    s2 = skia.Surface(1920, 1080); c2 = s2.getCanvas()
    D.sky(c2, skia.Rect.MakeLTRB(0, 0, 1920, 1080), 'nuit')
    c2.save(); c2.translate(1280, 0); c2.scale(1080 / 1920, 1080 / 1920); c2.drawImage(img, 0, 0); c2.restore()
    c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
    shape(c2, rrect(120, 160, 330, 90, 45), ST['accent'], 5)
    text(c2, 'PARTIE 2', 285, 225, 62, '#FFFFFF')
    text(c2, 'JOUR 8', 120, 520, 260, '#FFFFFF', LINE, 22, align='left')
    text(c2, 'QUI FRAPPE', 120, 680, 110, '#FFFFFF', LINE, 16, align='left')
    text(c2, 'À 3H12 ?', 120, 830, 150, ST['key'], LINE, 18, align='left')
    s2.makeImageSnapshot().save(os.path.join(HERE, 'couverture_16x9.png'), skia.kPNG)


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < len(PLAN) else END - 0.5 for i in range(len(PLAN))]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        ep.apercu(ts)
    elif cmd == 'rendu':
        ep.rendu(events(ep))
    elif cmd == 'couvertures':
        couvertures(ep)
