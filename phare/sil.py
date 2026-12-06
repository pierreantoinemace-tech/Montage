"""Moteur « ombres chinoises » pour la série LE PHARE : ciels, mer, phare, silhouettes, transitions."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'survie'))
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE

NOIR = '#07050C'
OR = '#FFB45C'
ROUGE = '#FF5A3C'


def col(h, a=255):
    h = h.lstrip('#'); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mixc(a, b, u):
    a, b = a.lstrip('#'), b.lstrip('#')
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]; cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return '#' + ''.join(f'{int(lerp(x, y, clamp(u))):02X}' for x, y in zip(ca, cb))


def halo(c, x, y, r, colr, a=120, mode=skia.BlendMode.kScreen):
    if r <= 0 or a <= 0:
        return
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col(colr, int(a)), col(colr, 0)]))
    p.setBlendMode(mode)
    c.drawCircle(x, y, r, p)


def vgrad(c, rect, cols, pos=None):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, rect.top()), (0, rect.bottom())], [col(x) for x in cols], pos))
    c.drawRect(rect, p)


def blurred(c, s, fn):
    c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(s, s)))
    fn(); c.restore()


# ------------------------------------------------------------------ ciels & mer
CIELS = {
    'couchant': ['#1E0B33', '#5A1E4A', '#C2413A', '#FF8A3D', '#FFD27A'],
    'crepuscule': ['#0A0820', '#26164A', '#5B2A5E', '#B0475A', '#E9875A'],
    'nuit': ['#03030B', '#0A0C22', '#151A3A', '#232A52', '#2E3560'],
}


def ciel(c, kind='couchant', horizon=1250, soleil=True, sx=540, seed=1):
    vgrad(c, skia.Rect.MakeLTRB(-300, -300, W + 300, horizon + 5), CIELS[kind])
    if kind == 'nuit':
        rnd = random.Random(seed)
        for _ in range(90):
            c.drawCircle(rnd.uniform(-100, W + 100), rnd.uniform(-200, horizon - 100), rnd.uniform(1, 3), P('#FFFFFF', a=rnd.randint(80, 230)))
        halo(c, 820, 330, 260, '#CFD8FF', 70)
        c.drawCircle(820, 330, 70, P('#E8ECFF'))
    elif soleil:
        halo(c, sx, horizon - 40, 520, '#FFD27A', 200)
        c.drawCircle(sx, horizon - 30, 130, P('#FFE6A6'))
    if kind == 'couchant':
        for k, (y, w, a) in enumerate(((horizon - 420, 520, 60), (horizon - 300, 700, 45), (horizon - 520, 380, 40))):  # nuages longs
            c.drawPath(rrect(100 + k * 160 - w / 2 + 300, y, w, 34, 17), P('#3A1430', a=int(a * 2.4)))


def mer(c, gt, horizon=1250, kind='couchant', sx=540):
    top = {'couchant': '#2A1030', 'crepuscule': '#14102A', 'nuit': '#05060F'}[kind]
    vgrad(c, skia.Rect.MakeLTRB(-300, horizon, W + 300, H + 300), [top, '#05030A'])
    if kind != 'nuit':
        for k in range(26):  # reflets du soleil qui ondulent
            y = horizon + 14 + k * k * 1.6
            w = 60 + k * 14 + math.sin(gt * 2 + k) * 20
            c.drawPath(rrect(sx - w / 2 + math.sin(gt * 1.5 + k * 1.7) * 30, y, w, 5 + k * 0.4, 3), P('#FFC27A', a=max(0, 200 - k * 7)))
    for k in range(8):  # crêtes de vagues sombres
        y = horizon + 40 + k * 90
        p = skia.Path(); p.moveTo(-100, y)
        for x in range(-100, W + 200, 80):
            p.lineTo(x, y + math.sin(x * 0.02 + gt * 1.4 + k) * 6)
        c.drawPath(p, P('#000000', 'stroke', 3 + k, a=60))


# ------------------------------------------------------------------ phare
def phare(c, x, base, h, gt, beam=None, lamp=1.0, beam_a=1.0):
    """Silhouette du phare. beam = angle (rad) du faisceau ou None."""
    w0, w1 = h * 0.16, h * 0.10
    top = base - h
    if beam is not None and lamp > 0:
        ly = top - h * 0.06
        L = 2600
        for side in (1, -1):
            a = beam if side > 0 else beam + math.pi
            spread = 0.11
            # le faisceau « vers la caméra » est plus large quand cos ~ 0
            k = abs(math.cos(a))
            pth = poly([(x, ly), (x + math.cos(a - spread) * L * k + 1, ly + math.sin(a - spread) * 140),
                        (x + math.cos(a + spread) * L * k + 1, ly + math.sin(a + spread) * 140 + 160)])
            pp = skia.Paint(AntiAlias=True)
            pp.setShader(skia.GradientShader.MakeRadial((x, ly), L * max(0.2, k), [col('#FFF3C4', int(170 * lamp * beam_a)), col('#FFF3C4', 0)]))
            pp.setBlendMode(skia.BlendMode.kScreen)
            c.drawPath(pth, pp)
    # rocher
    c.drawPath(poly([(x - h * 0.55, base + 400), (x - h * 0.42, base - 10), (x - h * 0.2, base - 40), (x + h * 0.25, base - 30),
                     (x + h * 0.5, base + 10), (x + h * 0.65, base + 400)]), P(NOIR))
    c.drawPath(poly([(x - w0 / 2, base), (x + w0 / 2, base), (x + w1 / 2, top), (x - w1 / 2, top)]), P(NOIR))  # tour
    c.drawRect(skia.Rect.MakeLTRB(x - w1 * 0.75, top - h * 0.02, x + w1 * 0.75, top + h * 0.01), P(NOIR))  # galerie
    for k in range(7):
        xx = x - w1 * 0.7 + k * w1 * 0.233
        c.drawLine(xx, top - h * 0.02, xx, top - h * 0.055, P(NOIR, 'stroke', h * 0.006))
    c.drawLine(x - w1 * 0.75, top - h * 0.055, x + w1 * 0.75, top - h * 0.055, P(NOIR, 'stroke', h * 0.006))
    lr = skia.Rect.MakeLTRB(x - w1 * 0.4, top - h * 0.1, x + w1 * 0.4, top - h * 0.02)  # lanterne
    c.drawRect(lr, P(mixc('#1A1420', '#FFF3C4', lamp)))
    if lamp > 0:
        halo(c, x, top - h * 0.06, h * 0.22 * (0.5 + lamp), '#FFF3C4', 220 * lamp)
    for k in range(3):
        xx = lr.left() + (k + 1) * lr.width() / 4
        c.drawLine(xx, lr.top(), xx, lr.bottom(), P(NOIR, 'stroke', h * 0.005))
    c.drawPath(poly([(x - w1 * 0.55, top - h * 0.1), (x + w1 * 0.55, top - h * 0.1), (x, top - h * 0.16)]), P(NOIR))  # toit
    c.drawLine(x, top - h * 0.16, x, top - h * 0.19, P(NOIR, 'stroke', h * 0.006))
    for k in range(3):  # petites fenêtres éclairées
        yy = base - h * (0.25 + k * 0.22)
        c.drawRect(skia.Rect.MakeXYWH(x - h * 0.012, yy, h * 0.024, h * 0.04), P('#FFC874', a=int(200 * lamp)))


# ------------------------------------------------------------------ silhouettes humaines
def _membre(c, x0, y0, x1, y1, w, colr=NOIR):
    c.drawLine(x0, y0, x1, y1, P(colr, 'stroke', w))


def ik(x0, y0, x1, y1, L1, L2, bend=1):
    dx, dy = x1 - x0, y1 - y0
    d = max(1e-3, min(math.hypot(dx, dy), L1 + L2 - 0.5))
    a = math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
    base = math.atan2(dy, dx)
    kx, ky = x0 + math.cos(base - bend * a) * L1, y0 + math.sin(base - bend * a) * L1
    ex, ey = kx + math.cos(math.atan2(y1 - ky, x1 - kx)) * L2, ky + math.sin(math.atan2(y1 - ky, x1 - kx)) * L2
    return (kx, ky), (ex, ey)


def silhouette(c, x, fy, h, kind='toi', pose='debout', t=0.0, face=0, colr=NOIR, rim=None, yeux=0.0, vent=0.0,
               feet=None, hands=None, body_y=0.0):
    """feet / hands : listes de 2 points absolus (pieds, mains) résolus en cinématique inverse.
    body_y : décalage vertical du corps (montée d'une marche, respiration…)."""
    fy0 = fy
    fy = fy + body_y
    """Silhouette pleine. pose : debout, marche, court, pointe, assis_lit, couche, bras_tendus, mains_visage.
    kind : toi, pere, mere, ombre (créature de la mer). Retourne (x tête, y tête, r)."""
    r = h * (0.095 if kind != 'toi' else 0.105)
    stroke = r * 0.62
    hy = fy - h + r
    sh = hy + r * 1.55
    hip = fy - h * 0.46
    lean = {'court': 0.12, 'marche': 0.04}.get(pose, 0)
    sx = x + lean * h * (1 if face >= 0 else -1)
    ph = t * (11 if pose == 'court' else 6)
    # jambes
    if feet:
        dirn = 1 if face >= 0 else -1
        for k, (fx, fyy) in enumerate(feet):
            hx0 = x + (k - 0.5) * h * 0.05
            (kx, ky), (ex, ey) = ik(hx0, hip, fx, fyy, h * 0.25, h * 0.25, bend=dirn)  # genou vers l'avant
            _membre(c, hx0, hip, kx, ky, stroke * 1.2, colr)
            _membre(c, kx, ky, ex, ey, stroke * 1.05, colr)
            c.drawPath(oval(ex + dirn * stroke * 0.4, ey - stroke * 0.2, stroke * 0.9, stroke * 0.45), P(colr))
    elif pose in ('marche', 'court'):
        amp = 0.25 if pose == 'marche' else 0.45
        for s in (-1, 1):
            a = math.sin(ph) * amp * s
            kx, ky = x + math.sin(a) * h * 0.24, hip + h * 0.23
            _membre(c, x, hip, kx, ky, stroke * 1.2, colr)
            _membre(c, kx, ky, kx + math.sin(a - 0.3 * s) * h * 0.2, fy, stroke * 1.05, colr)
    elif pose in ('assis_lit', 'couche'):
        pass
    else:
        for s in (-1, 1):
            _membre(c, x + s * h * 0.05, hip, x + s * h * 0.07, fy, stroke * 1.15, colr)
    if pose == 'couche':
        c.drawPath(rrect(x - h * 0.55, fy - h * 0.12, h * 1.1, h * 0.12, h * 0.05), P(colr))
        c.drawCircle(x - h * 0.55, fy - h * 0.12, r * 1.1, P(colr))
        return x - h * 0.55, fy - h * 0.12, r
    # torse
    tw = h * (0.22 if kind == 'pere' else 0.17)
    if kind == 'mere':  # robe qui flotte dans le vent
        pts = [(sx - tw * 0.5, sh), (sx + tw * 0.5, sh)]
        for k in range(7):
            u = k / 6
            xx = lerp(x + tw * 0.9, x - tw * (0.9 + vent * 0.9), u) - vent * tw * 0.5 * u
            yy = fy - h * 0.08 + math.sin(t * 5 + u * 6) * h * 0.02 * (0.4 + vent)
            pts.append((xx, yy))
        c.drawPath(poly(pts), P(colr))
    else:
        c.drawPath(rrect(sx - tw / 2, sh - r * 0.2, tw, hip - sh + r * 0.4, tw * 0.3), P(colr))
    if kind == 'toi':  # capuche
        c.drawPath(oval(sx, sh - r * 0.1, tw * 0.55, r * 0.55), P(colr))
    # bras
    arms = {'debout': [(0.15, 0.95), (-0.15, 0.95)], 'marche': [(0.35 * math.sin(ph), 0.9), (-0.35 * math.sin(ph), 0.9)],
            'court': [(0.9 * math.sin(ph), 0.7), (-0.9 * math.sin(ph), 0.7)], 'pointe': [(1.45, 0.0), (-0.15, 0.95)],
            'bras_tendus': [(1.5, 0.15), (1.5, 0.3)], 'mains_visage': [(2.3, 0.0), (2.5, 0.0)], 'assis_lit': [(0.5, 0.6), (-0.3, 0.9)]}.get(pose, [(0.15, 0.95), (-0.15, 0.95)])
    if hands:
        arms = []
        for k, (tx, ty) in enumerate(hands):
            (ex, ey), (hx, hy2) = ik(sx, sh + r * 0.1, tx, ty, h * 0.19, h * 0.19, bend=(-1 if face >= 0 else 1))  # coude vers le bas
            _membre(c, sx, sh + r * 0.1, ex, ey, stroke, colr)
            _membre(c, ex, ey, hx, hy2, stroke * 0.85, colr)
            c.drawCircle(hx, hy2, stroke * 0.65, P(colr))
    for k, (a, _) in enumerate(arms):
        side = 1 if k == 0 else -1
        ang = math.pi / 2 - a * (face if face else side)
        L = h * 0.36
        ex, ey = sx + math.cos(ang) * L * 0.5, sh + math.sin(ang) * L * 0.5
        hx, hy2 = ex + math.cos(ang) * L * 0.5, ey + math.sin(ang) * L * 0.5
        _membre(c, sx, sh + r * 0.1, ex, ey, stroke, colr)
        _membre(c, ex, ey, hx, hy2, stroke * 0.85, colr)
        c.drawCircle(hx, hy2, stroke * 0.6, P(colr))
    # cou + tête
    c.drawRect(skia.Rect.MakeLTRB(sx - r * 0.35, hy + r * 0.6, sx + r * 0.35, sh + r * 0.1), P(colr))
    c.drawCircle(sx, hy, r, P(colr))
    if face:
        c.drawPath(poly([(sx + face * r * 0.9, hy - r * 0.1), (sx + face * r * 1.2, hy + r * 0.15), (sx + face * r * 0.85, hy + r * 0.3)]), P(colr))  # nez
    if kind == 'pere':
        c.drawPath(oval(sx, hy + r * 0.6, r * 0.75, r * 0.5), P(colr))  # barbe
        c.drawPath(rrect(sx - r * 1.05, hy - r * 0.85, r * 2.1, r * 0.55, r * 0.25), P(colr))  # bonnet de marin
    if kind == 'mere':
        for k in range(6):  # cheveux longs dans le vent
            a = math.sin(t * 3 + k * 0.7) * (0.25 + vent * 0.5)
            p = skia.Path(); p.moveTo(sx - r * 0.6, hy - r * 0.5 + k * r * 0.15)
            p.quadTo(sx - r * (1.6 + vent), hy + k * r * 0.25 + a * r, sx - r * (2.2 + vent * 1.5), hy + r * (0.6 + k * 0.3) + a * 2 * r)
            c.drawPath(p, P(colr, 'stroke', r * 0.28))
    if rim:
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(sx - r, hy - r, sx + r, hy + r), 200 if face <= 0 else -20, 140)
        c.drawPath(p, P(rim, 'stroke', max(2, r * 0.08), a=220))
    if yeux > 0:
        for s in (-1, 1):
            ex, ey = sx + s * r * 0.35 + face * r * 0.3, hy - r * 0.05
            halo(c, ex, ey, r * 0.9 * yeux, '#FFFFFF', 140 * yeux)
            c.drawPath(oval(ex, ey, r * 0.18 * yeux, r * 0.1 * yeux), P('#FFFFFF'))
    return sx, hy, r


# ------------------------------------------------------------------ finitions & transitions
def finition(c, gt, grain=True):
    vg = skia.Paint(AntiAlias=True)
    vg.setShader(skia.GradientShader.MakeRadial((540, 900), 1250, [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 200)], [0.5, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), vg)
    if grain:
        rnd = random.Random(int(gt * 24))
        for _ in range(500):
            c.drawRect(skia.Rect.MakeXYWH(rnd.uniform(0, W), rnd.uniform(0, H), 2, 2), P('#FFFFFF', a=rnd.randint(8, 26)))


class Ombres(S.Episode):
    """Transitions du style : 'wipe' (silhouette noire qui balaie), 'flash', 'fade' (passage au noir), 'cut', ou glissements."""
    TR = 0.36

    def frame(self, c, t):
        i = self.shot_index(t)
        kind = self.plan[i][2]
        nxt = i + 1 if i + 1 < len(self.plan) else None
        near_next = nxt is not None and t > self.cuts[nxt] - self.TR / 2
        near_prev = i > 0 and t < self.cuts[i] + self.TR / 2
        b = nxt if near_next else (i if near_prev else None)
        if b is not None and self.plan[b][2] in ('left', 'right', 'up', 'down'):
            p = ease((t - (self.cuts[b] - self.tr / 2)) / self.tr)
            if -0.01 <= p <= 1.01 and abs(t - self.cuts[b]) < self.tr / 2:
                vx, vy = {'left': (-W, 0), 'right': (W, 0), 'up': (0, -H), 'down': (0, H)}[self.plan[b][2]]
                self.draw_shot(c, b - 1, t, vx * p, vy * p)
                self.draw_shot(c, b, t, -vx * (1 - p), -vy * (1 - p))
            else:
                self.draw_shot(c, i, t, 0, 0)
        else:
            self.draw_shot(c, i, t, 0, 0)
        if b is not None:
            tb = self.cuts[b]; tk = self.plan[b][2]
            u = (t - (tb - self.TR / 2)) / self.TR
            if tk == 'wipe':
                x = lerp(-800, W + 800, u)
                c.drawPath(poly([(x - 700, -200), (x + 760, -200), (x + 640, H + 200), (x - 820, H + 200)]), P(NOIR))
            elif tk == 'fade':
                c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(255 * clamp(1 - abs(t - tb) / (self.TR / 2)))))
            elif tk == 'flash' and t >= tb:
                c.drawRect(skia.Rect.MakeWH(W, H), P('#DCE6F5', a=int(110 * clamp(1 - (t - tb) / 0.3))))
        finition(c, t)
        self.captions(c, t)
