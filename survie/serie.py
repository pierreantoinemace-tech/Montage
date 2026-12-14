"""Infrastructure commune de montage SURVIE (à partir de la Partie 2).
Une partie = un dossier avec voix.wav, voix16k.wav, words.json + un montage.py qui définit ses plans
et appelle Episode(...).main().
"""
import json, math, os, subprocess, sys, wave
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'cerveau'))
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE

FPS = 30


# ------------------------------------------------------------------ voix
class Voix:
    def __init__(self, folder, fix=None, fix_fn=None):
        self.folder = folder
        raw = json.load(open(os.path.join(folder, 'words.json')))
        out = []
        for w, s, e in raw:
            if w in ('«', '»'):
                continue
            if (w.startswith("'") or w.startswith('-')) and out:
                out[-1]['raw'] += w; out[-1]['e'] = e
                continue
            out.append(dict(raw=w, s=s, e=e))
        fix = fix or {}
        for w in out:
            r = w['raw']
            w['brk'] = r.rstrip()[-1:] in '.,?!'
            t = r.strip(' .,?!«»').upper()
            w['t'] = fix.get(t, t)
        if fix_fn:
            fix_fn(out)
        self.words = out
        wv = wave.open(os.path.join(folder, 'voix16k.wav'))
        a = np.frombuffer(wv.readframes(wv.getnframes()), np.int16).astype(float)
        f = 320; n = len(a) // f
        self.en = 20 * np.log10(np.sqrt((a[:n * f].reshape(n, f) ** 2).mean(1)) + 1)

    def snap(self, t, win=0.22):
        i0, i1 = max(0, int((t - win) / 0.02)), int((t + win) / 0.02)
        i = i0 + int(np.argmin(self.en[i0:i1]))
        return round(i * 0.02 + 0.01, 3)

    def wt(self, word, after=0.0, nth=1):
        k = 0
        for w in self.words:
            if w['t'] == word and w['s'] >= after - 0.05:
                k += 1
                if k == nth:
                    return w['s']
        raise KeyError(word)

    @property
    def end(self):
        return self.words[-1]['e']


# ------------------------------------------------------------------ outils visuels
def darkness(c, a, lights=()):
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
            p2.setShader(skia.GradientShader.MakeRadial((x1, y1), wd * 1.3, [skia.ColorBLACK, skia.ColorTRANSPARENT]))
            c.drawCircle(x1, y1, wd * 1.3, p2)
        else:
            (x, y), r = L[1], L[2]
            p.setShader(skia.GradientShader.MakeRadial((x, y), r, [skia.ColorBLACK, skia.ColorTRANSPARENT]))
            c.drawCircle(x, y, r, p)
    c.restore()


def eyes_in_dark(c, info, t, big=False):
    x, hcy, r = info['head']
    cy = hcy + r * 0.12
    if (t % 2.7) < 0.12:
        return
    for side in (-1, 1):
        ex = x + side * r * 0.32
        c.drawCircle(ex, cy, r * (0.17 if big else 0.13), P('#FFFFFF'))
        c.drawCircle(ex, cy, r * 0.055, P('#111111'))


def pill(c, s, y, color=None):
    tw = D.measure(s, 54)
    shape(c, rrect(540 - tw / 2 - 30, y - 60, tw + 60, 80, 40), color or D.ST['accent'], 5)
    text(c, s, 540, y, 54, '#FFFFFF')


def jour_card(c, lt, n, night=False):
    bg = '#141B38' if night else '#2C3446'
    c.drawRect(skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), P(bg))
    for i in range(-20, 30):
        c.drawLine(i * 90, -300, i * 90 + 1600, H + 300, P('#FFFFFF', 'stroke', 28, a=10))
    x0, y0, x1, y1 = 150, 520, 930, 1420
    c.drawPath(rrect(x0 + 22, y0 + 26, x1 - x0, y1 - y0, 40), P('#000000', a=90))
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
    size = 640 if n < 10 else 520
    text(c, str(n), 540, y1 - 130, size, D.ST['accent'] if night else LINE, scale=s)
    if lt < 0.3:
        u = ease(lt / 0.3)
        c.save(); c.translate(540, y0 + 220); c.rotate(-25 * u); c.scale(1, 1 - u)
        c.translate(0, -u * 300)
        shape(c, rrect(x0 - 540, 0, x1 - x0, y1 - y0 - 220, 30), paper, 8)
        text(c, str(n - 1), 0, y1 - y0 - 350, size, LINE, alpha=255 * (1 - u))
        c.restore()


def choice_buttons(c, gt, t_a, t_b, a_txt, b_txt, t_end):
    pulse = lambda ph: 1 + 0.03 * math.sin(gt * 6 + ph)
    for (t0, y, colr, txt, ph) in ((t_a, 870, '#3FB950', a_txt, 0), (t_b, 1200, D.ST['accent'], b_txt, 2)):
        if gt > t0:
            s = back_out((gt - t0) / 0.22) * pulse(ph)
            c.save(); c.translate(540, y); c.scale(s, s)
            shape(c, rrect(-400, -140, 800, 260, 60), colr, 10)
            f = 150 if D.measure(txt, 150) < 700 else 150 * 700 / D.measure(txt, 150)
            text(c, txt, 0, f * 0.4, f, '#FFFFFF', LINE, 14)
            c.restore()
    if gt > t_end:
        u = back_out((gt - t_end) / 0.25)
        text(c, 'RÉPONDS EN COMMENTAIRE', 540, 1440, 70, D.ST['key'], LINE, 10, scale=u)


# ------------------------------------------------------------------ épisode
class Episode:
    def __init__(self, folder, voix, plan, end, key_y=(), key_r=(), no_cap=(), tr=0.2, cap_y=1450, name='survie'):
        self.folder, self.v, self.end, self.tr, self.cap_y, self.name = folder, voix, end, tr, cap_y, name
        self.plan = plan
        self.cuts = [0.0] + [voix.snap(t) if snap else t for t, _, _, snap in plan[1:]] + [end + 5]
        self.key_y, self.key_r = set(key_y), set(key_r)
        self.no_cap = list(no_cap)
        self.chunks = self._chunks()

    def _chunks(self):
        out, cur = [], []
        for w in self.v.words:
            cur.append(w)
            if w['brk'] or len(cur) >= 3 or len(' '.join(x['t'] for x in cur)) > 13:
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

    def captions(self, c, t):
        for a, b in self.no_cap:
            if a <= t < b:
                return
        for s, e, ch in self.chunks:
            if s <= t < e:
                f = 100
                words = [w['t'] for w in ch]
                ws = [D.measure(x, f) for x in words]
                total = sum(ws) + 28 * (len(ws) - 1)
                sc = min(1.0, 940 / total)
                pop = lerp(0.82, 1.0, back_out((t - s) / 0.12))
                c.save(); c.translate(540, self.cap_y); c.scale(sc * pop, sc * pop)
                x = -total / 2
                for wd, ww, w in zip(words, ws, ch):
                    colr = D.ST['key'] if wd in self.key_y else ('#FF5A3C' if wd in self.key_r else '#FFFFFF')
                    text(c, wd, x, 0, f, colr, LINE, 20, align='left', alpha=255 if t >= w['s'] - 0.03 else 150)
                    x += ww + 28
                c.restore()
                return

    def shot_index(self, t):
        for i in range(len(self.plan)):
            if self.cuts[i] <= t < self.cuts[i + 1]:
                return i
        return len(self.plan) - 1

    def draw_shot(self, c, i, t, dx, dy):
        c.save(); c.translate(dx, dy)
        c.clipRect(skia.Rect.MakeLTRB(0, 0, W, H))
        self.plan[i][1](c, t - self.cuts[i], t)
        c.restore()

    def frame(self, c, t):
        i = self.shot_index(t)
        TR = self.tr
        nxt = i + 1 if i + 1 < len(self.plan) and t > self.cuts[i + 1] - TR / 2 else None
        prv = i - 1 if i > 0 and t < self.cuts[i] + TR / 2 else None
        if nxt is not None or prv is not None:
            a, b = (i, nxt) if nxt is not None else (prv, i)
            p = ease((t - (self.cuts[b] - TR / 2)) / TR)
            vx, vy = {'left': (-W, 0), 'right': (W, 0), 'up': (0, -H), 'down': (0, H)}[self.plan[b][2]]
            self.draw_shot(c, a, t, vx * p, vy * p)
            self.draw_shot(c, b, t, -vx * (1 - p), -vy * (1 - p))
        else:
            self.draw_shot(c, i, t, 0, 0)
        self.captions(c, t)

    def render_frame(self, t, scale=1):
        surf = skia.Surface(int(W * scale), int(H * scale))
        c = surf.getCanvas(); c.scale(scale, scale); c.clear(skia.ColorBLACK)
        self.frame(c, t)
        return surf

    def _raw(self, args):
        t, scale = args
        return self.render_frame(t, scale).makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()

    def apercu(self, times):
        out = os.path.join(self.folder, 'apercu'); os.makedirs(out, exist_ok=True)
        for t in times:
            self.render_frame(t).makeImageSnapshot().save(os.path.join(out, f'f_{t:05.2f}.png'), skia.kPNG)

    def mix(self, events):
        import sfx
        base = os.path.join(self.folder, 'voix_long.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(self.folder, 'voix.wav'), '-af',
                        f'apad=whole_dur={self.end}', '-t', str(self.end), '-ar', '48000', '-ac', '1', base], check=True)
        ev = [(self.cuts[k] - 0.12, 'whoosh', 0.35) for k in range(1, len(self.plan))] + list(events)
        sfx.mix(base, ev, os.path.join(self.folder, 'mix.wav'), level=0.38)

    def rendu(self, events):
        from multiprocessing import Pool
        self.mix(events)
        n = int(self.end * FPS)
        out4 = os.path.join(self.folder, f'{self.name}_4k.mp4')
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '2160x3840',
                                '-r', str(FPS), '-i', '-', '-i', os.path.join(self.folder, 'mix.wav'),
                                '-c:v', 'libx264', '-profile:v', 'high', '-level', '5.1', '-crf', '15', '-preset', 'medium',
                                '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', str(self.end),
                                '-movflags', '+faststart', out4], stdin=subprocess.PIPE)
        global _EP
        _EP = self
        with Pool(int(os.environ.get('RENDU_PROCS', 4)), maxtasksperchild=int(os.environ.get('RENDU_RECYCLE', 0)) or None) as pool:
            lot = int(os.environ.get('RENDU_LOT', 48))  # par lots : la mémoire reste bornée même si une image est lente
            for k0 in range(0, n, lot):
                for j, b in enumerate(pool.imap(_raw_global, [(k / FPS, 2) for k in range(k0, min(n, k0 + lot))], chunksize=2)):
                    enc.stdin.write(b)
                    if (k0 + j) % 60 == 0:
                        print(f'{k0 + j}/{n}', flush=True)
        enc.stdin.close(); enc.wait()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out4, '-vf', 'scale=1080:1920:flags=lanczos',
                        '-c:v', 'libx264', '-profile:v', 'high', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', os.path.join(self.folder, f'{self.name}_1080.mp4')], check=True)


_EP = None


def _raw_global(args):
    return _EP._raw(args)


# ------------------------------------------------------------------ bruitages en plus
def sfx_lib():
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
        return np.sin(2 * np.pi * 60 * t) * np.exp(-t * 18) + sfx.click(0.25)[:len(t)] * 0.3

    def crickets(d=1.2):
        t = sfx._t(d)
        chirp = np.sin(2 * np.pi * 4600 * t) * (np.sin(2 * np.pi * 30 * t) > 0.3) * (np.sin(2 * np.pi * 2.2 * t) > 0)
        return chirp * 0.15 * sfx._env(len(t), 0.05, 0.2)

    def wind(d=2.0):
        n = sfx.rng.standard_normal(int(d * S))
        cut = 300 + 500 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * sfx._t(d)))
        return sfx._lp(n, cut) * 3 * sfx._env(len(n), 0.3, 0.6)

    def tick():
        return sfx.click(0.03) * 0.8

    return dict(knock=knock, growl=growl, thud=thud, crickets=crickets, wind=wind, tick=tick, sfx=sfx)


def subscribe_cta(c, gt, t0, y=1580, sub='POUR NE PAS RATER LA SUITE'):
    """Bouton « Abonne-toi pour la suite » avec cloche qui s'agite (écran final)."""
    if gt < t0:
        return
    u = back_out((gt - t0) / 0.25)
    pulse = 1 + 0.04 * math.sin((gt - t0) * 7)
    c.save(); c.translate(540, y); c.scale(u * pulse, u * pulse)
    shape(c, rrect(-330, -62, 660, 124, 62), '#FE2C55', 7)
    text(c, '+ ABONNE-TOI', -30, 22, 64, '#FFFFFF')
    # cloche
    a = math.sin((gt - t0) * 18) * 18 * max(0, 1 - (gt - t0) / 1.5)
    c.save(); c.translate(250, -6); c.rotate(a)
    bell = skia.Path(); bell.moveTo(-30, 24); bell.quadTo(-30, -36, 0, -38); bell.quadTo(30, -36, 30, 24); bell.close()
    shape(c, bell, '#FFD23F', 5)
    c.drawCircle(0, 30, 8, P('#FFD23F'))
    c.restore()
    c.restore()
    if gt > t0 + 0.25:
        text(c, sub, 540, y + 115, 48, '#FFFFFF', LINE, 8)
