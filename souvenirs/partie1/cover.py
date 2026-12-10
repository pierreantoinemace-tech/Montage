"""Affiche LES SOUVENIRS — épisode 1 (v2, nouveaux personnages) : 4K + 1080p, 9:16 et 3:4."""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
ROOT = os.path.dirname(SERIE)
sys.path.insert(0, SERIE)
sys.path.insert(0, os.path.join(ROOT, 'survie'))
import skia
import persos as PS
import lieux as LX
from dessin import W, H, P, rrect, text, LINE


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


M = _load('souv1', os.path.join(HERE, 'montage.py'))
C1 = _load('cover1', os.path.join(ROOT, 'phare', 'partie1', 'cover.py'))
SS = 3


def affiche(c):
    gt = 0.7
    LX.rue_nuit(c, gt)
    c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=90))
    LX.halo(c, 540, 1000, 700, LX.OR, 170, add=True)
    LX.bocal(c, 540, 1180, 3.0, LX.OR, gt, scene=M.m_maman, seed=7)
    c.saveLayerAlpha(None, 255)
    PS.perso(c, 250, 2050, 1000, 'toi', 'triste', t=gt, look=1)
    PS.perso(c, 850, 2050, 1000, 'maman', 'neutre', t=gt, look=-1)
    c.restore()
    vg = skia.Paint(AntiAlias=True)
    vg.setShader(skia.GradientShader.MakeRadial((540, 1000), 1150, [skia.Color(0, 0, 0, 0), skia.Color(10, 6, 24, 220)], [0.45, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), vg)
    for y0, y1, a0, a1 in ((0, 650, 230, 0), (1300, H, 0, 240)):
        g = skia.Paint(AntiAlias=True)
        g.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [skia.Color(14, 10, 30, a0), skia.Color(14, 10, 30, a1)]))
        c.drawRect(skia.Rect.MakeLTRB(0, y0, W, y1), g)
    for side in (-1, 1):
        c.drawLine(540 + side * 330, 380, 540 + side * 490, 380, P('#FFFFFF', 'stroke', 3, a=170))
    C1.neon(c, 'LES SOUVENIRS', 540, 430, 130, '#FFFFFF', LX.OR, sigma=22, sw=12)
    x, y = 540, 600
    C1.blurred(c, 16, lambda: c.drawPath(rrect(x - 260, y - 95, 520, 140, 70), P(LX.OR, a=170)))
    c.drawPath(rrect(x - 260, y - 95, 520, 140, 70), P('#1A1430', a=230))
    c.drawPath(rrect(x - 260, y - 95, 520, 140, 70), P(LX.OR, 'stroke', 7))
    text(c, 'ÉPISODE 1', x, y + 18, 96, LX.OR, LINE, 6)
    C1.neon(c, "ELLE T'A OUBLIÉ", 540, 1470, 120, '#FFFFFF', LX.OR, sigma=16, sw=12)
    C1.neon(c, 'POUR TE SAUVER', 540, 1620, 120, '#FFD23F', '#FF9A3C', sigma=20, sw=12)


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
