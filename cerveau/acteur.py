"""Jeu d'acteur pour le perso aux trois yeux : bouche qui parle, sourcils, émotions, inclinaison de tête, squash & stretch, effets
(veine de colère, goutte de sueur, rougeurs, larmes). S'appuie sur hero() (même visage, même DA, haut étroit)."""
import math
import skia
import nez as _N
from nez import hero, HERO, P, circle, mix, OUT, opath, clamp

OLD = '#120624'


def _face_patch(cv, cx, cy, s, skin, x0, y0, x1, y1):
    """Repeint une zone du visage à l'identique (peau + ombre du côté droit) pour redessiner la bouche par-dessus."""
    face = skia.Path(); face.addOval(skia.Rect.MakeLTRB(cx - 0.72 * s, cy - 0.98 * s, cx + 0.72 * s, cy + 0.98 * s))
    cv.save(); cv.clipPath(face, doAntiAlias=True); cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P(skin))
    cv.drawOval(skia.Rect.MakeLTRB(cx + 0.45 * s - 0.5 * s, cy + 0.2 * s - 1.1 * s, cx + 0.45 * s + 0.5 * s, cy + 0.2 * s + 1.1 * s), P(mix(skin, '#000000', 0.35), 110))
    cv.restore()


def mouth(cv, cx, cy, s, mood, op):
    """op = ouverture (0..1) quand il parle."""
    y = cy + 0.61 * s; w = 0.17 * s
    if mood in ('shock', 'scream') or op > 0.05:
        o = max(op, 0.75 if mood == 'scream' else 0.5 if mood == 'shock' else 0)
        h = 0.05 * s + 0.2 * s * o
        m = skia.Path(); m.addOval(skia.Rect.MakeLTRB(cx - w * (0.7 + 0.3 * (mood == 'scream')), y - h * 0.4, cx + w * (0.7 + 0.3 * (mood == 'scream')), y + h))
        cv.drawPath(m, P('#3A0A1E')); cv.save(); cv.clipPath(m, doAntiAlias=True)
        cv.drawRect(skia.Rect.MakeLTRB(cx - w, y - h * 0.4, cx + w, y - h * 0.4 + 0.045 * s), P('#FFFFFF'))
        cv.drawOval(skia.Rect.MakeLTRB(cx - w * 0.5, y + h * 0.4, cx + w * 0.5, y + h * 1.4), P('#E05A7A'))
        cv.restore(); cv.drawPath(m, P(OLD, 255, stroke=5)); return
    p = skia.Path()
    if mood in ('happy', 'smug'):
        p.moveTo(cx - w, y - 0.03 * s); p.quadTo(cx, y + 0.13 * s, cx + w, y - 0.05 * s if mood == 'smug' else y - 0.03 * s)
    elif mood in ('angry', 'sad', 'cringe'):
        d = 0.08 * s if mood != 'cringe' else 0.0
        if mood == 'cringe':                                     # bouche en zigzag gênée
            p.moveTo(cx - w, y)
            for k in range(1, 7): p.lineTo(cx - w + k * w / 3, y + (0.03 * s if k % 2 else -0.03 * s))
        else:
            p.moveTo(cx - w, y + d * 0.6); p.quadTo(cx, y - d, cx + w, y + d * 0.6)
    elif mood == 'sleepy':
        p.moveTo(cx - w * 0.6, y); p.quadTo(cx, y + 0.03 * s, cx + w * 0.6, y)
    else:
        p.moveTo(cx - w * 0.8, y); p.lineTo(cx + w * 0.7, y - 0.01 * s)
    cv.drawPath(p, P(OLD, 255, stroke=6))


def brows(cv, cx, cy, s, mood, t):
    for k in (-1, 1):
        ex, ey = cx + k * 0.3 * s, cy - 0.05 * s
        y = ey - 0.3 * s
        inner = {'angry': 0.1, 'sad': -0.1, 'cringe': -0.07, 'shock': -0.12, 'scream': 0.06, 'smug': -0.04 * k}.get(mood, 0.0) * s
        lift = -0.08 * s if mood in ('shock', 'scream') else 0
        x_in, x_out = ex - k * 0.12 * s, ex + k * 0.2 * s
        cv.drawLine(x_in, y + inner + lift, x_out, y + lift - 0.02 * s, P(OLD, 255, stroke=0.07 * s))


def fx(cv, cx, cy, s, mood, t):
    if mood in ('cringe', 'happy', 'smug'):                     # rougeurs
        for k in (-1, 1): cv.drawOval(skia.Rect.MakeLTRB(cx + k * 0.42 * s - 0.13 * s, cy + 0.28 * s, cx + k * 0.42 * s + 0.13 * s, cy + 0.38 * s), P('#F27A9A', 120))
    if mood in ('cringe', 'shock'):                             # goutte de sueur
        x, y = cx + 0.7 * s, cy - 0.5 * s + (t * 0.25 % 1) * 0.3 * s
        d = skia.Path(); d.moveTo(x, y - 0.13 * s); d.quadTo(x + 0.09 * s, y + 0.02 * s, x, y + 0.06 * s); d.quadTo(x - 0.09 * s, y + 0.02 * s, x, y - 0.13 * s)
        opath(cv, d, '#9FE0FF', 4)
    if mood in ('angry', 'scream'):                             # veine de colère
        x, y = cx - 0.45 * s, cy - 0.55 * s; r = 0.08 * s * (1 + 0.15 * math.sin(t * 12))
        for a in (45, 135, 225, 315):
            g = math.radians(a); cv.drawLine(x + math.cos(g) * r * 0.4, y + math.sin(g) * r * 0.4, x + math.cos(g) * r * 1.3, y + math.sin(g) * r * 1.3, P('#E8304A', 255, stroke=0.04 * s))
    if mood == 'sad':                                           # larme
        y = cy + 0.15 * s + (t * 0.4 % 1) * 0.4 * s
        circle(cv, cx - 0.36 * s, y, 0.05 * s, '#9FE0FF')


EYES = {'neutral': 'open', 'happy': 'open', 'angry': 'open', 'shock': 'open', 'scream': 'open', 'sad': 'lidded', 'cringe': 'closed',
        'sleepy': 'lidded', 'smug': 'lidded', 'asleep': 'closed'}


def feet(cv, cx, ground, s, t, walk, pal):
    """Deux jambes courtes + chaussures ; walk > 0 : cycle de marche."""
    for k, side in enumerate((-1, 1)):
        ph = t * 9 + k * math.pi
        lift = max(0.0, math.sin(ph)) * 0.18 * s * walk
        fx = cx + side * 0.28 * s + math.cos(ph) * 0.14 * s * walk
        top = ground - 0.5 * s
        cv.drawLine(cx + side * 0.25 * s, top, fx, ground - lift - 0.05 * s, P(OUT, 255, stroke=0.17 * s + 8))
        cv.drawLine(cx + side * 0.25 * s, top, fx, ground - lift - 0.05 * s, P(mix(pal['skin'], '#000000', 0.25), 255, stroke=0.17 * s))
        sh = skia.Path(); sh.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(fx - 0.2 * s, ground - lift - 0.12 * s, fx + 0.26 * s, ground - lift + 0.06 * s), 0.08 * s, 0.08 * s))
        opath(cv, sh, '#2A1E3A', 5)


def actor(cv, t, cx, cy, s, mood='neutral', talk=False, look=None, arms=None, tilt=0.0, pulse=0.0, pal=HERO, seed=5, eyes=None, legs=False, walk=0.0):
    """Perso expressif. talk : True pendant qu'il parle (bouche animée + tête qui bouge). pulse : 0..1 (squash & stretch sur un temps fort)."""
    op = (0.35 + 0.65 * abs(math.sin(t * 17))) * (0.6 + 0.4 * abs(math.sin(t * 5.3))) if talk else 0.0
    nod = (0.03 * s * math.sin(t * 9)) if talk else 0.0
    tl = tilt + (4 * math.sin(t * 4.5) if talk else 0.0) + (6 * math.sin(t * 40) if mood == 'scream' else 0.0)
    sq = 0.08 * pulse
    if walk: cy -= abs(math.sin(t * 9)) * 0.06 * s * walk; tl += 3 * math.sin(t * 9) * walk
    base = cy + 1.3 * s
    cv.save(); cv.translate(cx, base); cv.rotate(tl); cv.scale(1 + sq, 1 - sq); cv.translate(-cx, -base + nod)
    if look is None:
        look = {'angry': (0, 0.1), 'shock': (0, 0), 'sad': (0, 0.5), 'smug': (0.6, -0.2), 'happy': (0.1, 0.1)}.get(mood, (0.14, 0.18))
    e = eyes or EYES.get(mood, 'open')
    if legs:                                                     # robe raccourcie + jambes
        pd = _N.R.pd; oldS = pd.S; ground = cy + 3.15 * s
        feet(cv, cx, ground, s, t, walk, pal)
        pd.S = ground - 0.5 * s - 50
        hero(cv, t, cx, cy, s, e, look=look, arms=arms, pal=pal, seed=seed)
        pd.S = oldS
    else:
        hero(cv, t, cx, cy, s, e, look=look, arms=arms, pal=pal, seed=seed)
    yb = cy + 5 * math.sin(t * 2.1)                              # même petite respiration que hero()
    if mood == 'shock' and e == 'open':                         # pupilles minuscules
        for k in (-1, 1):
            ex, ey = cx + k * 0.3 * s, yb - 0.05 * s
            circle(cv, ex, ey, 0.2 * s, '#F4ECFF'); circle(cv, ex, ey, 0.05 * s, OLD)
    _face_patch(cv, cx, yb, s, pal['skin'], cx - 0.26 * s, yb + 0.5 * s, cx + 0.26 * s, yb + 0.86 * s)
    mouth(cv, cx, yb, s, mood, op)
    if mood != 'asleep': brows(cv, cx, yb, s, mood, t)
    fx(cv, cx, yb, s, mood, t)
    cv.restore()
