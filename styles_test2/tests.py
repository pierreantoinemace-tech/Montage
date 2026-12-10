"""Extraits de test de 6 styles (même scène : ta mère de dos se retourne… six yeux).
python3 tests.py 1..6|all [planche]
"""
import importlib.util, math, os, random, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'survie'))
sys.path.insert(0, os.path.join(ROOT, 'imitateurs'))
sys.path.insert(0, os.path.join(ROOT, 'cerveau'))
import skia
import dessin as D
import decors as DC
import serie as S
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST

_spec = importlib.util.spec_from_file_location('imi1', os.path.join(ROOT, 'imitateurs', 'partie1', 'montage.py'))
p1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(p1)
FPS, DUR = 30, 8.0
T_TURN, T_REVEAL = 4.2, 5.2


def col(h, a=255):
    h = h.lstrip('#'); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def halo(c, x, y, r, colr, a=120):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col(colr, int(a)), col(colr, 0)]))
    c.drawCircle(x, y, r, p)


def vgrad(c, rect, cols):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, rect.top()), (0, rect.bottom())], [col(x) for x in cols]))
    c.drawRect(rect, p)


def turn_u(t):
    return clamp((t - T_TURN) / 0.8)


def mere_classique(c, x, fy, h, t, after=None):
    """Personnage du moteur habituel qui se retourne (pour VHS, BD, téléphone)."""
    u = turn_u(t)
    c.save(); c.translate(x, 0)
    if u < 0.5:
        c.scale(max(0.03, 1 - 2 * u), 1); c.translate(-x, 0)
        info = D.person(c, x, fy, h, 'mere', 'neutre', 'bas', t=t, back=True, bob=u == 0)
    else:
        c.scale(max(0.03, 2 * u - 1), 1); c.translate(-x, 0)
        info = D.person(c, x, fy, h, 'mere', 'fier', 'bas', t=t, blink=False, bob=False)
        if t > T_REVEAL - 0.2:
            p1.monstrify(c, info, t, tongue=clamp((t - T_REVEAL) / 0.6) * 0.7, eyes=clamp((t - T_REVEAL + 0.2) / 0.3))
    c.restore()
    return info


# ------------------------------------------------------------------ rendu
def render(name, frame_fn, events):
    from multiprocessing import Pool
    out = os.path.join(HERE, f'style_{name}.mp4')
    sil = os.path.join(HERE, f'_sil_{name}.wav'); mix = os.path.join(HERE, f'_mix_{name}.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', str(DUR), sil], check=True)
    import sfx
    sfx.mix(sil, events, mix, level=0.6)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1080x1920', '-r', str(FPS),
                            '-i', '-', '-i', mix, '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                            '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    global _FN
    _FN = frame_fn
    with Pool(4) as pool:
        for b in pool.imap(_raw, [k / FPS for k in range(int(DUR * FPS))], chunksize=4):
            enc.stdin.write(b)
    enc.stdin.close(); enc.wait()
    os.remove(sil); os.remove(mix)
    return out


_FN = None


def frame_surface(fn, t):
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(skia.ColorBLACK); fn(c, t)
    return surf


def _raw(t):
    return frame_surface(_FN, t).makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()


def still(name, fn, ts):
    from PIL import Image
    ims = [Image.fromarray(frame_surface(fn, t).makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)).convert('RGB').resize((216, 384)) for t in ts]
    s = Image.new('RGB', (216 * len(ims), 384))
    for i, im in enumerate(ims):
        s.paste(im, (i * 216, 0))
    s.save(os.path.join(HERE, f'planche_{name}.png'))


def base_events(extra=()):
    import sfx
    t = sfx._t(DUR)
    drone = (np.sin(2 * np.pi * 50 * t) + 0.4 * np.sin(2 * np.pi * 75 * t)) * 0.2 * np.minimum(1, t / 1.5)
    return [(0, drone, 0.6), (0.0, 'impact', 0.6), (3.3, 'heartbeat', 0.7), (T_TURN, sfx.whoosh(0.6, 200, 1500), 0.6),
            (T_REVEAL, 'impact', 1.0), (T_REVEAL + 0.1, 'heartbeat', 0.8)] + list(extra)


# ================================================================== 1. BONHOMME BÂTON TRACÉ EN DIRECT
PAPIER = '#F7F3EA'
ENCRE = '#1C1C22'


def trait(c, pts, prog, w=10, colr=ENCRE):
    """Dessine une polyligne jusqu'à prog (0..1) de sa longueur : le trait se trace."""
    if prog <= 0 or len(pts) < 2:
        return
    segs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    total = sum(segs) * clamp(prog)
    path = skia.Path(); path.moveTo(*pts[0])
    acc = 0
    for (a, b), L in zip(zip(pts, pts[1:]), segs):
        if acc + L >= total:
            u = (total - acc) / max(L, 1e-6)
            path.lineTo(lerp(a[0], b[0], u), lerp(a[1], b[1], u)); break
        path.lineTo(*b); acc += L
    p = P(colr, 'stroke', w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    c.drawPath(path, p)


def cercle_pts(x, y, r, n=40, a0=-90):
    return [(x + math.cos(math.radians(a0 + 360 * k / n)) * r, y + math.sin(math.radians(a0 + 360 * k / n)) * r) for k in range(n + 1)]


def baton(c, x, fy, h, t, prog=1.0, pose=0.0, cheveux=False, w=10):
    r = h * 0.13
    hy = fy - h + r
    neck, hip = hy + r, fy - h * 0.45
    parts = [cercle_pts(x, hy, r), [(x, neck), (x, hip)],
             [(x, neck + h * 0.08), (x - h * 0.2, neck + h * 0.28 - pose * h * 0.3)],
             [(x, neck + h * 0.08), (x + h * 0.2, neck + h * 0.28 - pose * h * 0.3)],
             [(x, hip), (x - h * 0.13, fy)], [(x, hip), (x + h * 0.13, fy)]]
    if cheveux:
        parts.append([(x - r, hy), (x - r * 1.1, hy + r * 1.3)]); parts.append([(x + r, hy), (x + r * 1.1, hy + r * 1.3)])
        parts.append([(x - r * 0.9, hy - r * 0.4), (x, hy - r * 1.1), (x + r * 0.9, hy - r * 0.4)])
    n = len(parts)
    for i, pts in enumerate(parts):
        trait(c, pts, clamp(prog * n - i), w)
    return x, hy, r


def s1(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-100, -100, W + 100, H + 100), P(PAPIER))
    for k in range(40):  # lignes du carnet
        c.drawLine(0, 160 + k * 46, W, 160 + k * 46, P('#B9D3E8', 'stroke', 2))
    jit = lambda k: random.Random(int(t * 12) * 7 + k).uniform(-1.5, 1.5)  # trait qui « vit » à 12 i/s
    c.save(); c.translate(jit(1), jit(2))
    z = 1.55 + 0.12 * clamp((t - 2.5) / 2.5) + (0.35 if t > T_REVEAL else 0) * ease((t - T_REVEAL) / 0.3)
    c.translate(540, 1150); c.scale(z, z); c.translate(-470, -1250)
    pr = clamp(t / 1.4)
    trait(c, [(80, 1500), (1000, 1500)], pr * 1.5, 8)  # sol
    trait(c, [(700, 1500), (700, 1260), (1000, 1260), (1000, 1500)], pr * 1.3 - 0.2, 8)  # plan de travail
    trait(c, [(760, 1260), (760, 1200), (840, 1200), (840, 1260)], pr * 1.3 - 0.4, 6)  # casserole
    for k in range(3):  # vapeur
        trait(c, [(790 + k * 15, 1180 - j * 30 + math.sin(t * 3 + j + k) * 8) for j in range(4)], pr * 2 - 1, 4, '#8A8A96')
    trait(c, [(140, 1500), (140, 760), (360, 760), (360, 1500)], pr * 1.4 - 0.1, 8)  # porte
    baton(c, 250, 1500, 520, t, clamp((t - 0.6) / 0.9))  # toi
    u = turn_u(t)
    mx = 620
    sc = abs(1 - 2 * u) if u < 1 else 1
    c.save(); c.translate(mx, 0); c.scale(max(0.05, sc), 1); c.translate(-mx, 0)
    hx, hy, r = baton(c, mx, 1500, 620, t, clamp((t - 0.3) / 1.1), cheveux=True)
    c.restore()
    if t > T_REVEAL - 0.15:  # six yeux tracés à l'encre rouge
        for i in range(6):
            ex, ey = hx + (i % 3 - 1) * r * 0.42, hy - r * 0.25 + (i // 3) * r * 0.45
            trait(c, cercle_pts(ex, ey, r * 0.16, 16), clamp((t - T_REVEAL - i * 0.06) / 0.15), 7, '#C0281E')
            if t > T_REVEAL + i * 0.06 + 0.15:
                c.drawCircle(ex, ey, r * 0.06, P('#C0281E'))
        trait(c, [(hx - r * 0.5, hy + r * 0.55), (hx, hy + r * 0.75), (hx + r * 0.5, hy + r * 0.55)], clamp((t - T_REVEAL - 0.4) / 0.2), 7, '#C0281E')
    c.restore()
    # la main qui dessine (crayon) au début
    if t < 1.6:
        px, py = lerp(200, 800, t / 1.6), 1300 + math.sin(t * 9) * 80
        c.save(); c.translate(px, py); c.rotate(35)
        c.drawPath(rrect(-14, -200, 28, 200, 6), P('#F2C14E')); c.drawPath(poly([(-14, 0), (14, 0), (0, 40)]), P('#E9C9A0'))
        c.drawPath(poly([(-5, 28), (5, 28), (0, 40)]), P(ENCRE))
        c.restore()
    text(c, 'MAMAN ?', 540, 320, 120, ENCRE, font='marker') if t < T_REVEAL else text(c, 'ELLE A 6 YEUX.', 540, 320, 110, '#C0281E', font='marker')
    if t > 7.3:  # coup de gomme : la page s'efface
        u = ease((t - 7.3) / 0.6)
        c.drawRect(skia.Rect.MakeLTRB(-100, -100, lerp(-100, W + 100, u), H + 100), P(PAPIER))


def e1():
    import sfx
    pencil = lambda d: sfx._bp(sfx.rng.standard_normal(int(d * sfx.SR)), 2500, 7000) * 0.5
    return base_events([(0.0, pencil(1.6), 0.5), (T_REVEAL - 0.1, pencil(0.6), 0.6), (7.3, sfx.whoosh(0.5, 800, 4000), 0.6)])


# ================================================================== 2. PÂTE À MODELER
def boule(c, x, y, rx, ry, colr, shade=0.35, seed=0):
    p = skia.Paint(AntiAlias=True)
    light = '#' + ''.join(f'{min(255, int(int(colr[i:i + 2], 16) * 1.25 + 20)):02X}' for i in (1, 3, 5))
    dark = '#' + ''.join(f'{int(int(colr[i:i + 2], 16) * (1 - shade)):02X}' for i in (1, 3, 5))
    p.setShader(skia.GradientShader.MakeRadial((x - rx * 0.35, y - ry * 0.4), max(rx, ry) * 1.5, [col(light), col(colr), col(dark)], [0.0, 0.45, 1.0]))
    c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), p)
    rnd = random.Random(seed)
    if seed:  # empreinte de doigt
        fx, fy = x + rnd.uniform(-rx, rx) * 0.4, y + rnd.uniform(-ry, ry) * 0.4
        for k in range(5):
            r = 8 + k * 7
            pa = skia.Path(); pa.addArc(skia.Rect.MakeLTRB(fx - r, fy - r * 0.8, fx + r, fy + r * 0.8), 200, 140)
            c.drawPath(pa, P('#000000', 'stroke', 2, a=22))
    c.drawOval(skia.Rect.MakeLTRB(x - rx * 0.5, y - ry * 0.75, x - rx * 0.1, y - ry * 0.5), P('#FFFFFF', a=70))  # reflet


def perso_pate(c, x, fy, s, colr, t, dos=False, cheveux=None, melt=0.0, yeux6=0.0, seed=1):
    boule(c, x - 40 * s, fy - 40 * s, 38 * s, 45 * s, '#3B3F52', seed=seed)  # jambes
    boule(c, x + 40 * s, fy - 40 * s, 38 * s, 45 * s, '#3B3F52')
    boule(c, x, fy - 200 * s, 120 * s, 140 * s, colr, seed=seed + 1)  # corps
    hy = fy - 420 * s
    if cheveux:
        boule(c, x, hy - 10 * s, 128 * s, 120 * s, cheveux)
    boule(c, x, hy + (melt * 60 * s), 110 * s, 110 * s * (1 + melt * 0.35), '#F2D6C2', seed=seed + 2)  # tête (elle « fond »)
    if cheveux and dos:
        boule(c, x, hy, 115 * s, 112 * s, cheveux, seed=seed + 3)
    if melt > 0:  # coulures de pâte
        for k in range(4):
            dx = (k - 1.5) * 50 * s
            c.drawPath(rrect(x + dx - 12 * s, hy + 80 * s, 24 * s, melt * (60 + k * 25) * s, 12 * s), P('#E6C5AE'))
    if not dos:
        if yeux6 > 0:
            for i in range(6):
                ex, ey = x + (i % 3 - 1) * 40 * s, hy - 25 * s + (i // 3) * 40 * s + melt * 40 * s
                boule(c, ex, ey, 16 * s * back_out(yeux6), 14 * s * back_out(yeux6), '#FFE14D', 0.25)
                c.drawCircle(ex, ey, 6 * s * yeux6, P('#8A1E12'))
        else:
            for sd in (-1, 1):
                boule(c, x + sd * 35 * s, hy - 5 * s, 16 * s, 18 * s, '#FFFFFF', 0.15)
                c.drawCircle(x + sd * 35 * s, hy - 2 * s, 7 * s, P('#1C1C22'))
        c.drawPath(oval(x, hy + 55 * s + melt * 60 * s, 30 * s, 12 * s + melt * 25 * s), P('#7A2E2A'))
    return hy


def s2(c, t):
    tq = math.floor(t * 12) / 12  # stop-motion 12 i/s
    rnd = random.Random(int(t * 12))
    c.save(); c.translate(rnd.uniform(-2, 2), rnd.uniform(-2, 2))
    c.drawRect(skia.Rect.MakeLTRB(-100, -100, W + 100, 1350), P('#C7D8C2'))  # mur en pâte
    for k in range(60):
        r2 = random.Random(k)
        c.drawCircle(r2.uniform(0, W), r2.uniform(0, 1350), r2.uniform(4, 14), P('#B7CBB2', a=120))
    c.drawRect(skia.Rect.MakeLTRB(-100, 1350, W + 100, H + 100), P('#C9A27A'))
    for k in range(8):
        c.drawLine(-100, 1400 + k * 70, W + 100, 1400 + k * 70, P('#B48D66', 'stroke', 6))
    boule(c, 900, 1150, 230, 90, '#E9E4DA', seed=5)  # plan de travail
    boule(c, 900, 1050, 90, 50, '#8A8F98', seed=6)  # casserole
    z = 1 + (0.3 * ease((t - T_REVEAL) / 0.3) if t > T_REVEAL else 0.06 * clamp(t / 4))
    c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    perso_pate(c, 250, 1900, 1.7, '#3D6FA8', tq, seed=10)
    u = turn_u(tq)
    sc = abs(1 - 2 * u) if u < 1 else 1
    c.save(); c.translate(700, 0); c.scale(max(0.05, sc), 1); c.translate(-700, 0)
    melt = clamp((tq - T_REVEAL - 0.4) / 1.5)
    perso_pate(c, 700, 1800, 2.0, '#E07A5F', tq, dos=u < 0.5, cheveux='#6B3F2A', melt=melt,
               yeux6=clamp((tq - T_REVEAL) / 0.3) if u >= 0.5 else 0, seed=20)
    c.restore()
    c.restore()
    text(c, 'MAMAN ?', 540, 300, 130, '#FFFFFF', '#5A3E2B', 14, font='bangers') if t < T_REVEAL else text(c, 'ELLE FOND…', 540, 300, 130, '#FFE14D', '#5A3E2B', 14, font='bangers')


def e2():
    import sfx
    squish = lambda: sfx._lp(sfx.rng.standard_normal(int(0.25 * sfx.SR)), 600) * np.exp(-sfx._t(0.25) * 10) * 3
    return base_events([(T_REVEAL + 0.4, squish(), 0.8), (T_REVEAL + 0.9, squish(), 0.7), (T_REVEAL + 1.4, squish(), 0.6)])


# ================================================================== 3. CASSETTE VHS
def scene_cartoon(c, t):
    DC.salon(c, t)
    D.person(c, 230, 1850, 700, 'toi', 'peur' if t > T_REVEAL else 'neutre', 'bas', t=t)
    z = 1 + (0.25 * ease((t - T_REVEAL) / 0.2) if t > T_REVEAL else 0)
    c.save(); c.translate(640, 1100); c.scale(z, z); c.translate(-640, -1100)
    mere_classique(c, 640, 1800, 900, t)
    c.restore()
    DC.table_diner(c, 1650, assiettes=(500, 860))


def s3(c, t):
    surf = frame_surface(scene_cartoon, t)
    img = surf.makeImageSnapshot()
    glitch = 1.0 if (T_REVEAL - 0.1 < t < T_REVEAL + 0.5) else 0.15
    off = 6 + 18 * glitch
    for k, (m, dx) in enumerate((((1, 0, 0), -off), ((0, 1, 0), 0), ((0, 0, 1), off))):
        mat = [m[0], 0, 0, 0, 0, 0, m[1], 0, 0, 0, 0, 0, m[2], 0, 0, 0, 0, 0, 1, 0]
        p = skia.Paint(ColorFilter=skia.ColorFilters.Matrix(mat))
        p.setBlendMode(skia.BlendMode.kPlus if k else skia.BlendMode.kSrcOver)
        c.drawImage(img, dx, 0, skia.SamplingOptions(), p)
    # désaturation + teinte VHS
    sat = skia.Paint(Color=skia.Color(90, 80, 100, 110)); sat.setBlendMode(skia.BlendMode.kSaturation)
    c.drawRect(skia.Rect.MakeWH(W, H), sat)
    c.drawRect(skia.Rect.MakeWH(W, H), P('#1A2A20', a=40))
    for y in range(0, H, 6):  # lignes de balayage
        c.drawLine(0, y, W, y, P('#000000', 'stroke', 2, a=50))
    rnd = random.Random(int(t * 30))
    band = (t * 380) % (H + 300) - 150  # bande de tracking qui descend
    c.drawRect(skia.Rect.MakeLTRB(0, band, W, band + 60 + 80 * glitch), P('#FFFFFF', a=int(30 + 60 * glitch)))
    for _ in range(int(20 + 200 * glitch)):
        y = rnd.uniform(0, H)
        c.drawRect(skia.Rect.MakeXYWH(rnd.uniform(-100, W), y, rnd.uniform(40, 400), 3), P('#FFFFFF', a=rnd.randint(30, 120)))
    # incrustations
    text(c, '▶ LECTURE', 70, 160, 64, '#FFFFFF', align='left', font='anton')
    s = int(t + 194)
    text(c, f'03:{s // 60:02d}:{s % 60:02d}', 1010, 160, 64, '#FFFFFF', align='right')
    text(c, '12 JUIL. 1996', 70, 1830, 58, '#FFFFFF', align='left')
    if t > T_REVEAL:  # bandeau d'alerte
        c.drawRect(skia.Rect.MakeLTRB(0, 1560, W, 1680), P('#C0281E'))
        msg = 'ALERTE : NE REGARDEZ PAS SES YEUX — NE REGARDEZ PAS SES YEUX — '
        x0 = 1100 - (t - T_REVEAL) * 700
        text(c, msg * 3, x0, 1640, 60, '#FFFFFF', align='left')
    else:
        text(c, 'MAMAN ?', 540, 420, 110, '#FFFFFF', '#000000', 10)
    if 7.6 < t:  # coupure de la cassette
        c.drawRect(skia.Rect.MakeWH(W, H), P('#1A3AFF', a=int(255 * clamp((t - 7.6) / 0.1))))
        text(c, 'PAS DE SIGNAL', 540, 980, 90, '#FFFFFF')


def e3():
    import sfx
    hiss = sfx._lp(sfx.rng.standard_normal(int(DUR * sfx.SR)), 6000) * 0.12
    glitch = sfx._bp(sfx.rng.standard_normal(int(0.6 * sfx.SR)), 800, 6000) * (sfx.rng.random(int(0.6 * sfx.SR)) > 0.6) * 2
    bip = np.sin(2 * np.pi * 1000 * sfx._t(1.0)) * 0.3
    return base_events([(0, hiss, 0.5), (T_REVEAL - 0.1, glitch, 0.9), (T_REVEAL + 0.3, bip, 0.4), (7.6, bip, 0.5)])


# ================================================================== 4. FEUILLETON DE CHATS
def chat(c, x, fy, s, colr, t, dos=False, tablier=False, yeux='normal', look=0, bob=True):
    by = fy - (abs(math.sin(t * 3)) * 6 * s if bob else 0)
    boule(c, x, by - 190 * s, 120 * s, 150 * s, colr)  # corps
    if tablier and not dos:
        c.drawPath(rrect(x - 75 * s, by - 280 * s, 150 * s, 200 * s, 30 * s), P('#FFFFFF', a=230))
    c.drawPath(rrect(x + 90 * s, by - 120 * s, 150 * s, 34 * s, 17 * s), P(colr))  # queue
    hy = by - 400 * s
    for sd in (-1, 1):  # oreilles
        c.drawPath(poly([(x + sd * 50 * s, hy - 70 * s), (x + sd * 115 * s, hy - 170 * s), (x + sd * 125 * s, hy - 30 * s)]), P(colr))
        c.drawPath(poly([(x + sd * 70 * s, hy - 70 * s), (x + sd * 110 * s, hy - 140 * s), (x + sd * 112 * s, hy - 55 * s)]), P('#F2A7B5'))
    boule(c, x, hy, 130 * s, 115 * s, colr)
    if dos:
        return hy
    if yeux == 'normal':
        for sd in (-1, 1):
            boule(c, x + sd * 48 * s + look * 8 * s, hy - 10 * s, 26 * s, 30 * s, '#FFFFFF', 0.1)
            c.drawPath(oval(x + sd * 48 * s + look * 14 * s, hy - 6 * s, 10 * s, 20 * s), P('#1C1C22'))
    else:  # le méchant : yeux jaunes brillants, six
        for i in range(6):
            ex, ey = x + (i % 3 - 1) * 48 * s, hy - 35 * s + (i // 3) * 42 * s
            halo(c, ex, ey, 45 * s, '#FFE14D', 120)
            c.drawPath(oval(ex, ey, 18 * s, 16 * s), P('#FFE14D'))
            c.drawPath(oval(ex, ey, 4 * s, 13 * s), P('#1C1C22'))
    c.drawPath(poly([(x - 12 * s, hy + 35 * s), (x + 12 * s, hy + 35 * s), (x, hy + 50 * s)]), P('#F27E9B'))  # truffe
    for sd in (-1, 1):  # moustaches
        for k in range(3):
            c.drawLine(x + sd * 40 * s, hy + 45 * s + k * 10 * s, x + sd * 150 * s, hy + 30 * s + k * 22 * s, P('#FFFFFF', 'stroke', 3 * s))
    return hy


def s4(c, t):
    vgrad(c, skia.Rect.MakeLTRB(-100, -100, W + 100, 1350), ['#F6D6B8', '#F2C9A2'])
    for k in range(-1, 12):  # papier peint à pois
        for j in range(8):
            c.drawCircle(k * 110 + (55 if j % 2 else 0), 80 + j * 160, 14, P('#EFB98C'))
    c.drawRect(skia.Rect.MakeLTRB(-100, 1350, W + 100, H + 100), P('#B9825A'))
    boule(c, 880, 1260, 220, 80, '#E9E4DA')
    boule(c, 880, 1170, 80, 40, '#8A8F98')
    z = 1 + (0.3 * ease((t - T_REVEAL) / 0.3) if t > T_REVEAL else 0.05 * clamp(t / 4))
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    chat(c, 250, 1950, 1.5, '#F2A65A', t, look=1 if t < T_REVEAL else 0)  # toi, petit chat roux
    u = turn_u(t)
    sc = abs(1 - 2 * u) if u < 1 else 1
    c.save(); c.translate(700, 0); c.scale(max(0.05, sc), 1); c.translate(-700, 0)
    chat(c, 700, 1850, 1.9, '#8E8E9A', t, dos=u < 0.5, tablier=True, yeux='mechant' if t > T_REVEAL - 0.1 else 'normal', bob=u == 0)
    c.restore()
    c.restore()
    if t < T_REVEAL:
        D.bubble(c, 90, 160, 900, 260, (300, 520), clamp(t / 0.3))
        text(c, '« MAMAN, ON MANGE QUOI ? »', 540, 320, 70, LINE, font='bangers')
    else:
        text(c, 'MIAOU ?!', 540, 320, 170, '#FFE14D', '#5A2E1E', 16, font='bangers', scale=back_out((t - T_REVEAL) / 0.2))


def e4():
    import sfx
    miaou = lambda f0: np.sin(2 * np.pi * np.cumsum(np.interp(np.arange(int(0.5 * sfx.SR)), [0, 0.25 * sfx.SR, 0.5 * sfx.SR], [f0, f0 * 1.5, f0 * 0.8])) / sfx.SR) * sfx._env(int(0.5 * sfx.SR), 0.05, 0.2) * 0.4
    return base_events([(0.6, miaou(500), 0.6), (T_REVEAL + 0.3, miaou(300), 0.9)])


# ================================================================== 5. BD / MANGA QUI DÉBORDE
def trame(c, rect, step=14, r=3, a=90):
    c.save(); c.clipRect(rect)
    for y in range(int(rect.top()), int(rect.bottom()), step):
        for x in range(int(rect.left()) + (step // 2 if (y // step) % 2 else 0), int(rect.right()), step):
            c.drawCircle(x, y, r, P('#000000', a=a))
    c.restore()


def gris(c, rect):
    p = skia.Paint(Color=skia.Color(128, 128, 128, 255)); p.setBlendMode(skia.BlendMode.kSaturation)
    c.drawRect(rect, p)


def s5(c, t):
    step = int(t * 12)
    tq = step / 12
    c.drawRect(skia.Rect.MakeLTRB(-100, -100, W + 100, H + 100), P('#FAFAF7'))
    r1 = skia.Rect.MakeLTRB(40, 60, 1040, 720)
    r2 = skia.Rect.MakeLTRB(40, 760, 520, 1300)
    r3 = skia.Rect.MakeLTRB(560, 760, 1040, 1300)
    r4 = skia.Rect.MakeLTRB(40, 1340, 1040, 1880)
    show = [r1, r2 if t > 1.6 else None, r3 if t > 3.0 else None, r4 if t > T_REVEAL - 0.4 else None]

    def case(rect, fn, shake=0):
        if rect is None:
            return
        c.save(); c.clipRect(rect)
        c.drawRect(rect, P('#FFFFFF'))
        fn()
        gris(c, rect)
        c.restore()
        rr = random.Random(step + int(rect.left()))
        c.drawRect(rect.makeOffset(rr.uniform(-1.5, 1.5), rr.uniform(-1.5, 1.5)), P('#000000', 'stroke', 8))

    def c1():
        c.save(); c.translate(0, -950)
        DC.salon(c, tq)
        D.person(c, 250, 1700, 600, 'toi', 'neutre', 'bas', t=tq)
        mere_classique(c, 700, 1650, 650, tq)
        c.restore()
        trame(c, skia.Rect.MakeLTRB(40, 520, 1040, 720))
        D.bubble(c, 70, 90, 480, 150, (220, 360), 1.0)
        text(c, 'MAMAN ?', 310, 190, 70, '#000000', font='bangers')

    def c2():
        c.save(); c.translate(280 - 700 * 1.0, 0)
        mere_classique(c, 700, 2000, 1300, min(tq, T_TURN - 0.01))
        c.restore()
        trame(c, r2, 10, 2, 70)
        text(c, '…', 280, 880, 110, '#000000', font='bangers')

    def c3():
        for k in range(30):  # lignes de vitesse
            a = k / 30 * 2 * math.pi
            c.drawLine(800 + math.cos(a) * 160, 1030 + math.sin(a) * 160, 800 + math.cos(a) * 600, 1030 + math.sin(a) * 600, P('#000000', 'stroke', 3))
        D.person(c, 800, 1700, 950, 'toi', 'choc', 'bas', t=0, blink=False, bob=False)
        text(c, 'GLOUPS', 800, 860, 80, '#000000', font='bangers', rot=-6)

    def c4():
        for k in range(48):
            a = k / 48 * 2 * math.pi
            c.drawLine(540 + math.cos(a) * 300, 1600 + math.sin(a) * 300, 540 + math.cos(a) * 1200, 1600 + math.sin(a) * 1200, P('#000000', 'stroke', 5 if k % 2 else 2))

    case(show[0], c1); case(show[1], c2); case(show[2], c3); case(show[3], c4)
    if t > T_REVEAL - 0.4:  # la mère SORT de la case : elle déborde sur les autres
        g = clamp((t - T_REVEAL + 0.4) / 0.5)
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(0, lerp(1340, 600, ease(g)), W, H))
        c.translate(540, 1600); s = lerp(0.9, 1.25, ease(g)); c.scale(s, s); c.translate(-540, -1600)
        info = D.person(c, 540, 2500, 1500, 'mere', 'fier', 'tend', t=tq, blink=False, bob=False)
        p1.monstrify(c, info, tq, tongue=0.6)
        c.restore()
        gris(c, skia.Rect.MakeLTRB(0, lerp(1340, 600, ease(g)), W, H))
        c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), P('#FFFFFF', a=0))
        for k in range(6):  # ses yeux restent en jaune : seule couleur de la page
            pass
        text(c, 'OUI, MON CHÉRI ?', 540, 1830, 90, '#000000', '#FFFFFF', 12, font='bangers')
        # touche de couleur : six yeux jaunes recolorés par-dessus
        x, hcy, r = info['head']
        hy2 = lerp(1600, 1600, 0) + (hcy - 1600) * s
        cx = 540 + (x - 540) * s
        rr = r * s
        cy = hy2 + rr * 0.12
        for row in range(2):
            for k in (-1, 0, 1):
                ex, ey = cx + k * rr * 0.3, cy - rr * 0.32 + row * rr * 0.3
                if ey > lerp(1340, 600, ease(g)):
                    c.drawPath(oval(ex, ey, rr * 0.12, rr * 0.1), P('#FFE14D'))
                    c.drawCircle(ex, ey, rr * 0.045, P('#B3261E'))


def e5():
    import sfx
    return base_events([(0.1, 'flip', 0.7), (1.6, 'pop', 0.5), (3.0, 'pop', 0.5), (T_REVEAL - 0.4, sfx.whoosh(0.5, 300, 3000), 0.8)])


# ================================================================== 6. À TRAVERS L'ÉCRAN DU TÉLÉPHONE
def pastel(c, rect):
    p = skia.Paint(Color=skia.Color(255, 235, 245, 70)); p.setBlendMode(skia.BlendMode.kScreen)
    c.drawRect(rect, p)


def s6(c, t):
    shake = (math.sin(t * 60) * 10 if t > T_REVEAL else math.sin(t * 2) * 3)
    c.save(); c.translate(shake, math.cos(t * 1.7) * 4)
    # ce que filme la caméra
    c.save(); c.translate(540, 1000); z = 1.0 + 0.05 * t + (0.4 * ease((t - T_REVEAL) / 0.25) if t > T_REVEAL else 0)
    c.scale(z, z); c.translate(-540, -1000)
    DC.salon(c, t)
    mere_classique(c, 560, 1900, 1100, t)
    DC.table_diner(c, 1700, assiettes=(300, 800))
    c.restore()
    pastel(c, skia.Rect.MakeWH(W, H))
    c.restore()
    # interface caméra
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 200), P('#000000', a=140))
    c.drawRect(skia.Rect.MakeLTRB(0, 1660, W, H), P('#000000', a=170))
    c.drawCircle(80, 130, 16, P('#FF3B30', a=255 if int(t * 2) % 2 == 0 else 80))
    s = int(t)
    text(c, f'00:{s:02d}', 110, 145, 46, '#FFFFFF', align='left')
    c.drawCircle(540, 1790, 70, P('#FFFFFF', 'stroke', 10)); c.drawPath(rrect(510, 1760, 60, 60, 12), P('#FF3B30'))
    text(c, '1×', 900, 1800, 46, '#FFFFFF')
    fx, fy = 560, 900  # carré de mise au point
    fs = 160 + (20 * math.sin(t * 8) if t < 1 else 0)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        c.drawLine(fx + sx * fs, fy + sy * fs, fx + sx * fs - sx * 40, fy + sy * fs, P('#FFD23F', 'stroke', 5))
        c.drawLine(fx + sx * fs, fy + sy * fs, fx + sx * fs, fy + sy * fs - sy * 40, P('#FFD23F', 'stroke', 5))
    # la notification qui contredit ce qu'on voit
    tn = 2.3
    if t > tn:
        u = ease_out((t - tn) / 0.35)
        y = lerp(-200, 230, u)
        c.drawPath(rrect(40, y, 1000, 190, 40), P('#F4F4F8', a=240))
        c.drawPath(rrect(70, y + 30, 120, 120, 28), P('#34C759'))
        text(c, '💬', 130, y + 115, 60, '#FFFFFF') if False else text(c, 'SMS', 130, y + 105, 40, '#FFFFFF')
        text(c, 'MAMAN', 220, y + 75, 44, '#1C1C22', align='left')
        text(c, "Je suis encore au travail, j'arrive à 22h ❤", 220, y + 140, 36, '#3A3A44', align='left') if False else \
            text(c, "JE SUIS ENCORE AU TRAVAIL, J'ARRIVE À 22H", 220, y + 140, 34, '#3A3A44', align='left')
    if t < tn:
        text(c, 'MAMAN ?', 540, 420, 110, '#FFFFFF', '#000000', 10)
    if t > T_REVEAL:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#FF2A2A', a=int(40 * abs(math.sin(t * 6)))))
    if t > 7.5:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(255 * clamp((t - 7.5) / 0.2))))


def e6():
    import sfx
    return base_events([(0.1, 'beep', 0.4), (2.3, 'ding', 0.6), (2.45, 'pop', 0.5), (7.5, sfx.click(0.05), 1.0)])


STYLES = {'1': (s1, e1), '2': (s2, e2), '3': (s3, e3), '4': (s4, e4), '5': (s5, e5), '6': (s6, e6)}

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    mode = sys.argv[2] if len(sys.argv) > 2 else 'rendu'
    for k in (STYLES if which == 'all' else [which]):
        fn, ev = STYLES[k]
        if mode == 'planche':
            still(k, fn, [0.4, 1.8, 3.5, 4.6, 5.6, 7.0])
        else:
            print(render(k, fn, ev()))
