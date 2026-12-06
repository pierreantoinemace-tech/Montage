"""Extraits de test de 4 nouveaux styles (même scène : ta mère de dos se retourne… six yeux).
python3 tests.py A|B|C|D|all   ->  style_X.mp4 (1080x1920, 8 s)
"""
import importlib.util, math, os, random, subprocess, sys, wave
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
FPS = 30
DUR = 8.0


# ------------------------------------------------------------------ outils communs
def col(h, a=255):
    h = h.lstrip('#'); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def halo(c, x, y, r, colr, a=120, mode=skia.BlendMode.kScreen):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col(colr, a), col(colr, 0)]))
    p.setBlendMode(mode)
    c.drawCircle(x, y, r, p)


def vgrad(c, rect, top, bot):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, rect.top()), (0, rect.bottom())], [col(top), col(bot)]))
    c.drawRect(rect, p)


def blurred(c, sx, sy, fn):
    c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(sx, sy)))
    fn(); c.restore()


def turn(c, x, fy, h, kind, u, gt, emo='neutre', arms='bas', after=None):
    """Personnage qui se retourne : de dos -> (écrasé) -> de face. u dans [0,1]."""
    c.save(); c.translate(x, 0)
    if u < 0.5:
        c.scale(max(0.02, 1 - 2 * u), 1); c.translate(-x, 0)
        info = D.person(c, x, fy, h, kind, emo, arms, t=gt, back=True, bob=False)
    else:
        c.scale(max(0.02, 2 * u - 1), 1); c.translate(-x, 0)
        info = D.person(c, x, fy, h, kind, emo, arms, t=gt, blink=False, bob=False)
        if after:
            after(info)
    c.restore()
    return info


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


def _raw(t):
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(skia.ColorBLACK)
    _FN(c, t)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()


def still(name, frame_fn, ts):
    from PIL import Image
    ims = []
    for t in ts:
        surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(skia.ColorBLACK); frame_fn(c, t)
        ims.append(Image.fromarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)).convert('RGB').resize((270, 480)))
    s = Image.new('RGB', (270 * len(ims), 480))
    for i, im in enumerate(ims):
        s.paste(im, (i * 270, 0))
    s.save(os.path.join(HERE, f'planche_{name}.png'))


# ================================================================== A. OMBRES CHINOISES
NOIR = '#07050C'


def sil_mere(c, x, fy, h, back=True, sway=0.0):
    """Silhouette pleine : chignon, épaules, robe."""
    r = h * 0.13
    hy = fy - h + r
    p = skia.Path()
    p.moveTo(x - h * 0.17, hy + r * 1.3)
    p.quadTo(x, hy + r * 0.7, x + h * 0.17, hy + r * 1.3)
    p.lineTo(x + h * 0.24, fy); p.lineTo(x - h * 0.24, fy); p.close()
    c.drawPath(p, P(NOIR))
    c.drawCircle(x + sway, hy, r, P(NOIR))
    c.drawCircle(x + sway + (0 if back else 0), hy - r * 0.95, r * 0.45, P(NOIR))  # chignon
    c.drawRect(skia.Rect.MakeLTRB(x - r * 0.35, hy + r * 0.6, x + r * 0.35, hy + r * 1.2), P(NOIR))  # cou
    return x + sway, hy, r


def rim(c, x, hy, r, colr='#FF9A4C', a=200):
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r, hy - r, x + r, hy + r), 200, 140)
    c.drawPath(p, P(colr, 'stroke', 5, a=a))


def couchant(c, rect):
    vgrad(c, rect, '#2B0F3A', '#FF7A3C')
    halo(c, rect.centerX(), rect.bottom() - 120, 380, '#FFD27A', 230)
    c.drawCircle(rect.centerX(), rect.bottom() - 120, 120, P('#FFE6A6'))


def a_frame(c, t):
    if t < 2.6:  # plan large : minuscule dans l'immensité
        z = 1 + 0.06 * t / 2.6
        c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
        c.drawRect(skia.Rect.MakeLTRB(-100, -100, W + 100, H + 100), P('#120A1A'))
        win = skia.Rect.MakeLTRB(120, 260, 960, 1380)
        couchant(c, win)
        for x in (400, 680):  # croisillons
            c.drawRect(skia.Rect.MakeLTRB(x - 10, 260, x + 10, 1380), P(NOIR))
        c.drawRect(skia.Rect.MakeLTRB(120, 810, 960, 830), P(NOIR))
        c.drawRect(skia.Rect.MakeLTRB(-100, 1380, W + 100, H + 100), P(NOIR))  # plan de travail
        for x, hh in ((220, 120), (300, 80), (860, 150)):  # bocaux, bouilloire
            c.drawPath(rrect(x - 35, 1380 - hh, 70, hh, 14), P(NOIR))
        lx = 540 + math.sin(t * 1.4) * 30  # lampe suspendue
        c.drawLine(540, -100, lx, 420, P(NOIR, 'stroke', 5))
        c.drawPath(poly([(lx - 90, 520), (lx + 90, 520), (lx + 40, 420), (lx - 40, 420)]), P(NOIR))
        x, hy, r = sil_mere(c, 540, 1400, 560)
        rim(c, x, hy, r)
        c.restore()
        text(c, 'ELLE NE SE RETOURNE PAS.', 540, 1640, 72, '#FFFFFF', alpha=230)
    elif t < 5.2:  # plan moyen de dos, elle se fige
        lt = t - 2.6
        c.drawRect(skia.Rect.MakeLTRB(-100, -100, W + 100, H + 100), P('#120A1A'))
        couchant(c, skia.Rect.MakeLTRB(-100, -100, W + 100, 1500))
        c.drawRect(skia.Rect.MakeLTRB(-100, 1450, W + 100, H + 100), P(NOIR))
        sway = 0 if lt > 1.2 else math.sin(lt * 9) * 6  # elle remuait… puis plus rien
        x, hy, r = sil_mere(c, 540, 2250, 1650, sway=sway)
        rim(c, x, hy, r, a=230)
        if lt > 1.6:  # la tête pivote : le liseré glisse sur le côté
            u = ease((lt - 1.6) / 0.9)
            p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r, hy - r, x + r, hy + r), lerp(200, 140, u), 140)
            c.drawPath(p, P('#FFD27A', 'stroke', 7))
        if lt > 1.0:
            text(c, '…MAMAN ?', 540, 1640, 90, '#FFFFFF', alpha=230)
    else:  # très gros plan : les yeux s'allument un à un
        lt = t - 5.2
        c.drawRect(skia.Rect.MakeLTRB(-100, -100, W + 100, H + 100), P('#0A0610'))
        halo(c, 540, 960, 900, '#FF7A3C', int(150 * (1 - clamp((lt - 2.1) / 0.6))))
        c.save(); z = 1 + 0.04 * lt; c.translate(540, 960); c.scale(z, z); c.translate(-540, -960)
        c.drawCircle(540, 900, 400, P(NOIR)); c.drawCircle(540, 440, 170, P(NOIR))
        c.drawRect(skia.Rect.MakeLTRB(330, 1150, 750, 1500), P(NOIR))
        c.drawPath(poly([(100, H + 100), (980, H + 100), (760, 1400), (320, 1400)]), P(NOIR))
        order = [(0, 1), (2, 1), (1, 1), (0, 0), (2, 0), (1, 0)]
        for i, (k, row) in enumerate(order):
            ti = 0.15 + i * 0.28
            if lt > ti:
                s = back_out((lt - ti) / 0.18)
                ex, ey = 540 + (k - 1) * 120, 840 + row * 110
                blink = 0.15 if 2.35 < lt < 2.5 else 1.0
                halo(c, ex, ey, 110, '#FFD23F', 160)
                c.drawPath(oval(ex, ey, 44 * s, 30 * s * blink), P('#FFE14D'))
                c.drawCircle(ex, ey, 12 * s * blink, P('#B3261E'))
        c.restore()
        if lt > 1.9:
            text(c, 'SIX.', 540, 1650, 150, '#FFE14D', scale=back_out((lt - 1.9) / 0.2))
    # transitions : silhouette noire qui balaie / noir
    for tc in (2.6,):
        if abs(t - tc) < 0.22:
            u = (t - tc + 0.22) / 0.44
            x = lerp(-700, W + 700, u)
            c.drawRect(skia.Rect.MakeLTRB(x - 650, -100, x + 650, H + 100), P(NOIR))
    if 5.0 < t < 5.4:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(255 * (1 - abs(t - 5.2) / 0.2))))
    if t > 7.6:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(255 * clamp((t - 7.6) / 0.3))))


def a_events():
    import sfx
    t = sfx._t(DUR)
    drone = (np.sin(2 * np.pi * 55 * t) + 0.4 * np.sin(2 * np.pi * 82.5 * t)) * 0.25 * np.minimum(1, t / 1.5)
    ev = [(0, drone, 0.7), (2.45, sfx.whoosh(0.5, 100, 900), 0.8), (3.8, 'heartbeat', 0.8), (4.6, 'heartbeat', 0.8)]
    for i in range(6):
        ev.append((5.2 + 0.15 + i * 0.28, 'ting', 0.35))
    ev += [(7.1, 'impact', 1.0)]
    return ev


# ================================================================== B. BD PAPIER
PAPIER = '#F1E6CC'
_RND = random.Random(4)
FIBRES = [(_RND.uniform(-200, 1300), _RND.uniform(-700, 3900), _RND.uniform(0.6, 2.4), _RND.randint(10, 40)) for _ in range(1600)]


def papier(c, x0, y0, x1, y1):
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P(PAPIER))
    for x, y, r, a in FIBRES:
        c.drawCircle(x, y, r, P('#7A6440', a=a))


def p4sueur(cc, info):
    x, hcy, r = info['head']
    for dx in (-0.6, 0.62):
        cc.drawPath(oval(x + dx * r, hcy - r * 0.2, r * 0.06, r * 0.1), P('#7FD3FF')); cc.drawPath(oval(x + dx * r, hcy - r * 0.2, r * 0.06, r * 0.1), P(LINE, 'stroke', 3))


def hachures(c, rect, dens=26, a=70, ang=1):
    c.save(); c.clipRect(rect)
    for k in range(-40, 80):
        x = rect.left() + k * dens
        c.drawLine(x, rect.top(), x + ang * (rect.height()), rect.bottom(), P(LINE, 'stroke', 2, a=a))
    c.restore()


def case(c, rect, draw, step):
    rnd = random.Random(step * 7 + int(rect.left()))
    c.save(); c.clipRect(rect)
    c.translate(rnd.uniform(-2, 2), rnd.uniform(-2, 2))  # traits qui « bouillonnent » (12 i/s)
    draw(c)
    c.restore()
    p = skia.Paint(Color=col(PAPIER, 70)); p.setBlendMode(skia.BlendMode.kMultiply)  # rendu aquarelle
    c.drawRect(rect, p)
    for k in range(2):
        r = rect.makeOffset(rnd.uniform(-2, 2), rnd.uniform(-2, 2))
        c.drawRect(r, P(LINE, 'stroke', 7 if k == 0 else 3))


def cartouche(c, s, x, y, w=420):
    shape(c, rrect(x, y, w, 90, 4), '#FFE58A', 5)
    text(c, s, x + 20, y + 62, 50, LINE, font='marker', align='left')


def bulle(c, s, x, y, w, h, tail, size=56):
    D.bubble(c, x, y, w, h, tail, 1.0)
    text(c, s, x + w / 2, y + h / 2 + size * 0.35, size, LINE, font='marker')


def b_page(c, gt, step):
    papier(c, -300, -700, 1400, 3900)
    r1 = skia.Rect.MakeLTRB(50, 60, 1030, 1000)
    r2 = skia.Rect.MakeLTRB(50, 1040, 520, 1880)
    r3 = skia.Rect.MakeLTRB(560, 1040, 1030, 1880)
    r4 = skia.Rect.MakeLTRB(50, 1920, 1030, 3300)

    def c1(cc):
        cc.save(); cc.translate(0, -300); cc.scale(1, 1)
        DC.salon(cc, gt)
        D.person(cc, 700, 1700, 820, 'mere', 'neutre', 'bas', t=gt, back=True)
        DC.table_diner(cc, 1600, assiettes=(400, 760))
        D.person(cc, 170, 1850, 760, 'toi', 'neutre', 'bas', t=gt, look=1)
        cc.restore()
        hachures(cc, skia.Rect.MakeLTRB(50, 760, 1030, 1000), a=55)
        cartouche(cc, 'MARDI, 19H47.', 80, 90)
        bulle(cc, 'MAMAN ? JE SUIS RENTRÉ.', 90, 230, 600, 150, (220, 520), 46)

    def c2(cc):
        cc.drawRect(r2, P('#C9B48A'))
        D.person(cc, 285, 2950, 1800, 'mere', 'neutre', 'bas', t=0, back=True, bob=False)
        hachures(cc, skia.Rect.MakeLTRB(50, 1500, 520, 1880), dens=18, a=80, ang=-1)
        text(cc, '…', 285, 1200, 120, LINE, font='marker')

    def c3(cc):
        cc.drawRect(r3, P('#9FB4C8'))
        info = D.person(cc, 795, 2950, 1800, 'toi', 'peur', 'bas', t=0, blink=False, bob=False)
        p4sueur(cc, info)
        hachures(cc, skia.Rect.MakeLTRB(560, 1650, 1030, 1880), dens=18, a=80)
        text(cc, 'GLOUPS', 795, 1150, 90, LINE, font='bangers', rot=-6)

    def c4(cc):
        cc.drawRect(r4, P('#F4E9D0'))
        for k in range(48):  # traits de vitesse
            a = k / 48 * 2 * math.pi
            cc.drawLine(540 + math.cos(a) * 380, 2500 + math.sin(a) * 380, 540 + math.cos(a) * 1300, 2500 + math.sin(a) * 1300, P(LINE, 'stroke', 6 if k % 2 else 3))
        info = D.person(cc, 540, 3700, 1700, 'mere', 'fier', 'bas', t=0, blink=False, bob=False)
        p1.monstrify(cc, info, gt, tongue=0.5)
        hachures(cc, skia.Rect.MakeLTRB(50, 3000, 1030, 3300), dens=20, a=90)
        text(cc, 'OUI, MON CHÉRI ?', 540, 2040, 100, ST['accent'], LINE, 10, font='bangers')

    for r, d in ((r1, c1), (r2, c2), (r3, c3), (r4, c4)):
        case(c, r, d, step)


def b_frame(c, t):
    step = int(t * 12)
    tq = step / 12  # animation à 12 images/s, comme du dessin à la main
    # caméra qui se pose sur chaque case, puis glisse
    keys = [(0.0, -260, 1.05), (2.2, -330, 1.0), (2.6, 500, 1.1), (4.6, 500, 1.1), (5.0, 1650, 1.25), (8.0, 1650, 1.35)]
    for (t0, y0, z0), (t1, y1, z1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = ease((t - t0) / (t1 - t0)); cy = lerp(y0, y1, u); z = lerp(z0, z1, u); break
    c.save(); c.translate(540, 960); c.scale(z, z); c.translate(-540, -960 - cy + 0)
    b_page(c, tq, step)
    c.restore()


def b_events():
    import sfx
    return [(0.1, 'flip', 0.8), (0.4, 'pop', 0.5), (2.3, sfx.whoosh(0.4, 600, 4000), 0.6), (2.7, 'pop', 0.4),
            (3.4, 'heartbeat', 0.8), (4.7, sfx.whoosh(0.4, 600, 4000), 0.6), (5.05, 'impact', 1.0), (5.1, 'boing', 0.2)]


# ================================================================== C. PAPIER DÉCOUPÉ EN PROFONDEUR
def ombre_couche(c, d, fn):
    c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.DropShadow(10 + d * 3, 16 + d * 4, 9, 9, skia.Color(0, 0, 0, 120))))
    fn(); c.restore()


def couche(c, depth, camz, camx, fn, cy=960):
    s = depth / max(0.05, depth - camz)
    c.save(); c.translate(540 - camx * s * 300, cy); c.scale(s, s); c.translate(-540, -cy)
    ombre_couche(c, depth, lambda: fn(c))
    c.restore()


def texture_carton(c, colr, rect, seed):
    c.drawRect(rect, P(colr))
    rnd = random.Random(seed)
    for _ in range(300):
        c.drawCircle(rnd.uniform(rect.left(), rect.right()), rnd.uniform(rect.top(), rect.bottom()), rnd.uniform(1, 3), P('#000000', a=18))


def c_frame(c, t):
    if t < 3.0:  # couloir : on avance à travers l'encadrement de porte
        camz = lerp(0, 1.75, ease_in(t / 3.0))
        camx = math.sin(t * 0.8) * 0.05
        def fond(cc):
            texture_carton(cc, '#3B2F4A', skia.Rect.MakeLTRB(-1500, -1500, 2600, 3400), 1)
            cc.drawRect(skia.Rect.MakeLTRB(360, 620, 720, 1300), P('#FFC874'))  # la cuisine allumée au bout
            D.person(cc, 560, 1290, 360, 'mere', 'neutre', 'bas', t=t, back=True)
        def cadre(cc):
            pth = skia.Path(); pth.addRect(skia.Rect.MakeLTRB(-1500, -1500, 2600, 3400))
            pth.addRect(skia.Rect.MakeLTRB(250, 450, 830, 1500)); pth.setFillType(skia.PathFillType.kEvenOdd)
            cc.drawPath(pth, P('#5A4566'))
            cc.drawRect(skia.Rect.MakeLTRB(250, 450, 830, 1500), P('#2B2118', 'stroke', 14))
            for k in range(3):  # cadres photo au mur
                shape(cc, rrect(-20 + k * 60, 600 + k * 260, 180, 200, 6), '#E9DCC4', 5)
        def premier(cc):
            shape(cc, rrect(-120, 1150, 260, 900, 20), '#2E7D4F', 0)  # plante
            for k in range(5):
                cc.drawPath(oval(10 + (k - 2) * 60, 1150 - k % 2 * 60, 90, 160), P('#3E9A60'))
            shape(cc, rrect(930, 900, 260, 1100, 18), '#7A4E2E', 0)  # portemanteau
        couche(c, 3.4, camz, camx, fond)
        couche(c, 2.0, camz, camx, cadre)
        couche(c, 1.2, camz, camx, premier)
        if t < 2.0:
            text(c, 'TU RENTRES.', 540, 300, 110, '#FFFFFF', LINE, 12, font='bangers')
    else:  # cuisine en couches
        lt = t - 3.0
        camz = lerp(0, 0.5, ease(lt / 2.2)) + (lerp(0, 1.05, ease_out((lt - 2.7) / 0.6)) if lt > 2.7 else 0)
        camx = 0.15 * math.sin(lt * 0.7) - 0.1
        u = clamp((lt - 1.9) / 0.6)
        flick = 1.0 if lt < 2.6 or int(t * 15) % 4 else 0.5
        def mur(cc):
            texture_carton(cc, '#E8C98F', skia.Rect.MakeLTRB(-1500, -1500, 2600, 3400), 2)
            shape(cc, rrect(620, 360, 380, 440, 10), '#26305C', 8)
            cc.drawCircle(900, 450, 40, P('#FFF3C4'))
            for k in range(6):
                shape(cc, rrect(60 + k * 85, 520, 60, 90, 8), ['#E07A5F', '#5E8C61', '#F2C14E'][k % 3], 4)  # bocaux
        def mere(cc):
            info = turn(cc, 540, 1750, 1100, 'mere', u, t, after=lambda i: p1.monstrify(cc, i, t, tongue=0.5 * clamp((lt - 2.8) / 0.4)))
        def table(cc):
            shape(cc, rrect(-300, 1520, 1700, 120, 10), '#8C5A3C', 0)
            shape(cc, rrect(-300, 1640, 1700, 700, 0), '#6F4630', 0)
            for x in (250, 780):
                shape(cc, oval(x, 1520, 150, 34), '#FFFFFF', 4)
        def chaise(cc):
            shape(cc, rrect(-60, 1300, 340, 1100, 30), '#3B2B22', 0)
            shape(cc, rrect(-20, 1360, 260, 180, 20), '#55402F', 0)
        couche(c, 4.0, camz, camx, mur)
        couche(c, 2.9, camz, camx, mere)
        couche(c, 2.2, camz, camx, table)
        couche(c, 1.35, camz, camx, chaise)
        c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(120 * (1 - flick))))
        if lt > 2.75:
            text(c, 'SES 6 YEUX.', 540, 300, 140, '#FFE14D', LINE, 14, font='bangers', scale=back_out((lt - 2.75) / 0.2))
    if t > 7.7:
        c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(255 * clamp((t - 7.7) / 0.3))))


def ease_in(x):
    x = clamp(x); return x * x * x


def c_events():
    import sfx
    return [(0.0, sfx.whoosh(3.0, 80, 500), 0.6), (2.8, sfx.whoosh(0.4, 300, 3000), 0.8), (4.3, 'heartbeat', 0.8),
            (4.9, sfx.whoosh(0.5, 200, 1500), 0.6), (5.75, 'impact', 1.0), (5.8, 'heartbeat', 0.9)]


# ================================================================== D. CAMÉRA SUBJECTIVE (POV)
def mains(c, t, phone=True, up=0.0, shake=0.0):
    y = 1720 - up * 500 + math.sin(t * 1.7) * 10
    sx = math.sin(t * 40) * shake
    for side in (-1, 1):
        x = 540 + side * (230 + up * 120) + sx
        c.drawPath(poly([(x - 120, H + 200), (x + 120, H + 200), (x + 70 * side * -1 + 60, y + 60), (x - 60 + 70 * side * -1, y + 60)]), P(ST['toi']))
        shape(c, oval(x - side * 30, y, 95, 110), ST['skin'], 6)
    if phone and up < 0.3:
        c.save(); c.translate(540 + sx, y - 140); c.rotate(-4)
        shape(c, rrect(-170, -260, 340, 520, 40), '#111111', 6)
        shape(c, rrect(-150, -235, 300, 470, 28), '#1C2430', 0)
        shape(c, rrect(-130, -120, 260, 110, 20), '#3A86FF', 0)
        text(c, "Maman : T'ES OÙ ?", 0, -50, 36, '#FFFFFF')
        text(c, '19:47', 0, -170, 54, '#FFFFFF')
        c.restore()


def paupieres(c, u):
    if u <= 0:
        return
    h = H / 2 * clamp(u)
    p = skia.Path(); p.moveTo(-50, -50); p.lineTo(W + 50, -50); p.lineTo(W + 50, h); p.quadTo(540, h + 160 * u, -50, h); p.close()
    c.drawPath(p, P('#000000'))
    p = skia.Path(); p.moveTo(-50, H + 50); p.lineTo(W + 50, H + 50); p.lineTo(W + 50, H - h); p.quadTo(540, H - h - 160 * u, -50, H - h); p.close()
    c.drawPath(p, P('#000000'))


def camera(c, t, amp=1.0):
    c.translate(540, 960); c.rotate(math.sin(t * 1.3) * 0.7 * amp); c.translate(-540, -960)
    c.translate(math.sin(t * 0.9) * 8 * amp, math.sin(t * 1.7) * 10 * amp)


def sous_titre(c, s, colr='#FFFFFF'):
    text(c, s, 540, 1250, 84, colr, LINE, 14)


def d_frame(c, t):
    if t < 2.5:  # tu entres, elle est loin, de dos
        c.save(); camera(c, t * 1.4, 1.6)
        z = 1 + 0.12 * t / 2.5
        c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
        DC.salon(c, t)
        D.person(c, 650, 1600, 600, 'mere', 'neutre', 'bas', t=t, back=True)
        DC.table_diner(c, 1520, assiettes=(400, 760))
        c.restore()
        mains(c, t)
        text(c, 'TA MÈRE NE TE RÉPOND PAS.', 540, 260, 74, '#FFFFFF', LINE, 12)
    elif t < 4.8:  # plus près, elle se fige
        lt = t - 2.5
        c.save(); camera(c, t, 1.0)
        z = 1 + 0.08 * lt
        c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
        DC.salon(c, t)
        D.person(c, 560, 2300, 1550, 'mere', 'neutre', 'bas', t=t if lt < 1.0 else 2.5 + 1.0, back=True, bob=lt < 1.0)
        c.restore()
        mains(c, t, phone=True)
        sous_titre(c, '« MAMAN ? »', ST['key'])
    else:  # coup de tête : elle est juste devant toi
        lt = t - 4.8
        c.save(); camera(c, t * 3, 2.5 if lt > 0.4 else 1.0)
        z = 1.05 + 0.1 * ease(lt / 2.5)
        c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
        DC.salon(c, t)
        info = D.person(c, 540, 2700, 2250, 'mere', 'fier', 'bas', t=t, blink=False)
        p1.monstrify(c, info, t, tongue=clamp((lt - 0.5) / 0.6) * 0.8)
        c.restore()
        mains(c, t, phone=False, up=ease_out((lt - 0.3) / 0.4), shake=8 if lt > 0.3 else 0)
        if lt > 0.5:
            text(c, 'ELLE A 6 YEUX.', 540, 300, 120, '#FFE14D', LINE, 14, scale=back_out((lt - 0.5) / 0.2))
    # transitions : clignement + coup de tête flou
    if 2.25 < t < 2.75:
        paupieres(c, 1 - abs(t - 2.5) / 0.25)
    if 7.5 < t:
        paupieres(c, clamp((t - 7.5) / 0.3))


def d_frame_flou(c, t):
    if 4.55 < t < 5.05:  # coup de tête rapide = flou de bougé horizontal
        u = 1 - abs(t - 4.8) / 0.25
        c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(60 * u, 2)))
        c.translate(-260 * u * (1 if t < 4.8 else -1), 0)
        d_frame(c, t)
        c.restore()
    else:
        d_frame(c, t)


def d_events():
    import sfx
    L = S.sfx_lib()
    ev = []
    for k in range(5):
        ev.append((0.15 + k * 0.45, L['thud'](), 0.5))  # tes pas
    ev += [(2.3, 'blink', 0.7), (3.1, 'heartbeat', 0.7), (3.9, 'heartbeat', 0.8), (4.55, sfx.whoosh(0.45, 200, 3000), 1.0),
           (5.25, 'impact', 1.0), (5.4, L['growl'](0.9), 0.6), (7.45, 'blink', 0.6)]
    return ev


# ------------------------------------------------------------------
STYLES = dict(A=(a_frame, a_events), B=(b_frame, b_events), C=(c_frame, c_events), D=(d_frame_flou, d_events))

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    mode = sys.argv[2] if len(sys.argv) > 2 else 'rendu'
    for k in (STYLES if which == 'all' else [which]):
        fn, ev = STYLES[k]
        if mode == 'planche':
            still(k, fn, [0.8, 2.6, 3.6, 4.8, 5.6, 6.8, 7.4])
        else:
            print(render(k, fn, ev()))
