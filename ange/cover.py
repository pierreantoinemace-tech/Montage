"""Cover ANGE GARDIEN : Lina sur les rails, le train arrive, une plume dorée tombe."""
import os, sys
sys.argv = sys.argv[:1]
import montage as M
import skia
import decors_a as A
HERE = os.path.dirname(os.path.abspath(__file__))


def cover(c):
    gt = 0.2
    M.plan(c, [(1.0, lambda c: (A.passage_niveau(c, gt, barriere=1.0, train_u=0.6),
                                 M.pers(c, 330, 1760, 760, 'lina', 'choc', gt=0, blink=False, look=0.8)))], 0, 40, 1.12, 0)
    A.plume(c, 800, 820, 1.5, 25)
    M.vignette(c, 110)
    M.titre(c, 'SI TU VAS MOURIR…', 250, 110, '#FFFFFF')
    M.titre(c, 'TON ANGE GARDIEN', 385, 110, M.JAUNE)
    M.titre(c, 'TE SAUVE', 515, 110, M.JAUNE)


s = skia.Surface(2160, 3840); c = s.getCanvas(); c.scale(2, 2)
cover(c)
s.makeImageSnapshot().save(os.path.join(HERE, 'cover_4k.png'), skia.kPNG)
from PIL import Image
im = Image.open(os.path.join(HERE, 'cover_4k.png')).convert('RGB')
im.resize((1080, 1920), Image.LANCZOS).save(os.path.join(HERE, 'cover_1080.png'))
im.crop((0, 200, 2160, 3080)).resize((1080, 1440), Image.LANCZOS).save(os.path.join(HERE, 'cover_3x4.png'))
