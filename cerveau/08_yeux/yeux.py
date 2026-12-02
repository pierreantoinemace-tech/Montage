"""« Tes yeux » (dans l'esprit de « Ton nez », la vidéo qui a le mieux marché) : DA sombre, perso expressif en buste, hook unique au centre
+ action dès l'image 0, plans changés dans les silences (caméra qui glisse, nette), plans et effets calés sur les mots, bruitages."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ('01_nez', '02_tache_aveugle', '03_passe', '04_porte', ''): sys.path.insert(0, os.path.join(HERE, '..', d))
import nez as N
import tache as TA
import porte as PO
from nez import (W, H, SC, OW_, OH_, PX, PY, HERO, OTHER, FONT, clamp, back, banded_sky, hill, striped_sun, plant, dots, BIG,
                 opath, rect, pop, CREAM, GOLD, sym, OUT, P, C, mix, rad, circle, ease, ease_out, qmark, brain, skia, X)
from tache import BGS, INK
from porte import label
from acteur import actor
import numpy as np, subprocess
from multiprocessing import Pool

WORK = os.path.join(HERE, '..', 'work', '08')
N.WORK = WORK; FPS = 30
N.KEYS = {'JAMAIS', 'YEUX', 'BOUGER', 'MIROIR', 'GAUCHE', 'DROIT', 'BOUGÉ', 'RIEN', 'POURTANT', 'SAUTENT', 'CERVEAU', 'COUPE',
          "L'IMAGE", 'AVEUGLE', 'RECOLLE', 'MORCEAUX', 'SECONDE', 'DIZAINES', 'MINUTES', 'ESSAYER'}
FIX = {'SORTENT': 'SAUTENT', 'RECOLE': 'RECOLLE', 'VU': 'VUS', 'OU': 'OÙ'}
WORDS = []
for w in N.load_words():
    if w[0] == 'VU' and WORDS and WORDS[-1][0] != 'AURAIT': pass
    w[0] = FIX.get(w[0], w[0]) if not (w[0] == 'VU' and WORDS and WORDS[-1][0] != 'AURAIT') else w[0]
    w[3] = w[0] in N.KEYS; WORDS.append(w)
N.WORDS = WORDS
X.WORDS = [(w, s, k) for w, s, e, k, b in WORDS]


def _w(word, after=0.0):
    for w in WORDS:
        if w[0] == word and w[1] >= after: return w
    raise KeyError(word)


A = {'miroir': _w('VA')[1], 'gros': _w('TES', 6.0)[1], 'ami': _w('POURTANT')[1], 'saut': _w('PARCE')[1], 'noir': _w('PENDANT')[1],
     'colle': _w('ET', 19.5)[1], 'compte': _w('ÇA')[1], 'fin': _w('ET', 27.0)[1]}
GAUCHE = _w('GAUCHE')[1]; DROIT = _w('DROIT')[1]; RIEN = _w('RIEN')[1]; COUPE = _w('COUPE')[1]; AVEUGLE = _w('AVEUGLE')[1]
TOTAL = _w('TOTAL')[1]; ESSAYER = _w('ESSAYER')[1]
N.DUR = DUR = round(_w('MIROIR', 29.0)[2] + 2.1, 2)
N.CHUNKS = [c for c in N.make_chunks() if c[0] >= A['miroir'] - 0.2]
TW = 0.14


def S0(k): return A[k] - TW


# ---------------- éléments ----------------
def mirror(cv, cx, cy, rw, rh, t, inner):
    """Miroir ovale ; inner(cv) dessine le reflet (déjà inversé gauche/droite)."""
    fr = skia.Path(); fr.addOval(skia.Rect.MakeLTRB(cx - rw - 40, cy - rh - 40, cx + rw + 40, cy + rh + 40))
    opath(cv, fr, '#B8904A', 10)
    gl = skia.Path(); gl.addOval(skia.Rect.MakeLTRB(cx - rw, cy - rh, cx + rw, cy + rh))
    cv.drawPath(gl, P('#2A3A5A'))
    cv.save(); cv.clipPath(gl, doAntiAlias=True)
    cv.save(); cv.translate(cx, 0); cv.scale(-1, 1); cv.translate(-cx, 0); inner(cv); cv.restore()
    cv.drawRect(BIG, P('#BFE6FF', 30))
    for k in range(3): cv.drawLine(cx - rw * 0.6 + k * 60, cy - rh * 0.7, cx - rw * 0.2 + k * 60, cy - rh * 0.3, P('#FFFFFF', 70, stroke=14))
    cv.restore(); cv.drawPath(gl, P(OUT, 255, stroke=8))


def arrow(cv, x0, y0, x1, y1, col=GOLD, w=10):
    cv.drawLine(x0, y0, x1, y1, P(OUT, 255, stroke=w + 8)); cv.drawLine(x0, y0, x1, y1, P(col, 255, stroke=w))
    g = math.atan2(y1 - y0, x1 - x0)
    p = skia.Path(); p.moveTo(x1 + math.cos(g) * 26, y1 + math.sin(g) * 26)
    p.lineTo(x1 + math.cos(g + 2.4) * 30, y1 + math.sin(g + 2.4) * 30); p.lineTo(x1 + math.cos(g - 2.4) * 30, y1 + math.sin(g - 2.4) * 30); p.close()
    opath(cv, p, col, 5)


def bust_y(s): return 1930 - 2.05 * s


# ---------------- plans ----------------
def s_hook(cv, t, lt):
    """Image 0 : très gros plan sur les yeux qui sautent d'un côté à l'autre."""
    banded_sky(cv, BGS[0], -600, 2400, t); dots(cv, 91, 140, (-100, -100, W + 100, H), '#B8A8D0')
    k = int(lt * 2.6) % 2; look = (-0.95, 0) if k == 0 else (0.95, 0)
    actor(cv, t, PX, 1350, 520, 'neutral', look=look)
    for j in range(3):                                           # traits de mouvement autour des yeux
        a = 0.5 + 0.5 * math.sin(t * 15)
        cv.drawLine(PX - 520 - j * 30, 1300 + j * 40, PX - 600 - j * 30, 1300 + j * 40, P(CREAM, int(160 * a), stroke=8))
        cv.drawLine(PX + 520 + j * 30, 1300 + j * 40, PX + 600 + j * 30, 1300 + j * 40, P(CREAM, int(160 * a), stroke=8))


def s_miroir(cv, t, lt):
    """« Va devant un miroir. Regarde ton œil gauche… puis ton œil droit. » : le perso devant son miroir, ses yeux vont à gauche puis à droite."""
    cv.drawRect(BIG, P('#1A1228'))
    for k in range(-2, 14): cv.drawLine(k * 90, -100, k * 90, 1550, P('#160F22', 255, stroke=30))
    look = (0.2, 0) if t < GAUCHE else (-0.95, 0) if t < DROIT else (0.95, 0)
    def refl(cv): actor(cv, t, PX, 1180, 280, 'neutral', look=look)
    mirror(cv, PX, 1150, 400, 600, t, refl)
    if GAUCHE <= t < GAUCHE + 0.8: arrow(cv, PX + 120, 1830, PX - 160, 1830); label(cv, PX, 1760, 'GAUCHE', 64, GOLD)
    if DROIT <= t < DROIT + 0.8: arrow(cv, PX - 120, 1830, PX + 160, 1830); label(cv, PX, 1760, 'DROIT', 64, GOLD)


def s_gros(cv, t, lt):
    """« Tes yeux ont bougé. Mais dans le miroir… rien. » : gros plan sur le reflet ; les yeux changent de place sans mouvement visible."""
    cv.drawRect(BIG, P('#1A1228'))
    k = int(lt * 1.5) % 2
    def refl(cv): actor(cv, t, PX, 1150, 330, 'neutral', look=(-0.95, 0) if k == 0 else (0.95, 0))
    mirror(cv, PX, 1150, 460, 640, t, refl)
    if t > RIEN:
        u = pop(t, RIEN, 0.3); cv.save(); cv.translate(PX, 1700); cv.scale(u, u); cv.rotate(-5)
        opath(cv, rect(-200, -70, 400, 140, 30), '#E8304A', 8); label(cv, 0, 26, 'RIEN', 90, CREAM); cv.restore()


def s_ami(cv, t, lt):
    """« Pourtant, quelqu'un à côté de toi les aurait vus bouger. » : un ami regarde ses yeux bouger, avec les flèches de mouvement."""
    banded_sky(cv, BGS[2], -600, 2000, t); dots(cv, 93, 120, (-100, -100, W + 100, H), '#D8C0E0')
    k = int(lt * 2.4) % 2
    actor(cv, t, 330, bust_y(200), 200, 'neutral', look=(-0.95, 0) if k == 0 else (0.95, 0))
    actor(cv, t, 800, bust_y(170) + 40, 170, 'shock', look=(-1, -0.2), pal=OTHER, seed=9)
    ey = bust_y(200) - 0.05 * 200
    arrow(cv, 330 - 140, ey - 150, 330 + 140, ey - 150) if k else arrow(cv, 330 + 140, ey - 150, 330 - 140, ey - 150)


def s_saut(cv, t, lt):
    """« …tes yeux sautent d'un point à un autre, ton cerveau coupe l'image. » : un œil géant saute entre deux points ; sur « coupe », écran coupé."""
    cv.drawRect(BIG, P('#120A1C')); dots(cv, 95, 100, (-100, -100, W + 100, H), '#9A8AB8')
    p1, p2 = (240, 1500), (840, 1500)
    for (x, y), c in ((p1, GOLD), (p2, '#E8506A')): circle(cv, x, y, 34, c); cv.drawCircle(x, y, 60 + 8 * math.sin(t * 6), P(c, 200, stroke=6))
    k = int(lt * 1.6) % 2; u = clamp((lt * 1.6 % 1) / 0.15)
    tx = (p1[0] if k == 0 else p2[0]) if u >= 1 else ((p2[0] if k == 0 else p1[0]) + ((p1[0] if k == 0 else p2[0]) - (p2[0] if k == 0 else p1[0])) * u)
    TA.eye_icon(cv, PX, 1000, 230, False, t)
    cv.drawLine(PX, 1000, tx, 1500, P(GOLD, 140, stroke=6))
    if t >= COUPE:
        a = clamp((t - COUPE) / 0.08)
        cv.drawRect(BIG, P('#000000', int(255 * a)))
        if t < COUPE + 0.25: cv.drawRect(skia.Rect.MakeLTRB(0, PY - 6, W, PY + 6), P('#FFFFFF'))
        label(cv, PX, 1150, 'COUPÉ', 140, '#E8304A', int(255 * clamp((t - COUPE - 0.2) / 0.2)))


def s_noir(cv, t, lt):
    """« Pendant une fraction de seconde, tu es aveugle. » : noir total, un chrono minuscule, le perso les yeux fermés qui apparaît."""
    cv.drawRect(BIG, P('#000000'))
    f = skia.Font(FONT, 110); s = '0,05 s'; tw = f.measureText(s)
    cv.drawString(s, PX - tw / 2, 1200, f, P('#E8304A', 230))
    if t > AVEUGLE:
        a = clamp((t - AVEUGLE) / 0.3)
        cv.saveLayerAlpha(None, int(255 * a)); actor(cv, t, PX, bust_y(220), 220, 'asleep'); cv.restore()


def s_colle(cv, t, lt):
    """« Et il recolle les morceaux pour que tu ne remarques rien. » : le cerveau monteur recolle une pellicule avec du scotch."""
    banded_sky(cv, BGS[3], -600, 2000, t); dots(cv, 97, 120, (-100, -100, W + 100, H), '#B8A8D0')
    brain(cv, PX, 760, 220, t)
    gap = 160 * (1 - ease(clamp((lt - 0.6) / 0.8)))
    for side in (-1, 1):
        for k in range(3):
            x = PX + side * (gap / 2 + 120 + k * 230) - 100
            opath(cv, rect(x, 1180, 200, 260, 10), '#2A2230', 6)
            cv.drawRect(skia.Rect.MakeLTRB(x + 25, 1215, x + 175, 1405), P('#6A8ABA'))
            circle(cv, x + 100, 1300, 30, HERO['skin'])
    if gap < 20:
        opath(cv, rect(PX - 60, 1160, 120, 300, 10), '#F4EEE2', 5)
        u = pop(lt, 1.4, 0.3); cv.save(); cv.translate(PX, 1600); cv.scale(u, u); label(cv, 0, 0, 'INVISIBLE', 80, GOLD); cv.restore()


def s_compte(cv, t, lt):
    """« Ça t'arrive plusieurs fois par seconde. Au total, des dizaines de minutes par jour… » : compteur qui défile, puis sablier de minutes noires."""
    banded_sky(cv, BGS[1], -600, 2000, t); dots(cv, 99, 120, (-100, -100, W + 100, H), '#A8C8D0')
    if t < TOTAL:
        n = int(lt * 3.2)
        label(cv, PX, 1200, f'×{n}', 240, GOLD)
        for k in range(min(n, 20)):
            x = 140 + (k % 5) * 200; y = 1450 + (k // 5) * 110
            TA.eye_icon(cv, x, y, 50, (k + int(t * 6)) % 3 == 0, t)
    else:
        u = ease_out(clamp((t - TOTAL) / 0.6))
        x, y = PX, 1250
        hg = skia.Path(); hg.moveTo(x - 200, y - 330); hg.lineTo(x + 200, y - 330); hg.lineTo(x + 20, y); hg.lineTo(x + 200, y + 330); hg.lineTo(x - 200, y + 330); hg.lineTo(x - 20, y); hg.close()
        cv.drawPath(hg, P('#BFE6FF', 50)); cv.drawPath(hg, P(OUT, 255, stroke=10))
        lvl = 300 * u
        cv.save(); cv.clipPath(hg, doAntiAlias=True); cv.drawRect(skia.Rect.MakeLTRB(x - 220, y + 330 - lvl, x + 220, y + 330), P('#000000')); cv.restore()
        for k in range(6):
            uu = (t * 1.5 + k / 6) % 1; circle(cv, x, y + uu * 300, 10, '#000000')
        label(cv, PX, 1720, 'MINUTES / JOUR', 74, CREAM, int(255 * u))


def s_fin(cv, t, lt):
    """« Et maintenant que tu le sais… va essayer devant le miroir. » : le perso, malicieux, montre le spectateur ; le miroir derrière."""
    cv.drawRect(BIG, P('#1A1228'))
    for k in range(-2, 14): cv.drawLine(k * 90, -100, k * 90, 1550, P('#160F22', 255, stroke=30))
    def refl(cv): actor(cv, t, 820, 900, 120, 'smug', look=(0.6, 0))
    mirror(cv, 820, 900, 190, 270, t, refl)
    actor(cv, t, 380, bust_y(230), 230, 'smug', look=(0.2, 0.4), arms='reach' if t > ESSAYER else None)
    if t > ESSAYER:
        u = pop(t, ESSAYER, 0.4); cv.save(); cv.translate(PX, 1430); cv.scale(u, u); cv.rotate(-3)
        opath(cv, rect(-400, -110, 800, 220, 40), GOLD, 9); label(cv, 0, -5, 'VA ESSAYER', 90, INK); label(cv, 0, 80, 'TU VAS VOIR', 60, INK); cv.restore()


SCENES = [(0.0, s_hook, None), (S0('miroir'), s_miroir, 'pan_r'), (S0('gros'), s_gros, 'pan_d'), (S0('ami'), s_ami, 'pan_l'),
          (S0('saut'), s_saut, 'pan_u'), (S0('noir'), s_noir, 'cut'), (S0('colle'), s_colle, 'pan_d'), (S0('compte'), s_compte, 'pan_r'),
          (S0('fin'), s_fin, 'pan_l')]
N.SCENES = SCENES; PO.SCENES = SCENES
N.TW = TW; PO.TW = TW
N.draw_scene = TA._ds


def hook_title(cv, t):
    a = 1.0 if t < A['miroir'] - 0.35 else max(0.0, 1 - (t - A['miroir'] + 0.35) / 0.25)
    s = 1 + 0.04 * math.sin(t * 5)
    cv.save(); cv.translate(W / 2, 330); cv.scale(s, s)
    for i, (txt, col, size) in enumerate((("TU N'AS JAMAIS VU", CREAM, 110), ('TES YEUX BOUGER', GOLD, 128))):
        f = skia.Font(FONT, size); tw = f.measureText(txt)
        if tw > 990: f.setSize(size * 990 / tw); tw = 990
        y = i * 150
        o = P(OUT, int(255 * a), stroke=f.getSize() * 0.17); o.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawString(txt, -tw / 2 + 4, y + 8, f, o); cv.drawString(txt, -tw / 2, y, f, o); cv.drawString(txt, -tw / 2, y, f, P(col, int(255 * a)))
    cv.restore()


EVENTS = [(0.0, 'impact', 0.5)] + [(k / 2.6, 'click', 0.45) for k in range(11)]          # tic des yeux qui sautent
for s0, _, kind in SCENES[1:]:
    if kind in N.DIRS: EVENTS.append((s0 - TW + 0.03, 'whoosh', 0.45))
EVENTS += [(s, 'pop', 0.2) for w, s, e, k, b in WORDS if k and s > A['miroir']]
EVENTS += [(GAUCHE, 'click', 0.6), (DROIT, 'click', 0.6), (RIEN, 'boing', 0.6), (RIEN, 'pop', 0.8), (A['ami'] + 0.2, 'whoosh', 0.3),
           (COUPE, 'impact', 0.9), (COUPE + 0.02, 'powerdown', 0.7), (AVEUGLE, 'blink', 0.6), (A['colle'] + 0.6, 'scrub', 0.6),
           (A['colle'] + 1.4, 'ding', 0.6), (TOTAL, 'rise', 0.5), (ESSAYER, 'pop', 0.9), (ESSAYER + 0.05, 'sparkle', 0.6)]
EVENTS += [(A['compte'] + k / 3.2, 'tick' if False else 'click', 0.3) for k in range(6)]


def frame(fi):
    t = fi / FPS
    surf = skia.Surface(OW_, OH_); cv = surf.getCanvas(); cv.scale(SC, SC)
    cv.save(); cv.translate(PX, PY); cv.rotate(0.3 * math.sin(t * 0.35)); cv.scale(1.03, 1.03); cv.translate(-PX + 8 * math.sin(t * 0.4), -PY + 8 * math.cos(t * 0.33))
    PO.scene(cv, t); cv.restore()
    cv.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(W / 2, H / 2, 1250, [C('#000000', 0), C('#000000', 0), C('#000000', 70)], [0, 0.7, 1])))
    if t < A['miroir']: hook_title(cv, t)
    if t < ESSAYER: N.draw_text(cv, t)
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
    sfx.mix(os.path.join(WORK, 'voice.wav'), EVENTS, os.path.join(WORK, 'mix.wav'), level=0.3)
    out = os.path.join(HERE, 'yeux_4k.mp4'); hd = os.path.join(HERE, 'yeux_1080p.mp4')
    n = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{OW_}x{OH_}', '-r', str(FPS), '-i', '-',
                           '-i', os.path.join(WORK, 'mix.wav'),
                           '-filter_complex', '[0:v]format=yuv420p,split=2[v4][vh];[vh]scale=1080:1920:flags=lanczos[v1];[1:a]apad,asplit=2[a1][a2]',
                           '-map', '[v4]', '-map', '[a1]', '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '5.1', '-preset', 'slow', '-crf', '15',
                           '-maxrate', '25M', '-bufsize', '50M', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', out,
                           '-map', '[v1]', '-map', '[a2]', '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.2', '-preset', 'slow', '-crf', '14',
                           '-maxrate', '20M', '-bufsize', '40M', '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', hd],
                          stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for i, b in enumerate(pool.imap(frame, range(n), chunksize=2)):
            ff.stdin.write(b)
            if i % 300 == 0: print(i, '/', n, flush=True)
    ff.stdin.close(); ff.wait()
    print('ok')
