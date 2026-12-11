"""10 propositions de style pour LES MIROIRS : persos 2D cernés + décor en couches avec profondeur, ombres, lumière."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import skia
import couches as K
from couches import calque, tour, vgrad, halo, rayons, nino_corde, rose_fenetre, pigeon, ombre_monte, grain, rendu_image
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, LINE

T = 1.3
LIGNE = 1380  # niveau de l'ombre à l'écran


def titre(c, n, nom):
    c.drawPath(rrect(60, 70, 960, 150, 30), P('#FFFFFF', a=235)); c.drawPath(rrect(60, 70, 960, 150, 30), P(LINE, 'stroke', 6))
    text(c, f'{n}. {nom}', 540, 170, 62, LINE)


def scene_contre(c, s):
    """Contre-plongée : on regarde Nino d'en bas, les tours filent vers le ciel."""
    vgrad(c, skia.Rect.MakeLTRB(0, 0, W, H), s['ciel'])
    halo(c, 560, 120, 600, '#FFF1C2', 200); c.drawCircle(560, 120, 90, P('#FFF1C2'))
    vx, vy = 540, -2600

    def vers(x, y, k):  # point (x,y) tiré vers le point de fuite
        return lerp(x, vx, k), lerp(y, vy, k)

    def fond(c):
        for i, (x0, x1, k) in enumerate([(-200, 120, 0.55), (980, 1300, 0.5), (130, 330, 0.62), (760, 990, 0.6)]):
            q = [vers(x0, H + 100, k), vers(x1, H + 100, k), (x1, H + 100), (x0, H + 100)]
            K.tour_quad(c, q, s['loin'], 4, 16, seed=i, lw=3, allume=0.25)
    calque(c, fond, contour=1.5, flou=3, voile=(s['ciel'][-1], 0.45), ombre=(8, 10, 8, 80))
    rayons(c, 560, 120, 7, 2400, '#FFF1C2', 60, T, 60, 120)

    def proche(c):
        q = [vers(-150, H + 200, 0.42), vers(330, H + 200, 0.42), (330, H + 200), (-150, H + 200)]
        K.tour_quad(c, q, s['milieu'], 4, 22, seed=7, lw=4, allume=0.3)
        q = [vers(560, H + 200, 0.4), vers(1300, H + 200, 0.4), (1300, H + 200), (560, H + 200)]
        K.tour_quad(c, q, s['proche'], 5, 22, seed=8, lw=5, allume=0.0)
    calque(c, proche, contour=2, ombre=(16, 22, 12, 120))
    p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kSoftLight)
    p.setShader(skia.GradientShader.MakeLinear([(560, 100), (540, 1900)], [K.col('#FFF1C2', 140), K.col('#000000', 60)]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    calque(c, lambda c: nino_corde(c, 480, 1750, 820, T, emo='fier', look=0.2), contour=s['ct_perso'], ombre=(18, 26, 14, 110))


def scene_plonge(c, s):
    """Vue plongeante : Nino en haut, la tour plonge vers l'ombre grise en bas."""
    vgrad(c, skia.Rect.MakeLTRB(0, 0, W, H), ['#7BB8DA', '#3B4A66'])
    vx, vy = 540, H + 2200

    def vers(x, y, k):
        return lerp(x, vx, k), lerp(y, vy, k)

    def fond(c):
        for i, (x0, x1, k) in enumerate([(-300, -40, 0.5), (1120, 1400, 0.5)]):
            q = [(x0, -100), (x1, -100), vers(x1, -100, k), vers(x0, -100, k)]
            K.tour_quad(c, q, s['milieu'], 3, 18, seed=i, lw=3, allume=0.2)
    calque(c, fond, contour=1.5, flou=2, ombre=(8, 12, 8, 80))

    def proche(c):
        q = [(40, -100), (1040, -100), vers(1040, -100, 0.62), vers(40, -100, 0.62)]
        K.tour_quad(c, q, s['proche'], 5, 20, seed=8, lw=5, allume=0.0)
        rose_fenetre(c, 640, 860, 190, 170, T, emo='fier', look=-0.6)
    calque(c, proche, contour=2, ombre=(14, 20, 10, 120))
    calque(c, lambda c: nino_corde(c, 420, 760, 560, T, emo='choc', look=0.0), contour=s['ct_perso'], ombre=(30, 40, 10, 140))


def scene(c, s):
    if s.get('compo') == 'contre':
        return scene_contre(c, s)
    if s.get('compo') == 'plonge':
        return scene_plonge(c, s)
    """Scène type : Nino en nacelle devant la tour, Rose à sa fenêtre juste au-dessus de l'ombre, la ville derrière."""
    sky = s['ciel']
    vgrad(c, skia.Rect.MakeLTRB(0, 0, W, H), sky)
    sx, sy = s.get('soleil', (850, 260))
    halo(c, sx, sy, 520, s.get('soleil_c', '#FFF1C2'), s.get('halo', 170))
    c.drawCircle(sx, sy, 80, P(s.get('soleil_c', '#FFF1C2')))
    voile = sky[-1] if len(sky) else '#FFFFFF'
    pers = s.get('persp', 0)

    def loin(c):  # plan 1 : tours lointaines, petites, jusqu'à l'horizon
        for i, (x, y, w) in enumerate([(-30, 760, 110), (90, 680, 90), (190, 820, 120), (320, 720, 100), (430, 860, 110), (560, 780, 90), (700, 700, 100), (820, 830, 120), (960, 740, 100)]):
            tour(c, x, y + pers * 120, w, 16, s['loin'], -1 if x > sx else 1, 10, seed=i, lw=s['lw_decor'] * 0.5, allume=s.get('allume', 0.2), nuit=s.get('nuit', False))

    def milieu(c):  # plan 2
        for i, (x, y, w) in enumerate([(-60, 900, 200), (170, 1040, 170), (380, 960, 190)]):
            tour(c, x, y + pers * 60, w, 40, s['milieu'], -1 if x + w / 2 > sx else 1, 20, seed=10 + i, lw=s['lw_decor'] * 0.75, allume=s.get('allume', 0.2), nuit=s.get('nuit', False))

    def proche(c):  # plan 3 : la tour de Rose, à droite
        tour(c, 470, 380 - pers * 80, 720, 110, s['proche'], -1, 62, seed=30, lw=s['lw_decor'], allume=0.0, nuit=s.get('nuit', False), fen_h=100, fen_pas=180)
        rose_fenetre(c, 700, 1120, 220, 230, T, emo='fier', look=-0.6, lum=s.get('fen_lum', '#FFE7A8'))
        shape(c, rrect(470, 1345, 720, 26, 4), K.teinte(s['proche'], -0.2), s['lw_decor'])  # corniche du 81e

    calque(c, loin, contour=s.get('ct_decor', 0), flou=s.get('flou_loin', 0), voile=(voile, s.get('brume', 0.45)), ombre=s.get('ombre_loin'))
    if s.get('rayons'):
        rayons(c, sx, sy, 7, 2200, s.get('soleil_c', '#FFF1C2'), s['rayons'], T)
    calque(c, milieu, contour=s.get('ct_decor', 0), flou=s.get('flou_mil', 0), voile=(voile, s.get('brume', 0.45) * 0.5), ombre=s.get('ombre_mil'))
    calque(c, proche, contour=s.get('ct_decor', 0), ombre=s.get('ombre_proche'))
    # lumière chaude rasante sur la façade
    if s.get('lumiere'):
        p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kSoftLight)
        p.setShader(skia.GradientShader.MakeLinear([(sx, sy), (140, 1500)], [K.col(s.get('soleil_c', '#FFF1C2'), s['lumiere']), K.col('#000000', 0)]))
        c.drawRect(skia.Rect.MakeWH(W, H), p)

    if s.get('bande'):
        p = skia.Paint(AntiAlias=True); p.setColor(skia.Color(30, 20, 50, 70)); p.setBlendMode(skia.BlendMode.kMultiply)
        c.drawPath(poly([(470, 1500), (1080, 900), (1080, 1300), (470, 1900)]), p)

    def perso(c):
        nino_corde(c, 520, 1560, 600, T, emo='fier', look=0.6)

    calque(c, perso, contour=s['ct_perso'], ombre=s.get('ombre_perso', (18, 26, 14, 110)))
    if s.get('premier'):  # plan 5 : pigeon flou au premier plan
        calque(c, lambda c: pigeon(c, 160, 1760, 2.6, T), contour=s['ct_perso'] * 0.7, flou=s['premier'])
    if s.get('vignette_flou'):
        pass


STYLES = [
    ('PAPIER DÉCOUPÉ', dict(ciel=['#8FD3F4', '#D9F1FB'], loin='#B7C7E0', milieu='#8FA7C9', proche='#E8C9A0', lw_decor=4, ct_decor=2.5, ct_perso=5,
                            ombre_loin=(10, 14, 6, 90), ombre_mil=(14, 20, 8, 110), ombre_proche=(20, 28, 10, 130), brume=0.35, lumiere=0, rayons=0)),
    ('PROFONDEUR DOUCE', dict(ciel=['#9FD8F7', '#F4FBFF'], loin='#AFC2DD', milieu='#88A2C6', proche='#EBCFA9', lw_decor=4, ct_decor=1.5, ct_perso=4.5,
                              flou_loin=5, flou_mil=2, brume=0.6, ombre_mil=(8, 12, 12, 70), ombre_proche=(14, 20, 18, 100), lumiere=90, rayons=0, premier=9)),
    ('LUMIÈRE DORÉE', dict(ciel=['#F7B267', '#FFE3B0'], soleil=(820, 330), soleil_c='#FFD98A', halo=220, loin='#E0A982', milieu='#C98A72', proche='#F2C79B',
                           lw_decor=4, ct_decor=2, ct_perso=5, brume=0.5, flou_loin=3, ombre_mil=(10, 14, 10, 90), ombre_proche=(18, 24, 14, 120), lumiere=140, rayons=70)),
    ('SOLEIL / OMBRE', dict(ciel=['#62B8F0', '#CDEBFA'], loin='#B4C5DE', milieu='#8CA4C8', proche='#F0D2A8', lw_decor=4, ct_decor=2, ct_perso=5,
                            brume=0.4, ombre_mil=(10, 14, 8, 90), ombre_proche=(16, 22, 12, 120), lumiere=110, rayons=45, ombre_monte=(0.95, 0.45))),
    ('VUE PLONGEANTE', dict(compo='plonge', ciel=['#8FD3F4', '#D9F1FB'], loin='#B7C7E0', milieu='#8FA7C9', proche='#E8C9A0', lw_decor=4, ct_perso=5, ombre_monte=(0.9, 0.5), ligne=1100)),
    ('CRÉPUSCULE BLEU', dict(ciel=['#2B2F6B', '#C9719A'], soleil=(860, 560), soleil_c='#FFB37A', halo=200, loin='#5B5C8F', milieu='#46477A', proche='#7D6C9C',
                             lw_decor=4, ct_decor=2, ct_perso=5, brume=0.35, allume=0.5, nuit=True, fen_lum='#FFD27A', ombre_mil=(10, 14, 10, 120), ombre_proche=(16, 22, 14, 150), lumiere=80, rayons=40)),
    ('CONTRE-PLONGÉE', dict(compo='contre', ciel=['#5FB2EE', '#E4F5FD'], loin='#B9C9E2', milieu='#93ABCC', proche='#ECCDA4', lw_decor=4, ct_decor=2, ct_perso=5, persp=-1.2,
                            brume=0.45, flou_loin=2, ombre_mil=(12, 16, 10, 100), ombre_proche=(18, 24, 12, 130), lumiere=110, rayons=60, premier=7)),
    ('DIORAMA', dict(ciel=['#7CC6F2', '#E8F7FF'], loin='#B2C3DD', milieu='#8EA6C9', proche='#EFCCA0', lw_decor=4, ct_decor=2.5, ct_perso=5,
                     brume=0.4, ombre_loin=(8, 12, 6, 80), ombre_mil=(12, 18, 8, 110), ombre_proche=(18, 26, 10, 140), lumiere=90, rayons=0, tiltshift=True)),
    ('OMBRES DURES', dict(ciel=['#56AEEA', '#E0F3FC'], loin='#B5C4DC', milieu='#8DA3C4', proche='#F0D0A6', lw_decor=4.5, ct_decor=2.5, ct_perso=5.5,
                          brume=0.4, ombre_mil=(26, 30, 1, 140), ombre_proche=(34, 40, 1, 150), ombre_perso=(40, 46, 1, 120), lumiere=120, rayons=0, bande=True)),
    ('CINÉMA', dict(ciel=['#3E8FD0', '#BFE3F7'], soleil=(900, 200), loin='#9DB2D3', milieu='#7590B8', proche='#E6C397', lw_decor=4, ct_decor=2, ct_perso=5,
                    brume=0.55, flou_loin=6, flou_mil=3, ombre_mil=(12, 16, 16, 110), ombre_proche=(20, 26, 18, 150), lumiere=150, rayons=80, premier=12,
                    ombre_monte=(0.8, 0.5), contraste=True)),
]


def post_fn(s):
    def f(img):
        import numpy as np
        if s.get('ombre_monte'):
            fo, so = s['ombre_monte']
            img = ombre_monte(img, s.get('ligne', LIGNE), 60, fo, so)
        if s.get('tiltshift'):
            from PIL import Image, ImageFilter
            im = Image.fromarray(img)
            bl = np.asarray(im.filter(ImageFilter.GaussianBlur(img.shape[0] / 260)))
            y = np.linspace(0, 1, img.shape[0])[:, None, None]
            m = np.clip((np.abs(y - 0.58) - 0.2) / 0.18, 0, 1)
            img = (img * (1 - m) + bl * m).astype(np.uint8)
            hsv = img.astype(np.float32)
            mean = hsv[..., :3].mean(2, keepdims=True)
            img[..., :3] = np.clip(mean + (hsv[..., :3] - mean) * 1.25, 0, 255).astype(np.uint8)
        if s.get('contraste'):
            a = img[..., :3].astype(np.float32)
            a = (a - 128) * 1.08 + 128
            img[..., :3] = np.clip(a, 0, 255).astype(np.uint8)
        if s.get('grain'):
            img = grain(img, s['grain'])
        return img
    return f


if __name__ == '__main__':
    from PIL import Image
    only = [int(x) for x in sys.argv[1:]]
    for i, (nom, s) in enumerate(STYLES, 1):
        if only and i not in only:
            continue

        def draw(c, s=s, i=i, nom=nom):
            scene(c, s)

        path = os.path.join(HERE, f'style_{i:02d}.png')
        rendu_image(draw, path, ss=2, post=post_fn(s))
        im = Image.open(path)
        from PIL import ImageDraw
        # bandeau titre (hors rendu pour ne pas être désaturé)
        surf = skia.Surface(W, H); c = surf.getCanvas()
        titre(c, i, nom)
        ov = Image.fromarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))
        im.paste(ov, (0, 0), ov)
        im.save(path)
        print('ok', i, nom)
    fs = [os.path.join(HERE, f'style_{i:02d}.png') for i in range(1, 11) if os.path.exists(os.path.join(HERE, f'style_{i:02d}.png'))]
    sheet = Image.new('RGB', (5 * 300, 2 * 534), 'white')
    for k, f in enumerate(fs):
        sheet.paste(Image.open(f).resize((300, 534)), ((k % 5) * 300, (k // 5) * 534))
    sheet.save(os.path.join(HERE, 'planche.png'))
