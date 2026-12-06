"""Moteur de dessin SURVIE (style A « BD illustrée chaude »), réutilisable pour toutes les parties.
Coordonnées logiques 1080x1920 ; le rendu 4K applique simplement canvas.scale(2).
"""
import math, os, random
import skia

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {k: skia.Typeface.MakeFromFile(os.path.join(HERE, 'fonts', f))
         for k, f in [('anton', 'Anton.ttf'), ('bangers', 'Bangers.ttf'), ('marker', 'Marker.ttf')]}

LINE = '#2B2118'
LW = 5
ST = dict(wall='#E9D9B6', wall2='#D9C49C', floor='#CDBF9F', floor_line='#B3A482',
          zombie='#7C9A5B', zombie_dark='#4F6B39', glass='#9CC3D6', skin='#F6F2EA',
          toi='#3D6FA8', vigile='#2C3446', controleur='#2F6F7E', gerard='#B9A07A', soldat='#5A6B3E', colonel='#4E5B3A', mere='#E07A5F', mere2='#3E5C6B', pere='#4C7BAA', soeur='#9C5D8F', facteur='#F2C14E', voisine='#5E8C61', mamie='#B48AC4', skirt='#6E5A7E', caddie='#9AA3AD',
          accent='#E8452C', key='#FFD23F',
          products=['#C9553F', '#E0A243', '#5E8C61', '#4C7BAA', '#D9CBA0', '#9C5D8F'])


def col(h, a=255):
    if not isinstance(h, str):
        return h
    h = h.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3


def back_out(t, s=1.9):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def P(color, style='fill', w=0, a=None):
    c = col(color)
    if a is not None:
        c = skia.ColorSetA(c, int(a))
    p = skia.Paint(AntiAlias=True, Color=c)
    if style == 'stroke':
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def shape(c, path, fill, lw=LW, line=LINE):
    if fill:
        c.drawPath(path, P(fill))
    if lw:
        c.drawPath(path, P(line, 'stroke', lw))


def rrect(x, y, w, h, r):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)); return p


def oval(cx, cy, rx, ry):
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)); return p


def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def limb(c, x0, y0, x1, y1, w, fill):
    c.drawLine(x0, y0, x1, y1, P(LINE, 'stroke', w + 2 * LW))
    c.drawLine(x0, y0, x1, y1, P(fill, 'stroke', w))


def text(c, s, x, y, size, color, stroke=None, sw=0, font='anton', align='center', rot=0, scale=1.0, alpha=255):
    f = skia.Font(FONTS[font], size)
    w = f.measureText(s)
    ox = {'center': -w / 2, 'left': 0, 'right': -w}[align]
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(scale, scale)
    blob = skia.TextBlob.MakeFromString(s, f)
    if stroke:
        c.drawTextBlob(blob, ox, 0, P(stroke, 'stroke', sw, a=alpha))
    c.drawTextBlob(blob, ox, 0, P(color, a=alpha))
    c.restore()
    return w


def measure(s, size, font='anton'):
    return skia.Font(FONTS[font], size).measureText(s)


# ============================================================== décor magasin
def shelf(c, x, y, w, h, rnd, products=None, rows=4):
    shape(c, rrect(x, y, w, h, 6), ST['wall2'])
    for i in range(rows):
        sh = (h - 40) / rows
        sy = y + 30 + i * sh
        px = x + 18
        while px < x + w - 40:
            pw = rnd.choice([34, 42, 50, 58])
            ph = rnd.choice([0.55, 0.7, 0.8]) * sh
            shape(c, rrect(px, sy + sh - 18 - ph, pw - 6, ph, 5), rnd.choice(products or ST['products']), 2)
            px += pw
        c.drawLine(x, sy + sh - 16, x + w, sy + sh - 16, P(LINE, 'stroke', LW))


def neons(c, on=1.0):
    for x in (120, 440, 760):
        shape(c, rrect(x, 548, 200, 18, 9), '#FFFDF2' if on > 0.5 else '#8C8576', 4)
        if on > 0.5:
            c.drawRect(skia.Rect.MakeXYWH(x - 20, 566, 240, 30), P('#FFFDF2', a=40))


def floor(c, y0=1290, vx=540, vy=760):
    c.drawRect(skia.Rect.MakeLTRB(0, y0, W, H + 400), P(ST['floor']))
    for i in range(-10, 11):
        xb = 540 + i * 170
        t = (y0 - vy) / (H - vy)
        c.drawLine(vx + (xb - vx) * t, y0, xb + (xb - vx) * 0.3, H + 300, P(ST['floor_line'], 'stroke', 4))
    y, k = y0, 26
    while y < H + 300:
        c.drawLine(-100, y, W + 100, y, P(ST['floor_line'], 'stroke', 4))
        k *= 1.35; y += k
    c.drawLine(-100, y0, W + 100, y0, P(LINE, 'stroke', LW))


def store_bg(c, seed=3, doors=True, light=1.0, outside='jour', t=0, zombies=True, door_open=0.0):
    rnd = random.Random(seed)
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 400), P(ST['wall']))
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, 560), P(ST['wall2']))
    neons(c, light)
    floor(c)
    for x0 in (-20, 830):
        shelf(c, x0, 600, 270, 690, rnd)
    if doors:
        door_frame(c, 290, 600, 790, 1290, t, outside, zombies, door_open)


def sky(c, rect, mode):
    top, bot = {'jour': ('#F29E4C', '#B9472E'), 'nuit': ('#141B38', '#2E2A55')}[mode]
    c.drawRect(rect, skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, rect.top()), (0, rect.bottom())], [col(top), col(bot)])))


def door_frame(c, x0, y0, x1, y1, t, outside='jour', zombies=True, door_open=0.0, crack=0.0, bang=0.0, zs=None, mouth=0.4):
    r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
    sky(c, r, outside)
    c.save(); c.clipRect(r)
    if zombies:
        zr = random.Random(7)
        n = 4
        for i in range(n):
            zx = x0 + (i + 0.5) * (x1 - x0) / n
            k = (zs or 1.35 * (x1 - x0) / 500) * zr.uniform(0.9, 1.1)
            zombie(c, zx, y1 - 60 * k / 1.35, k, t + i * 0.7, zr, bang=bang, mouth=mouth)
    c.restore()
    c.drawRect(r, P(ST['glass'], a=70))
    mid = (x0 + x1) / 2
    half = (x1 - x0) / 2
    # vantaux qui coulissent : door_open=1 -> ouverts
    off = half * 0.92 * door_open
    for side in (-1, 1):
        px0 = mid + (0 if side > 0 else -half) + side * off
        pr = skia.Rect.MakeXYWH(px0, y0, half, y1 - y0)
        c.save(); c.clipRect(r)
        c.drawRect(pr, P('#FFFFFF', a=22))
        c.drawPath(poly([(px0 + 40, y1), (px0 + 110, y1), (px0 + half - 20, y0 + 200), (px0 + half - 20, y0 + 60)]),
                   P('#FFFFFF', a=40))
        c.drawRect(skia.Rect.MakeLTRB(px0 - 10, y0, px0 + 10, y1), P(ST['caddie']))
        c.drawRect(skia.Rect.MakeLTRB(px0 - 10, y0, px0 + 10, y1), P(LINE, 'stroke', LW))
        c.drawRect(skia.Rect.MakeLTRB(px0 + half - 10, y0, px0 + half + 10, y1), P(ST['caddie']))
        c.drawRect(skia.Rect.MakeLTRB(px0 + half - 10, y0, px0 + half + 10, y1), P(LINE, 'stroke', LW))
        c.restore()
    if crack > 0:
        cracks(c, mid - 120, y0 + (y1 - y0) * 0.45, crack, 9)
        cracks(c, mid + 140, y0 + (y1 - y0) * 0.3, crack * 0.8, 4)
    c.drawRect(skia.Rect.MakeLTRB(x0 - 14, y0 - 26, x1 + 14, y0), P(ST['caddie']))
    c.drawRect(skia.Rect.MakeLTRB(x0 - 14, y0 - 26, x1 + 14, y1), P(LINE, 'stroke', LW + 2))


def cracks(c, cx, cy, amt, seed):
    rnd = random.Random(seed)
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        L = rnd.uniform(80, 220) * clamp(amt)
        x, y = cx, cy
        path = skia.Path(); path.moveTo(x, y)
        for k in range(3):
            a += rnd.uniform(-0.5, 0.5)
            x += math.cos(a) * L / 3; y += math.sin(a) * L / 3
            path.lineTo(x, y)
        c.drawPath(path, P('#FFFFFF', 'stroke', 4, a=230))
    c.drawCircle(cx, cy, 10 * clamp(amt), P('#FFFFFF', a=230))


# ============================================================== zombies
def zombie(c, cx, base, s, t, rnd, bang=0.0, mouth=0.4, walk=False):
    fill, dark = ST['zombie'], ST['zombie_dark']
    sway = math.sin(t * 3.1) * 8 * s
    cx = cx + sway
    for side in (-1, 1):
        ph = t * 7 + side
        lift = (math.sin(ph) * 0.5 + 0.5) * 40 * s * bang
        hx = cx + side * 72 * s
        hy = base - 230 * s - lift + (math.sin(t * 2 + side) * 10 * s)
        if walk:
            hx = cx + side * 40 * s; hy = base - 150 * s + math.sin(t * 6 + side * 2) * 8 * s
        limb(c, cx + side * 38 * s, base - 115 * s, hx, hy, 24 * s, fill)
        shape(c, oval(hx, hy, 20 * s, 24 * s), fill, LW * 0.8)
    body = skia.Path()
    body.moveTo(cx - 62 * s, base + 60 * s)
    body.cubicTo(cx - 64 * s, base - 120 * s, cx - 40 * s, base - 140 * s, cx, base - 140 * s)
    body.cubicTo(cx + 40 * s, base - 140 * s, cx + 64 * s, base - 120 * s, cx + 62 * s, base + 60 * s)
    body.close()
    shape(c, body, dark)
    # chemise déchirée
    c.drawPath(poly([(cx - 30 * s, base - 120 * s), (cx + 10 * s, base - 60 * s), (cx - 20 * s, base)], False),
               P(LINE, 'stroke', 3))
    hx = cx + math.sin(t * 2.3) * 6 * s
    hy = base - 175 * s
    c.save(); c.rotate(math.sin(t * 1.7) * 8, hx, hy + 40 * s)
    shape(c, oval(hx, hy, 42 * s, 48 * s), fill)
    for side in (-1, 1):
        c.drawCircle(hx + side * 15 * s, hy - 6 * s, 8 * s, P('#F4F0C8'))
        c.drawCircle(hx + side * 15 * s, hy - 6 * s, 8 * s, P(LINE, 'stroke', 2))
    m = mouth + 0.25 * math.sin(t * 9) * (1 if mouth > 0.5 else 0)
    shape(c, oval(hx, hy + 24 * s, 13 * s, 6 * s + 12 * s * m), '#2A1A1A', 2)
    c.restore()


# ============================================================== personnages
def face(c, cx, cy, r, emo, kind, blink=False, look=0.0, mouth=None):
    L = LINE
    if kind == 'controleur':  # bouc + favoris
        shape(c, poly([(cx - r * 0.2, cy + r * 0.74), (cx + r * 0.2, cy + r * 0.74), (cx, cy + r * 0.98)]), '#7A4E32', 3)
        for side in (-1, 1):
            shape(c, rrect(cx + side * r * 0.86 - r * 0.08, cy - r * 0.45, r * 0.16, r * 0.45, r * 0.06), '#7A4E32', 3)
    lx = look * r * 0.08
    for side in (-1, 1):
        ex = cx + side * r * 0.32
        if blink:
            c.drawLine(ex - r * 0.1, cy, ex + r * 0.1, cy, P(L, 'stroke', 5))
        elif emo == 'triste':
            c.drawCircle(ex, cy + r * 0.07, r * 0.07, P(L))
            c.drawLine(ex - r * 0.12, cy - r * 0.02, ex + r * 0.12, cy - r * 0.02, P(L, 'stroke', 4))
        elif emo in ('peur', 'choc'):
            rr = r * (0.13 if emo == 'peur' else 0.16)
            c.drawCircle(ex, cy, rr, P('#FFFFFF')); c.drawCircle(ex, cy, rr, P(L, 'stroke', 3))
            c.drawCircle(ex + lx, cy, r * 0.055, P(L))
        else:
            c.drawCircle(ex + lx, cy, r * 0.075, P(L))
    by = cy - r * 0.3
    for side in (-1, 1):
        bx = cx + side * r * 0.34
        if emo in ('peur', 'choc', 'triste'):
            a, b = (bx - side * r * 0.18, by - r * 0.1), (bx + side * r * 0.16, by + r * 0.02)
        elif emo == 'decide':
            a, b = (bx - side * r * 0.18, by + r * 0.08), (bx + side * r * 0.16, by - r * 0.06)
        elif emo == 'fier':
            a, b = (bx - side * r * 0.16, by - r * 0.06), (bx + side * r * 0.16, by - r * 0.1)
        else:
            a, b = (bx - side * r * 0.16, by), (bx + side * r * 0.16, by - r * 0.03)
        c.drawLine(*a, *b, P(L, 'stroke', max(5, r * 0.09)))
    my = cy + r * 0.5
    if mouth is None:
        mouth = {'peur': 0.8, 'choc': 1.0}.get(emo, 0)
    if mouth > 0.05:
        shape(c, oval(cx, my, r * 0.15 + r * 0.03 * mouth, r * 0.06 + r * 0.17 * mouth), '#5A1E1E', 4)
    elif emo == 'decide':
        c.drawLine(cx - r * 0.2, my, cx + r * 0.2, my - r * 0.04, P(L, 'stroke', 6))
    elif emo == 'triste':
        p = skia.Path(); p.moveTo(cx - r * 0.2, my + r * 0.04); p.quadTo(cx, my - r * 0.12, cx + r * 0.2, my + r * 0.04)
        c.drawPath(p, P(L, 'stroke', 6))
    elif emo == 'gene':
        p = skia.Path(); p.moveTo(cx - r * 0.22, my); p.lineTo(cx - r * 0.08, my - r * 0.05)
        p.lineTo(cx + r * 0.06, my + r * 0.02); p.lineTo(cx + r * 0.22, my - r * 0.04)
        c.drawPath(p, P(L, 'stroke', 6))
    else:
        p = skia.Path(); p.moveTo(cx - r * 0.22, my - r * 0.04); p.quadTo(cx, my + r * 0.14, cx + r * 0.22, my - r * 0.04)
        c.drawPath(p, P(L, 'stroke', 6))
    if kind in ('vigile', 'colonel'):
        m = skia.Path()
        my2 = my - (r * 0.06 if mouth > 0.05 else 0)
        m.moveTo(cx - r * 0.42, my2 - r * 0.06)
        m.cubicTo(cx - r * 0.3, my2 - r * 0.38, cx - r * 0.05, my2 - r * 0.3, cx, my2 - r * 0.22)
        m.cubicTo(cx + r * 0.05, my2 - r * 0.3, cx + r * 0.3, my2 - r * 0.38, cx + r * 0.42, my2 - r * 0.06)
        m.cubicTo(cx + r * 0.2, my2 - r * 0.16, cx, my2 - r * 0.16, cx, my2 - r * 0.16)
        m.cubicTo(cx, my2 - r * 0.16, cx - r * 0.2, my2 - r * 0.16, cx - r * 0.42, my2 - r * 0.06)
        shape(c, m, '#6B4226' if kind == 'vigile' else '#A8A8A8', 3)
    if kind == 'gerard':
        for side in (-1, 1):
            c.drawCircle(cx + side * r * 0.34, cy, r * 0.25, P(L, 'stroke', 6))
        c.drawLine(cx - r * 0.09, cy, cx + r * 0.09, cy, P(L, 'stroke', 6))
        m = skia.Path(); my2 = my - (r * 0.06 if mouth > 0.05 else 0)
        m.moveTo(cx - r * 0.45, my2 - r * 0.04)
        m.cubicTo(cx - r * 0.32, my2 - r * 0.32, cx - r * 0.05, my2 - r * 0.28, cx, my2 - r * 0.18)
        m.cubicTo(cx + r * 0.05, my2 - r * 0.28, cx + r * 0.32, my2 - r * 0.32, cx + r * 0.45, my2 - r * 0.04)
        m.cubicTo(cx + r * 0.2, my2 - r * 0.14, cx, my2 - r * 0.12, cx, my2 - r * 0.12)
        m.cubicTo(cx, my2 - r * 0.12, cx - r * 0.2, my2 - r * 0.14, cx - r * 0.45, my2 - r * 0.04)
        shape(c, m, '#F4F4F4', 3)
    if kind == 'mamie':
        for side in (-1, 1):
            c.drawCircle(cx + side * r * 0.32, cy, r * 0.22, P(L, 'stroke', 5))
        c.drawLine(cx - r * 0.1, cy, cx + r * 0.1, cy, P(L, 'stroke', 5))


ARMS = {
    # (épaule -> main) en fractions de h, par côté (-1 gauche, +1 droite)
    'bas': {-1: (-0.21, 0.40), 1: (0.21, 0.40)},
    'peur': {-1: (-0.32, -0.10), 1: (0.32, -0.10)},
    'caddie': {-1: (-0.20, 0.36), 1: (-0.02, 0.36)},
    'lampe': {-1: (-0.34, 0.16), 1: (0.21, 0.40)},
    'balai': {-1: (-0.21, 0.40), 1: (0.24, 0.12)},
    'salut': {-1: (-0.21, 0.40), 1: (0.13, -0.17)},
    'brandit': {-1: (-0.21, 0.40), 1: (0.26, -0.20)},
    'hanches': {-1: (-0.24, 0.30), 1: (0.24, 0.30)},
    'tend': {-1: (-0.21, 0.40), 1: (0.36, 0.08)},
}


def person(c, x, fy, h, kind, emo='neutre', arms='bas', t=0.0, blink=None, look=0.0, mouth=None,
           bob=True, prop=None, back=False):
    """Personnage de face (ou de dos avec back=True). Proportions ~3,5 têtes, vraies chaussures."""
    r = h * 0.15
    if bob:
        fy_body = fy - abs(math.sin(t * 2.2)) * h * 0.006
    else:
        fy_body = fy
    hcy = fy_body - h + r
    sh_y = hcy + r * 1.05
    hip_y = fy_body - h * 0.40
    tw = h * {'vigile': 0.40, 'controleur': 0.36, 'gerard': 0.37, 'soldat': 0.38, 'colonel': 0.40}.get(kind, 0.33)
    cloth = ST.get(kind, '#888888')
    legc = {'toi': '#3B3F52', 'vigile': '#1F2433', 'mamie': '#E9D6C3', 'controleur': '#23313A', 'gerard': '#5B5F66', 'soldat': '#3B4530', 'colonel': '#3B4530'}.get(kind, '#3B3F52')
    shoe = {'toi': '#EDEDED', 'vigile': '#151515', 'mamie': '#6B3F2A', 'controleur': '#151515', 'gerard': '#5A3A22', 'soldat': '#151515', 'colonel': '#151515'}.get(kind, '#333333')
    if blink is None:
        blink = (t % 3.1) < 0.12
    for side in (-1, 1):
        lx = x + side * h * 0.075
        limb(c, lx, hip_y - 10, lx, fy - h * 0.05, h * 0.115, legc)
        shape(c, oval(lx + side * h * 0.03, fy - h * 0.03, h * 0.095, h * 0.045), shoe)
    bottom = hip_y + (h * 0.16 if kind == 'mamie' else 0)
    flare = 0.12 * h if kind == 'mamie' else 0
    tor = skia.Path()
    tor.moveTo(x - tw / 2, sh_y + h * 0.05)
    tor.quadTo(x - tw / 2, sh_y, x - tw / 2 + 14, sh_y)
    tor.lineTo(x + tw / 2 - 14, sh_y)
    tor.quadTo(x + tw / 2, sh_y, x + tw / 2, sh_y + h * 0.05)
    tor.lineTo(x + tw / 2 + flare, bottom)
    tor.lineTo(x - tw / 2 - flare, bottom)
    tor.close()
    pose = ARMS[arms]
    hands = {}
    wob = math.sin(t * 9) * h * 0.01 if arms == 'peur' else 0
    for side in (-1, 1):
        sx, sy = x + side * tw * 0.46, sh_y + 20
        ex, ey = x + pose[side][0] * h, sh_y + pose[side][1] * h + wob * side
        hands[side] = (ex, ey)
    # bras derrière le corps si on est de dos -> dessinés après ; de face -> avant le torse
    def draw_arms():
        for side in (-1, 1):
            sx, sy = x + side * tw * 0.46, sh_y + 20
            ex, ey = hands[side]
            limb(c, sx, sy, ex, ey, h * 0.085, cloth)
            shape(c, oval(ex, ey, h * 0.045, h * 0.045), ST['skin'], LW * 0.8)
    if prop == 'balai':  # manche derrière la main
        hx, hy = hands[1]
        c.drawLine(hx, hy - h * 0.55, hx, hy + h * 0.45, P(LINE, 'stroke', 22))
        c.drawLine(hx, hy - h * 0.55, hx, hy + h * 0.45, P('#C08A4A', 'stroke', 12))
        shape(c, poly([(hx - 50, hy - h * 0.55), (hx + 50, hy - h * 0.55), (hx + 70, hy - h * 0.72), (hx - 70, hy - h * 0.72)]), '#E0B44C')
        for k in range(-3, 4):
            c.drawLine(hx + k * 18, hy - h * 0.72, hx + k * 22, hy - h * 0.6, P('#9C7A2A', 'stroke', 3))
    if not back:
        draw_arms()
    shape(c, tor, cloth)
    if kind == 'mamie':
        c.drawRect(skia.Rect.MakeLTRB(x - tw / 2 - flare * 0.55, hip_y - h * 0.02, x + tw / 2 + flare * 0.55, hip_y + 4), P(ST['skirt']))
    if not back:
        if kind == 'vigile':
            shape(c, rrect(x + tw * 0.1, sh_y + h * 0.06, tw * 0.3, h * 0.05, 4), '#F2C14E', 3)
            text(c, 'SÉCURITÉ', x, sh_y + h * 0.2, h * 0.045, '#FFFFFF')
        if kind in ('soldat', 'colonel'):
            c.drawRect(skia.Rect.MakeLTRB(x - tw / 2, hip_y - h * 0.05, x + tw / 2, hip_y), P('#2E3522'))
            shape(c, rrect(x - tw * 0.36, sh_y + h * 0.08, tw * 0.24, h * 0.07, 6), '#4A5833', 3)
            shape(c, rrect(x + tw * 0.12, sh_y + h * 0.08, tw * 0.24, h * 0.07, 6), '#4A5833', 3)
        if kind == 'colonel':
            for k, cl in enumerate(('#E8452C', '#FFD23F', '#3D6FA8')):
                shape(c, rrect(x - tw * 0.36 + k * tw * 0.09, sh_y + h * 0.03, tw * 0.07, h * 0.035, 3), cl, 2)
            for side in (-1, 1):
                shape(c, rrect(x + side * tw * 0.42 - tw * 0.1, sh_y - 6, tw * 0.2, h * 0.03, 5), '#FFD23F', 3)
        if kind == 'mere':
            shape(c, rrect(x - tw * 0.3, sh_y + h * 0.1, tw * 0.6, bottom - sh_y - h * 0.08, 14), '#FFFFFF', 4)
            shape(c, rrect(x - tw * 0.14, sh_y + h * 0.28, tw * 0.28, h * 0.07, 6), '#F2D7CF', 3)
        if kind == 'pere':
            shape(c, poly([(x - tw * 0.2, sh_y + 2), (x + tw * 0.2, sh_y + 2), (x, sh_y + h * 0.1)]), '#FFFFFF', 3)
            shape(c, poly([(x - 10, sh_y + h * 0.06), (x + 10, sh_y + h * 0.06), (x + 14, sh_y + h * 0.25), (x, sh_y + h * 0.29), (x - 14, sh_y + h * 0.25)]), '#B3261E', 3)
        if kind == 'facteur':
            c.drawLine(x - tw * 0.45, sh_y + 6, x + tw * 0.35, hip_y - h * 0.02, P('#6B4E2E', 'stroke', 12))
            shape(c, rrect(x + tw * 0.15, hip_y - h * 0.12, tw * 0.45, h * 0.13, 8), '#8C6A3E', 4)
            text(c, 'LA POSTE', x, sh_y + h * 0.13, h * 0.04, '#2B4C8C')
        if kind == 'gerard':
            shape(c, poly([(x - tw * 0.22, sh_y + 2), (x + tw * 0.22, sh_y + 2), (x, sh_y + h * 0.13)]), '#FFFFFF', 3)
            for k in range(3):
                c.drawCircle(x, sh_y + h * (0.17 + k * 0.065), h * 0.012, P('#6B4E2E'))
        if kind == 'controleur':
            c.drawLine(x - tw * 0.25, sh_y + 4, x, sh_y + h * 0.16, P('#E8452C', 'stroke', 7))
            c.drawLine(x + tw * 0.25, sh_y + 4, x, sh_y + h * 0.16, P('#E8452C', 'stroke', 7))
            shape(c, rrect(x - tw * 0.11, sh_y + h * 0.15, tw * 0.22, h * 0.07, 5), '#FFFFFF', 3)
            text(c, 'CONTRÔLE', x, sh_y + h * 0.3, h * 0.042, '#FFFFFF')
        if kind == 'toi':
            shape(c, oval(x, sh_y + 4, tw * 0.32, h * 0.03), cloth, 3)
            for side in (-1, 1):
                c.drawLine(x + side * 14, sh_y + 6, x + side * 16, sh_y + h * 0.12, P('#FFFFFF', 'stroke', 5))
    else:
        if kind == 'vigile':
            text(c, 'SÉCURITÉ', x, sh_y + h * 0.16, h * 0.07, '#FFFFFF')
        if kind == 'controleur':
            text(c, 'CONTRÔLE', x, sh_y + h * 0.16, h * 0.065, '#FFFFFF')
        if kind == 'toi':  # capuche
            shape(c, oval(x, sh_y + h * 0.04, tw * 0.33, h * 0.07), cloth, 4)
    c.save(); c.clipPath(tor, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(x + tw * 0.15, sh_y, x + tw, bottom), P('#000000', a=45))
    c.restore()
    if back:
        draw_arms()
    # tête
    if kind == 'mamie':
        shape(c, oval(x, hcy - r * 0.95, r * 0.45, r * 0.38), '#D8D8D8')
    if kind == 'gerard':
        for side in (-1, 1):
            shape(c, oval(x + side * r * 0.9, hcy - r * 0.05, r * 0.25, r * 0.32), '#EDEDED', 4)
    head = oval(x, hcy, r * 0.95, r * 1.05)
    shape(c, head, ST['skin'] if not (back and kind == 'mamie') else '#D8D8D8')
    c.save(); c.clipPath(head, doAntiAlias=True)
    c.drawCircle(x + r * 0.9, hcy + r * 0.3, r * 0.9, P('#000000', a=22))
    c.restore()
    if kind == 'mamie' and not back:
        hair = skia.Path()
        hair.addArc(skia.Rect.MakeLTRB(x - r, hcy - r, x + r, hcy + r), 180, 180)
        hair.lineTo(x + r * 0.7, hcy - r * 0.35)
        hair.quadTo(x, hcy - r * 0.6, x - r * 0.7, hcy - r * 0.35)
        hair.close()
        shape(c, hair, '#D8D8D8')
    if kind in ('vigile', 'controleur', 'facteur'):
        capc = {'vigile': ST['vigile'], 'controleur': '#1E4F5A', 'facteur': '#2B4C8C'}[kind]
        if back:
            shape(c, rrect(x - r * 0.95, hcy - r * 1.12, r * 1.9, r * 0.6, r * 0.25), capc)
        else:
            shape(c, rrect(x - r * 0.95, hcy - r * 1.12, r * 1.9, r * 0.55, r * 0.25), capc)
            shape(c, rrect(x - r * 1.25, hcy - r * 0.66, r * 1.4, r * 0.18, 6), capc, 3)
            if kind == 'controleur':
                c.drawRect(skia.Rect.MakeLTRB(x - r * 0.95, hcy - r * 0.86, x + r * 0.95, hcy - r * 0.76), P('#E8452C'))
    HAIR = {'mere': ('#6B3F2A', 'carre'), 'mere2': ('#6B3F2A', 'carre'), 'pere': ('#3A2418', 'court'), 'soeur': ('#2B1B12', 'queue'),
            'voisine': ('#C0392B', 'carre')}
    if kind in HAIR and back:  # vue de dos : on voit la chevelure
        hc, style = HAIR[kind]
        long_ = r * (1.95 if style == 'carre' else 1.5)
        shape(c, rrect(x - r * 1.02, hcy - r * 1.08, r * 2.04, long_, r * 0.95), hc)
        if style == 'queue':
            shape(c, oval(x, hcy + r * 0.75, r * 0.28, r * 0.5), hc)
    if kind in HAIR and not back:
        hc, style = HAIR[kind]
        hair = skia.Path()
        hair.addArc(skia.Rect.MakeLTRB(x - r * 1.02, hcy - r * 1.08, x + r * 1.02, hcy + r * 0.95), 180, 180)
        if style == 'court':
            hair.lineTo(x + r * 0.8, hcy - r * 0.45); hair.quadTo(x, hcy - r * 0.75, x - r * 0.8, hcy - r * 0.45)
        else:
            hair.lineTo(x + r * 1.0, hcy + r * 0.55); hair.lineTo(x + r * 0.72, hcy + r * 0.55)
            hair.lineTo(x + r * 0.72, hcy - r * 0.35); hair.quadTo(x, hcy - r * 0.7, x - r * 0.72, hcy - r * 0.35)
            hair.lineTo(x - r * 0.72, hcy + r * 0.55); hair.lineTo(x - r * 1.0, hcy + r * 0.55)
        hair.close()
        if style == 'queue':
            shape(c, oval(x + r * 1.05, hcy - r * 0.3, r * 0.3, r * 0.55), hc)
        shape(c, hair, hc)
    if kind == 'soldat':
        helm = skia.Path(); helm.addArc(skia.Rect.MakeLTRB(x - r * 1.1, hcy - r * 1.25, x + r * 1.1, hcy + r * 0.6), 180, 180); helm.close()
        shape(c, helm, '#4A5833')
        shape(c, rrect(x - r * 1.2, hcy - r * 0.38, r * 2.4, r * 0.16, 6), '#3B4530', 3)
    if kind == 'colonel':
        shape(c, oval(x - r * 0.15, hcy - r * 0.86, r * 1.0, r * 0.3), '#B3261E')
        c.drawCircle(x - r * 0.55, hcy - r * 0.86, r * 0.1, P('#FFD23F'))
    if kind == 'gerard':
        shape(c, oval(x + r * 0.1, hcy - r * 0.86, r * 0.95, r * 0.32), '#2C3446')
        shape(c, rrect(x + r * 0.05, hcy - r * 1.3, r * 0.12, r * 0.2, 4), '#2C3446', 3)
    if not back:
        face(c, x, hcy + r * 0.12, r, emo, kind, blink, look, mouth)
    if prop == 'lampe':
        hx, hy = hands[-1]
        shape(c, rrect(hx - 70, hy - 18, 70, 36, 8), '#333333', 4)
    if prop == 'gant':
        hx, hy = hands[1]
        c.save(); c.rotate(-10, hx, hy)
        mit = skia.Path(); mit.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(hx - h * 0.065, hy - h * 0.09, h * 0.13, h * 0.17), h * 0.06, h * 0.06))
        thumb = oval(hx - h * 0.075, hy - h * 0.02, h * 0.03, h * 0.05)
        mit = skia.Op(mit, thumb, skia.PathOp.kUnion_PathOp)
        shape(c, mit, '#D9443A')
        c.save(); c.clipPath(mit, doAntiAlias=True)
        for i in range(-4, 5):
            c.drawLine(hx + i * h * 0.025, hy - h * 0.1, hx + i * h * 0.025, hy + h * 0.1, P('#FFFFFF', 'stroke', 3, a=120))
            c.drawLine(hx - h * 0.1, hy + i * h * 0.025, hx + h * 0.1, hy + i * h * 0.025, P('#FFFFFF', 'stroke', 3, a=120))
        c.restore()
        shape(c, rrect(hx - h * 0.07, hy + h * 0.06, h * 0.14, h * 0.035, 6), '#FFFFFF', 3)
        c.restore()
    if prop == 'pantoufle':
        hx, hy = hands[1]
        c.save(); c.rotate(-25, hx, hy)
        shape(c, rrect(hx - h * 0.05, hy - h * 0.2, h * 0.1, h * 0.22, h * 0.05), '#FF8FB1')
        c.drawPath(oval(hx, hy - h * 0.13, h * 0.04, h * 0.06), P('#E8668F'))
        shape(c, oval(hx, hy - h * 0.2, h * 0.04, h * 0.035), '#FFFFFF', 3)
        c.restore()
    if prop == 'ticket':
        hx, hy = hands[1]
        c.save(); c.rotate(-15, hx, hy)
        shape(c, rrect(hx - 8, hy - h * 0.09, h * 0.13, h * 0.06, 4), '#F3E6A6', 3)
        c.drawRect(skia.Rect.MakeXYWH(hx - 8, hy - h * 0.055, h * 0.13, h * 0.012), P('#7A5A30'))
        c.restore()
    if prop == 'baguette':
        hx, hy = hands[1]
        c.save(); c.rotate(-20, hx, hy)
        shape(c, rrect(hx - 22, hy - h * 0.5, 44, h * 0.6, 22), '#E0A243')
        for k in range(4):
            c.drawLine(hx - 12, hy - h * 0.45 + k * 50, hx + 12, hy - h * 0.42 + k * 50, P('#A96F22', 'stroke', 4))
        c.restore()
    return dict(head=(x, hcy, r), hands=hands, top=hcy - r)


def caddie(c, x, y, s, fill=True, t=0):
    if fill:
        shape(c, rrect(x + 30 * s, y - 70 * s, 26 * s, 120 * s, 12 * s), '#E0A243', 4)
        shape(c, oval(x + 120 * s, y - 10 * s, 50 * s, 34 * s), '#F2D06B', 4)
        shape(c, poly([(x + 160 * s, y + 10 * s), (x + 215 * s, y - 40 * s), (x + 220 * s, y + 10 * s)]), '#F7E08A', 4)
    basket = poly([(x, y), (x + 230 * s, y), (x + 205 * s, y + 150 * s), (x + 30 * s, y + 150 * s)])
    shape(c, basket, col(ST['caddie'], 200))
    for i in range(1, 6):
        xx = x + i * 38 * s
        c.drawLine(xx, y, xx - 4 * s, y + 150 * s, P(LINE, 'stroke', 3))
    c.drawLine(x - 40 * s, y - 40 * s, x, y, P(LINE, 'stroke', LW + 2))
    c.drawLine(x + 30 * s, y + 150 * s, x + 30 * s, y + 210 * s, P(LINE, 'stroke', LW))
    c.drawLine(x + 205 * s, y + 150 * s, x + 205 * s, y + 210 * s, P(LINE, 'stroke', LW))
    for wx in (x + 40 * s, x + 195 * s):
        shape(c, oval(wx, y + 222 * s, 18 * s, 18 * s), '#333333', 3)
        a = t * 12
        c.drawLine(wx, y + 222 * s, wx + math.cos(a) * 14 * s, y + 222 * s + math.sin(a) * 14 * s, P('#AAAAAA', 'stroke', 3))


def label(c, txt, x, y, prog, color='#FFFFFF', size=64):
    """flèche « TOI » qui pointe vers le bas, pop à l'apparition"""
    if prog <= 0:
        return
    s = back_out(prog)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawLine(0, -60, 0, -10, P(LINE, 'stroke', 20)); c.drawLine(0, -60, 0, -10, P(color, 'stroke', 10))
    shape(c, poly([(-26, -26), (26, -26), (0, 8)]), color, 4)
    text(c, txt, 0, -72, size, color, LINE, 12)
    c.restore()


def pack(c, x, y, w=150, h=90):
    """pack de 6 bouteilles d'eau sous film"""
    shape(c, rrect(x, y, w, h, 12), '#BFE3F2')
    for i in range(3):
        cx = x + w * (i + 0.5) / 3
        c.drawRect(skia.Rect.MakeXYWH(cx - w / 8, y + 10, w / 4, h - 20), P('#8CCBE6'))
        shape(c, rrect(cx - 12, y - 14, 24, 20, 5), '#3F7FD1', 3)
    c.drawRect(skia.Rect.MakeXYWH(x + 8, y + h * 0.4, w - 16, h * 0.22), P('#3F7FD1'))
    c.drawLine(x + 14, y + 12, x + 30, y + h - 14, P('#FFFFFF', 'stroke', 5, a=160))


def cheese(c, x, y, r, kind=0):
    if kind == 0:  # meule
        shape(c, rrect(x - r, y - r * 0.45, 2 * r, r * 0.9, r * 0.3), '#F2C14E')
        c.drawPath(oval(x, y - r * 0.2, r * 0.95, r * 0.25), P('#F7D77A'))
        c.drawPath(oval(x, y - r * 0.2, r * 0.95, r * 0.25), P(LINE, 'stroke', 3))
    else:  # part triangle à trous
        shape(c, poly([(x - r, y + r * 0.5), (x + r, y + r * 0.5), (x + r, y - r * 0.4)]), '#F7D77A')
        for (dx, dy, rr) in ((0.4, 0.2, 0.12), (0.7, -0.05, 0.08), (0.1, 0.35, 0.07)):
            c.drawCircle(x + dx * r, y + dy * r, rr * r, P('#D9A93A'))


def bubble(c, x, y, w, h, tail, prog, fill='#FFFFFF'):
    s = back_out(prog)
    c.save(); c.translate(tail[0], tail[1]); c.scale(s, s); c.translate(-tail[0], -tail[1])
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 50, 50))
    t = poly([(x + w * 0.35, y + h - 4), (x + w * 0.55, y + h - 4), tail])
    p = skia.Op(p, t, skia.PathOp.kUnion_PathOp)
    shape(c, p, fill, 7)
    c.restore()


# ============================================================== décor métro (Partie 2)
METRO = dict(wall='#E3E7EA', ceil='#C9D2DA', seat='#2E5FA6', seat2='#244C86', floor='#7D8590',
             tunnel='#14161C', line13='#6EC4E8', pole='#C9CED4')


def metro_bg(c, t=0.0, light=1.0, zombies=True, bang=0.0, seed=1, curtain=0.0):
    """intérieur de rame vu de face : plan de ligne, fenêtres sur le tunnel, banquettes, barres"""
    M = METRO
    rnd = random.Random(seed)
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 400), P(M['wall']))
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, 430), P(M['ceil']))
    shape(c, rrect(60, 300, 960, 34, 17), '#FFFDF2' if light > 0.5 else '#8C8576', 4)
    if light > 0.5:
        c.drawRect(skia.Rect.MakeXYWH(40, 334, 1000, 40), P('#FFFDF2', a=45))
    c.drawLine(-200, 430, W + 200, 430, P(LINE, 'stroke', LW))
    # plan de ligne
    shape(c, rrect(30, 450, 1020, 80, 10), '#FFFFFF', 4)
    c.drawLine(190, 490, 1010, 490, P(M['line13'], 'stroke', 14))
    for k in range(9):
        xx = 210 + k * 98
        c.drawCircle(xx, 490, 13, P('#FFFFFF')); c.drawCircle(xx, 490, 13, P(LINE, 'stroke', 4))
    shape(c, oval(110, 490, 32, 32), M['line13'], 4)
    text(c, '13', 110, 507, 46, '#FFFFFF', LINE, 6)
    # fenêtres
    for k in range(3):
        x0 = 60 + k * 330
        r = skia.Rect.MakeXYWH(x0, 580, 300, 380)
        win = skia.Path(); win.addRRect(skia.RRect.MakeRectXY(r, 40, 40))
        c.drawPath(win, P(M['tunnel']))
        c.save(); c.clipPath(win, doAntiAlias=True)
        for j in range(3):  # câbles du tunnel
            y = 640 + j * 26 + math.sin(k + j) * 6
            c.drawLine(x0 - 20, y, x0 + 320, y + 8, P('#3A3D46', 'stroke', 6))
        if zombies:
            zombie(c, x0 + 150, 1010, 1.5, t + k * 0.9, rnd, bang=bang, mouth=0.8)
        c.drawRect(r, P('#9CC3D6', a=40))
        c.drawPath(poly([(x0 + 40, 960), (x0 + 100, 960), (x0 + 260, 580), (x0 + 200, 580)]), P('#FFFFFF', a=30))
        c.restore()
        shape(c, win, None, 8, '#9AA3AD')
        shape(c, win, None, 3)
    # banquettes
    for (x0, x1) in ((30, 520), (560, 1050)):
        shape(c, rrect(x0, 1000, x1 - x0, 230, 30), M['seat'])
        for i in range(int((x1 - x0) / 34)):
            for j in range(6):
                if (i + j) % 3 == 0:
                    c.drawCircle(x0 + 20 + i * 34 + (j % 2) * 17, 1030 + j * 34, 5, P(['#F2C14E', '#E8452C', '#6EC4E8'][(i + j) % 3]))
        shape(c, rrect(x0 - 10, 1200, x1 - x0 + 20, 80, 24), M['seat2'])
    c.drawRect(skia.Rect.MakeLTRB(-200, 1290, W + 200, H + 400), P(M['floor']))
    for k in range(220):
        c.drawCircle(rnd.uniform(-100, W + 100), rnd.uniform(1300, H + 300), rnd.uniform(2, 4), P('#6A717C'))
    c.drawLine(-200, 1290, W + 200, 1290, P(LINE, 'stroke', LW))
    # rideau de douche de la mamie (Jour 3)
    if curtain > 0:
        x0, x1 = 600, 600 + 460 * curtain
        c.drawLine(560, 560, 1060, 560, P(LINE, 'stroke', 8))
        cur = skia.Path(); cur.moveTo(x0, 560)
        n = 8
        for i in range(n + 1):
            xx = lerp(x0, x1, i / n)
            cur.lineTo(xx, 560 if i % 2 == 0 else 575)
        cur.lineTo(x1, 1290); cur.lineTo(x0, 1290); cur.close()
        shape(c, cur, '#F7C6D9')
        for i in range(1, n):
            xx = lerp(x0, x1, i / n)
            c.drawLine(xx, 580, xx, 1280, P('#E59DBB', 'stroke', 4))
        for i in range(n):  # petits canards
            xx = lerp(x0, x1, (i + 0.5) / n)
            c.drawCircle(xx, 800 + (i % 3) * 160, 14, P('#FFD23F'))


def poles(c, xs=(150, 930)):
    for x in xs:
        c.drawLine(x, -100, x, H + 300, P(LINE, 'stroke', 22))
        c.drawLine(x, -100, x, H + 300, P(METRO['pole'], 'stroke', 13))
        c.drawLine(x - 3, -100, x - 3, H + 300, P('#FFFFFF', 'stroke', 3, a=180))


def tunnel(c, t=0.0, headlights=0.0, dark=0.0):
    """tunnel vu depuis la cabine : voûte, rails qui fuient, phares au loin"""
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 400), P('#0E1016'))
    cx, cy = 540, 980
    for k in range(9, 0, -1):  # anneaux de voûte
        s = 0.12 + k * 0.11
        arch = skia.Path()
        arch.addArc(skia.Rect.MakeLTRB(cx - 620 * s, cy - 700 * s, cx + 620 * s, cy + 700 * s), 180, 180)
        arch.lineTo(cx + 620 * s, cy + 620 * s); arch.lineTo(cx - 620 * s, cy + 620 * s); arch.close()
        g = int(22 + k * 5)
        c.drawPath(arch, P(skia.Color(g, g + 2, g + 8)))
        c.drawPath(arch, P('#000000', 'stroke', 4, a=120))
    for side in (-1, 1):  # rails
        c.drawLine(cx + side * 40, cy + 60, cx + side * 380, H + 200, P('#8C9099', 'stroke', 14))
    for k in range(10):
        y = cy + 70 + (k ** 1.8) * 9
        hw = 50 + (y - cy) * 0.5
        c.drawLine(cx - hw, y, cx + hw, y, P('#3A2E24', 'stroke', 6 + k))
    if headlights > 0:
        sp = 30 + 50 * headlights
        for side in (-1, 1):
            hx = cx + side * (24 + 30 * headlights)
            gl = skia.Paint(AntiAlias=True)
            gl.setShader(skia.GradientShader.MakeRadial((hx, cy + 20), sp * 4,
                         [skia.Color(255, 246, 200, 230), skia.Color(255, 246, 200, 0)]))
            c.drawCircle(hx, cy + 20, sp * 4, gl)
            c.drawCircle(hx, cy + 20, sp * 0.45, P('#FFFFFF'))
