"""Affiche LA NUIT — partie 1 : Tom tout seul devant la porte, la nuit. 4K + 1080p, 9:16 et 3:4."""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location('nuit1', os.path.join(HERE, 'montage.py'))
MT = importlib.util.module_from_spec(spec); spec.loader.exec_module(MT)
import skia
import persos as PS
import couches as K
from dessin import W, H, P, shape, rrect, text, LINE

SS = 3


def affiche(c):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, 1640)], [K.col('#1A2550'), K.col('#2E4078'), K.col('#4F68A6')], [0, 0.6, 1]))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 1640), p)
    K.halo(c, 860, 230, 420, MT.LUNE, 120)
    c.drawCircle(860, 230, 90, P('#F4F7FF'))
    # mur de la maison et la porte, à plat
    c.drawRect(skia.Rect.MakeLTRB(0, 760, W, 1640), P('#3E4A78'))
    c.drawLine(0, 760, W, 760, P('#2A3360', 'stroke', 8))
    shape(c, rrect(330, 840, 420, 800, 8), '#8C5A3C', 8)
    for k in range(2):
        shape(c, rrect(370, 890 + k * 370, 340, 320, 10), '#7A4C32', 5)
    shape(c, rrect(440, 1190, 200, 36, 6), '#5A3A26', 4); c.drawRect(skia.Rect.MakeXYWH(448, 1194, 184, 28), P('#B8B8C0'))
    c.drawCircle(380, 1250, 16, P('#E0C060'))
    # lumière chaude qui passe sous la porte
    K.halo(c, 540, 1645, 260, '#FFC870', 200)
    c.drawRect(skia.Rect.MakeLTRB(340, 1632, 740, 1644), P('#FFD98A'))
    p.setShader(skia.GradientShader.MakeLinear([(0, 1640), (0, H)], [K.col('#2E365E'), K.col('#151A33')]))
    c.drawRect(skia.Rect.MakeLTRB(0, 1640, W, H), p)
    MT.nuit_voile(c, 0.35)
    # Tom, tout petit, qui frappe
    PS.ombre_sol(c, 250, 1700, 470)
    MT.ombre_mur(c, lambda cc: PS.perso(cc, 250, 1700, 470, 'tom', 'triste', mains=[(170, 1600), (372, 1390)], t=0.6, look=0.8, ombre=False, bob=False), dx=70, dy=14)
    MT.calque(c, lambda cc: PS.perso(cc, 250, 1700, 470, 'tom', 'triste', mains=[(170, 1600), (372, 1390)], t=0.6, look=0.8, ombre=False, bob=False),
              contour=5, ombre=(14, 18, 12, 90))
    text(c, 'TOC', 520, 1340, 80, '#CFE0FF', LINE, 8, rot=8)
    text(c, 'LA NUIT  ·  PARTIE 1', MT.SAFE_CX, 330, 44, '#FFFFFF')
    MT.titre(c, 'MON PETIT FRÈRE', 470, 104, '#FFFFFF')
    MT.titre(c, 'EST RESTÉ DEHORS', 590, 104, MT.JAUNE)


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
