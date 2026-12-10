"""Affiche LES SOUVENIRS — épisode final, version épurée (fond clair, une seule bille, typo nette) : 4K + 1080p, 9:16 et 3:4."""
import importlib.util, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
ROOT = os.path.dirname(SERIE)
sys.path.insert(0, SERIE)
sys.path.insert(0, os.path.join(ROOT, 'survie'))
import skia
import lieux as LX
from dessin import W, H, P, rrect, text, LINE


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


M = _load('souv2', os.path.join(HERE, 'montage.py'))
SS = 3
VIOLET = '#3E2E52'
CORAIL = '#E8553E'


def affiche(c):
    gt = 0.6
    LX.vgrad(c, skia.Rect.MakeLTRB(0, 0, W, H), ['#FFF6E8', '#FFE7CC'])
    rnd = random.Random(12)
    for _ in range(26):  # petites billes en filigrane
        x, y, r = rnd.uniform(40, 1040), rnd.uniform(120, 1800), rnd.uniform(10, 28)
        c.drawCircle(x, y, r, P(rnd.choice(LX.TEINTES), a=70))
    cx, cy, R = 540, 930, 290
    LX.halo(c, cx, cy, R * 1.9, '#FF8FB1', 110)  # lueur dorée douce (claire, pas sombre)
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((cx - R * 0.3, cy - R * 0.35), R * 1.4, [LX.col('#FFFFFF'), LX.col('#FF8FB1'), LX.col('#E0607F')], [0, 0.5, 1]))
    c.drawCircle(cx, cy, R + 18, p)
    clip = skia.Path(); clip.addCircle(cx, cy, R)
    c.save(); c.clipPath(clip, doAntiAlias=True)
    M.m_nous(c, cx, cy, R, gt)
    c.restore()
    c.drawCircle(cx, cy, R + 18, P(LINE, 'stroke', 10))
    c.drawCircle(cx, cy, R, P('#FFFFFF', 'stroke', 6, a=160))
    c.save(); c.translate(cx - R * 0.68, cy - R * 0.62); c.rotate(-40); c.drawPath(LX.oval(0, 0, R * 0.16, R * 0.06), P('#FFFFFF', a=220)); c.restore()  # reflet sur le bord
    # titre
    text(c, 'LES SOUVENIRS', 540, 420, 128, VIOLET)
    c.drawPath(rrect(540 - 230, 470, 460, 84, 42), P(CORAIL))
    text(c, 'ÉPISODE FINAL', 540, 532, 60, '#FFFFFF')
    # accroche
    text(c, 'UN SOUVENIR', 540, 1420, 112, VIOLET)
    text(c, 'PAR SOIR', 540, 1550, 112, CORAIL)


def main():
    from PIL import Image
    surf = skia.Surface(W * SS, H * SS); c = surf.getCanvas(); c.scale(SS, SS)
    affiche(c)
    big = Image.fromarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)).convert('RGB')
    for nom, (w, h) in (('4k', (2160, 3840)), ('1080p', (1080, 1920))):
        im = big.resize((w, h), Image.LANCZOS)
        im.save(os.path.join(HERE, f'affiche_{nom}.png'), optimize=True)
        k = w / W
        im.crop((0, int(240 * k), w, int(1680 * k))).save(os.path.join(HERE, f'affiche_{nom}_3x4.png'), optimize=True)


if __name__ == '__main__':
    main()
