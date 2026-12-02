"""Aperçus décor Partie 2 (métro) avant la voix : python3 apercu.py -> apercu/*.png"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import skia
import dessin as D
from dessin import W, H, P, shape, rrect, text, LINE

OUT = os.path.join(HERE, 'apercu')
os.makedirs(OUT, exist_ok=True)


def pill(c, s, y):
    tw = D.measure(s, 54)
    shape(c, rrect(540 - tw / 2 - 30, y - 60, tw + 60, 80, 40), D.ST['accent'], 5)
    text(c, s, 540, y, 54, '#FFFFFF')


def cap(c, words):
    f = 100
    ws = [D.measure(w, f) for w, _ in words]
    x = 540 - (sum(ws) + 28 * (len(ws) - 1)) / 2
    for (w, colr), ww in zip(words, ws):
        text(c, w, x, 1450, f, colr, LINE, 20, align='left'); x += ww + 28


def save(surf, name):
    surf.makeImageSnapshot().save(os.path.join(OUT, name), skia.kPNG)


# 1) image 0 : JOUR 1, rame bondée de zombies derrière les vitres
s = skia.Surface(W, H); c = s.getCanvas()
D.metro_bg(c, t=0.4, bang=1.0)
D.poles(c)
D.person(c, 250, 1700, 520, 'controleur', 'peur', 'bas', t=0.3, prop='ticket')
D.person(c, 560, 1740, 520, 'toi', 'peur', 'peur', t=0.3)
D.person(c, 870, 1720, 450, 'mamie', 'decide', 'caddie', t=0.3)
D.caddie(c, 690, 1500, 0.8)
pill(c, 'PARTIE 2', 190)
text(c, 'JOUR 1', 540, 545 - 280 + 280, 290, '#FFFFFF', LINE, 26)
cap(c, [('LIGNE', '#FFFFFF'), ('13', D.ST['key'])])
save(s, 'p2_jour1.png')

# 2) Jour 3 : le contrôleur contrôle, la mamie a son « studio »
s = skia.Surface(W, H); c = s.getCanvas()
D.metro_bg(c, t=1.0, curtain=1.0, zombies=True, bang=0.3)
D.person(c, 330, 1760, 640, 'controleur', 'decide', 'tend', t=1.0, prop='ticket')
D.person(c, 840, 1700, 470, 'mamie', 'fier', 'hanches', t=1.0)
cap(c, [('SON', '#FFFFFF'), ('STUDIO', D.ST['key'])])
save(s, 'p2_jour3.png')

# 3) Jour 7 : des phares au fond du tunnel
s = skia.Surface(W, H); c = s.getCanvas()
D.tunnel(c, headlights=0.6)
cap(c, [('DES', '#FFFFFF'), ('PHARES', D.ST['key'])])
save(s, 'p2_jour7.png')

from PIL import Image
ims = [Image.open(os.path.join(OUT, f)).resize((540, 960)) for f in ('p2_jour1.png', 'p2_jour3.png', 'p2_jour7.png')]
sheet = Image.new('RGB', (3 * 540 + 40, 960), 'white')
for i, im in enumerate(ims):
    sheet.paste(im, (i * 560, 0))
sheet.save(os.path.join(OUT, 'p2_planche.png'))
print('ok')
