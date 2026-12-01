"""« La chanson coincée » — 22,6 s. Hook unique au centre + action dès la frame 0 ; l'astuce (chewing-gum) arrive tard, annoncée par
la barre « ASTUCE » ; la question finale est dite ET affichée en gros."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ('01_nez', '02_tache_aveugle', '03_passe', '04_porte', ''): sys.path.insert(0, os.path.join(HERE, '..', d))
import nez as N
import tache as TA
import porte as PO
from nez import (W, H, SC, OW_, OH_, PX, PY, HERO, OTHER, FONT, clamp, back, hero, banded_sky, hill, striped_sun, dots, BIG,
                 opath, rect, pop, CREAM, GOLD, sym, OUT, P, C, mix, rad, circle, ease, ease_out, qmark, brain, skia, X)
from tache import BGS, INK
from porte import label
from video import figure
import numpy as np, subprocess
from multiprocessing import Pool

WORK = os.path.join(HERE, '..', 'work', '07')
N.WORK = WORK; N.DUR = DUR = 22.6; FPS = 30
N.KEYS = {'CHANSON', 'COINCÉE', 'TÊTE', 'ASTUCE', "L'ARRÊTER", 'PRESQUE', 'SEMAINE', 'REFRAIN', 'CERVEAU', 'BOUCLE', 'SUITE', 'COUPER',
          'CHERCHEURS', 'MÂCHER', 'CHEWING-GUM', 'VOIX', 'CHANTE', 'QUOI'}
raw = N.load_words(); WORDS = []
for w in raw:
    if w[0] == 'QUAND' and not WORDS: continue
    if w[0] == 'QUE' and WORDS and WORDS[-1][0] == 'PRÈS':
        WORDS[-1][0] = 'PRESQUE'; WORDS[-1][2] = w[2]; continue
    w[0] = {'MACHER': 'MÂCHER'}.get(w[0], w[0]); WORDS.append(w)
for w in WORDS: w[3] = w[0] in N.KEYS
N.WORDS = WORDS
X.WORDS = [(w, s, k) for w, s, e, k, b in WORDS]
N.CHUNKS = [c for c in N.make_chunks() if c[0] >= 1.7]
TIP = 14.15; Q = 18.6
NOTE_COLS = [GOLD, '#D89AAE', '#8FC8C0', '#C8A8D8']


def note(cv, x, y, s, col, rot=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(-s * 0.45, -s * 0.3, s * 0.45, s * 0.3)), col, 5)
    cv.drawLine(s * 0.38, 0, s * 0.38, -s * 1.5, P(OUT, 255, stroke=s * 0.18 + 8)); cv.drawLine(s * 0.38, 0, s * 0.38, -s * 1.5, P(col, 255, stroke=s * 0.18))
    fl = skia.Path(); fl.moveTo(s * 0.38, -s * 1.5); fl.quadTo(s * 0.95, -s * 1.2, s * 0.8, -s * 0.7); fl.quadTo(s * 0.75, -s * 1.05, s * 0.38, -s * 1.1); fl.close()
    opath(cv, fl, col, 4); cv.restore()


def note_ring(cv, cx, cy, rx, ry, t, n=7, s=50, speed=1.6, a=255):
    for k in range(n):
        g = t * speed + k * 2 * math.pi / n
        x = cx + math.cos(g) * rx; y = cy + math.sin(g) * ry
        if a < 255: cv.saveLayerAlpha(None, a)
        note(cv, x, y, s * (0.85 + 0.15 * math.sin(g * 2)), NOTE_COLS[k % 4], 15 * math.sin(g))
        if a < 255: cv.restore()
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    pa = P(GOLD, 120, stroke=5); pa.setPathEffect(skia.DashPathEffect.Make([20, 22], -t * 60)); cv.drawPath(p, pa)


# ---------------- scènes ----------------
def s_hook(cv, t, lt):
    """Frame 0 : les notes tournent déjà en boucle autour de la tête ; le perso secoue la tête, excédé."""
    banded_sky(cv, BGS[0], -600, 2000, t); dots(cv, 71, 130, (-100, -100, W + 100, H), '#B8A8D0')
    shake = 26 * math.sin(lt * 14) * (0.6 + 0.4 * math.sin(lt * 3))
    hero(cv, t, PX + shake, 1320, 230, 'lidded', look=(0.6 * math.sin(lt * 7), -0.6))
    note_ring(cv, PX + shake, 1180, 380, 140, t, n=8, s=58, speed=2.2)


def s_astuce(cv, t, lt):
    """« Il existe une astuce pour l'arrêter » : un gros bouton STOP… caché sous un « ? »."""
    banded_sky(cv, BGS[3], -600, 2000, t); dots(cv, 73, 120, (-100, -100, W + 100, H), '#B8A8D0')
    oct_ = skia.Path(); r = 260
    for k in range(8):
        g = math.pi / 8 + k * math.pi / 4; x = PX + math.cos(g) * r; y = 1200 + math.sin(g) * r
        oct_.moveTo(x, y) if k == 0 else oct_.lineTo(x, y)
    oct_.close(); opath(cv, oct_, '#C0304A', 12)
    label(cv, PX, 1240, 'STOP', 130, CREAM)
    u = 1 - ease(clamp((lt - 0.4) / 0.6))
    if u > 0.02:
        cv.save(); cv.translate(PX, 1200); cv.scale(u, u); opath(cv, skia.Path().addCircle(0, 0, 300), '#3A2A58', 10); cv.restore()
        qmark(cv, PX, 1200, 340 * u, 8 * math.sin(t * 3), GOLD)


def s_tous(cv, t, lt):
    """« Presque tout le monde vit ça, chaque semaine » : une semaine de 7 jours, une note qui saute sur chaque jour."""
    banded_sky(cv, BGS[1], -600, 2000, t); dots(cv, 75, 120, (-100, -100, W + 100, H), '#A8C8D0')
    days = ['L', 'M', 'M', 'J', 'V', 'S', 'D']
    for k, d in enumerate(days):
        x = 120 + k * 140; y = 1350
        opath(cv, rect(x - 60, y - 70, 120, 140, 18), '#EFE6D8', 6); label(cv, x, y + 25, d, 70, INK)
        u = pop(lt, 0.15 + k * 0.25, 0.3)
        if u > 0: note(cv, x, y - 140 - 20 * abs(math.sin(t * 4 + k)), 44 * u, NOTE_COLS[k % 4])
    for k in range(6):
        x = 140 + k * 160; figure(cv, x, 1780, 60, ['#8FC8C0', '#E0B890', '#D89AAE'][k % 3])
        note(cv, x + 30, 1640 - 10 * math.sin(t * 3 + k), 26, NOTE_COLS[k % 4])


def s_refrain(cv, t, lt):
    """« juste un petit bout de refrain » : une portée ; un petit morceau surligné se répète en boucle."""
    cv.drawRect(BIG, P('#140E22')); dots(cv, 77, 100, (-100, -100, W + 100, H), '#9A8AB8')
    y0 = 1150
    for k in range(5): cv.drawLine(40, y0 + k * 40, W - 40, y0 + k * 40, P(CREAM, 200, stroke=4))
    pos = [(100, 3), (210, 1), (320, 2), (430, 0), (540, 2), (650, 1), (760, 3), (870, 2), (980, 0)]
    hl = skia.Rect.MakeLTRB(300, y0 - 140, 680, y0 + 220)
    cv.drawRoundRect(hl, 30, 30, P(GOLD, 60)); cv.drawRoundRect(hl, 30, 30, P(GOLD, 255, stroke=6))
    cur = int(lt * 4) % 4
    for i, (x, l) in enumerate(pos):
        inside = 2 <= i <= 5
        a = 255 if inside else 90
        cv.saveLayerAlpha(None, a)
        sc = 1.25 if inside and i - 2 == cur else 1.0
        note(cv, x, y0 + l * 40 + 20, 46 * sc, GOLD if inside else CREAM)
        cv.restore()
    loop = skia.Path(); loop.addArc(skia.Rect.MakeLTRB(330, y0 + 240, 650, y0 + 420), 0, 300)
    cv.drawPath(loop, P(OUT, 255, stroke=22)); cv.drawPath(loop, P(GOLD, 255, stroke=12))
    g = math.radians(300); ax, ay = 490 + 160 * math.cos(g), y0 + 330 + 90 * math.sin(g)
    ar = skia.Path(); ar.moveTo(ax - 30, ay - 30); ar.lineTo(ax + 40, ay - 5); ar.lineTo(ax - 10, ay + 40); ar.close(); opath(cv, ar, GOLD, 5)


def vinyl(cv, x, y, r, t, stuck=0.0):
    ang = t * 200 - stuck * (t * 200 % 40)
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    opath(cv, skia.Path().addCircle(0, 0, r), '#1A1426', 9)
    for k in range(5): cv.drawCircle(0, 0, r * (0.45 + k * 0.1), P('#3A3050', 255, stroke=3))
    opath(cv, skia.Path().addCircle(0, 0, r * 0.3), '#C0304A', 6); circle(cv, 0, 0, r * 0.05, CREAM)
    cv.drawLine(r * 0.32, 0, r * 0.95, 0, P('#FFFFFF', 60, stroke=10))
    cv.restore()


def s_boucle(cv, t, lt):
    """« ton cerveau rejoue en boucle, comme s'il cherchait la suite » : un disque rayé sous le cerveau ; une pièce de puzzle manque."""
    banded_sky(cv, BGS[2], -600, 2000, t); dots(cv, 79, 120, (-100, -100, W + 100, H), '#D8C0E0')
    brain(cv, PX, 620, 220, t)
    vinyl(cv, PX - 120, 1350, 300, t, stuck=1.0)
    for k in range(3):
        u = (lt * 1.4 + k / 3) % 1; cv.drawCircle(PX - 120, 1350, 320 + u * 120, P(GOLD, int(150 * (1 - u)), stroke=6))
    u = pop(lt, 1.3, 0.4)
    if u > 0:                                                    # la suite qui manque
        cv.save(); cv.translate(820, 1000); cv.scale(u, u); cv.rotate(10 * math.sin(t * 2))
        pz = skia.Path(); pz.addRect(skia.Rect.MakeLTRB(-90, -90, 90, 90)); pz.addCircle(0, -90, 34); pz.addCircle(90, 0, 34)
        pz.setFillType(skia.PathFillType.kWinding)
        cv.drawPath(pz, P(OUT, 255, stroke=10)); cv.drawPath(pz, P('#000000', 200))
        pa = P(GOLD, 255, stroke=6); pa.setPathEffect(skia.DashPathEffect.Make([18, 14], -t * 40)); cv.drawPath(pz, pa)
        qmark(cv, 0, 10, 120, 0, GOLD); cv.restore()


def s_labo(cv, t, lt):
    """« des chercheurs ont trouvé un truc tout bête » : deux chercheurs, une ampoule qui s'allume (roulement de tambour)."""
    cv.drawRect(BIG, P('#120C1C'))
    opath(cv, rect(60, 1500, W - 120, 120, 20), '#3A3050', 8)
    for k, (x, col) in enumerate(((330, '#F4EEE2'), (750, '#F4EEE2'))):
        figure(cv, x, 1500, 110, col)
        opath(cv, rect(x - 40, 1290, 80, 20, 6), '#8FC8C0', 4)
    on = lt > 1.6
    bx, by = PX, 900 + 10 * math.sin(t * 3)
    if on:
        for j in range(10):
            g = j * math.pi / 5 + t; cv.drawLine(bx + math.cos(g) * 150, by + math.sin(g) * 150, bx + math.cos(g) * 220, by + math.sin(g) * 220, P(GOLD, 255, stroke=10))
    opath(cv, skia.Path().addCircle(bx, by, 120), GOLD if on else '#6A6070', 9)
    opath(cv, rect(bx - 55, by + 100, 110, 80, 14), '#8A8AA0', 7)
    for k in range(4):                                           # fioles
        x = 180 + k * 240; opath(cv, rect(x - 30, 1400, 60, 100, 20), ['#8FC8C0', '#D89AAE', '#E0B890', '#C8A8D8'][k], 5)
        circle(cv, x, 1380 - ((t * 60 + k * 30) % 80), 10, CREAM, 180)


def s_gum(cv, t, lt):
    """L'ASTUCE : « mâcher un chewing-gum » — grosse bulle rose qui gonfle, étincelles."""
    banded_sky(cv, ['#2A1030', '#36143A', '#441A44', '#52204E', '#622858', '#723062'], -600, 2000, t)
    for k in range(16):
        g = k * math.pi / 8 + lt * 0.5
        p = skia.Path(); p.moveTo(PX, 1150); p.lineTo(PX + math.cos(g) * 2000, 1150 + math.sin(g) * 2000); p.lineTo(PX + math.cos(g + 0.12) * 2000, 1150 + math.sin(g + 0.12) * 2000); p.close()
        cv.drawPath(p, P('#FFB8D0', 22))
    u = ease_out(clamp(lt / 0.8)); r = 80 + 240 * u + 10 * math.sin(t * 6)
    opath(cv, skia.Path().addCircle(PX, 1150, r), '#F29AC0', 10)
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(PX - r * 0.7, 1150 - r * 0.7, PX + r * 0.7, 1150 + r * 0.7), 200, 50); cv.drawPath(p, P('#FFFFFF', 200, stroke=14))
    for k in range(8):
        g = k * math.pi / 4 + t; sym(cv, 'star4', PX + math.cos(g) * (r + 80), 1150 + math.sin(g) * (r + 80), 30, 0, CREAM, t)


def s_voix(cv, t, lt):
    """« Ça occupe la petite voix dans ta tête… celle qui chante » : il mâche ; dans sa tête, un mini-perso chante… puis se tait."""
    banded_sky(cv, BGS[3], -600, 2000, t); dots(cv, 81, 120, (-100, -100, W + 100, H), '#B8A8D0')
    cx, cy, s = PX, 1250, 330
    hero(cv, t, cx, cy, s, 'lidded', look=(0.3, -0.3))
    jaw = abs(math.sin(t * 9)) * 18                               # il mâche
    opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(cx - 40, cy + 0.6 * s - 10 - jaw / 2, cx + 40, cy + 0.6 * s + 14 + jaw / 2)), '#C86A8A', 5)
    quiet = clamp((lt - 1.2) / 0.8)
    bx, by = 250, 1640
    opath(cv, skia.Path().addCircle(bx, by, 170), '#F4EEE2', 8)
    for k in range(3): circle(cv, cx - 170 - k * 60, cy + 150 + k * 70, 14 + k * 6, '#F4EEE2')
    cv.save(); cv.clipPath(skia.Path().addCircle(bx, by, 160), doAntiAlias=True)
    hero(cv, t, bx, by + 30, 55, 'closed' if quiet > 0.5 else 'open', look=(0, -0.5), seed=8)
    cv.restore()
    if quiet < 1:
        cv.saveLayerAlpha(None, int(255 * (1 - quiet)))
        for k in range(4): note(cv, bx - 120 + k * 80, by - 200 - 30 * math.sin(t * 4 + k), 32, NOTE_COLS[k])
        cv.restore()
    if quiet > 0.6: label(cv, bx, by - 200, 'CHUT', 60, GOLD, int(255 * clamp((quiet - 0.6) / 0.4)))


def s_question(cv, t, lt):
    """La question, dite ET écrite en gros : « C'EST QUOI TA CHANSON ? »"""
    banded_sky(cv, ['#1E1838', '#2A2048', '#3A2A58', '#4C3466', '#5E4072', '#704C7C'], -600, 2000, t)
    dots(cv, 83, 120, (-100, -100, W + 100, H), '#D8C8E0')
    note_ring(cv, PX, 1240, 440, 170, t, n=8, s=50, speed=1.0, a=160)
    u = pop(lt, 0.6, 0.5)
    if u > 0:
        cv.save(); cv.translate(PX, 1250); cv.scale(u, u); cv.rotate(-3 + 2 * math.sin(t * 2))
        opath(cv, rect(-470, -170, 940, 340, 50), GOLD, 10)
        label(cv, 0, -30, "C'EST QUOI", 104, INK); label(cv, 0, 105, 'TA CHANSON ?', 104, INK)
        cv.restore()
    hero(cv, t, PX, 1800, 120, 'open', look=(0.0, 0.3))


SCENES = [(0.0, s_hook, None), (1.75, s_astuce, 'pan_r'), (3.7, s_tous, 'pan_d'), (6.05, s_refrain, 'pan_l'), (8.35, s_boucle, 'pan_u'),
          (11.2, s_labo, 'pan_r'), (TIP, s_gum, 'pan_d'), (15.65, s_voix, 'pan_l'), (Q, s_question, 'pan_u')]
N.SCENES = SCENES; TW = N.TW
_ds = TA._ds; N.draw_scene = _ds
PO.SCENES = SCENES


def progress(cv, t):
    if t < 1.7 or t > TIP + 0.3: return
    y = 1850; x0, x1 = 80, W - 80; fx = x0 + (x1 - x0) * TIP / DUR
    cv.drawRoundRect(skia.Rect.MakeLTRB(x0, y - 9, x1, y + 9), 9, 9, P('#000000', 120))
    cv.drawRoundRect(skia.Rect.MakeLTRB(x0, y - 9, x0 + (x1 - x0) * t / DUR, y + 9), 9, 9, P(GOLD))
    cv.drawLine(fx, y, fx, y - 90, P(OUT, 255, stroke=10)); cv.drawLine(fx, y, fx, y - 90, P(CREAM, 255, stroke=5))
    opath(cv, rect(fx - 190, y - 92, 190, 58, 10), '#C0304A', 5)
    f = skia.Font(FONT, 36); tw = f.measureText('ASTUCE'); cv.drawString('ASTUCE', fx - 95 - tw / 2, y - 50, f, P(CREAM))


def hook_title(cv, t):
    a = 1.0 if t < 1.5 else max(0.0, 1 - (t - 1.5) / 0.25)
    s = 1 + 0.04 * math.sin(t * 5)
    cv.save(); cv.translate(W / 2, N.TY - 160); cv.scale(s, s)
    for i, (txt, col, size) in enumerate((('UNE CHANSON', CREAM, 140), ('COINCÉE ?', GOLD, 175))):
        f = skia.Font(FONT, size); tw = f.measureText(txt); y = -40 + i * 175
        o = P(OUT, int(255 * a), stroke=size * 0.17); o.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawString(txt, -tw / 2 + 4, y + 8, f, o); cv.drawString(txt, -tw / 2, y, f, o); cv.drawString(txt, -tw / 2, y, f, P(col, int(255 * a)))
    cv.restore()


EVENTS = [(0.0, 'impact', 0.5)] + [(k * 0.25, 'ting', 0.35) for k in range(7)] + [(0.6, 'boing', 0.5)]
for s0, _, kind in SCENES[1:]:
    if kind in N.DIRS: EVENTS.append((s0 - TW + 0.05, 'whoosh', 0.5))
EVENTS += [(s, 'pop', 0.22) for w, s, e, k, b in WORDS if k and s > 1.7]
EVENTS += [(2.3, 'pop', 0.8), (2.4, 'ding', 0.5)] + [(3.85 + k * 0.25, 'ting', 0.4) for k in range(7)]
EVENTS += [(6.3 + k * 0.25, 'ting', 0.35) for k in range(8)] + [(8.6 + k * 0.45, 'click', 0.4) for k in range(6)] + [(9.7, 'pop', 0.6)]
EVENTS += [(11.3 + k * 0.08, 'flip', 0.25) for k in range(18)] + [(12.8, 'ding', 0.7)]
EVENTS += [(TIP, 'impact', 0.6), (TIP + 0.05, 'sparkle', 0.9), (TIP + 0.1, 'ding', 0.8), (TIP + 0.4, 'rise', 0.5)]
EVENTS += [(15.8 + k * 0.33, 'click', 0.25) for k in range(8)] + [(16.9, 'powerdown', 0.5), (Q + 0.6, 'pop', 0.9), (Q + 0.65, 'ding', 0.6)]


def frame(fi):
    t = fi / FPS
    surf = skia.Surface(OW_, OH_); cv = surf.getCanvas(); cv.scale(SC, SC)
    cv.save(); cv.translate(PX, PY); cv.rotate(0.3 * math.sin(t * 0.35)); cv.scale(1.03, 1.03); cv.translate(-PX + 8 * math.sin(t * 0.4), -PY + 8 * math.cos(t * 0.33))
    PO.scene(cv, t); cv.restore()
    cv.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(W / 2, H / 2, 1250, [C('#000000', 0), C('#000000', 0), C('#000000', 70)], [0, 0.7, 1])))
    if t < 1.75: hook_title(cv, t)
    progress(cv, t)
    if t < Q + 0.6: N.draw_text(cv, t)                           # à la fin, la grande carte remplace les sous-titres
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--preview':
        from PIL import Image
        ims = []
        for ts in sys.argv[2].split(','):
            arr = np.frombuffer(frame(int(float(ts) * FPS)), np.uint8).reshape(OH_, OW_, 4)
            ims.append(Image.fromarray(arr[..., :3]).resize((270, 480), Image.LANCZOS))
        m = Image.new('RGB', (270 * min(6, len(ims)), 480 * ((len(ims) + 5) // 6)))
        for k, im in enumerate(ims): m.paste(im, ((k % 6) * 270, (k // 6) * 480))
        m.save(sys.argv[3]); sys.exit()
    import sfx
    sfx.mix(os.path.join(WORK, 'voice.wav'), EVENTS, os.path.join(WORK, 'mix.wav'))
    out = os.path.join(HERE, 'chanson_4k.mp4'); hd = os.path.join(HERE, 'chanson_1080p.mp4')
    n = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{OW_}x{OH_}', '-r', str(FPS), '-i', '-',
                           '-i', os.path.join(WORK, 'mix.wav'),
                           '-filter_complex', '[0:v]format=yuv420p,split=2[v4][vh];[vh]scale=1080:1920:flags=lanczos[v1]',
                           '-map', '[v4]', '-map', '1:a', '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '5.1', '-preset', 'slow', '-crf', '15',
                           '-maxrate', '25M', '-bufsize', '50M', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', out,
                           '-map', '[v1]', '-map', '1:a', '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.2', '-preset', 'slow', '-crf', '14',
                           '-maxrate', '20M', '-bufsize', '40M', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', hd],
                          stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for i, b in enumerate(pool.imap(frame, range(n), chunksize=2)):
            ff.stdin.write(b)
            if i % 300 == 0: print(i, '/', n, flush=True)
    ff.stdin.close(); ff.wait()
    print('ok')
