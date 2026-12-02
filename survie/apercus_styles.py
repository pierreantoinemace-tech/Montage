"""Aperçus des 3 styles proposés pour la série SURVIE (compte 2).
Même plan pour chaque style : image 0 de la Partie 1 (JOUR 1, supermarché).
python3 survie/apercus_styles.py  ->  survie/apercus/style_*.png
"""
import math, os, random
import skia

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {k: skia.Typeface.MakeFromFile(os.path.join(HERE, 'fonts', f))
         for k, f in [('anton', 'Anton.ttf'), ('bangers', 'Bangers.ttf'), ('marker', 'Marker.ttf')]}


def col(h, a=255):
    h = h.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


STYLES = {
    # A : BD illustrée chaude, têtes rondes blanches (le look « Big Dave » qui cartonne aux US)
    'A': dict(name='bd', line='#2B2118', lw=5, wall='#E9D9B6', wall2='#D9C49C', floor='#CDBF9F',
              floor_line='#B3A482', outside_top='#F29E4C', outside_bot='#B9472E', zombie='#7C9A5B',
              zombie_dark='#4F6B39', glass='#9CC3D6', skin='#F6F2EA', shade=True,
              toi='#3D6FA8', vigile='#2C3446', mamie='#B48AC4', skirt='#6E5A7E', caddie='#9AA3AD',
              font='anton', title='#FFFFFF', title_stroke='#2B2118', accent='#E8452C', key='#FFD23F',
              products=['#C9553F', '#E0A243', '#5E8C61', '#4C7BAA', '#D9CBA0', '#9C5D8F']),
    # B : bonshommes bâtons, papier + feutre noir, rouge et vert seulement
    'B': dict(name='baton', line='#151515', lw=8, wall='#F5F1E8', wall2='#F5F1E8', floor='#F5F1E8',
              floor_line='#CFC8BA', outside_top='#D9D4C8', outside_bot='#BDB6A8', zombie='#79C24F',
              zombie_dark='#151515', glass=None, skin='#F5F1E8', shade=False,
              toi='#F5F1E8', vigile='#F5F1E8', mamie='#F5F1E8', skirt='#F5F1E8', caddie='#F5F1E8',
              font='marker', title='#151515', title_stroke=None, accent='#E23B2E', key='#E23B2E',
              products=['#F5F1E8']),
    # C : cartoon pop plat, couleurs saturées, gros contours, grands yeux
    'C': dict(name='pop', line='#16131F', lw=9, wall='#33C3B5', wall2='#27A89C', floor='#FFE7B0',
              floor_line='#F2C46E', outside_top='#5B2A86', outside_bot='#E84A5F', zombie='#93D94E',
              zombie_dark='#5E9E2A', glass='#BDEBFF', skin='#FFC9A0', shade=False,
              toi='#FF5A36', vigile='#28306B', mamie='#C77DFF', skirt='#7B3FBF', caddie='#D0D6E0',
              font='bangers', title='#FFE14D', title_stroke='#16131F', accent='#FF3B5C', key='#FFE14D',
              products=['#FF5A36', '#FFE14D', '#4D7CFE', '#FF8FB1', '#7ED957', '#FFFFFF']),
}


# ---------------------------------------------------------------- primitives
def P(color, style='fill', w=0, aa=True, cap=skia.Paint.kRound_Cap):
    p = skia.Paint(AntiAlias=aa, Color=col(color) if isinstance(color, str) else color)
    if style == 'stroke':
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def shape(c, path, fill, st, lw=None):
    if fill:
        c.drawPath(path, P(fill))
    if st['line'] and (lw or st['lw']):
        c.drawPath(path, P(st['line'], 'stroke', lw or st['lw']))


def rrect(x, y, w, h, r):
    p = skia.Path()
    p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r))
    return p


def oval(cx, cy, rx, ry):
    p = skia.Path()
    p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    return p


def poly(pts, close=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def limb(c, x0, y0, x1, y1, w, fill, st):
    """membre = capsule épaisse (contour puis remplissage)"""
    if st['name'] == 'baton':
        c.drawLine(x0, y0, x1, y1, P(st['line'], 'stroke', st['lw']))
        return
    c.drawLine(x0, y0, x1, y1, P(st['line'], 'stroke', w + 2 * st['lw']))
    c.drawLine(x0, y0, x1, y1, P(fill, 'stroke', w))


def text(c, s, x, y, size, st, color, stroke=None, sw=0, font=None, align='center', rot=0):
    f = skia.Font(FONTS[font or st['font']], size)
    w = f.measureText(s)
    ox = {'center': -w / 2, 'left': 0, 'right': -w}[align]
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    blob = skia.TextBlob.MakeFromString(s, f)
    if stroke:
        c.drawTextBlob(blob, ox, 0, P(stroke, 'stroke', sw))
    c.drawTextBlob(blob, ox, 0, P(color))
    c.restore()
    return w


# ---------------------------------------------------------------- décor
def background(c, st, rnd):
    c.clear(col(st['wall']))
    # bandeau haut du mur (teinte plus foncée)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 560), P(st['wall2']))
    # néons au plafond
    for x in (120, 440, 760):
        shape(c, rrect(x, 548, 200, 18, 9), '#FFFDF2', st, 4)
    floor_y = 1290
    # sol avec carrelage en perspective
    c.drawRect(skia.Rect.MakeLTRB(0, floor_y, W, H), P(st['floor']))
    vx, vy = 540, 760
    for i in range(-8, 9):
        xb = 540 + i * 170
        t = (floor_y - vy) / (H - vy)
        xt = vx + (xb - vx) * t
        c.drawLine(xt, floor_y, xb, H, P(st['floor_line'], 'stroke', 4))
    y = floor_y
    k = 26
    while y < H:
        c.drawLine(0, y, W, y, P(st['floor_line'], 'stroke', 4))
        k *= 1.35
        y += k
    c.drawLine(0, floor_y, W, floor_y, P(st['line'], 'stroke', st['lw']))
    # rayons gauche / droite
    for x0 in (-20, 830):
        shelf(c, x0, 600, 270, 690, st, rnd)
    # portes automatiques
    doors(c, st, rnd)


def shelf(c, x, y, w, h, st, rnd):
    shape(c, rrect(x, y, w, h, 6), st['wall2'] if st['name'] != 'baton' else None, st)
    n = 4
    for i in range(n):
        sy = y + 30 + i * (h - 40) / n
        sh = (h - 40) / n
        px = x + 18
        while px < x + w - 40:
            pw = rnd.choice([34, 42, 50, 58])
            ph = rnd.choice([0.55, 0.7, 0.8]) * sh
            colr = rnd.choice(st['products'])
            if st['name'] == 'baton':
                if rnd.random() < 0.6:
                    c.drawRect(skia.Rect.MakeXYWH(px, sy + sh - 18 - ph, pw - 6, ph),
                               P(st['line'], 'stroke', 4))
            else:
                shape(c, rrect(px, sy + sh - 18 - ph, pw - 6, ph, 5), colr, st, max(2, st['lw'] - 3))
            px += pw
        c.drawLine(x, sy + sh - 16, x + w, sy + sh - 16, P(st['line'], 'stroke', st['lw']))


def zombie(c, cx, base, s, st, rnd, arms=True):
    fill, dark = st['zombie'], st['zombie_dark']
    lw = st['lw']
    # bras levés, mains contre la vitre
    if arms:
        for side in (-1, 1):
            hx = cx + side * 70 * s
            hy = base - 230 * s + rnd.uniform(-20, 20) * s
            limb(c, cx + side * 38 * s, base - 120 * s, hx, hy, 24 * s, fill, st)
            shape(c, oval(hx, hy, 20 * s, 24 * s), fill, st, lw * 0.8)
            for f in range(4):  # doigts écartés
                a = math.radians(-60 + f * 40 - 90 * 0)
                c.drawLine(hx, hy, hx + math.cos(a + (0 if side > 0 else math.pi / 3)) * 0,
                           hy, P(st['line'], 'stroke', 1))
    # buste
    body = skia.Path()
    body.moveTo(cx - 62 * s, base + 40 * s)
    body.cubicTo(cx - 64 * s, base - 120 * s, cx - 40 * s, base - 140 * s, cx, base - 140 * s)
    body.cubicTo(cx + 40 * s, base - 140 * s, cx + 64 * s, base - 120 * s, cx + 62 * s, base + 40 * s)
    body.close()
    shape(c, body, dark if st['name'] != 'baton' else fill, st)
    # tête (penchée)
    hy = base - 175 * s
    hx = cx + rnd.uniform(-10, 10) * s
    shape(c, oval(hx, hy, 42 * s, 48 * s), fill, st)
    # yeux vides + bouche
    ey = hy - 6 * s
    for side in (-1, 1):
        if st['name'] == 'pop':
            c.drawCircle(hx + side * 16 * s, ey, 11 * s, P('#FFFFFF'))
            c.drawCircle(hx + side * 16 * s, ey, 4 * s, P('#E8452C'))
        else:
            c.drawCircle(hx + side * 15 * s, ey, 7 * s, P('#F4F0C8' if st['name'] == 'bd' else st['line']))
    shape(c, oval(hx, hy + 22 * s, 13 * s, 9 * s), '#2A1A1A', st, 2)


def doors(c, st, rnd):
    x0, y0, x1, y1 = 290, 600, 790, 1290
    # extérieur
    sky = skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, y0), (0, y1)], [col(st['outside_top']), col(st['outside_bot'])]))
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), sky)
    if st['name'] == 'baton':  # hachures pour la nuit
        for i in range(-40, 40):
            c.drawLine(x0 + i * 26, y0, x0 + i * 26 + 400, y1, P('#A9A295', 'stroke', 3))
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    zr = random.Random(7)
    for i, (zx, zs) in enumerate([(340, 0.95), (470, 1.1), (610, 1.0), (735, 0.92)]):
        zombie(c, zx, y1 - 60, zs * 1.35, st, zr)
    c.restore()
    # vitres
    if st['glass']:
        c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P(col(st['glass'], 70)))
        for k in range(2):
            c.drawPath(poly([(x0 + 60 + k * 250, y1), (x0 + 130 + k * 250, y1), (x0 + 330 + k * 250, y0),
                             (x0 + 260 + k * 250, y0)]), P(col('#FFFFFF', 45)))
    # cadres
    for xx in (x0, 540, x1):
        c.drawRect(skia.Rect.MakeLTRB(xx - 12, y0, xx + 12, y1), P(st['caddie'] if st['name'] != 'baton' else '#F5F1E8'))
        c.drawRect(skia.Rect.MakeLTRB(xx - 12, y0, xx + 12, y1), P(st['line'], 'stroke', st['lw']))
    c.drawRect(skia.Rect.MakeLTRB(x0 - 12, y0 - 24, x1 + 12, y0), P(st['caddie'] if st['name'] != 'baton' else '#F5F1E8'))
    c.drawRect(skia.Rect.MakeLTRB(x0 - 12, y0 - 24, x1 + 12, y1), P(st['line'], 'stroke', st['lw']))
    # bande rouge « bloqué » sur la porte
    tape = poly([(x0, 980), (x1, 900), (x1, 950), (x0, 1030)])
    shape(c, tape, st['accent'], st, 4)


# ---------------------------------------------------------------- personnages
def face(c, cx, cy, r, st, emo, kind):
    L = st['line']
    if st['name'] == 'pop':  # grands yeux
        for side in (-1, 1):
            ex = cx + side * r * 0.36
            shape(c, oval(ex, cy - r * 0.05, r * 0.27, r * 0.33), '#FFFFFF', st, 4)
            lx = 0.06 * r if kind != 'toi' else -0.0
            c.drawCircle(ex + lx * side * 0, cy + (0.02 if emo != 'peur' else -0.04) * r, r * 0.12, P(L))
            c.drawCircle(ex - r * 0.04, cy - r * 0.08, r * 0.04, P('#FFFFFF'))
        by = cy - r * 0.48
    else:
        for side in (-1, 1):
            ex = cx + side * r * 0.32
            if emo == 'peur':
                c.drawCircle(ex, cy, r * 0.13, P('#FFFFFF'))
                c.drawCircle(ex, cy, r * 0.13, P(L, 'stroke', 3))
                c.drawCircle(ex, cy, r * 0.06, P(L))
            else:
                c.drawCircle(ex, cy, r * 0.075, P(L))
        by = cy - r * 0.3
    # sourcils
    for side in (-1, 1):
        bx = cx + side * r * 0.34
        if emo == 'peur':      # relevés vers le centre
            a, b = (bx - side * r * 0.18, by - r * 0.08), (bx + side * r * 0.16, by + r * 0.04)
        elif emo == 'decide':  # froncés
            a, b = (bx - side * r * 0.18, by + r * 0.08), (bx + side * r * 0.16, by - r * 0.06)
        else:
            a, b = (bx - side * r * 0.16, by), (bx + side * r * 0.16, by - r * 0.03)
        c.drawLine(*a, *b, P(L, 'stroke', max(5, r * 0.09)))
    my = cy + r * 0.5
    if emo == 'peur':
        shape(c, oval(cx, my, r * 0.17, r * 0.22), '#5A1E1E', st, 4)
        if st['name'] != 'baton':
            c.drawPath(oval(cx, my + r * 0.1, r * 0.1, r * 0.07), P('#E86A6A'))
    elif emo == 'decide':
        c.drawLine(cx - r * 0.2, my, cx + r * 0.2, my - r * 0.04, P(L, 'stroke', 6))
    else:
        p = skia.Path(); p.moveTo(cx - r * 0.22, my - r * 0.02); p.quadTo(cx, my + r * 0.12, cx + r * 0.22, my - r * 0.04)
        c.drawPath(p, P(L, 'stroke', 6))
    if kind == 'vigile':  # moustache
        m = skia.Path()
        m.moveTo(cx - r * 0.42, my - r * 0.06)
        m.cubicTo(cx - r * 0.3, my - r * 0.38, cx - r * 0.05, my - r * 0.3, cx, my - r * 0.22)
        m.cubicTo(cx + r * 0.05, my - r * 0.3, cx + r * 0.3, my - r * 0.38, cx + r * 0.42, my - r * 0.06)
        m.cubicTo(cx + r * 0.2, my - r * 0.16, cx, my - r * 0.16, cx, my - r * 0.16)
        m.cubicTo(cx, my - r * 0.16, cx - r * 0.2, my - r * 0.16, cx - r * 0.42, my - r * 0.06)
        shape(c, m, '#6B4226' if st['name'] != 'baton' else L, st, 3)
    if kind == 'mamie':  # lunettes
        for side in (-1, 1):
            c.drawCircle(cx + side * r * 0.32, cy, r * 0.22, P(L, 'stroke', 5))
        c.drawLine(cx - r * 0.1, cy, cx + r * 0.1, cy, P(L, 'stroke', 5))


def person(c, x, fy, h, kind, st, emo, arms='down'):
    stick = st['name'] == 'baton'
    L, lw = st['line'], st['lw']
    r = h * 0.15
    hcy = fy - h + r
    sh_y = hcy + r * 1.05
    hip_y = fy - h * 0.40
    tw = h * (0.40 if kind == 'vigile' else 0.33)
    cloth = st[kind]
    legc = {'toi': '#3B3F52', 'vigile': '#1F2433', 'mamie': '#E9D6C3'}[kind] if not stick else None
    if st['name'] == 'pop':
        legc = {'toi': '#2F4BA0', 'vigile': '#1F2433', 'mamie': '#FFC9A0'}[kind]
    shoe = {'toi': '#EDEDED', 'vigile': '#151515', 'mamie': '#6B3F2A'}[kind]
    # jambes (proportionnées) + chaussures bien dimensionnées
    lg = h * 0.115
    for side in (-1, 1):
        lx = x + side * h * 0.075
        if stick:
            c.drawLine(x, hip_y, lx + side * 8, fy - 22, P(L, 'stroke', lw))
            shape(c, oval(lx + side * 22, fy - 14, h * 0.085, h * 0.04), L, st, 2)
        else:
            limb(c, lx, hip_y - 10, lx, fy - h * 0.05, lg, legc, st)
            shape(c, oval(lx + side * h * 0.03, fy - h * 0.03, h * 0.095, h * 0.045), shoe, st)
    # bras
    def arm_pts(side):
        sx = x + side * tw * 0.46
        if arms == 'peur':
            return sx, sh_y + 20, x + side * tw * 0.95, sh_y - h * 0.12
        if arms == 'caddie':
            return sx, sh_y + 20, x + side * tw * 0.55 + (-90 if side > 0 else -80), hip_y - 10
        if arms == 'lampe' and side < 0:
            return sx, sh_y + 20, x - tw * 0.95, sh_y + h * 0.1
        return sx, sh_y + 20, x + side * tw * 0.62, hip_y + h * 0.06
    if stick:
        c.drawLine(x, sh_y - 8, x, hip_y, P(L, 'stroke', lw))
        for side in (-1, 1):
            sx, sy, ex, ey = arm_pts(side)
            c.drawLine(x, sh_y + 20, ex, ey, P(L, 'stroke', lw))
            c.drawCircle(ex, ey, 9, P(L))
        if kind == 'mamie':  # jupe triangle
            shape(c, poly([(x, sh_y + 30), (x - h * 0.16, hip_y + h * 0.12), (x + h * 0.16, hip_y + h * 0.12)]), '#F5F1E8', st, lw * 0.8)
        if kind == 'vigile':
            text(c, 'SÉCU', x + 70, sh_y + 60, 34, st, L, font='marker')
    else:
        # torse
        bottom = hip_y + (h * 0.16 if kind == 'mamie' else 0)
        tor = skia.Path()
        flare = 0.12 * h if kind == 'mamie' else 0
        tor.moveTo(x - tw / 2, sh_y + h * 0.05)
        tor.quadTo(x - tw / 2, sh_y, x - tw / 2 + 14, sh_y)
        tor.lineTo(x + tw / 2 - 14, sh_y)
        tor.quadTo(x + tw / 2, sh_y, x + tw / 2, sh_y + h * 0.05)
        tor.lineTo(x + tw / 2 + flare, bottom)
        tor.lineTo(x - tw / 2 - flare, bottom)
        tor.close()
        for side in (-1, 1):
            sx, sy, ex, ey = arm_pts(side)
            limb(c, sx, sy, ex, ey, h * 0.085, cloth, st)
            shape(c, oval(ex, ey, h * 0.045, h * 0.045), st['skin'], st, lw * 0.8)
        shape(c, tor, cloth, st)
        if kind == 'mamie':
            c.drawRect(skia.Rect.MakeLTRB(x - tw / 2 - flare * 0.55, hip_y - h * 0.02, x + tw / 2 + flare * 0.55, hip_y + 4),
                       P(st['skirt']))
        if kind == 'vigile':
            shape(c, rrect(x + tw * 0.1, sh_y + h * 0.06, tw * 0.3, h * 0.05, 4), '#F2C14E', st, 3)
            text(c, 'SÉCURITÉ', x, sh_y + h * 0.2, h * 0.045, st, '#FFFFFF', font='anton')
        if kind == 'toi':  # capuche + cordons
            shape(c, oval(x, sh_y + 4, tw * 0.32, h * 0.03), cloth, st, 3)
            for side in (-1, 1):
                c.drawLine(x + side * 14, sh_y + 6, x + side * 16, sh_y + h * 0.12, P('#FFFFFF', 'stroke', 5))
        if st['shade']:  # ombre douce côté droit (look illustré)
            c.save(); c.clipPath(tor, doAntiAlias=True)
            c.drawRect(skia.Rect.MakeLTRB(x + tw * 0.15, sh_y, x + tw, bottom), P(col('#000000', 45)))
            c.restore()
    # tête
    if kind == 'mamie':  # chignon
        shape(c, oval(x, hcy - r * 0.95, r * 0.45, r * 0.38), '#D8D8D8' if not stick else '#F5F1E8', st)
    head = oval(x, hcy, r * (1.0 if st['name'] != 'bd' else 0.95), r * (1.05 if st['name'] == 'bd' else 1.0))
    shape(c, head, st['skin'], st)
    if st['shade']:
        c.save(); c.clipPath(head, doAntiAlias=True)
        c.drawCircle(x + r * 0.9, hcy + r * 0.3, r * 0.9, P(col('#000000', 22)))
        c.restore()
    if kind == 'mamie' and not stick:  # cheveux gris
        hair = skia.Path()
        hair.addArc(skia.Rect.MakeLTRB(x - r, hcy - r, x + r, hcy + r), 180, 180)
        hair.lineTo(x + r * 0.7, hcy - r * 0.35)
        hair.quadTo(x, hcy - r * 0.6, x - r * 0.7, hcy - r * 0.35)
        hair.close()
        shape(c, hair, '#D8D8D8', st)
    if kind == 'toi' and st['name'] == 'pop':
        hair = skia.Path()
        hair.addArc(skia.Rect.MakeLTRB(x - r, hcy - r * 1.02, x + r, hcy + r), 190, 160)
        hair.quadTo(x + r * 0.2, hcy - r * 0.45, x - r * 0.95, hcy - r * 0.2)
        hair.close()
        shape(c, hair, '#4A2C1D', st)
    if kind == 'vigile':  # casquette
        shape(c, rrect(x - r * 0.95, hcy - r * 1.12, r * 1.9, r * 0.55, r * 0.25), st['vigile'] if not stick else '#151515', st)
        shape(c, rrect(x - r * 1.25, hcy - r * 0.66, r * 1.4, r * 0.18, 6), st['vigile'] if not stick else '#151515', st, 3)
    face(c, x, hcy + r * 0.12, r, st, emo, kind)
    return hcy - r


def caddie(c, x, y, s, st):
    L = st['line']
    lw = st['lw']
    basket = poly([(x, y), (x + 230 * s, y), (x + 205 * s, y + 150 * s), (x + 30 * s, y + 150 * s)])
    if st['name'] != 'baton':
        # contenu : baguette, fromages
        shape(c, rrect(x + 30 * s, y - 70 * s, 26 * s, 120 * s, 12 * s), '#E0A243', st, 4)
        shape(c, oval(x + 120 * s, y - 10 * s, 50 * s, 34 * s), '#F2D06B', st, 4)
        shape(c, poly([(x + 160 * s, y + 10 * s), (x + 215 * s, y - 40 * s), (x + 220 * s, y + 10 * s)]), '#F7E08A', st, 4)
    else:
        c.drawLine(x + 40 * s, y + 40 * s, x + 50 * s, y - 70 * s, P(L, 'stroke', 14))
        c.drawCircle(x + 130 * s, y - 5 * s, 40 * s, P(L, 'stroke', 5))
    shape(c, basket, col(st['caddie'], 200) if st['name'] != 'baton' else None, st)
    for i in range(1, 6):
        xx = x + i * 38 * s
        c.drawLine(xx, y, xx - 4 * s, y + 150 * s, P(L, 'stroke', 3))
    c.drawLine(x - 40 * s, y - 40 * s, x, y, P(L, 'stroke', lw))  # poignée
    c.drawLine(x + 30 * s, y + 150 * s, x + 30 * s, y + 210 * s, P(L, 'stroke', lw))
    c.drawLine(x + 205 * s, y + 150 * s, x + 205 * s, y + 210 * s, P(L, 'stroke', lw))
    for wx in (x + 40 * s, x + 195 * s):
        shape(c, oval(wx, y + 222 * s, 18 * s, 18 * s), '#333333' if st['name'] != 'baton' else '#151515', st, 3)


# ---------------------------------------------------------------- titres
def burst(c, cx, cy, r, color, st):
    p = skia.Path()
    n = 18
    for i in range(n * 2):
        a = math.pi * i / n
        rr = r if i % 2 == 0 else r * 0.72
        q = (cx + math.cos(a) * rr * 1.25, cy + math.sin(a) * rr * 0.7)
        p.moveTo(*q) if i == 0 else p.lineTo(*q)
    p.close()
    shape(c, p, color, st)


def titles(c, st):
    n = st['name']
    if n == 'pop':
        burst(c, 540, 330, 400, st['accent'], st)
    # pastille PARTIE 1
    f = skia.Font(FONTS[st['font']], 54)
    tw = f.measureText('PARTIE 1')
    pill_col = st['accent'] if n != 'pop' else '#16131F'
    shape(c, rrect(540 - tw / 2 - 30, 150, tw + 60, 80, 40), pill_col, st, 4)
    text(c, 'PARTIE 1', 540, 210, 54, st, '#FFFFFF')
    if n == 'bd':
        text(c, 'JOUR 1', 540, 545, 290, st, st['title'], st['title_stroke'], 26)
    elif n == 'baton':
        w = text(c, 'JOUR', 470, 520, 250, st, st['title'])
        text(c, '1', 470 + w / 2 + 90, 520, 270, st, st['accent'])
        c.drawLine(140, 530, 940, 520, P(st['accent'], 'stroke', 12))
    else:
        text(c, 'JOUR 1', 545, 545, 320, st, st['title'], st['title_stroke'], 30, rot=-4)


def caption(c, st, y=1075):
    """bloc de sous-titre 2-3 mots, mot clé en couleur"""
    words = [('dans un', '#FFFFFF'), ('CARREFOUR', st['key'])]
    if st['name'] == 'baton':
        words = [('dans un', '#151515'), ('CARREFOUR', st['accent'])]
    size = 92
    f = skia.Font(FONTS[st['font']], size)
    sp = 26
    total = sum(f.measureText(w) for w, _ in words) + sp
    x = 540 - total / 2
    for w, cl in words:
        ww = f.measureText(w)
        if st['name'] == 'baton':
            shape(c, rrect(x - 14, y - size * 0.95, ww + 28, size * 1.2, 14), '#FFFFFF', st, 5)
            text(c, w, x, y, size, st, cl, align='left')
        else:
            text(c, w, x, y, size, st, cl, '#111111', 16, align='left')
        x += ww + sp


def label_toi(c, x, top, st):
    L = st['line']
    y = top - 12
    c.drawLine(x, y - 40, x, y, P(st['accent'] if st['name'] != 'bd' else '#FFFFFF', 'stroke', 10))
    c.drawPath(poly([(x - 24, y - 20), (x + 24, y - 20), (x, y + 10)]), P(st['accent'] if st['name'] != 'bd' else '#FFFFFF'))
    text(c, 'TOI', x, y - 48, 58, st, st['accent'] if st['name'] != 'bd' else '#FFFFFF',
         None if st['name'] == 'baton' else '#111111', 12)


def render(key):
    st = STYLES[key]
    rnd = random.Random(3)
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    background(c, st, rnd)
    titles(c, st)
    person(c, 215, 1690, 470, 'vigile', st, 'peur', 'lampe')
    if True:  # lampe torche du vigile
        st2 = st
        shape(c, rrect(70, 1290, 70, 34, 8), '#333333' if st['name'] != 'baton' else '#F5F1E8', st, 4)
        if st['name'] != 'baton':
            c.drawPath(poly([(70, 1300), (0, 1250), (0, 1370), (70, 1316)]), P(col('#FFF6B0', 120)))
    top = person(c, 520, 1730, 500, 'toi', st, 'peur', 'peur')
    person(c, 870, 1700, 430, 'mamie', st, 'decide', 'caddie')
    caddie(c, 660, 1470, 0.82, st)
    caption(c, st)
    label_toi(c, 520, top, st)
    out = os.path.join(HERE, 'apercus')
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, f"style_{key}_{st['name']}.png")
    surf.makeImageSnapshot().save(p, skia.kPNG)
    return p


if __name__ == '__main__':
    for k in STYLES:
        print(render(k))
