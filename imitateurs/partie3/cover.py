"""Couverture « ils sourient trop… et lui, il pleure » (9:16, 3:4, 16:9)."""
import importlib.util, os
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('m3', os.path.join(HERE, 'montage.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
import skia
from dessin import W, H, P, shape, rrect, oval, text, LINE, ST
D, S, DC, p1, p2 = m.D, m.S, m.DC, m.p1, m.p2

surf = skia.Surface(W * 2, H * 2); c = surf.getCanvas(); c.scale(2, 2)
m.camp_fond(c, 0.5)
c.drawRect(skia.Rect.MakeWH(W, H), P('#05060C', a=120))
# trois sourires figés en haut
for i, (x, k) in enumerate(((190, 'pere'), (540, 'voisine'), (890, 'facteur'))):
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x - 170, 420, 340, 470))
    info = D.person(c, x, 1650, 1250, k, 'fier', 'bas', t=0, blink=False, bob=False)
    m.sourire_fige(c, info)
    c.restore()
    c.drawRect(skia.Rect.MakeXYWH(x - 170, 420, 340, 470), P('#FFFFFF', 'stroke', 8))
# le monstre qui pleure en bas
c.save(); c.clipRect(skia.Rect.MakeXYWH(40, 1000, 1000, 760))
DC.rue(c, 0.5)
info = D.person(c, 540, 3330, 2300, 'mere', 'fier', 'bas', t=0.5, blink=False)
p1.monstrify(c, info, 0.5, tongue=0.15)
m.larmes(c, info, 0.5)
c.restore()
c.drawRect(skia.Rect.MakeXYWH(40, 1000, 1000, 760), P('#7FD3FF', 'stroke', 10))
p2.grade(c, 0)
S.pill(c, 'PARTIE 3', 120)
text(c, 'ILS SOURIENT TROP…', 540, 330, 120, '#FFFFFF', LINE, 16)
text(c, '…ET LUI, IL PLEURE.', 540, 960, 100, '#7FD3FF', LINE, 14)
text(c, 'QUI TU CROIS ?', 540, 1880, 120, ST['key'], LINE, 16)
img = surf.makeImageSnapshot()
img.save(os.path.join(HERE, 'couverture_9x16.png'), skia.kPNG)
from PIL import Image
Image.open(os.path.join(HERE, 'couverture_9x16.png')).crop((0, 480, 2160, 3360)).save(os.path.join(HERE, 'couverture_3x4.png'))
s2 = skia.Surface(3840, 2160); c2 = s2.getCanvas(); c2.scale(2, 2)
c2.drawRect(skia.Rect.MakeLTRB(0, 0, 1920, 1080), P('#0E1020'))
c2.save(); c2.translate(1280, 0); c2.scale(1080 / 3840, 1080 / 3840); c2.drawImage(img, 0, 0); c2.restore()
c2.drawRect(skia.Rect.MakeXYWH(1280, 0, 1080 * 1080 / 1920, 1080), P(LINE, 'stroke', 10))
shape(c2, rrect(120, 140, 330, 90, 45), ST['accent'], 5)
text(c2, 'PARTIE 3', 285, 205, 62, '#FFFFFF')
text(c2, 'ILS SOURIENT TROP…', 120, 470, 140, '#FFFFFF', LINE, 16, align='left')
text(c2, '…ET LUI, IL PLEURE.', 120, 650, 130, '#7FD3FF', LINE, 16, align='left')
text(c2, 'QUI TU CROIS ?', 120, 860, 150, ST['key'], LINE, 18, align='left')
s2.makeImageSnapshot().save(os.path.join(HERE, 'couverture_16x9.png'), skia.kPNG)
print('ok')
