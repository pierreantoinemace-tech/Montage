"""LES MIROIRS — moteur « couches » : personnages 2D cernés, décor en plans superposés avec profondeur, ombres et lumière."""
import math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'souvenirs'))
sys.path.insert(0, os.path.join(ROOT, 'survie'))
import skia
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, LINE
import persos as PS

col = PS.col
PS.CAST['nino'] = dict(peau='#EFC9A8', cheveux=('#B8502A', 'court'), haut=('#F28C28', 'bomber', '#2F4F6F'), bas=('#3E5C8A', 'jean'),
                       chaussures='#F4F4F4', taches=True, largeur=0.36, tete=0.2)
PS.CAST['rose'] = dict(peau='#F3D9C8', cheveux=('#ECE8E2', 'chignon'), haut=('#7FA893', 'gilet', '#F7EEDC'), bas=('#6B4E71', 'jupe'),
                       chaussures='#4A2E3A', lunettes='#9C6B4A', boucles='#F4F1E8', levres='#B8475A', cils=True, largeur=0.33)


# ------------------------------------------------------------------ filtres de calque
def _noir(w):
    return skia.ImageFilters.ColorFilter(skia.ColorFilters.Blend(col(LINE), skia.BlendMode.kSrcIn), skia.ImageFilters.Dilate(w, w))


def calque(c, fn, contour=0.0, ombre=None, flou=0.0, gris=0.0, voile=None):
    """Dessine fn(c) dans un calque : contour épais extérieur, flou de profondeur, désaturation, voile de brume, ombre portée (dx, dy, sigma, alpha)."""
    f = None
    if contour > 0:
        f = skia.ImageFilters.Merge([_noir(contour), None])
    if voile is not None:  # brume atmosphérique : on mélange la couleur vers la teinte du ciel
        coul, k = voile
        r, g, b = [int(coul[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        m = [1 - k, 0, 0, 0, r * k, 0, 1 - k, 0, 0, g * k, 0, 0, 1 - k, 0, b * k, 0, 0, 0, 1, 0]
        f = skia.ImageFilters.ColorFilter(skia.ColorFilters.Matrix(m), f)
    if gris > 0:
        s = 1 - gris
        lr, lg, lb = 0.2126 * gris, 0.7152 * gris, 0.0722 * gris
        m = [lr + s, lg, lb, 0, 0, lr, lg + s, lb, 0, 0, lr, lg, lb + s, 0, 0, 0, 0, 0, 1, 0]
        f = skia.ImageFilters.ColorFilter(skia.ColorFilters.Matrix(m), f)
    if flou > 0:
        f = skia.ImageFilters.Blur(flou, flou, skia.TileMode.kDecal, f)
    if ombre:
        dx, dy, s, a = ombre
        f = skia.ImageFilters.DropShadow(dx, dy, s, s, skia.Color(20, 14, 30, a), f)
    p = skia.Paint()
    if f is not None:
        p.setImageFilter(f)
    c.saveLayer(None, p)
    fn(c)
    c.restore()


def vgrad(c, rect, cols, pos=None):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(rect.left(), rect.top()), (rect.left(), rect.bottom())], [col(x) for x in cols], pos))
    c.drawRect(rect, p)


def halo(c, x, y, r, coul, a=120, add=True):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, [col(coul, a), col(coul, 0)]))
    if add:
        p.setBlendMode(skia.BlendMode.kScreen)
    c.drawCircle(x, y, r, p)


def rayons(c, x, y, n, long, coul, a, t=0.0, ang0=100, ang1=150):
    p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
    for k in range(n):
        ang = math.radians(lerp(ang0, ang1, (k + 0.5) / n) + math.sin(t * 0.5 + k) * 1.5)
        w = math.radians(2.2 + (k % 3))
        pts = [(x, y), (x + math.cos(ang - w) * long, y + math.sin(ang - w) * long), (x + math.cos(ang + w) * long, y + math.sin(ang + w) * long)]
        p.setShader(skia.GradientShader.MakeLinear([(x, y), (x + math.cos(ang) * long, y + math.sin(ang) * long)], [col(coul, a), col(coul, 0)]))
        c.drawPath(poly(pts), p)


# ------------------------------------------------------------------ tours
def tour(c, x, y_top, w, prof, coul, cote, fen, seed=0, y_bas=H + 200, allume=0.25, fen_lum='#FFE7A8', lw=5, nuit=False, fen_h=None, fen_pas=None):
    """Tour vue de face avec une face latérale fuyante (impression 3D). cote : -1 face à gauche, 1 face à droite."""
    rnd = random.Random(seed)
    sx = x + (w if cote > 0 else 0)
    side = poly([(sx, y_top), (sx + cote * prof, y_top + prof * 0.35), (sx + cote * prof, y_bas), (sx, y_bas)])
    shape(c, side, cote_c := teinte(coul, -0.28), lw)
    shape(c, rrect(x, y_top, w, y_bas - y_top, 4), coul, lw)
    # toit
    shape(c, poly([(x - 6, y_top), (x + w + 6, y_top), (x + w + 6, y_top + 14), (x - 6, y_top + 14)]), teinte(coul, -0.15), lw)
    fw = fen
    fh = fen_h or fen * 1.3
    pas_x = fw * 1.7
    pas_y = fen_pas or fh * 1.55
    nx = max(1, int((w - fw * 0.6) // pas_x))
    x0 = x + (w - (nx - 1) * pas_x - fw) / 2
    y = y_top + 40
    while y < y_bas:
        for i in range(nx):
            lit = rnd.random() < allume
            fc = fen_lum if lit else (teinte(coul, -0.42) if not nuit else '#1C2140')
            c.drawRect(skia.Rect.MakeXYWH(x0 + i * pas_x, y, fw, fh), P(fc))
            c.drawRect(skia.Rect.MakeXYWH(x0 + i * pas_x, y, fw, fh), P(LINE, 'stroke', max(1.5, lw * 0.5)))
            if not lit:  # reflet de vitre
                c.drawPath(poly([(x0 + i * pas_x + fw * 0.15, y + fh * 0.9), (x0 + i * pas_x + fw * 0.55, y + fh * 0.1), (x0 + i * pas_x + fw * 0.75, y + fh * 0.1), (x0 + i * pas_x + fw * 0.35, y + fh * 0.9)]), P('#FFFFFF', a=45))
        y += pas_y


def teinte(h, k):
    return PS.teinte(h, k)


# ------------------------------------------------------------------ personnages
def nino_corde(c, x, y, h, t, emo='fier', look=0.0):
    """Nino assis sur sa nacelle de laveur : corde à côté de lui, planche sous les hanches, seau, raclette."""
    rx = x - h * 0.24
    sw = math.sin(t * 1.3) * 4
    hip = y - h * 0.40
    c.drawLine(rx, -400, rx, hip, P('#3A2A20', 'stroke', 7))
    c.drawLine(rx, hip - h * 0.25, x + h * 0.2, hip, P('#3A2A20', 'stroke', 4))
    shape(c, rrect(x - h * 0.27, hip - h * 0.01, h * 0.54, h * 0.045, 6), '#A9744A', 5)  # planche (derrière les jambes)
    shape(c, poly([(x - h * 0.36, hip + h * 0.03), (x - h * 0.22, hip + h * 0.03), (x - h * 0.24, hip + h * 0.17), (x - h * 0.34, hip + h * 0.17)]), '#E8553E', 5)  # seau
    c.drawLine(x - h * 0.36, hip + h * 0.03, rx, hip - h * 0.02, P(LINE, 'stroke', 3))
    hx, hy2 = x + h * 0.32, y - h * 0.66
    info = PS.perso(c, x + sw, y, h, 'nino', emo, mains=[(rx + 4, y - h * 0.62), (hx, hy2)], t=t, look=look, ombre=False, bob=False)
    c.drawLine(hx, hy2, hx + h * 0.07, hy2 - h * 0.15, P('#5A5A5A', 'stroke', 7))  # raclette
    shape(c, rrect(hx - h * 0.01, hy2 - h * 0.2, h * 0.17, h * 0.035, 4), '#2F7FA8', 4)
    c.drawCircle(rx + 4, y - h * 0.62, h * 0.03, P(K_PEAU))
    c.drawCircle(rx + 4, y - h * 0.62, h * 0.03, P(LINE, 'stroke', 4))
    return info


K_PEAU = '#EFC9A8'


def rose_fenetre(c, x, y, w, h, t, emo='fier', look=0.0, lum='#FFE7A8'):
    """Grand-mère Rose à sa fenêtre (cadrée dans la vitre)."""
    shape(c, rrect(x, y, w, h, 6), lum, 6)
    clip = skia.Path(); clip.addRect(skia.Rect.MakeXYWH(x, y, w, h))
    c.save(); c.clipPath(clip, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(x, y + h * 0.6, w, h * 0.4), P(teinte(lum, -0.2)))
    PS.perso(c, x + w * 0.5, y + h * 1.9, h * 2.0, 'rose', emo, t=t, look=look, ombre=False, bob=False)
    c.restore()
    shape(c, rrect(x - 10, y + h - 6, w + 20, 22, 4), '#E9E2D6', 5)  # rebord
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(LINE, 'stroke', 7))


def pigeon(c, x, y, s, t, coul='#8C8C9C'):
    shape(c, oval(x, y, 40 * s, 26 * s), coul, 5)
    shape(c, oval(x + 32 * s, y - 22 * s, 18 * s, 16 * s), teinte(coul, 0.1), 5)
    c.drawCircle(x + 37 * s, y - 25 * s, 4 * s, P(LINE))
    shape(c, poly([(x + 48 * s, y - 22 * s), (x + 62 * s, y - 18 * s), (x + 48 * s, y - 15 * s)]), '#E0A243', 3)
    shape(c, poly([(x - 30 * s, y - 4 * s), (x - 62 * s, y - 14 * s), (x - 36 * s, y + 10 * s)]), teinte(coul, -0.15), 5)


# ------------------------------------------------------------------ post-traitement (ombre qui monte : désaturation sous la ligne)
def ombre_monte(img, y_ligne, doux=80, force=0.85, sombre=0.55):
    """img : array HxWx4 (uint8). Sous y_ligne, les couleurs s'éteignent (gris + assombri)."""
    h = img.shape[0]
    k = h / H
    yy = np.arange(h, dtype=np.float32)[:, None]
    m = np.clip((yy - y_ligne * k) / (doux * k), 0, 1)[..., None]
    rgb = img[..., :3].astype(np.float32)
    lum = (rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    gris = rgb * (1 - force) + lum * force
    gris = gris * sombre + np.array([30, 34, 48], np.float32) * (1 - sombre) * 0.6
    out = rgb * (1 - m) + gris * m
    img[..., :3] = np.clip(out, 0, 255).astype(np.uint8)
    return img


def grain(img, force=10, seed=0):
    rnd = np.random.default_rng(seed)
    n = rnd.normal(0, force, img.shape[:2])[..., None]
    img[..., :3] = np.clip(img[..., :3].astype(np.float32) + n, 0, 255).astype(np.uint8)
    return img


def rendu_image(draw, path, ss=2, post=None, taille=(W, H)):
    from PIL import Image
    surf = skia.Surface(W * ss, H * ss); c = surf.getCanvas(); c.scale(ss, ss)
    draw(c)
    img = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    if post:
        img = post(img)
    Image.fromarray(img).convert('RGB').resize(taille, Image.LANCZOS).save(path)


def _bil(q, u, v):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = q  # haut-gauche, haut-droite, bas-droite, bas-gauche
    xt, yt = lerp(x0, x1, u), lerp(y0, y1, u)
    xb, yb = lerp(x3, x2, u), lerp(y3, y2, u)
    return lerp(xt, xb, v), lerp(yt, yb, v)


def tour_quad(c, q, coul, nx, ny, seed=0, lw=5, allume=0.2, fen_lum='#FFE7A8', cote=None):
    """Façade en perspective (quadrilatère hg, hd, bd, bg) avec grille de fenêtres interpolée. cote : quad de la face latérale."""
    rnd = random.Random(seed)
    if cote:
        shape(c, poly(cote), teinte(coul, -0.28), lw)
    shape(c, poly(q), coul, lw)
    for j in range(ny):
        for i in range(nx):
            u0, u1 = (i + 0.25) / nx, (i + 0.75) / nx
            v0, v1 = (j + 0.2) / ny, (j + 0.72) / ny
            pts = [_bil(q, u0, v0), _bil(q, u1, v0), _bil(q, u1, v1), _bil(q, u0, v1)]
            lit = rnd.random() < allume
            shape(c, poly(pts), fen_lum if lit else teinte(coul, -0.42), max(1.2, lw * 0.45))
