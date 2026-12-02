"""SURVIE — Partie 1 : coincé dans un Carrefour.
python3 montage.py apercu        -> quelques images PNG de contrôle (apercu/)
python3 montage.py rendu         -> survie_p1_4k.mp4 + survie_p1_1080.mp4
python3 montage.py couvertures   -> couverture_9x16.png / 3x4 / 16x9
"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'cerveau'))
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST

FPS = 30
END = 34.6

# ------------------------------------------------------------------ voix / mots
def load_words():
    raw = json.load(open(os.path.join(HERE, 'words.json')))
    out = []
    for w, s, e in raw:
        if w in ('«', '»'):
            if out and w == '»':
                out[-1]['end_punct'] = True
            continue
        if w.startswith("'") and out:
            out[-1]['raw'] += w; out[-1]['e'] = e
            continue
        out.append(dict(raw=w, s=s, e=e))
    fix = {'ILS': 'IL', 'INVESTENT': 'RESTE', 'PAQUE': 'PACKS', 'VOIE': 'VOIX'}
    for w in out:
        r = w['raw']
        w['brk'] = r.rstrip()[-1:] in '.,?!' or w.get('end_punct', False)
        t = r.strip(' .,?!«»').upper()
        w['t'] = fix.get(t, t)
    return out


WORDS = load_words()
KEY_Y = {'ZOMBIE', 'CARREFOUR', 'VIGILE', 'MAMIE', 'CADDIE', 'FORTERESSE', 'PACKS', "D'EAU", 'BALAI', 'FROMAGE',
         "D'ÉLECTRICITÉ", 'CONGÉLATEURS', 'NUIT', 'PORTE', 'SERVICE', 'TOI', 'BLOQUENT', 'PERSONNE'}
KEY_R = {'HURLE', 'MORDU', 'FRAPPE', "L'APOCALYPSE"}

# énergie de la voix pour caler les coupes dans les silences
def energy():
    w = wave.open(os.path.join(HERE, 'voix16k.wav'))
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
    f = 320; n = len(a) // f
    return 20 * np.log10(np.sqrt((a[:n * f].reshape(n, f) ** 2).mean(1)) + 1)


EN = energy()


def snap(t, win=0.22):
    i0, i1 = int((t - win) / 0.02), int((t + win) / 0.02)
    i = i0 + int(np.argmin(EN[i0:i1]))
    return round(i * 0.02 + 0.01, 3)


def wt(word, after=0.0, nth=1):
    """temps de début du n-ième mot `word` après `after`"""
    k = 0
    for w in WORDS:
        if w['t'] == word and w['s'] >= after - 0.05:
            k += 1
            if k == nth:
                return w['s']
    raise KeyError(word)


# ------------------------------------------------------------------ outils de plan
def darkness(c, a, lights=()):
    """voile nocturne ; lights = [('cone', (x0,y0), (x1,y1), largeur) | ('spot', (x,y), r)]"""
    if a <= 0:
        return
    c.saveLayer()
    c.drawRect(skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), P('#060917', a=255 * a))
    for L in lights:
        p = skia.Paint(AntiAlias=True)
        p.setBlendMode(skia.BlendMode.kDstOut)
        if L[0] == 'cone':
            (x0, y0), (x1, y1), wd = L[1], L[2], L[3]
            ang = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(ang), math.cos(ang)
            path = poly([(x0 + nx * 12, y0 + ny * 12), (x0 - nx * 12, y0 - ny * 12),
                         (x1 - nx * wd, y1 - ny * wd), (x1 + nx * wd, y1 + ny * wd)])
            p.setShader(skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)],
                                                       [skia.Color4f(0, 0, 0, 0.55).toColor(), skia.Color4f(0, 0, 0, 0.95).toColor()]))
            c.drawPath(path, p)
            p2 = skia.Paint(AntiAlias=True); p2.setBlendMode(skia.BlendMode.kDstOut)
            p2.setShader(skia.GradientShader.MakeRadial((x1, y1), wd * 1.3,
                                                        [skia.ColorBLACK, skia.ColorTRANSPARENT]))
            c.drawCircle(x1, y1, wd * 1.3, p2)
        else:
            (x, y), r = L[1], L[2]
            p.setShader(skia.GradientShader.MakeRadial((x, y), r, [skia.ColorBLACK, skia.ColorTRANSPARENT]))
            c.drawCircle(x, y, r, p)
    c.restore()


def eyes_in_dark(c, info, t, scared=True):
    x, hcy, r = info['head']
    cy = hcy + r * 0.12
    if (t % 2.7) < 0.12:
        return
    for side in (-1, 1):
        ex = x + side * r * 0.32
        c.drawCircle(ex, cy, r * 0.13, P('#FFFFFF'))
        c.drawCircle(ex, cy, r * 0.055, P('#111111'))


def jour_card(c, lt, n, night=False):
    bg = '#141B38' if night else '#2C3446'
    c.drawRect(skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), P(bg))
    for i in range(-20, 30):  # rayures diagonales
        c.drawLine(i * 90, -300, i * 90 + 1600, H + 300, P('#FFFFFF', 'stroke', 28, a=10))
    x0, y0, x1, y1 = 150, 520, 930, 1420
    shadow = rrect(x0 + 22, y0 + 26, x1 - x0, y1 - y0, 40)
    c.drawPath(shadow, P('#000000', a=90))
    paper = '#D9D4C8' if night else '#FFF8EA'
    shape(c, rrect(x0, y0, x1 - x0, y1 - y0, 40), paper, 8)
    c.save(); c.clipPath(rrect(x0, y0, x1 - x0, y1 - y0, 40), doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 220), P(D.ST['accent']))
    c.restore()
    c.drawLine(x0, y0 + 220, x1, y0 + 220, P(LINE, 'stroke', 8))
    for k in range(5):
        shape(c, rrect(x0 + 110 + k * 135, y0 - 40, 26, 80, 13), '#8C8576', 5)
    text(c, 'JOUR', 540, y0 + 175, 150, '#FFFFFF', LINE, 14)
    s = back_out(clamp(lt / 0.22), 2.4)
    numc = D.ST['accent'] if night else LINE
    text(c, str(n), 540, y1 - 130, 640, numc, scale=s)
    # page précédente qui s'envole
    if lt < 0.3:
        u = ease(lt / 0.3)
        c.save(); c.translate(540, y0 + 220); c.rotate(-25 * u); c.scale(1, 1 - u)
        c.translate(0, -u * 300)
        shape(c, rrect(x0 - 540, 0, x1 - x0, y1 - y0 - 220, 30), paper, 8)
        text(c, str(n - 1 if n > 1 else 0), 0, y1 - y0 - 350, 640, LINE, alpha=255 * (1 - u))
        c.restore()


def store_inside(c, gt, light=1.0, zombies=True, bang=0.0):
    D.store_bg(c, light=light, t=gt, zombies=zombies)


# ------------------------------------------------------------------ plans
def s_exterieur(c, lt, gt):
    """JOUR 1 — le supermarché, les zombies arrivent"""
    c.save()
    z = 1 + 0.05 * lt
    c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1320), 'jour')
    c.drawCircle(820, 640, 90, P('#FFD9A0', a=200))
    # immeubles au loin
    rnd = random.Random(2)
    x = -100
    while x < W + 100:
        w = rnd.randint(90, 170); h = rnd.randint(150, 380)
        c.drawRect(skia.Rect.MakeXYWH(x, 760 - h + 200, w, h), P('#A65A3C', a=150))
        x += w + 10
    # bâtiment
    shape(c, rrect(40, 760, 1000, 560, 6), '#E9D9B6', 6)
    shape(c, rrect(20, 690, 1040, 120, 10), '#3D6FA8', 6)
    c.drawRect(skia.Rect.MakeLTRB(24, 790, 1056, 806), P(D.ST['accent']))
    text(c, 'SUPERMARCHÉ', 540, 785, 92, '#FFFFFF', LINE, 10)
    c.drawRect(skia.Rect.MakeLTRB(80, 880, 1000, 1320), P('#FFF1C1'))
    for xx in range(80, 1001, 115):
        c.drawLine(xx, 880, xx, 1320, P(D.ST['caddie'], 'stroke', 12))
    c.drawRect(skia.Rect.MakeLTRB(80, 880, 1000, 1320), P(LINE, 'stroke', 6))
    # parking
    c.drawRect(skia.Rect.MakeLTRB(-200, 1320, W + 200, H + 300), P('#6A6270'))
    for i in range(-6, 8):
        c.drawLine(540 + i * 120, 1320, 540 + i * 300, H + 100, P('#E9E4DA', 'stroke', 8, a=200))
    c.drawLine(-200, 1320, W + 200, 1320, P(LINE, 'stroke', 6))
    # caddie renversé
    c.save(); c.rotate(-70, 860, 1500)
    D.caddie(c, 800, 1460, 0.6, fill=False)
    c.restore()
    # zombies qui avancent vers nous
    zr = random.Random(11)
    for i, (zx, zy, zs) in enumerate([(150, 1450, 0.7), (420, 1420, 0.65), (700, 1440, 0.7), (950, 1470, 0.75),
                                      (260, 1680, 1.0), (820, 1720, 1.05), (540, 1900, 1.35)]):
        k = zs * (1 + 0.12 * lt)
        D.zombie(c, zx + (zx - 540) * 0.08 * lt, zy + 60 * lt * zs, k, gt + i, zr, bang=0.5, mouth=0.7)
    c.restore()
    # titre
    s = lerp(1.25, 1.0, ease_out(lt / 0.18))
    pill(c, 'PARTIE 1', 190)
    text(c, 'JOUR 1', 540, 545, 300, '#FFFFFF', LINE, 26, scale=s)


def pill(c, s, y):
    tw = D.measure(s, 54)
    shape(c, rrect(540 - tw / 2 - 30, y - 60, tw + 60, 80, 40), D.ST['accent'], 5)
    text(c, s, 540, y, 54, '#FFFFFF')


def s_toi_gros(c, lt, gt):
    c.save(); z = 1.25; c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
    store_inside(c, gt)
    c.restore()
    info = D.person(c, 540, 2420, 1550, 'toi', 'peur', 'bas', t=gt, look=math.sin(gt * 4) * 0.8)
    D.label(c, 'TOI', 540, info['top'] - 20, (gt - wt('TOI')) / 0.25, size=96)


def s_magasin_large(c, lt, gt):
    c.save(); z = lerp(1.18, 1.0, ease_out(lt / 1.2)); c.translate(540, 1300); c.scale(z, z); c.translate(-540, -1300)
    store_inside(c, gt)
    info = D.person(c, 540, 1720, 420, 'toi', 'peur', 'bas', t=gt, look=math.sin(gt * 3) * 1.0)
    D.label(c, 'TOI', 540, info['top'] - 10, 1.0, size=60)
    c.restore()


def s_portes(c, lt, gt):
    t_bloc = wt('BLOQUENT')
    sh = 0
    if gt > t_bloc:
        u = gt - t_bloc
        sh = math.sin(u * 60) * 14 * math.exp(-u * 6)
    c.save(); c.translate(sh, 0)
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 200), P(D.ST['wall']))
    D.floor(c, 1660, 540, 1100)
    op = 1 - ease((gt - (t_bloc - 0.95)) / 0.85)
    if gt > t_bloc:
        op = 0.06 * math.exp(-(gt - t_bloc) * 4) * abs(math.sin((gt - t_bloc) * 30))
    D.door_frame(c, 40, 360, 1040, 1660, gt, 'jour', True, op, zs=1.2)
    # gyrophare rouge
    on = gt > t_bloc and int((gt - t_bloc) * 6) % 2 == 0
    shape(c, rrect(470, 230, 140, 80, 30), D.ST['accent'] if on else '#7A2A20', 6)
    if on:
        c.drawCircle(540, 270, 220, P(D.ST['accent'], a=70))
        for k in range(8):  # étincelles sur le rail
            a = k * 0.8 + gt * 3
            c.drawLine(540, 360, 540 + math.cos(a) * 70, 360 + math.sin(a) * 50 + 30, P('#FFD23F', 'stroke', 6))
    c.restore()


def s_zombies_vitre(c, lt, gt):
    t_h = wt('HURLE')
    bangs = [6.95, 7.35, t_h]
    sh = sum(math.sin((gt - b) * 70) * 16 * math.exp(-(gt - b) * 9) for b in bangs if gt > b)
    c.drawRect(skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), P(D.ST['caddie']))
    c.save(); c.translate(sh, sh * 0.4)
    z = 1 + 0.04 * lt; c.translate(540, 960); c.scale(z, z); c.translate(-540, -960)
    D.door_frame(c, -80, 120, 1160, 1800, gt, 'jour', True, 0.0, crack=ease((gt - t_h) / 0.15), bang=1.0, zs=2.6,
                 mouth=1.0)
    c.restore()


def s_reste_toi(c, lt, gt):
    c.save(); z = 1 + 0.04 * lt; c.translate(540, 1500); c.scale(z, z); c.translate(-540, -1500)
    store_inside(c, gt)
    info = D.person(c, 540, 1730, 520, 'toi', 'peur', 'bas', t=gt, look=-0.6)
    c.restore()
    D.label(c, 'TOI', 540, (info['top'] - 15 - 1500) * z + 1500, (gt - wt('TOI', 9)) / 0.25, size=78)


def s_vigile(c, lt, gt):
    c.save(); c.translate(540, 900); c.scale(1.3, 1.3); c.translate(-540, -900)
    store_inside(c, gt)
    c.restore()
    u = back_out((gt - (wt('VIGILE') - 0.18)) / 0.3)
    dy = (1 - u) * 1100
    D.person(c, 540, 2250 + dy, 1300, 'vigile', 'peur', 'lampe', t=gt, prop='lampe', look=math.sin(gt * 5))
    if u > 0.5:
        c.drawPath(poly([(170, 1395 + dy), (-200, 1250 + dy), (-200, 1620 + dy)]), P('#FFF6B0', a=110))


def s_mamie(c, lt, gt):
    c.save(); c.translate(540, 1300); c.scale(1.08, 1.08); c.translate(-540, -1300)
    store_inside(c, gt)
    c.restore()
    t0 = wt('ET', 10.5) - 0.05
    u = ease_out((gt - t0) / 0.7)
    x = lerp(1500, 700, u)
    look = 0 if u > 0.95 else -1
    D.person(c, x, 1760, 620, 'mamie', 'decide', 'caddie', t=gt, look=look)
    D.caddie(c, x - 390, 1490, 1.05, t=gt * (1 - u + 0.02))


def s_forteresse(c, lt, gt):
    store_inside(c, gt)
    D.person(c, 540, 1560, 560, 'toi', 'fier', 'bas', t=gt)
    rows = 6
    for r in range(rows):
        tr = 0.1 + r * 0.22
        u = ease_out((lt - tr) / 0.18)
        if u <= 0:
            continue
        y = 1720 - (r + 1) * 92
        off = (1 - u) * -500
        n = 6 - (r % 2)
        x0 = 540 - n * 152 / 2
        for k in range(n):
            if r == rows - 1 and k in (0, n - 1):
                continue
            D.pack(c, x0 + k * 152, y + off)
    # le dernier pack posé par toi
    if lt > 1.6:
        D.label(c, 'FORTERESSE', 540, 900, (lt - 1.6) / 0.25, D.ST['key'], 70)


def s_garde(c, lt, gt):
    c.save(); z = 1 + 0.05 * lt; c.translate(540, 1200); c.scale(z, z); c.translate(-540, -1200)
    store_inside(c, gt)
    tb = wt('BALAI')
    arms = 'balai'
    D.person(c, 540, 1480, 700, 'vigile', 'decide', arms, t=gt, prop='balai', bob=False)
    for r in range(5):
        y = 1480 + r * 92
        n = 7
        x0 = 540 - n * 152 / 2
        for k in range(n):
            D.pack(c, x0 + k * 152 - (76 if r % 2 else 0), y)
    c.restore()
    if gt > tb:  # éclat « ding » sur le balai
        u = (gt - tb) / 0.3
        if u < 1:
            for k in range(8):
                a = k * math.pi / 4
                c.drawLine(760 + math.cos(a) * 40 * (1 + u), 520 + math.sin(a) * 40 * (1 + u),
                           760 + math.cos(a) * 80 * (1 + u), 520 + math.sin(a) * 80 * (1 + u), P('#FFFFFF', 'stroke', 8, a=255 * (1 - u)))


def s_fromage(c, lt, gt):
    rnd = random.Random(5)
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P(D.ST['wall']))
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, 560), P(D.ST['wall2']))
    D.floor(c, 1450)
    for (x0, w) in ((-30, 360), (750, 360)):
        shape(c, rrect(x0, 640, w, 820, 6), D.ST['wall2'])
        for i in range(4):
            y = 640 + 60 + i * 200
            for k in range(3):
                D.cheese(c, x0 + 70 + k * 110, y + 110, 48, (i + k) % 2)
            c.drawLine(x0, y + 140, x0 + w, y + 140, P(LINE, 'stroke', 5))
    shape(c, rrect(290, 600, 500, 120, 14), '#F2C14E', 6)
    text(c, 'FROMAGES', 540, 690, 90, LINE)
    tc = wt('CONTRÔLE')
    raised = gt > tc - 0.1
    info = D.person(c, 540, 1760, 700, 'mamie', 'decide', 'brandit' if raised else 'hanches', t=gt,
                    prop='baguette' if raised else None)
    # pile de meules au pied
    for (x, y) in ((250, 1720), (330, 1640), (830, 1720), (750, 1650), (190, 1800), (890, 1800)):
        D.cheese(c, x, y, 70, 0)
    # couronne
    if gt > tc + 0.25:
        u = back_out((gt - tc - 0.25) / 0.25)
        x, hcy, r = info['head']
        cy = hcy - r * 1.35
        c.save(); c.translate(x, cy); c.scale(u, u)
        shape(c, poly([(-70, 40), (-80, -40), (-40, 0), (0, -60), (40, 0), (80, -40), (70, 40)]), '#FFD23F', 5)
        c.restore()


def s_personne(c, lt, gt):
    c.save(); c.translate(540, 1300); c.scale(1.12, 1.12); c.translate(-540, -1300)
    store_inside(c, gt)
    c.restore()
    nod = abs(math.sin(gt * 10)) * 18
    for (x, kind, h) in ((330, 'toi', 640), (730, 'vigile', 680)):
        info = D.person(c, x, 1800 + nod * 0.3, h, kind, 'gene', 'bas', t=gt, look=1.0)
        hx, hcy, r = info['head']
        # goutte de sueur
        sy = hcy - r * 0.3 + (lt * 120) % 60
        shape(c, poly([(hx - r * 0.9, sy - 30), (hx - r * 0.9 - 16, sy + 6), (hx - r * 0.9 + 16, sy + 6)]), '#9CD3F0', 3)
        c.drawCircle(hx - r * 0.9, sy + 6, 16, P('#9CD3F0'))
    # la mamie surveille depuis le bord
    info = D.person(c, 1110, 1760, 680, 'mamie', 'decide', 'hanches', t=gt, look=-1)


def s_noir(c, lt, gt):
    te = wt("D'ÉLECTRICITÉ")
    toff = te + 0.15
    light = 1.0
    if gt > te - 0.25:
        light = 1.0 if int(gt * 22) % 3 else 0.0
    if gt > toff:
        light = 0.0
    store_inside(c, gt, light=light)
    a = clamp(1 - light) * 0.86 if gt > te - 0.25 else 0
    if gt > toff:
        a = 0.86
    infos = [D.person(c, 270, 1720, 520, 'vigile', 'peur', 'lampe', t=gt, prop='lampe'),
             D.person(c, 560, 1740, 500, 'toi', 'peur', 'peur', t=gt),
             D.person(c, 850, 1720, 470, 'mamie', 'decide', 'hanches', t=gt)]
    lamp = gt > toff + 0.35
    lights = [('cone', (110, 1440), (520, 900), 170)] if lamp else []
    darkness(c, a, lights)
    if a > 0.5:
        for i in infos:
            eyes_in_dark(c, i, gt + infos.index(i))


def s_congel(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P(D.ST['wall']))
    D.floor(c, 1500)
    shape(c, rrect(260, 640, 560, 110, 14), '#8FC3E6', 6)
    text(c, 'SURGELÉS', 540, 728, 84, '#FFFFFF', LINE, 10)
    # congélateur coffre
    shape(c, rrect(80, 1050, 920, 560, 26), '#F4F6F8', 7)
    shape(c, rrect(120, 980, 840, 110, 20), '#BFE3F2', 6)
    for k in range(6):
        x = 170 + k * 130
        shape(c, rrect(x, 1000, 100, 70, 10), ['#FF8FB1', '#F2C14E', '#8FC3E6'][k % 3], 4)
    # glace qui coule
    for k in range(7):
        x = 150 + k * 120
        L = 60 + (k * 37 % 50) + lt * 140
        c.drawLine(x, 1090, x, 1090 + L, P('#BFE3F2', 'stroke', 16))
        c.drawLine(x, 1090, x, 1090 + L, P(LINE, 'stroke', 2))
        dy = (lt * 600 + k * 90) % 420
        c.drawCircle(x, 1100 + L + dy, 12, P('#9CD3F0'))
    # flaque
    pr = 200 + lt * 260
    shape(c, oval(540, 1720, pr * 1.6, pr * 0.22), '#9CD3F0', 4)
    darkness(c, 0.75, [('cone', (980, 2000), (540, 1250), 330)])


def s_nuit(c, lt, gt):
    c.save(); z = 1 + 0.04 * lt; c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    D.sky(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1320), 'nuit')
    rnd = random.Random(4)
    for k in range(60):
        c.drawCircle(rnd.uniform(0, W), rnd.uniform(0, 700), rnd.uniform(2, 4), P('#FFFFFF', a=rnd.randint(120, 255)))
    c.drawCircle(780, 420, 190, P('#FFF3C4', a=40))
    shape(c, oval(780, 420, 120, 120), '#FFF3C4', 5)
    shape(c, rrect(40, 760, 1000, 560, 6), '#4B4766', 6)
    shape(c, rrect(20, 690, 1040, 120, 10), '#26304F', 6)
    text(c, 'SUPERMARCHÉ', 540, 785, 92, '#5A6280', LINE, 10)
    c.drawRect(skia.Rect.MakeLTRB(80, 880, 1000, 1320), P('#1A1E33'))
    c.drawCircle(560, 1160, 40, P('#FFF6B0', a=170))  # lampe torche dedans
    c.drawRect(skia.Rect.MakeLTRB(-200, 1320, W + 200, H + 300), P('#2A2838'))
    zr = random.Random(3)
    for i, (zx, zy, zs) in enumerate([(160, 1500, 0.8), (930, 1560, 0.9), (420, 1800, 1.2)]):
        D.zombie(c, zx + math.sin(gt + i) * 20, zy, zs, gt + i, zr, bang=0.2, walk=True)
    darkness(c, 0.45)
    c.restore()


KNOCKS = None


def s_porte_service(c, lt, gt):
    tf = wt('FRAPPE')
    knocks = [tf - 0.02, tf + 0.26, tf + 0.54]
    sh = sum(math.sin((gt - k) * 80) * 9 * math.exp(-(gt - k) * 12) for k in knocks if gt > k)
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#4A4560'))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1420, W + 200, H + 300), P('#2E2A3A'))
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
                text(c, 'TOC', 540 + (-260 if i % 2 == 0 else 260), 560 + i * 110, 120, '#FFFFFF', LINE, 14,
                     rot=(-12 if i % 2 == 0 else 12), scale=back_out(u * 3), alpha=255 * clamp(2 - 2 * u))
    D.person(c, 150, 2300, 1000, 'vigile', back=True, t=gt)
    D.person(c, 930, 2280, 900, 'mamie', back=True, t=gt)
    D.person(c, 540, 2330, 980, 'toi', back=True, t=gt)
    darkness(c, 0.72, [('cone', (250, 1700), (540, 950), 260)])


def s_sous_porte(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#6C7A89'))
    for y in (300, 900):
        c.drawLine(-100, y, W + 100, y, P('#5A6675', 'stroke', 10))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1630, W + 200, 1690), P('#FFE9A6'))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1690, W + 200, H + 300), P('#2E2A3A'))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1630, W + 200, 1690), P(LINE, 'stroke', 6))
    # ombre de deux pieds qui bougent
    c.drawPath(oval(540, 1720, 620, 70), P('#FFE9A6', a=90))
    darkness(c, 0.6, [('spot', (540, 1670), 650)])
    c.drawRect(skia.Rect.MakeLTRB(-200, 1634, W + 200, 1686), P('#FFE9A6'))
    for k, base in enumerate((330, 640)):
        x = base + math.sin(gt * 3 + k * 2) * 30
        c.drawRect(skia.Rect.MakeXYWH(x, 1634, 130, 52), P('#120E18'))


def s_voix(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#4A4560'))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1700, W + 200, H + 300), P('#2E2A3A'))
    shape(c, rrect(250, 760, 580, 940, 8), '#6C7A89', 8)
    shape(c, rrect(300, 880, 480, 120, 10), '#E9E4DA', 5)
    text(c, 'RÉSERVÉ AU', 540, 932, 50, LINE)
    text(c, 'PERSONNEL', 540, 985, 50, LINE)
    shape(c, rrect(290, 1270, 500, 50, 20), '#B0B8C2', 5)
    c.drawRect(skia.Rect.MakeLTRB(250, 1690, 830, 1708), P('#FFE9A6'))
    tm = wt('MORDU')
    if gt > tm + 0.05:  # doigts verts sous la porte
        u = ease_out((gt - tm - 0.05) / 0.5)
        for k in range(4):
            x = 470 + k * 46
            shape(c, rrect(x, 1700, 36, 30 + 60 * u, 18), D.ST['zombie'], 4)
    darkness(c, 0.6, [('spot', (540, 1300), 700)])
    tv = wt('OUVREZ')
    bubble_p = (gt - (tv - 0.15)) / 0.2
    if bubble_p > 0:
        D.bubble(c, 80, 190, 920, 470, (560, 760), bubble_p)
        if gt > tv:
            text(c, 'OUVREZ…', 540, 340, 120, LINE, scale=back_out((gt - tv) / 0.15))
        line2 = ['JE', 'SUIS', 'PAS', 'MORDU.']
        f = 100
        total = sum(D.measure(w, f) for w in line2) + 3 * 24
        x = 540 - total / 2
        for wd in line2:
            ts = wt(wd.strip('.'), tv)
            ww = D.measure(wd, f)
            if gt > ts:
                text(c, wd, x + ww / 2, 520, f, D.ST['accent'] if wd.startswith('MORDU') else LINE,
                     scale=back_out((gt - ts) / 0.15))
            x += ww + 24


def s_choix(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#2E2A3A'))
    shape(c, rrect(200, 300, 680, 1500, 8), '#4E5866', 8)
    c.drawRect(skia.Rect.MakeLTRB(200, 1790, 880, 1806), P('#FFE9A6'))
    for k in range(4):
        shape(c, rrect(420 + k * 46, 1800, 36, 80, 18), D.ST['zombie'], 4)
    darkness(c, 0.35)
    tu = wt('TU', 30)
    if gt > tu - 0.05:
        text(c, 'TU OUVRES…', 540, 470, 170, '#FFFFFF', LINE, 18, scale=back_out((gt - tu + 0.05) / 0.2))
    t_o = wt('OUVRES', 30)
    t_p = wt('OU', 31)
    pulse = lambda ph: 1 + 0.03 * math.sin(gt * 6 + ph)
    if gt > t_o:
        s = back_out((gt - t_o) / 0.22) * pulse(0)
        c.save(); c.translate(540, 870); c.scale(s, s)
        shape(c, rrect(-400, -140, 800, 260, 60), '#3FB950', 10)
        text(c, 'OUVRIR ?', 0, 60, 150, '#FFFFFF', LINE, 14)
        c.restore()
    if gt > t_p:
        s = back_out((gt - t_p) / 0.22) * pulse(2)
        c.save(); c.translate(540, 1200); c.scale(s, s)
        shape(c, rrect(-400, -140, 800, 260, 60), D.ST['accent'], 10)
        text(c, 'NE PAS OUVRIR ?', 0, 55, 120, '#FFFFFF', LINE, 14)
        c.restore()
    tc = WORDS[-1]['e'] + 0.2
    if gt > tc:
        u = back_out((gt - tc) / 0.25)
        text(c, 'RÉPONDS EN COMMENTAIRE', 540, 1440, 70, D.ST['key'], LINE, 10, scale=u)
        text(c, 'LA PARTIE 2 DÉPEND DE VOUS', 540, 1530, 52, '#FFFFFF', LINE, 8, scale=u)


# cuts approximatifs -> recalés dans les silences
PLAN = [
    (0.0, s_exterieur, 'left'),
    (2.55, s_toi_gros, 'left'),
    (3.3, s_magasin_large, 'up'),
    (5.05, s_portes, 'left'),
    (6.72, s_zombies_vitre, 'right'),
    (8.25, s_reste_toi, 'left'),
    (10.05, s_vigile, 'left'),
    (10.95, s_mamie, 'left'),
    (12.5, lambda c, lt, gt: jour_card(c, lt, 3), 'up'),
    (13.35, s_forteresse, 'up'),
    (15.55, s_garde, 'left'),
    (17.4, s_fromage, 'left'),
    (19.55, s_personne, 'right'),
    (20.9, lambda c, lt, gt: jour_card(c, lt, 7, True), 'up'),
    (21.88, s_noir, 'up'),
    (23.2, s_congel, 'left'),
    (24.55, s_nuit, 'left'),
    (25.5, s_porte_service, 'up'),
    (27.62, s_sous_porte, 'up'),
    (28.65, s_voix, 'up'),
    (30.6, s_choix, 'left'),
]
CUTS = [0.0] + [snap(t) for t, _, _ in PLAN[1:]] + [END + 5]
TR = 0.2
NO_CAP = [(0, CUTS[1] - 0.6), (CUTS[8] - 0.1, CUTS[9]), (CUTS[13] - 0.1, CUTS[14]), (CUTS[19] - 0.1, END + 1)]


def shot_index(t):
    for i in range(len(PLAN)):
        if CUTS[i] <= t < CUTS[i + 1]:
            return i
    return len(PLAN) - 1


def draw_shot(c, i, t, dx, dy):
    c.save(); c.translate(dx, dy)
    c.clipRect(skia.Rect.MakeLTRB(0, 0, W, H))
    PLAN[i][1](c, t - CUTS[i], t)
    c.restore()


def chunks():
    out, cur = [], []
    for w in WORDS:
        cur.append(w)
        txt = ' '.join(x['t'] for x in cur)
        if w['brk'] or len(cur) >= 3 or len(txt) > 13:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    res = []
    for k, ch in enumerate(out):
        s = ch[0]['s'] - 0.04
        e = ch[-1]['e'] + 0.3
        if k + 1 < len(out):
            e = min(e, out[k + 1][0]['s'] - 0.04)
        res.append((s, e, ch))
    return res


CHUNKS = chunks()


def captions(c, t):
    for a, b in NO_CAP:
        if a <= t < b:
            return
    for s, e, ch in CHUNKS:
        if s <= t < e:
            f = 100
            words = [w['t'] for w in ch]
            ws = [D.measure(x, f) for x in words]
            total = sum(ws) + 28 * (len(ws) - 1)
            sc = min(1.0, 940 / total)
            pop = lerp(0.82, 1.0, back_out((t - s) / 0.12))
            c.save(); c.translate(540, 1450); c.scale(sc * pop, sc * pop)
            x = -total / 2
            for wd, ww, w in zip(words, ws, ch):
                colr = D.ST['key'] if wd in KEY_Y else ('#FF5A3C' if wd in KEY_R else '#FFFFFF')
                spoken = t >= w['s'] - 0.03
                text(c, wd, x, 0, f, colr if spoken else colr, LINE, 20, align='left', alpha=255 if spoken else 150)
                x += ww + 28
            c.restore()
            return


def frame(c, t):
    i = shot_index(t)
    # transition : la caméra glisse, le plan suivant est déjà là (centrée sur la coupe)
    nxt = i + 1 if i + 1 < len(PLAN) and t > CUTS[i + 1] - TR / 2 else None
    prv = i - 1 if i > 0 and t < CUTS[i] + TR / 2 else None
    if nxt is not None or prv is not None:
        a, b = (i, nxt) if nxt is not None else (prv, i)
        cut = CUTS[b]
        p = ease((t - (cut - TR / 2)) / TR)
        d = PLAN[b][2]
        vx, vy = {'left': (-W, 0), 'right': (W, 0), 'up': (0, -H), 'down': (0, H)}[d]
        draw_shot(c, a, t, vx * p, vy * p)
        draw_shot(c, b, t, -vx * (1 - p), -vy * (1 - p))
    else:
        draw_shot(c, i, t, 0, 0)
    captions(c, t)


def render_frame(t, scale=1):
    surf = skia.Surface(int(W * scale), int(H * scale))
    c = surf.getCanvas()
    c.scale(scale, scale)
    c.clear(skia.ColorBLACK)
    frame(c, t)
    return surf


def _raw(args):
    t, scale = args
    return render_frame(t, scale).makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()


# ------------------------------------------------------------------ audio
def audio():
    import sfx
    S = sfx.SR

    def knock():
        t = sfx._t(0.18)
        return (np.sin(2 * np.pi * 95 * t) * np.exp(-t * 28) + sfx._lp(sfx.rng.standard_normal(len(t)), 400) * np.exp(-t * 40) * 3) * 0.9

    def growl(d=0.9):
        t = sfx._t(d)
        f = 70 + 25 * np.sin(2 * np.pi * 5 * t)
        saw = ((np.cumsum(f) / S) % 1) * 2 - 1
        n = sfx._bp(sfx.rng.standard_normal(len(t)), 200, 1500)
        return (saw * 0.5 + n * 1.5) * sfx._env(len(t), 0.05, 0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * 0.7

    def thud():
        t = sfx._t(0.25)
        return (np.sin(2 * np.pi * 60 * t) * np.exp(-t * 18) + sfx.click(0.25)[:len(t)] * 0.3)

    def squeak():
        t = sfx._t(0.3)
        f = 1900 + 500 * np.sin(2 * np.pi * 14 * t)
        return np.sin(2 * np.pi * np.cumsum(f) / S) * sfx._env(len(t), 0.01, 0.1) * 0.25

    def alarm():
        out = []
        for f in (950, 700, 950, 700):
            out.append(np.sin(2 * np.pi * f * sfx._t(0.16)) * 0.3)
        return np.concatenate(out)

    def drip():
        return sfx.pop(2200, 900, 0.07) * 0.5

    def buzz(d=0.4):
        t = sfx._t(d)
        return np.sign(np.sin(2 * np.pi * 100 * t)) * 0.12 * (np.random.default_rng(1).random(len(t)) > 0.3)

    def crack():
        return sfx._bp(sfx.rng.standard_normal(int(0.3 * S)), 2000, 9000) * np.exp(-sfx._t(0.3) * 14) * 3

    ev = []
    for k in range(1, len(PLAN)):
        ev.append((CUTS[k] - 0.12, 'whoosh', 0.35))
    ev += [(0.0, 'impact', 1.0), (0.05, growl(1.4), 0.5),
           (wt('TOI') , 'pop', 0.6),
           (wt('BLOQUENT') - 0.9, sfx.whoosh(0.8, 120, 700), 0.6), (wt('BLOQUENT'), thud(), 1.0), (wt('BLOQUENT') + 0.05, alarm(), 0.5),
           (6.95, thud(), 0.9), (7.35, thud(), 0.9), (wt('HURLE'), growl(1.0), 0.9), (wt('HURLE'), crack(), 0.6),
           (wt('TOI', 9), 'pop', 0.6), (wt('VIGILE') - 0.1, 'pop', 0.5), (wt('ET', 10.5), squeak(), 0.6),
           (CUTS[8], 'flip', 0.8), (CUTS[8] + 0.05, 'impact', 0.7)]
    for r in range(6):
        ev.append((CUTS[9] + 0.1 + r * 0.22 + 0.15, thud(), 0.6))
    ev += [(wt('BALAI'), 'ting', 0.6), (wt('CONTRÔLE'), 'ding', 0.4), (wt('CONTRÔLE') + 0.25, 'sparkle', 0.4),
           (wt('PERSONNE') + 0.2, sfx.pop(300, 120, 0.15), 0.6),
           (CUTS[13], 'flip', 0.8), (CUTS[13] + 0.05, 'impact', 1.0),
           (wt("D'ÉLECTRICITÉ") - 0.25, buzz(0.4), 0.7), (wt("D'ÉLECTRICITÉ") + 0.15, 'powerdown', 0.9),
           (wt("D'ÉLECTRICITÉ") + 0.5, sfx.click(), 0.8)]
    for k in range(6):
        ev.append((CUTS[15] + 0.2 + k * 0.22, drip(), 0.6))
    ev += [(CUTS[16] + 0.1, 'heartbeat', 0.7), (CUTS[17] + 0.2, 'heartbeat', 0.6)]
    tf = wt('FRAPPE')
    for k in (tf - 0.02, tf + 0.26, tf + 0.54):
        ev.append((k, knock(), 1.0))
    ev += [(wt('OUVREZ') - 0.15, 'pop', 0.4), (wt('MORDU') + 0.05, 'rise', 0.5), (wt('MORDU') + 0.05, growl(0.7), 0.35),
           (wt('OUVRES', 30), 'pop', 0.7), (wt('OU', 31), 'pop', 0.7), (WORDS[-1]['e'] + 0.2, 'ding', 0.5)]
    base = os.path.join(HERE, 'voix_long.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(HERE, 'voix.wav'), '-af', f'apad=whole_dur={END}',
                    '-t', str(END), '-ar', '48000', '-ac', '1', base], check=True)
    sfx.mix(base, ev, os.path.join(HERE, 'mix.wav'), level=0.38)


def rendu():
    from multiprocessing import Pool
    audio()
    n = int(END * FPS)
    out4 = os.path.join(HERE, 'survie_p1_4k.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '2160x3840',
                            '-r', str(FPS), '-i', '-', '-i', os.path.join(HERE, 'mix.wav'),
                            '-c:v', 'libx264', '-profile:v', 'high', '-level', '5.1', '-crf', '15', '-preset', 'medium',
                            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', str(END),
                            '-movflags', '+faststart', out4], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, b in enumerate(pool.imap(_raw, [(k / FPS, 2) for k in range(n)], chunksize=4)):
            enc.stdin.write(b)
            if k % 60 == 0:
                print(f'{k}/{n}', flush=True)
    enc.stdin.close(); enc.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out4, '-vf', 'scale=1080:1920:flags=lanczos',
                    '-c:v', 'libx264', '-profile:v', 'high', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                    '-c:a', 'copy', '-movflags', '+faststart', os.path.join(HERE, 'survie_p1_1080.mp4')], check=True)


def apercu(times):
    os.makedirs(os.path.join(HERE, 'apercu'), exist_ok=True)
    for t in times:
        render_frame(t).makeImageSnapshot().save(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png'), skia.kPNG)


def couvertures():
    surf = skia.Surface(W, H); c = surf.getCanvas()
    s_exterieur(c, 1.2, 1.2)
    text(c, 'COINCÉ DANS UN', 540, 1430, 110, '#FFFFFF', LINE, 18)
    text(c, 'CARREFOUR', 540, 1580, 160, D.ST['key'], LINE, 20)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
    from PIL import Image
    im = Image.open(os.path.join(HERE, 'couverture_9x16.png'))
    im.crop((0, 100, 1080, 1540)).save(os.path.join(HERE, 'couverture_3x4.png'))
    s2 = skia.Surface(1920, 1080); c2 = s2.getCanvas()
    D.sky(c2, skia.Rect.MakeLTRB(0, 0, 1920, 1080), 'jour')
    c2.save(); c2.translate(1280, 0); c2.scale(1080 / 1920, 1080 / 1920); c2.drawImage(img, 0, 0); c2.restore()
    c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
    shape(c2, rrect(120, 160, 330, 90, 45), D.ST['accent'], 5)
    text(c2, 'PARTIE 1', 285, 225, 62, '#FFFFFF')
    text(c2, 'JOUR 1', 120, 520, 260, '#FFFFFF', LINE, 22, align='left')
    text(c2, 'COINCÉ DANS UN', 120, 680, 110, '#FFFFFF', LINE, 16, align='left')
    text(c2, 'CARREFOUR', 120, 830, 150, D.ST['key'], LINE, 18, align='left')
    s2.makeImageSnapshot().save(os.path.join(HERE, 'couverture_16x9.png'), skia.kPNG)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        ts = [float(x) for x in sys.argv[2:]] or [(CUTS[i] + CUTS[i + 1]) / 2 if i + 1 < len(PLAN) else 33.5 for i in range(len(PLAN))]
        print('coupes:', CUTS[:-1])
        apercu(ts)
    elif cmd == 'rendu':
        rendu()
    elif cmd == 'couvertures':
        couvertures()
