"""Photos de profil du compte (style A). python3 pdp.py -> pdp_*.png + planche en cercle"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import skia
import dessin as D
from dessin import P, shape, rrect, oval, poly, text, LINE, ST

S = 1080


def bg(c, c1, c2):
    c.drawRect(skia.Rect.MakeWH(S, S), skia.Paint(Shader=skia.GradientShader.MakeRadial((540, 480), 760, [D.col(c1), D.col(c2)])))
    for k in range(24):  # rayons
        a = k * math.pi / 12
        p = poly([(540, 520), (540 + math.cos(a) * 1200, 520 + math.sin(a) * 1200), (540 + math.cos(a + 0.13) * 1200, 520 + math.sin(a + 0.13) * 1200)])
        c.drawPath(p, P('#FFFFFF', a=22))


def save(surf, name):
    surf.makeImageSnapshot().save(os.path.join(HERE, name), skia.kPNG)


# A : « toi » qui se demande quoi faire + gros « ? »
s = skia.Surface(S, S); c = s.getCanvas()
bg(c, '#FFD23F', '#F29E4C')
D.person(c, 540, 2350, 1900, 'toi', 'peur', 'bas', t=0.4, look=0.6, blink=False)
c.save(); c.translate(845, 300); c.rotate(12)
shape(c, oval(0, 0, 150, 150), '#FFFFFF', 10)
text(c, '?', 0, 75, 230, D.ST['accent'], LINE, 14)
c.restore()
save(s, 'pdp_A_toi.png')

# B : « toi » entre deux boutons de choix
s = skia.Surface(S, S); c = s.getCanvas()
bg(c, '#3D6FA8', '#1F3554')
D.person(c, 540, 2300, 1750, 'toi', 'gene', 'bas', t=0.4, look=-0.6, blink=False)
for (x, y, colr, t, r) in ((300, 330, '#3FB950', 'OUI', -10), (780, 330, D.ST['accent'], 'NON', 10)):
    c.save(); c.translate(x, y); c.rotate(r)
    shape(c, rrect(-140, -80, 280, 160, 44), colr, 10)
    text(c, t, 0, 44, 115, '#FFFFFF', LINE, 12)
    c.restore()
save(s, 'pdp_B_choix.png')

# C : la mamie (mascotte récurrente), pantoufle levée
s = skia.Surface(S, S); c = s.getCanvas()
bg(c, '#FF8FB1', '#B48AC4')
D.person(c, 560, 2250, 1750, 'mamie', 'decide', 'brandit', t=0.4, prop='pantoufle', blink=False)
save(s, 'pdp_C_mamie.png')

# planche en cercle (comme sur TikTok)
from PIL import Image, ImageDraw
ims = []
for f in ('pdp_A_toi.png', 'pdp_B_choix.png', 'pdp_C_mamie.png'):
    im = Image.open(os.path.join(HERE, f)).convert('RGBA').resize((360, 360))
    m = Image.new('L', (360, 360), 0); ImageDraw.Draw(m).ellipse((0, 0, 359, 359), fill=255)
    out = Image.new('RGBA', (360, 360), (255, 255, 255, 255)); out.paste(im, (0, 0), m); ims.append(out)
sheet = Image.new('RGBA', (3 * 380 + 20, 400), (255, 255, 255, 255))
for i, im in enumerate(ims):
    sheet.paste(im, (20 + i * 380, 20))
small = Image.new('RGBA', (3 * 120, 120), (255, 255, 255, 255))
for i, im in enumerate(ims):
    small.paste(im.resize((100, 100)), (10 + i * 120, 10))
sheet.paste(small, (0, 400 - 120)) if False else None
sheet.convert('RGB').save(os.path.join(HERE, 'planche_pdp.png'))
print('ok')
