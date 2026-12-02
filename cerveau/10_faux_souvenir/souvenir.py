"""« Un de tes souvenirs est faux » — même recette que « Tes yeux » : DA sombre, perso expressif en buste, hook unique au centre + action dès
l'image 0, plans changés dans les silences (caméra qui glisse), éléments calés sur les mots, bruitages, chute drôle à la fin."""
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
from video import figure
from acteur import actor
import numpy as np, subprocess
from multiprocessing import Pool

WORK = os.path.join(HERE, '..', 'work', '10')
N.WORK = WORK; FPS = 30
N.KEYS = {'SOUVENIRS', "D'ENFANCE", 'JAMAIS', 'ARRIVÉ', 'PRESQUE', 'COUSIN', 'FOOT', 'CHERCHEURS', 'INVENTÉ', 'PERDUS', 'COMMERCIAL',
          'QUATRE', 'SOUVENU', 'DÉTAILS', 'FAUX', 'CERVEAU', 'RETOUCHE', 'MONTEUR', 'VIDÉO', 'SABLE', 'PLAGE', 'TROIS', 'JOURS'}
raw = N.load_words(); WORDS = []
for i, w in enumerate(raw):
    prev = WORDS[-1][0] if WORDS else ''
    if w[0] == 'PETIT': w[0] = 'PETITS'
    elif w[0] == 'IL' and prev == 'PETITS': w[0] = 'ILS'
    elif w[0] == "S'ÉTAIT": w[0] = "S'ÉTAIENT"
    elif w[0] == 'PERDU': w[0] = 'PERDUS'
    elif w[0] == 'EST' and prev == 'TOUT': w[0] = 'ÉTAIT'
    elif w[0] == 'DÉFAUT': w[0] = 'FAUX'
    elif w[0] == 'UN' and prev == 'REPENSES': w[0] = 'À UN'
    w[3] = w[0] in N.KEYS; WORDS.append(w)
N.WORDS = WORDS
X.WORDS = [(w, s, k) for w, s, e, k, b in WORDS]


def _w(word, after=0.0):
    for w in WORDS:
        if w[0] == word and w[1] >= after: return w
    raise KeyError(word)


A = {'foot': _w('ET')[1], 'labo': _w('DES')[1], 'perdu': _w('PETITS')[1], 'quatre': _w('UN', 14.0)[1], 'monteur': _w('PARCE')[1],
     'plage': _w("D'AILLEURS")[1]}
PRESQUE = _w('PRESQUE')[1]; CA = _w('ÇA')[1]; DETAILS = _w('DÉTAILS')[1]; TOUT = _w('TOUT', 17)[1]; RETOUCHE = _w('RETOUCHE')[1]
MONTEUR = _w('MONTEUR')[1]; MANGE = _w('MANGÉ')[1]; NON = _w('NON')[1]; LAISSE = _w('LAISSE-TOI')[1]
N.DUR = DUR = round(_w('JOURS')[2] + 2.2, 2)
N.CHUNKS = [c for c in N.make_chunks() if c[0] >= A['foot'] - 0.2]
TW = 0.14


def S0(k): return A[k] - TW


def bust_y(s): return 1930 - 2.05 * s


KID = dict(skin=HERO['skin'], hair=HERO['hair'], robe='#2E6A8A')
COUSIN = dict(skin='#E8B0C8', hair='#4A2050', robe='#8A3A3A')


def polaroid(cv, x, y, w, rot, t, glitch=0.0, draw=None):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    opath(cv, rect(-w / 2, -w * 0.6, w, w * 1.2, 10), '#F4EEE4', 7)
    inner = rect(-w * 0.42, -w * 0.52, w * 0.84, w * 0.84, 4)
    cv.save(); cv.clipPath(inner, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -w * 0.6, w, w * 0.5), P('#F6D8B8')); cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -w * 0.1, w, w * 0.6), P('#8FC8C0'))
    if draw: draw(cv)
    if glitch > 0:                                               # le souvenir « bugue »
        rnd = random.Random(int(t * 12))
        for k in range(int(10 * glitch)):
            yy = rnd.uniform(-w * 0.5, w * 0.3); hh = rnd.uniform(6, 28)
            cv.drawRect(skia.Rect.MakeLTRB(-w / 2, yy, w / 2, yy + hh), P(rnd.choice(['#E8304A', '#2DE2E6', '#FFFFFF', '#000000']), 170))
    cv.restore(); cv.drawPath(inner, P(OUT, 255, stroke=4)); cv.restore()


def stamp(cv, x, y, txt, u, size=120, col='#E8304A', rot=-10):
    if u <= 0: return
    sc = 1.8 - 0.8 * ease_out(min(1, u)); a = int(255 * min(1, u * 2))
    f = skia.Font(FONT, size); tw = f.measureText(txt)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(sc, sc)
    cv.drawRoundRect(skia.Rect.MakeLTRB(-tw / 2 - 40, -size * 0.75, tw / 2 + 40, size * 0.45), 20, 20, P(col, a, stroke=16))
    label(cv, 0, size * 0.1, txt, size, col, a); cv.restore()


def card(cv, x, y, lines, u, col=GOLD):
    if u <= 0: return
    cv.save(); cv.translate(x, y); cv.scale(u, u); cv.rotate(-3)
    wmax = max(skia.Font(FONT, s).measureText(t) for t, s in lines)
    h = sum(s * 1.1 for t, s in lines) + 60
    opath(cv, rect(-wmax / 2 - 50, -h / 2, wmax + 100, h, 40), col, 9)
    yy = -h / 2 + 30
    for t, s in lines: yy += s * 0.95; label(cv, 0, yy, t, s, INK)
    cv.restore()


# ---------------- plans ----------------
def s_hook(cv, t, lt):
    """Image 0 : le perso tient la photo d'un souvenir… qui bugue et se déchire."""
    banded_sky(cv, BGS[0], -600, 2400, t); dots(cv, 101, 140, (-100, -100, W + 100, H), '#B8A8D0')
    def mem(cv):
        cv.drawCircle(0, -40, 60, P('#FFD8A0'))
        actor(cv, t, -40, 60, 60, 'happy', pal=KID, seed=4)
    polaroid(cv, PX + 150, 950, 420, -6 + 3 * math.sin(t * 3), t, glitch=0.4 + 0.6 * abs(math.sin(t * 4)), draw=mem)
    actor(cv, t, 300, bust_y(220), 220, 'shock', look=(0.9, -0.6))


def s_foot(cv, t, lt):
    """« …la fois où t'as presque battu ton cousin au foot. Ça, on sait tous que c'est jamais arrivé. »"""
    cv.drawRect(BIG, P('#1E4A2E'))
    for k in range(-1, 12): cv.drawRect(skia.Rect.MakeLTRB(k * 120, 0, k * 120 + 60, H), P('#22543A'))
    cv.drawLine(-50, 1100, W + 50, 1100, P(CREAM, 160, stroke=8)); cv.drawCircle(PX, 1100, 200, P(CREAM, 160, stroke=8))
    opath(cv, rect(PX - 260, 520, 520, 200, 24), '#14101C', 8)                   # tableau des scores
    sc = '2 - 3' if t < CA else '0 - 12'
    label(cv, PX, 655, sc, 130, '#FFD23A' if t < CA else '#E8304A')
    actor(cv, t, 300, bust_y(180), 180, 'happy' if t < CA else 'cringe', pal=KID, seed=4, look=(0.9, -0.2))
    actor(cv, t, 800, bust_y(180), 180, 'smug', pal=COUSIN, seed=9, look=(-0.9, -0.2))
    bx = PX + 120 * math.sin(t * 3); opath(cv, skia.Path().addCircle(bx, 1200, 50), '#F4F4F4', 6)
    if PRESQUE <= t < CA + 0.9: stamp(cv, PX, 1180, 'PRESQUE', (t - PRESQUE) / 0.25, 110, GOLD, -8)
    if t >= CA + 0.9: stamp(cv, PX, 1180, 'FAUX', (t - CA - 0.9) / 0.25, 150)


def s_labo(cv, t, lt):
    """« Des chercheurs ont raconté à des adultes un souvenir inventé » : deux chercheurs racontent une histoire au perso adulte."""
    cv.drawRect(BIG, P('#120C1C'))
    opath(cv, rect(60, 1550, W - 120, 120, 20), '#3A3050', 8)
    for x in (170, 330): figure(cv, x, 1550, 120, '#F4EEE2')
    actor(cv, t, 760, bust_y(190) - 40, 190, 'neutral', look=(-0.8, -0.2))
    u = pop(lt, 0.4, 0.35)
    if u > 0:
        cv.save(); cv.translate(330, 1080); cv.scale(u, u)
        bub = skia.Path(); bub.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-230, -150, 230, 150), 60, 60)); opath(cv, bub, '#F4EEE2', 7)
        for k in range(3): opath(cv, rect(-170 + k * 120, -70, 90, 110, 8), ['#D89AAE', '#8FC8C0', '#E0B890'][k], 4)
        label(cv, 0, 110, 'CENTRE COMMERCIAL', 34, INK); cv.restore()
    stamp(cv, 330, 1330, 'INVENTÉ', (t - _w('INVENTÉ')[1]) / 0.25 if t > _w('INVENTÉ')[1] else 0, 70, '#E8304A', -6)


def s_perdu(cv, t, lt):
    """« petits, ils s'étaient perdus dans un centre commercial » : le perso enfant, perdu, en pleurs, au milieu des boutiques géantes."""
    cv.drawRect(BIG, P('#2A2238'))
    for k, (x, col, name) in enumerate(((60, '#8A3A5A', 'JOUETS'), (420, '#3A6A8A', 'CHAUSSURES'), (780, '#6A5A2A', 'GLACES'))):
        opath(cv, rect(x, 420, 300, 700, 16), col, 8); opath(cv, rect(x + 20, 440, 260, 90, 10), '#F4EEE2', 5); label(cv, x + 150, 505, name, 38, INK)
    cv.drawRect(skia.Rect.MakeLTRB(-100, 1120, W + 100, H + 100), P('#4A4258'))
    for k in range(8):                                           # passants géants pressés
        x = (k * 220 + t * 260 * (1 if k % 2 else -1)) % (W + 400) - 200
        figure(cv, x, 1700, 190, ['#5A4A6A', '#4A5A6A', '#6A4A5A'][k % 3])
    actor(cv, t, PX, bust_y(150), 150, 'sad', pal=KID, seed=4, look=(0.6 * math.sin(t * 3), 0.3))
    for k in range(2):                                           # larmes
        u = (t * 1.6 + k / 2) % 1; circle(cv, PX - 50 + k * 100, bust_y(150) + 40 + u * 140, 12, '#9FE0FF', int(255 * (1 - u)))


def s_quatre(cv, t, lt):
    """« Un sur quatre s'en est souvenu. Avec des détails. Alors que tout était faux. » : 4 adultes ; l'un d'eux s'en « souvient »."""
    banded_sky(cv, BGS[2], -600, 2000, t); dots(cv, 103, 120, (-100, -100, W + 100, H), '#D8C0E0')
    for k in range(4):
        x = 150 + k * 260
        if k == 2:
            actor(cv, t, x, bust_y(150) - 40, 150, 'happy' if t < TOUT else 'shock', look=(0, -0.3), seed=6)
        else:
            figure(cv, x, 1780, 110, '#4A4060')
            label(cv, x, 1520, '?', 80, CREAM, 160)
    if t > DETAILS - 0.1:                                        # les détails inventés qui apparaissent
        for k, (dx, dy, txt) in enumerate(((-420, -560, 'LE MAGASIN'), (-80, -700, 'UNE DAME'), (-180, -440, 'UN BALLON ROUGE'))):
            u = pop(t, DETAILS - 0.1 + k * 0.2, 0.3)
            if u > 0:
                cv.save(); cv.translate(670 + dx, bust_y(150) + dy); cv.scale(u, u)
                f = skia.Font(FONT, 40); tw = f.measureText(txt)
                opath(cv, rect(-tw / 2 - 30, -45, tw + 60, 80, 30), '#F4EEE2', 5); label(cv, 0, 12, txt, 40, INK); cv.restore()
    if t >= TOUT: stamp(cv, PX, 1180, 'FAUX', (t - TOUT) / 0.25, 170)


def s_monteur(cv, t, lt):
    """« ton cerveau le retouche un peu. Comme un monteur vidéo. » : le cerveau, casque sur les oreilles, retouche le souvenir à l'écran."""
    cv.drawRect(BIG, P('#100A18'))
    opath(cv, rect(110, 520, 860, 560, 30), '#2A2240', 10)                      # écran
    cv.save(); cv.clipPath(rect(140, 550, 800, 500, 18), doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(140, 550, 940, 1050), P('#F6D8B8'))
    cv.drawRect(skia.Rect.MakeLTRB(140, 850, 940, 1050), P('#8FC8C0'))
    actor(cv, t, 420, 820, 90, 'happy', pal=KID, seed=4)
    if t > RETOUCHE:                                             # retouches qui apparaissent
        opath(cv, skia.Path().addCircle(720, 700, 70 * pop(t, RETOUCHE, 0.3)), '#FFD23A', 5)
        if t > RETOUCHE + 0.4:
            for k in range(6): cv.drawArc(skia.Rect.MakeLTRB(560 - k * 14, 760 - k * 14, 880 + k * 14, 1080 + k * 14), 180, 180, False,
                                           P(['#E8304A', '#FF9A3A', '#FFD23A', '#7AE8A0', '#5AB8F0', '#B48AF0'][k], 255, stroke=14))
    cv.restore()
    for k in range(10):                                          # timeline de montage
        x = 140 + k * 82; opath(cv, rect(x, 1150, 70, 60, 6), ['#D89AAE', '#8FC8C0', '#E0B890'][k % 3], 3)
    px_ = 140 + ((t * 120) % 820); cv.drawLine(px_, 1120, px_, 1240, P('#E8304A', 255, stroke=6))
    by = 1560
    brain(cv, PX, by, 200, t)
    for k in (-1, 1):                                            # yeux du cerveau + casque
        opath(cv, skia.Path().addOval(skia.Rect.MakeLTRB(PX + k * 66 - 34, by - 40, PX + k * 66 + 34, by + 40)), '#FFFFFF', 5)
        circle(cv, PX + k * 66, by - 20, 14, OUT)
    cv.drawArc(skia.Rect.MakeLTRB(PX - 230, by - 260, PX + 230, by + 80), 180, 180, False, P(OUT, 255, stroke=26))
    for k in (-1, 1): opath(cv, rect(PX + k * 230 - 40, by - 90, 80, 120, 30), '#2A2240', 6)
    if t > MONTEUR:
        u = pop(t, MONTEUR, 0.3); cv.save(); cv.translate(PX, 1830); cv.scale(u, u); label(cv, 0, 0, 'MONTEUR VIDÉO', 70, GOLD); cv.restore()


def s_plage(cv, t, lt):
    """« tu te souviens de la fois où t'as mangé du sable à la plage ? Non ? Laisse-toi trois jours. » : le souvenir se construit en direct."""
    banded_sky(cv, ['#2A5A8A', '#3A6A9A', '#4A7AAA', '#5A8AB8', '#6A9AC4', '#7AAAD0'], -600, 1200, t)
    striped_sun(cv, 820, 420, 130, t, ['#FFD080', '#FFDC9A', '#FFE8B8'])
    cv.drawRect(skia.Rect.MakeLTRB(-100, 1150, W + 100, 1350), P('#3A7AAA'))
    cv.drawRect(skia.Rect.MakeLTRB(-100, 1330, W + 100, H + 100), P('#E8C88A'))
    built = clamp((t - A['plage'] - 0.2) / 2.6)                  # le souvenir « se construit »
    cv.saveLayerAlpha(None, int(255 * (0.35 + 0.65 * built)))
    actor(cv, t, PX, bust_y(170), 170, 'cringe' if t > MANGE + 0.3 else 'happy', pal=KID, seed=4, look=(0, 0.6), talk=MANGE < t < MANGE + 0.6)
    for k in range(6): circle(cv, PX - 40 + k * 16, bust_y(170) + 0.62 * 170 + 8 * math.sin(k), 9, '#C8A060')
    cv.restore()
    rnd = random.Random(int(t * 10))
    for k in range(int(18 * (1 - built))):                       # pixels pas encore « chargés »
        x = rnd.uniform(0, W); y = rnd.uniform(700, 1900); s = rnd.uniform(30, 90)
        cv.drawRect(skia.Rect.MakeXYWH(x, y, s, s), P('#1A1428', 200))
    if t > LAISSE:                                               # barre de chargement du faux souvenir
        u = pop(t, LAISSE, 0.3)
        cv.save(); cv.translate(PX, 520); cv.scale(u, u)
        opath(cv, rect(-400, -110, 800, 220, 30), '#14101C', 7)
        label(cv, 0, -30, 'FAUX SOUVENIR', 56, CREAM)
        prog = clamp((t - LAISSE) / 1.6) * 0.33
        cv.drawRoundRect(skia.Rect.MakeLTRB(-340, 20, 340, 70), 20, 20, P('#3A3050'))
        cv.drawRoundRect(skia.Rect.MakeLTRB(-340, 20, -340 + 680 * prog, 70), 20, 20, P(GOLD))
        label(cv, 0, 62, f'CHARGEMENT… {int(prog * 100)} %', 34, CREAM)
        cv.restore()


SCENES = [(0.0, s_hook, None), (S0('foot'), s_foot, 'pan_r'), (S0('labo'), s_labo, 'pan_d'), (S0('perdu'), s_perdu, 'pan_l'),
          (S0('quatre'), s_quatre, 'pan_u'), (S0('monteur'), s_monteur, 'pan_r'), (S0('plage'), s_plage, 'pan_d')]
N.SCENES = SCENES; PO.SCENES = SCENES
N.TW = TW; PO.TW = TW
N.draw_scene = TA._ds


def hook_title(cv, t):
    a = 1.0 if t < A['foot'] - 0.35 else max(0.0, 1 - (t - A['foot'] + 0.35) / 0.25)
    s = 1 + 0.04 * math.sin(t * 5)
    cv.save(); cv.translate(W / 2, 300); cv.scale(s, s)
    for i, (txt, col, size) in enumerate((('UN DE TES SOUVENIRS', CREAM, 100), ('EST FAUX', GOLD, 170))):
        f = skia.Font(FONT, size); tw = f.measureText(txt)
        if tw > 990: f.setSize(size * 990 / tw); tw = 990
        y = i * 175
        o = P(OUT, int(255 * a), stroke=f.getSize() * 0.17); o.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawString(txt, -tw / 2 + 4, y + 8, f, o); cv.drawString(txt, -tw / 2, y, f, o); cv.drawString(txt, -tw / 2, y, f, P(col, int(255 * a)))
    cv.restore()


EVENTS = [(0.0, 'impact', 0.5), (0.0, 'scrub', 0.4), (0.6, 'scrub', 0.3), (1.2, 'scrub', 0.3)]                # le souvenir qui grésille
for s0, _, kind in SCENES[1:]:
    if kind in N.DIRS: EVENTS.append((s0 - TW + 0.03, 'whoosh', 0.45))
EVENTS += [(s, 'pop', 0.2) for w, s, e, k, b in WORDS if k and s > A['foot']]
EVENTS += [(PRESQUE, 'impact', 0.5), (CA, 'powerdown', 0.5), (CA + 0.9, 'impact', 0.9), (_w('INVENTÉ')[1], 'impact', 0.6),
           (A['perdu'] + 0.3, 'sparkle', 0.2), (DETAILS - 0.1, 'pop', 0.6), (DETAILS + 0.1, 'pop', 0.6), (DETAILS + 0.3, 'pop', 0.6),
           (TOUT, 'impact', 0.9), (RETOUCHE, 'scrub', 0.6), (RETOUCHE + 0.4, 'sparkle', 0.6), (MONTEUR, 'ding', 0.6),
           (MANGE + 0.3, 'boing', 0.6), (NON, 'click', 0.5), (LAISSE, 'pop', 0.9), (LAISSE + 0.1, 'rise', 0.5)]


def frame(fi):
    t = fi / FPS
    surf = skia.Surface(OW_, OH_); cv = surf.getCanvas(); cv.scale(SC, SC)
    cv.save(); cv.translate(PX, PY); cv.rotate(0.3 * math.sin(t * 0.35)); cv.scale(1.03, 1.03); cv.translate(-PX + 8 * math.sin(t * 0.4), -PY + 8 * math.cos(t * 0.33))
    PO.scene(cv, t); cv.restore()
    cv.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad(W / 2, H / 2, 1250, [C('#000000', 0), C('#000000', 0), C('#000000', 70)], [0, 0.7, 1])))
    if t < A['foot']: hook_title(cv, t)
    if t < LAISSE: N.draw_text(cv, t)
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
    out = os.path.join(HERE, 'souvenir_4k.mp4'); hd = os.path.join(HERE, 'souvenir_1080p.mp4')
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
