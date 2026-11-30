"""« Ta vraie voix » — 23 s. Hook unique au centre + action dès la frame 0 ; test (oreilles bouchées) à la fin, annoncé par la barre « TEST » ;
appel au partage (« la personne qui t'envoie des vocaux de 5 minutes »)."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ('01_nez', '02_tache_aveugle', '03_passe', '04_porte', ''): sys.path.insert(0, os.path.join(HERE, '..', d))
import nez as N
import tache as TA
import porte as PO
from nez import (W, H, SC, OW_, OH_, PX, PY, HERO, OTHER, FONT, clamp, back, hero, banded_sky, hill, striped_sun, dots, BIG,
                 opath, rect, pop, CREAM, GOLD, sym, OUT, P, C, mix, rad, circle, ease, ease_out, qmark, brain, skia, X)
from tache import BGS, INK
from porte import label, room
from video import figure
import numpy as np, subprocess
from multiprocessing import Pool

WORK = os.path.join(HERE, '..', 'work', '06')
N.WORK = WORK; N.DUR = DUR = 23.4; FPS = 30
N.KEYS = {'VRAIE', 'VOIX', 'JAMAIS', 'CRÂNE', 'VIBRE', 'OS', 'GRAVE', 'DOUCE', 'ENREGISTREMENT', "L'AIR", 'TOUT', 'MONDE', 'TESTE',
          'BOUCHE-TOI', 'OREILLES', 'PARLE', 'SEUL', 'ENVOIE', 'VOCAUX', 'CINQ', 'MINUTES'}
FIX = {'EAUX': 'OS', 'BOUGE-TOI': 'BOUCHE-TOI', 'ENTEND': 'ENTENDS', '5': 'CINQ', 'ENTENDU': 'ENTENDUE'}
WORDS = []
for w in N.load_words():
    if w[0] == 'ME' and not WORDS[-1][0] == 'TU' and False: continue
    if w[0] == 'ME': continue                                    # « tu ne me l'as » (erreur de transcription)
    w[0] = FIX.get(w[0], w[0]); w[3] = w[0] in N.KEYS; WORDS.append(w)
# « entend » de « tout le monde entend » doit rester tel quel
for i, w in enumerate(WORDS):
    if w[0] == 'ENTENDS' and i > 0 and WORDS[i - 1][0] == 'MONDE': w[0] = 'ENTEND'
N.WORDS = WORDS
X.WORDS = [(w, s, k) for w, s, e, k, b in WORDS]
N.CHUNKS = [c for c in N.make_chunks() if c[0] >= 2.5]
TEST = 15.2


# ---------------- éléments ----------------
def wave(cv, x0, x1, y, amp, freq, t, col, w=10, speed=4.0, jag=0.0):
    p = skia.Path(); n = 120
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n; u = k / n
        v = math.sin(u * freq * 2 * math.pi - t * speed) + jag * math.sin(u * freq * 7 * math.pi - t * speed * 2.3)
        yy = y + amp * v * math.sin(math.pi * u)
        p.lineTo(x, yy) if k else p.moveTo(x, yy)
    cv.drawPath(p, P(OUT, 255, stroke=w + 10)); cv.drawPath(p, P(col, 255, stroke=w))


def phone(cv, x, y, s, t, bars=True):
    opath(cv, rect(x - s * 0.5, y - s, s, s * 2, s * 0.12), '#1A1426', 9)
    cv.drawRect(skia.Rect.MakeLTRB(x - s * 0.42, y - s * 0.88, x + s * 0.42, y + s * 0.88), P('#2A3A5A'))
    if bars:
        opath(cv, rect(x - s * 0.38, y - s * 0.12, s * 0.76, s * 0.3, s * 0.15), '#5AB86A', 4)
        for k in range(12):
            h = s * 0.1 * (0.3 + abs(math.sin(t * 9 + k * 1.3)))
            cv.drawRect(skia.Rect.MakeLTRB(x - s * 0.22 + k * s * 0.045, y + s * 0.03 - h, x - s * 0.22 + k * s * 0.045 + s * 0.025, y + s * 0.03 + h), P(CREAM))
        circle(cv, x - s * 0.3, y + s * 0.03, s * 0.06, CREAM)


def ears_hands(cv, cx, cy, s, t):
    """Mains sur les oreilles (bras en nouilles depuis les épaules)."""
    for k in (-1, 1):
        sx, sy = cx + k * 0.5 * s, cy + 1.5 * s; hx, hy = cx + k * 0.62 * s, cy + 0.05 * s
        p = skia.Path(); p.moveTo(sx, sy); p.quadTo(cx + k * 1.15 * s, cy + 1.0 * s, hx, hy)
        cv.drawPath(p, P(OUT, 255, stroke=0.3 * s + 10)); cv.drawPath(p, P(HERO['robe'], 255, stroke=0.3 * s))
        opath(cv, skia.Path().addCircle(hx, hy, 0.17 * s), HERO['skin'], 6)


def skull(cv, x, y, s, t):
    cr = skia.Path(); cr.addOval(skia.Rect.MakeLTRB(x - s * 0.8, y - s, x + s * 0.8, y + s * 0.55))
    jaw = skia.Path(); jaw.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - s * 0.5, y + s * 0.2, x + s * 0.5, y + s * 0.95), s * 0.25, s * 0.25))
    sk = skia.Op(cr, jaw, skia.PathOp.kUnion_PathOp)
    opath(cv, sk, '#E8E0D0', 9)
    for k in (-1, 1): opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(x + k * s * 0.32 - s * 0.2, y - s * 0.2, x + k * s * 0.32 + s * 0.2, y + s * 0.12)), '#1A1426', 5)
    for k in range(5): cv.drawLine(x - s * 0.3 + k * s * 0.15, y + s * 0.55, x - s * 0.3 + k * s * 0.15, y + s * 0.8, P('#1A1426', 255, stroke=6))


# ---------------- scènes ----------------
def s_hook(cv, t, lt):
    """Frame 0 : le perso écoute son propre vocal… et grimace, il tremble de gêne."""
    room(cv, t, '#2A2048', '#1A1430')
    sh = 6 * math.sin(t * 40) * (0.5 + 0.5 * math.sin(t * 3))
    hero(cv, t, PX + 120 + sh, 1300, 210, 'closed', look=(0, 0))
    phone(cv, PX - 230, 1250, 190, t)
    for k in range(4):
        u = (lt * 1.3 + k / 4) % 1
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(PX - 230 - 120 - 300 * u, 1250 - 120 - 300 * u, PX - 230 + 120 + 300 * u, 1250 + 120 + 300 * u), 150, 60)
        cv.drawPath(p, P(GOLD, int(230 * (1 - u)), stroke=9))
    for k in range(3):                                           # gouttes de gêne
        u = (lt * 1.5 + k / 3) % 1; circle(cv, PX + 330 + k * 30, 980 + u * 200, 14, '#8FD8F0', int(255 * (1 - u)))


def s_crane(cv, t, lt):
    """« Quand tu parles, ton crâne vibre » : contour de tête qui vibre en anneaux."""
    banded_sky(cv, BGS[0], -600, 2000, t); dots(cv, 61, 120, (-100, -100, W + 100, H), '#B8A8D0')
    for k in range(5):
        r = 330 + k * 60 + 10 * math.sin(t * 30 + k)
        cv.drawOval(skia.Rect.MakeLTRB(PX - r * 0.62, 1160 - r, PX + r * 0.62, 1160 + r), P(GOLD, 200 - k * 35, stroke=6))
    hero(cv, t, PX + 4 * math.sin(t * 50), 1200, 280, 'open', look=(0, -0.2))


def s_os(cv, t, lt):
    """« le son passe par tes os » : radio du crâne, le son voyage dans l'os."""
    cv.drawRect(BIG, P('#0A1420'))
    for k in range(-10, 20): cv.drawLine(0, k * 120, W, k * 120, P('#12243A', 255, stroke=2))
    skull(cv, PX, 1150, 330, t)
    for k in range(6):
        u = (lt * 0.9 + k / 6) % 1; g = -math.pi * 0.95 + u * math.pi * 0.9
        x = PX + math.cos(g) * 270 * 1.05; y = 1150 + 0 + math.sin(g) * 330 * 0.95
        circle(cv, x, y, 22, GOLD); cv.drawCircle(x, y, 40, P(GOLD, 100, stroke=5))


def s_grave(cv, t, lt):
    """« dans ta tête, ta voix paraît plus grave, plus douce » : grande onde lente et chaude dans la tête."""
    banded_sky(cv, BGS[2], -600, 2000, t); dots(cv, 63, 120, (-100, -100, W + 100, H), '#D8C0E0')
    hero(cv, t, PX, 1250, 300, 'lidded', look=(0, -0.3))
    cv.save(); cv.clipPath(skia.Path().addOval(skia.Rect.MakeLTRB(PX - 300 * 0.52, 1250 - 300, PX + 300 * 0.52, 1250 + 300)), doAntiAlias=True)
    cv.drawRect(BIG, P('#E8A070', 70))
    cv.restore()
    wave(cv, 60, W - 60, 1560, 90, 1.5, t, '#F0A060', 16, speed=2.5)
    label(cv, PX, 1740, 'DANS TA TÊTE', 64, GOLD)


def s_micro(cv, t, lt):
    """« Un enregistrement ne capte que l'air » : un micro, l'air arrive, l'onde enregistrée est fine et aiguë."""
    cv.drawRect(BIG, P('#140E22')); dots(cv, 65, 100, (-100, -100, W + 100, H), '#9A8AB8')
    mx, my = PX, 1080
    opath(cv, rect(mx - 110, my - 230, 220, 330, 110), '#8A8AA0', 9)
    for k in range(5): cv.drawLine(mx - 90, my - 170 + k * 50, mx + 90, my - 170 + k * 50, P('#5A5A70', 255, stroke=6))
    cv.drawLine(mx, my + 100, mx, my + 330, P(OUT, 255, stroke=30)); cv.drawLine(mx, my + 100, mx, my + 330, P('#5A5A70', 255, stroke=18))
    opath(cv, rect(mx - 140, my + 320, 280, 40, 20), '#5A5A70', 7)
    for k in range(5):                                           # l'air arrive par la gauche
        u = (lt * 1.2 + k / 5) % 1; x = -50 + u * (mx - 160)
        cv.drawLine(x, 900 + k * 70, x + 80, 900 + k * 70, P('#BFE6FF', int(220 * (1 - u * 0.5)), stroke=8))
    wave(cv, 60, W - 60, 1580, 70, 6, t, '#8FD8F0', 8, speed=7, jag=0.5)
    label(cv, PX, 1760, "QUE L'AIR", 64, CREAM)


def s_tous(cv, t, lt):
    """« cette voix-là… c'est celle que tout le monde entend » : il parle, tout le monde autour entend l'onde fine."""
    banded_sky(cv, BGS[1], -600, 2000, t); dots(cv, 67, 120, (-100, -100, W + 100, H), '#A8C8D0')
    hill(cv, 1600, 30, 0.006, 0.5, '#12262E', '#183038', t)
    for k in range(8):
        g = k * math.pi / 4 + 0.3; x = PX + math.cos(g) * 400; y = 1350 + math.sin(g) * 260
        figure(cv, x, y, 70, ['#8FC8C0', '#E0B890', '#D89AAE', '#C8A8D8'][k % 4])
        u = (lt * 1.4 + k / 8) % 1
        wave(cv, PX + (x - PX) * 0.25, PX + (x - PX) * 0.75, 1200 + (y - 1300) * 0.5, 14, 3, t + k, '#8FD8F0', 5, speed=8)
    hero(cv, t, PX, 1150, 150, 'open', look=(0, 0.2))


def s_test(cv, t, lt):
    """LE TEST : bouche-toi les oreilles et parle -> la voix « de l'intérieur », grave, dorée."""
    banded_sky(cv, BGS[3], -600, 2000, 0)
    s = 280; cy = 1200
    hero(cv, t, PX, cy, s, 'closed' if lt > 1.0 else 'open', look=(0, -0.2))
    ears_hands(cv, PX, cy, s, t)
    if lt > 1.8:                                                 # la voix intérieure s'allume
        a = clamp((lt - 1.8) / 0.4)
        for k in range(4):
            r = 120 + k * 70 + 25 * math.sin(t * 3 - k)
            cv.drawOval(skia.Rect.MakeLTRB(PX - r * 0.6, cy - r * 0.9, PX + r * 0.6, cy + r * 0.9), P(GOLD, int((200 - k * 45) * a), stroke=8))
        wave(cv, 80, W - 80, 1700, 80 * a, 1.5, t, GOLD, 14, speed=2.5)


def s_vocaux(cv, t, lt):
    """« envoie ça à la personne qui t'envoie des vocaux de 5 minutes » : conversation remplie de longs vocaux."""
    cv.drawRect(BIG, P('#0E1A22'))
    opath(cv, rect(110, 260, 860, 1560, 60), '#14242E', 10)
    durs = ['5:02', '4:47', '7:13', '3:58', '6:21', '5:40', '9:05']
    n = min(len(durs), 1 + int(lt * 3.2))
    for k in range(n):
        y = 1650 - (n - 1 - k) * 190
        if y < 330: continue
        u = pop(lt, k / 3.2, 0.3)
        cv.save(); cv.translate(200, y); cv.scale(u, u)
        opath(cv, rect(0, -70, 640, 140, 60), '#2E5A44', 6)
        circle(cv, 60, 0, 30, CREAM)
        for j in range(16):
            h = 8 + 26 * abs(math.sin(j * 1.7 + k))
            cv.drawRect(skia.Rect.MakeLTRB(120 + j * 24, -h, 132 + j * 24, h), P(CREAM, 220))
        label(cv, 560, 18, durs[k], 44, CREAM)
        cv.restore()
    u = pop(lt, 2.4, 0.4)
    if u > 0:                                                    # flèche « partager »
        cv.save(); cv.translate(880, 1620); cv.scale(u, u); cv.rotate(-10)
        opath(cv, skia.Path().addCircle(0, 0, 90), GOLD, 8)
        ar = skia.Path(); ar.moveTo(-45, 30); ar.quadTo(-30, -25, 15, -25); ar.lineTo(15, -55); ar.lineTo(60, -10); ar.lineTo(15, 35); ar.lineTo(15, 5); ar.quadTo(-20, 5, -45, 30); ar.close()
        opath(cv, ar, INK, 4); cv.restore()


SCENES = [(0.0, s_hook, None), (2.65, s_crane, 'pan_r'), (4.7, s_os, 'pan_d'), (6.4, s_grave, 'pan_l'), (9.5, s_micro, 'pan_u'),
          (12.1, s_tous, 'pan_r'), (TEST, s_test, 'pan_d'), (19.85, s_vocaux, 'pan_l')]
N.SCENES = SCENES; TW = N.TW
_ds = TA._ds; N.draw_scene = _ds
PO.SCENES = SCENES


def progress(cv, t):
    if t < 2.6 or t > TEST + 0.3: return
    y = 1850; x0, x1 = 80, W - 80; fx = x0 + (x1 - x0) * TEST / DUR
    cv.drawRoundRect(skia.Rect.MakeLTRB(x0, y - 9, x1, y + 9), 9, 9, P('#000000', 120))
    cv.drawRoundRect(skia.Rect.MakeLTRB(x0, y - 9, x0 + (x1 - x0) * t / DUR, y + 9), 9, 9, P(GOLD))
    cv.drawLine(fx, y, fx, y - 90, P(OUT, 255, stroke=10)); cv.drawLine(fx, y, fx, y - 90, P(CREAM, 255, stroke=5))
    opath(cv, rect(fx - 150, y - 92, 150, 58, 10), '#C0304A', 5)
    f = skia.Font(FONT, 36); tw = f.measureText('TEST'); cv.drawString('TEST', fx - 75 - tw / 2, y - 50, f, P(CREAM))


def hook_title(cv, t):
    a = 1.0 if t < 2.3 else max(0.0, 1 - (t - 2.3) / 0.3)
    s = 1 + 0.04 * math.sin(t * 5)
    cv.save(); cv.translate(W / 2, N.TY - 120); cv.scale(s, s)
    for i, (txt, col, size) in enumerate((('TA VRAIE', CREAM, 160), ('VOIX ?', GOLD, 200))):
        f = skia.Font(FONT, size); tw = f.measureText(txt); y = -40 + i * 195
        o = P(OUT, int(255 * a), stroke=size * 0.17); o.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawString(txt, -tw / 2 + 4, y + 8, f, o); cv.drawString(txt, -tw / 2, y, f, o); cv.drawString(txt, -tw / 2, y, f, P(col, int(255 * a)))
    cv.restore()


EVENTS = [(0.0, 'impact', 0.5), (0.0, 'hum', 0.5), (0.05, 'sparkle', 0.4), (1.1, 'boing', 0.6)]
for s0, _, kind in SCENES[1:]:
    if kind in N.DIRS: EVENTS.append((s0 - TW + 0.05, 'whoosh', 0.5))
EVENTS += [(s, 'pop', 0.22) for w, s, e, k, b in WORDS if k and s > 2.5 and not (TEST < s < 19.8)]
EVENTS += [(2.8, 'hum', 0.8), (4.9, 'click', 0.4), (5.3, 'click', 0.4), (5.7, 'click', 0.4), (6.6, 'hum', 0.6), (9.7, 'click', 0.6),
           (10.2, 'beep', 0.4), (12.3, 'sparkle', 0.4), (TEST + 0.2, 'blink', 0.6), (TEST + 1.9, 'hum', 1.0), (TEST + 2.0, 'ding', 0.6)]
EVENTS += [(19.85 + k / 3.2, 'ting', 0.5) for k in range(7)] + [(22.3, 'pop', 0.9)]


def frame(fi):
    t = fi / FPS
    surf = skia.Surface(OW_, OH_); cv = surf.getCanvas(); cv.scale(SC, SC)
    cv.save(); cv.translate(PX, PY); cv.rotate(0.3 * math.sin(t * 0.35)); cv.scale(1.03, 1.03); cv.translate(-PX + 8 * math.sin(t * 0.4), -PY + 8 * math.cos(t * 0.33))
    PO.scene(cv, t); cv.restore()
    cv.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(W / 2, H / 2, 1250, [C('#000000', 0), C('#000000', 0), C('#000000', 70)], [0, 0.7, 1])))
    if t < 2.65: hook_title(cv, t)
    progress(cv, t)
    N.draw_text(cv, t)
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
    out = os.path.join(HERE, 'voix_4k.mp4'); hd = os.path.join(HERE, 'voix_1080p.mp4')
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
