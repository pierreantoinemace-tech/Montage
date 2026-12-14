"""PERSONNE — tu ne vis que tant qu'on dit ton prénom. Style adulte, pose droite.
python3 montage.py apercu [t...] | rendu | debut
"""
import importlib.util, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
_argv = sys.argv
sys.argv = sys.argv[:1]
_spec = importlib.util.spec_from_file_location('nuit1', os.path.join(ROOT, 'nuit', 'partie1', 'montage.py'))
NT = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(NT)
sys.argv = _argv
sys.path.insert(0, HERE)
import skia
import serie as S
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, back_out, LINE
import persos as PS
import couches as K
from couches import calque, halo, vgrad
import decor as DC
import cartoon as CT
import visage as VZ
import persos_personne  # noqa: F401  (distribution)

VZ.MAT = True
CT.DROIT = True
O1, HZ = NT.O1, NT.HZ
titre, etiquette, plan = O1.titre, O1.etiquette, O1.plan
JAUNE, ROUGE, SAFE_CX, KW_PERSO = O1.JAUNE, O1.ROUGE, O1.SAFE_CX, O1.KW_PERSO
souvenir, chaud = NT.souvenir, O1.chaud
BLEU_VIE = '#7FE0FF'


def _fix(words):
    m = {"S'ENVISITENT": 'SANS VISITE', 'BRODÉE': 'BRODÉ'}
    out = []
    for w in words:
        w['t'] = m.get(w['t'], w['t'])
        if w['t'].strip(' «»"!?') == '':
            continue
        if w['t'] == 'PERSONNE' and 44.3 < w['s'] < 44.8:
            w['t'] = '« PERSONNE »'
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix_fn=_fix)
wt = V.wt
END = round(V.end + 1.4, 2)


# ------------------------------------------------------------------ outils
def compteur(c, x, y, n, s=1.0, a=255, coul=BLEU_VIE):
    """Le chiffre de vie au-dessus d'une tête : sablier + nombre de jours, lueur."""
    c.save(); c.translate(x, y); c.scale(s, s)
    txt = n if isinstance(n, str) else f'{int(n):,}'.replace(',', ' ') + (' JOUR' if int(n) <= 1 else ' JOURS')
    w = 76 + 27 * len(txt)
    halo(c, 0, 0, w * 0.9, coul, int(110 * a / 255))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2, -42, w / 2, 42), 42, 42), P('#0E1A2A', a=int(200 * a / 255)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2, -42, w / 2, 42), 42, 42), P(coul, 'stroke', 5, a=a))
    sx = -w / 2 + 34
    c.drawPath(poly([(sx - 12, -20), (sx + 12, -20), (sx, 0), (sx + 12, 20), (sx - 12, 20), (sx, 0)]), P(coul, a=a))
    text(c, txt, sx + 22, 18, 54, '#FFFFFF', align='left', alpha=a)
    c.restore()


def disparition(c, fn, u, gt, x, y0, y1, seed=1):
    """Dessine fn de plus en plus transparent (u : 0 → 1) avec des particules qui s'envolent."""
    if u < 1:
        p = skia.Paint(); p.setAlphaf(max(0.0, 1 - u))
        c.saveLayer(None, p); fn(c); c.restore()
    rnd = random.Random(seed)
    for k in range(int(140 * min(1, u * 2))):
        px = x + rnd.uniform(-230, 230); py = rnd.uniform(y1, y0)
        dy = (gt * rnd.uniform(60, 160) + rnd.uniform(0, 300)) % 400
        al = int(230 * (1 - u * 0.6) * (1 - dy / 400))
        c.drawCircle(px + math.sin(gt * 2 + k) * 10, py - dy, rnd.uniform(4, 11), P('#FFFFFF' if k % 3 == 0 else BLEU_VIE, a=max(0, al)))


def rue_jour(c, gt, seed=8, y=1500):
    vgrad(c, skia.Rect.MakeLTRB(-3000, -3000, 4000, 3000), ['#3E3A6A', '#C9787A', '#F4B884'])
    halo(c, 760, 760, 520, '#FFD9A0', 150)
    NT.skyline(c, 0.35, y=y - 260, seed=seed)
    NT.rue(c, gt, 0.0, 0.25, seed=seed, y=y, lampes=False)


PS.CAST['pass1'] = dict(PS.CAST['lucie'], cheveux=('#2A1A12', 'carre'), haut=('#3F6A5A', 'cire', '#2F5648'), bas=('#2E3550', 'pantalon'), metre=False)
PS.CAST['pass2'] = dict(PS.CAST['enzo_p'], cheveux=('#3A2418', 'court'), haut=('#8A3A3A', 'cire', '#6E2E2E'), bas=('#3A3A44', 'pantalon'), blason=False)
PS.CAST['pass3'] = dict(PS.CAST['lucie'], cheveux=('#C89060', 'longs'), haut=('#C8A050', 'gilet', '#F2EADC'), bas=('#4A4A5A', 'jupe'), metre=False)


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    """Accroche : dans une rue bondée, un vieil homme s'efface ; son compteur de vie tombe 3 → 0. Personne ne le regarde."""
    cx, cy, z, r = DC.camera(lt, 3.2, [(0, 0, 40, 1.06, 0), (1, 0, -60, 1.28, 0)], gt, 0.5)
    n = 3 if lt < 0.7 else 2 if lt < 1.3 else 1 if lt < 1.9 else 0
    u = ease(clamp((lt - 1.9) / 1.1)) * 0.92 + clamp((lt - 0.3) / 1.6) * 0.08

    def homme(c):
        PS.perso(c, 540, 1880, 1000, 'enzo_v', 'choc', t=gt, look=0.0, blink=False, ombre=False)

    def passants(c):
        # la foule discute en petits groupes, tournée vers elle-même : personne ne le regarde
        for x, q, lk, hh in ((110, 'pass1', 0.8, 660), (300, 'pass2', -0.8, 700), (800, 'pass3', 0.8, 650), (985, 'pass1', -0.8, 690)):
            PS.perso(c, x, 1650, hh, q, 'content', t=gt * 1.5 + x, look=lk, ombre=False, back=True)
    plan(c, [(0.4, lambda c: rue_jour(c, gt), dict(contour=2, flou=2)),
             (0.8, passants, dict(contour=4, flou=1.5, anim=True)),
             (1.0, lambda c: disparition(c, homme, u, gt, 540, 1880, 900), None)], cx, cy, z, r)
    pop = back_out(clamp((lt % 0.6) / 0.2)) if lt < 2.0 else 1.0
    compteur(c, 540, 560, n, 1.7 * (0.85 + 0.15 * pop), int(255 * (1 - clamp((lt - 2.6) / 0.4))), ROUGE if n <= 1 else BLEU_VIE)
    titre(c, 'SI PLUS PERSONNE NE DIT', 250, 84, '#FFFFFF')
    titre(c, 'TON PRÉNOM… TU DISPARAIS', 350, 84, JAUNE)


def _c(word, after=0, nth=1, d=0.05):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'left', False),
    (_c('CHAQUE', 3.0), s_hook, 'left', True),
]


class Final(HZ.Final):
    pass


def build():
    ep = Final(HERE, V, PLAN, END, name='personne', cap_y=1280,
               key_y={'PERSONNE', '« PERSONNE »', 'PRÉNOM', 'PRÉNOMS', 'LUCIE', 'ENZO', 'VIE'},
               key_r={'DISPARAIS', 'DISPARU', 'PAUVRE', 'JAMAIS'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.05)]
    return ep


def events(ep):
    return []


def debut(ep, t1=3.3, nom='debut_3s.mp4'):
    """Rend seulement les premières secondes (1080p) avec la voix, pour validation rapide."""
    import subprocess
    from multiprocessing import Pool
    S._EP = ep
    ep.mix([])
    n = int(t1 * S.FPS)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1080x1920', '-r', str(S.FPS), '-i', '-',
                            '-i', os.path.join(HERE, 'mix.wav'), '-t', str(t1), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
                            '-movflags', '+faststart', os.path.join(HERE, nom)], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(S._raw_global, [(k / S.FPS, 1) for k in range(n)], chunksize=2):
            enc.stdin.write(b)
    enc.stdin.close(); enc.wait()


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        n = len(PLAN)
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < n else END - 0.8 for i in range(n)]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        os.makedirs(os.path.join(HERE, 'apercu'), exist_ok=True)
        ep.apercu(ts)
        from PIL import Image
        cols, rows = 6, (len(ts) + 5) // 6
        s = Image.new('RGB', (cols * 220, rows * 391), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((220, 391)), ((i % cols) * 220, (i // cols) * 391))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'debut':
        debut(ep)
    elif cmd == 'rendu':
        ep.rendu(events(ep))
