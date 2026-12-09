"""Affiche LE PHARE — épisode final : 4K + 1080p, 9:16 et 3:4."""
import importlib.util, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
sys.path.insert(0, SERIE)
sys.path.insert(0, os.path.join(os.path.dirname(SERIE), 'survie'))
import skia
from dessin import W, H, P, rrect, text, LINE


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


C1 = _load('cover1', os.path.join(SERIE, 'partie1', 'cover.py'))
E4 = _load('phare4', os.path.join(HERE, 'montage.py'))
from sil import halo, blurred, silhouette, ciel, mer, phare

SS = 3


def affiche(c):
    gt = 0.6
    ciel(c, 'nuit', 1250, seed=9)
    mer(c, gt, 1250, 'nuit')
    halo(c, 560, 1150, 900, '#FFD9B0', 110)
    E4.ames(c, gt, 14, 0.15, seed=12, hmax=420, deep=1450)
    phare(c, 180, 1420, 700, gt, beam=None, lamp=0.0)
    E4.rochers(c, 1560)
    silhouette(c, 640, 1580, 560, 'toi', 'debout', t=gt, face=-1, rim='#FFD9B0', hands=[(520, 1180), (560, 1230)])
    silhouette(c, 520, 1580, 740, 'mere', 'debout', t=gt, face=1, vent=0.5, rim='#FFD9B0', hands=[(650, 1160), (640, 1260)])
    E4.poussiere(c, gt, 70, 5, '#FFE6C8')
    vg = skia.Paint(AntiAlias=True)
    vg.setShader(skia.GradientShader.MakeRadial((560, 1100), 1150, [skia.Color(0, 0, 0, 0), skia.Color(3, 4, 12, 225)], [0.45, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), vg)
    for y0, y1, a0, a1 in ((0, 650, 235, 0), (1280, H, 0, 245)):
        g = skia.Paint(AntiAlias=True)
        g.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [skia.Color(4, 4, 14, a0), skia.Color(4, 4, 14, a1)]))
        c.drawRect(skia.Rect.MakeLTRB(0, y0, W, y1), g)
    for side in (-1, 1):
        c.drawLine(540 + side * 270, 380, 540 + side * 470, 380, P('#FFFFFF', 'stroke', 3, a=170))
    C1.neon(c, 'LE PHARE', 540, 430, 150, '#FFFFFF', '#FFB45C', sigma=22, sw=12)
    x, y = 540, 600
    blurred(c, 16, lambda: c.drawPath(rrect(x - 300, y - 95, 600, 140, 70), P('#FF5A3C', a=170)))
    c.drawPath(rrect(x - 300, y - 95, 600, 140, 70), P('#0B0814', a=230))
    c.drawPath(rrect(x - 300, y - 95, 600, 140, 70), P('#FF5A3C', 'stroke', 7))
    text(c, 'ÉPISODE FINAL', x, y + 18, 84, '#FF5A3C', LINE, 6)
    C1.neon(c, 'ON ÉTEINT', 540, 1470, 130, '#FFFFFF', '#FFB45C', sigma=16, sw=12)
    C1.neon(c, 'LE PHARE', 540, 1620, 140, '#FFD23F', '#FF9A3C', sigma=22, sw=12)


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
