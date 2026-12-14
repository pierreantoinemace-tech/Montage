"""Cover PERSONNE (style Hilda) : la foule de dos, un vieil homme qui s'efface, compteur à 0."""
import os, sys
sys.argv = sys.argv[:1]
import montage as M
import skia
import decors_h as D
from dessin import text
from hilda import fill
HERE = os.path.dirname(os.path.abspath(__file__))


def cover(c):
    gt, lt = 2.55, 2.55
    cx, cy, z, r = 0, -20, 1.12, 0
    u = 0.55

    def foule(c):
        for x, q in ((120, 'passant1'), (310, 'passant2'), (790, 'passant2'), (970, 'passant1')):
            M.pers(c, x, 1560, 640, q, dos=True, gt=0, seed=x)

    def lui(c):
        M.pers(c, 540, 1840, 1000, 'inconnu', 'choc', gt=gt, blink=False, a=int(255 * (1 - u * 0.8)))
        D.particules(c, 540, 1840, 900, 0.7, gt, n=120)
    M.plan(c, [(0.4, lambda c: M.rue(c, gt)), (0.8, foule), (1.0, lui)], cx, cy, z, r)
    M.vignette(c, 90)
    D.compteur(c, 540, 640, 0, 1.9, rouge=True)
    M.titre(c, 'SI PLUS PERSONNE', 230, 104, '#FFFFFF')
    M.titre(c, 'NE DIT TON PRÉNOM…', 355, 104, '#FFFFFF')
    M.titre(c, 'TU DISPARAIS', 500, 130, M.JAUNE)


s = skia.Surface(2160, 3840); c = s.getCanvas(); c.scale(2, 2)
cover(c)
s.makeImageSnapshot().save(os.path.join(HERE, 'cover_4k.png'), skia.kPNG)
from PIL import Image
im = Image.open(os.path.join(HERE, 'cover_4k.png')).convert('RGB')
im.resize((1080, 1920), Image.LANCZOS).save(os.path.join(HERE, 'cover_1080.png'))
im.crop((0, 200, 2160, 3080)).resize((1080, 1440), Image.LANCZOS).save(os.path.join(HERE, 'cover_3x4.png'))
