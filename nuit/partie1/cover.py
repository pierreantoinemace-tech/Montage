"""Affiche LA NUIT — partie 1 : Tom tout seul devant la porte, la nuit. 4K + 1080p, 9:16 et 3:4."""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location('nuit1', os.path.join(HERE, 'montage.py'))
MT = importlib.util.module_from_spec(spec); spec.loader.exec_module(MT)
import skia
import persos as PS
import couches as K
import decor as DC
from dessin import shape, rrect
from dessin import W, H, P, shape, rrect, text, LINE

SS = 3


def affiche(c):
    # ciel étoilé, lune, toits lointains, une rue aux volets fermés
    K.vgrad(c, skia.Rect.MakeLTRB(-10, -10, W + 10, H + 10), MT.NUIT)
    import random
    rnd = random.Random(7)
    for _ in range(70):
        c.drawCircle(rnd.uniform(0, W), rnd.uniform(0, 700), rnd.uniform(1.5, 4), P('#FFFFFF', a=int(rnd.uniform(120, 230))))
    K.halo(c, 860, 230, 460, MT.LUNE, 130)
    c.drawCircle(860, 230, 90, P('#F4F7FF'))
    MT.skyline(c, 1.0, y=900, seed=4)
    c.save(); c.translate(540, 1000); c.scale(0.55, 0.55); c.translate(-540, -1000)
    MT.rue(c, 0.0, 0.7, 0.4, seed=5, y=564, lampes=False)
    c.restore()
    MT.nuit_voile(c, 0.8)
    for _ in range(14):  # quelques fenêtres encore allumées
        x, y = rnd.uniform(40, 1040), rnd.uniform(330, 680)
    K.halo(c, 860, 230, 460, MT.LUNE, 120)
    c.drawCircle(860, 230, 90, P('#F4F7FF'))
    p = skia.Paint(AntiAlias=True)  # voile sombre derrière le titre
    p.setShader(skia.GradientShader.MakeRadial((540, 470), 560, [K.col('#0A0E24', 150), K.col('#0A0E24', 0)]))
    c.drawRect(skia.Rect.MakeLTRB(0, 150, W, 800), p)
    MT.brume(c, 0.0, 1000, 70)
    # le perron, au premier plan (même porte que dans la vidéo)
    k = 0.86
    c.save()
    clip = skia.Path(); clip.addRect(skia.Rect.MakeLTRB(-10, 760, W + 10, H + 10)); c.clipPath(clip, doAntiAlias=True)
    c.translate(540, 1920); c.scale(k, k); c.translate(-540, -1920)
    MT.porche(c, 0.0)
    K.halo(c, 550, 1700, 420, '#FFC870', 170)  # lumière chaude sous la porte
    c.drawRect(skia.Rect.MakeLTRB(300, 1688, 800, 1700), P('#FFD98A'))
    f = lambda cc: PS.perso(cc, 200, 1760, 600, 'tom', 'triste', mains=[(150, 1600), (318, 1320)], t=0.6, look=0.8, ombre=False, bob=False)
    MT.ombre_mur(c, f)
    MT.contre_jour(c, f, dessine=False)
    MT.calque(c, f, contour=5, ombre=(14, 18, 12, 90))
    DC.chat(c, 900, 1765, 0.9, 0.6, '#E0A243')
    MT.brume(c, 1.3, 1780, 80)
    text(c, 'TOC', 470, 1050, 90, '#CFE0FF', LINE, 9, rot=8)
    c.restore()
    # avant-toit du perron
    shape(c, rrect(-20, 740, W + 40, 50, 6), '#3A2E44', 6)
    for x in range(0, W, 60):
        c.drawLine(x, 745, x, 785, P('#2A2234', 'stroke', 4))
    # textes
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
