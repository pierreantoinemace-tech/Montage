"""LE PHARE — Épisode 2 : le sous-sol interdit.
python3 montage.py apercu [t...] | rendu
"""
import importlib.util, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
sys.path.insert(0, SERIE)
sys.path.insert(0, os.path.join(os.path.dirname(SERIE), 'survie'))
import skia
import serie as S
import dessin as D
import sil as L
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE
from sil import NOIR, OR, halo, blurred, silhouette, phare, ciel, mer, vgrad, mixc

_spec = importlib.util.spec_from_file_location('phare1', os.path.join(SERIE, 'partie1', 'montage.py'))
E1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(E1)
titre = E1.titre


def _fix(words):
    out = []
    for w in words:
        if w['t'] == '':
            if out:
                out[-1]['brk'] = True
            continue
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix={'4': '4 %', '%': '', 'TOC': 'TOC !'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 3.0, 2)
JAUNE = '#FFD23F'
SEPIA = '#E8D3A8'


# ------------------------------------------------------------------ éléments
def cave(c, gt, seed=3):
    """Sous-sol en pierre : murs, étagères, caisses (on ne voit que ce que la lampe éclaire)."""
    vgrad(c, skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), ['#2A2632', '#1C1922', '#0E0C12'])
    rnd = random.Random(seed)
    for row in range(14):  # pierres
        for k in range(8):
            x = k * 160 + (80 if row % 2 else 0) - 60
            y = row * 120 - 60
            c.drawPath(rrect(x + 6, y + 6, 148, 108, 18), P('#35303E', a=rnd.randint(150, 255)))
    for x in (60, 1020):  # étagères
        c.drawRect(skia.Rect.MakeLTRB(x - 20, 300, x + 20, 1750), P(NOIR))
    for y in (520, 860, 1200):
        c.drawRect(skia.Rect.MakeLTRB(-100, y, 240, y + 24), P(NOIR)); c.drawRect(skia.Rect.MakeLTRB(840, y, 1180, y + 24), P(NOIR))
        for k in range(3):
            c.drawPath(rrect(-60 + k * 90, y - 110, 70, 110, 8), P(NOIR)); c.drawPath(rrect(870 + k * 95, y - 90, 75, 90, 8), P(NOIR))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1750, W + 200, H + 300), P('#121016'))
    for k in range(3):  # caisses
        c.drawRect(skia.Rect.MakeXYWH(120 + k * 260, 1560 - (k % 2) * 60, 220, 200 + (k % 2) * 60), P(NOIR))


def lampe_tel(c, x0, y0, x1, y1, wd=260, a=0.0):
    """Faisceau de la lampe du téléphone dans le noir."""
    S.darkness(c, 0.93 - a, [('cone', (x0, y0), (x1, y1), wd)])


def main_plaquee(c, x, y, s, colr=NOIR, a=255):
    p = skia.Paint(Color=D.col(colr, a), AntiAlias=True)
    c.drawPath(rrect(x - 70 * s, y - 60 * s, 140 * s, 150 * s, 50 * s), p)
    for k, (dx, L_) in enumerate(((-52, 120), (-18, 150), (18, 155), (52, 130))):
        c.drawPath(rrect(x + dx * s - 15 * s, y - 60 * s - L_ * s, 30 * s, L_ * s + 20, 15 * s), p)
    c.drawPath(rrect(x + 60 * s, y - 20 * s, 90 * s, 30 * s, 15 * s), p)  # pouce
    c.drawPath(rrect(x - 55 * s, y + 80 * s, 110 * s, 200 * s, 40 * s), p)  # poignet


def hublot(c, gt, cx=540, cy=900, r=330, inside=None, shake=0.0):
    sx = math.sin(gt * 60) * shake
    c.save(); c.translate(sx, 0)
    clip = skia.Path(); clip.addCircle(cx, cy, r)
    c.save(); c.clipPath(clip, doAntiAlias=True)
    vgrad(c, skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), ['#1B2547', '#2E3E70', '#0C1430'])
    halo(c, cx + 140, cy - 160, 260, '#CFD8FF', 90)  # la lune
    wl = cy + math.sin(gt * 1.6) * 18  # ligne d'eau au milieu du hublot
    c.drawRect(skia.Rect.MakeLTRB(cx - r, wl, cx + r, cy + r), P('#0A1A30', a=230))
    for k in range(4):
        c.drawLine(cx - r, wl + 20 + k * 60, cx + r, wl + 30 + k * 60, P('#5B7BB0', 'stroke', 3, a=80))
    if inside:
        inside(c, wl)
    for k in range(5):  # gouttes sur la vitre
        y = cy - r + ((gt * 90 + k * 140) % (2 * r))
        c.drawCircle(cx - r * 0.6 + k * r * 0.3, y, 7, P('#9FB4E0', a=150))
    c.drawPath(poly([(cx - r, cy + r * 0.2), (cx - r * 0.2, cy - r), (cx, cy - r), (cx - r, cy + r * 0.5)]), P('#FFFFFF', a=25))  # reflet
    c.restore()
    c.drawCircle(cx, cy, r + 30, P('#3A3440', 'stroke', 60))
    c.drawCircle(cx, cy, r + 30, P(NOIR, 'stroke', 8))
    for k in range(8):  # rivets
        a = k / 8 * 2 * math.pi
        c.drawCircle(cx + math.cos(a) * (r + 30), cy + math.sin(a) * (r + 30), 12, P('#1A161E'))
    c.restore()


def mere_eau(c, x, wl, h, gt, approach=1.0):
    """Ta mère derrière la vitre, cheveux qui flottent dans l'eau."""
    hy = wl - h * 0.18 + (1 - approach) * h * 0.5
    r = h * 0.2
    for k in range(9):  # cheveux qui ondulent
        a = math.sin(gt * 1.8 + k * 0.7) * r * 0.5
        p = skia.Path(); p.moveTo(x - r * 0.8 + k * r * 0.2, hy - r * 0.5)
        p.cubicTo(x - r * 1.6 + k * r * 0.3 + a, hy, x - r * 1.4 + k * r * 0.35 - a, hy + r * 1.2, x - r * 1.8 + k * r * 0.45 + a * 1.5, hy + r * 2.2)
        c.drawPath(p, P('#05060C', 'stroke', r * 0.18))
    c.drawCircle(x, hy, r, P('#05060C'))
    c.drawRect(skia.Rect.MakeLTRB(x - r * 1.4, hy + r * 1.1, x + r * 1.4, wl + h), P('#05060C'))
    c.drawPath(rrect(x - r * 0.35, hy + r * 0.7, r * 0.7, r * 0.6, r * 0.2), P('#05060C'))
    for s in (-1, 1):  # yeux qui brillent faiblement
        halo(c, x + s * r * 0.35, hy, r * 0.5, '#CFE3FF', 70 * approach)
        c.drawPath(oval(x + s * r * 0.35, hy, r * 0.12, r * 0.06), P('#CFE3FF', a=int(200 * approach)))


def telephone(c, gt, batt=4):
    c.save(); c.translate(540, 1000); c.rotate(-6 + math.sin(gt * 3) * 1.5)
    halo(c, 0, -100, 700, '#BFD3FF', 60)
    c.drawPath(rrect(-250, -460, 500, 920, 60), P(NOIR))
    c.drawPath(rrect(-220, -420, 440, 840, 40), P('#0E1424'))
    blink = int(gt * 3) % 2 == 0
    c.drawPath(rrect(-110, -150, 200, 100, 16), P('#FFFFFF', 'stroke', 10))
    c.drawRect(skia.Rect.MakeXYWH(90, -120, 20, 40), P('#FFFFFF'))
    if blink:
        c.drawRect(skia.Rect.MakeXYWH(-95, -135, 20, 70), P('#FF3B30'))
    text(c, f'{batt} %', 0, 90, 150, '#FF3B30')
    text(c, 'BATTERIE FAIBLE', 0, 200, 46, '#FFFFFF', alpha=200)
    c.restore()
    for k in range(4):  # doigts qui tiennent le téléphone
        c.drawPath(rrect(250 + k * 6, 720 + k * 110, 140, 70, 35), P(NOIR))
    c.drawPath(rrect(560, 1360, 300, 700, 120), P(NOIR))


def journal(c, gt, lt, zoom=1.0, titre_on=1.0):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#0E0C12'))
    halo(c, 540, 900, 900, '#FFE6A6', 120)
    c.save(); c.translate(540, 950); c.rotate(-3); c.scale(zoom, zoom)
    pp = skia.Path(); pp.addRect(skia.Rect.MakeLTRB(-430, -620, 430, 620))
    c.drawPath(pp, P(SEPIA))
    rnd = random.Random(5)
    for _ in range(400):
        c.drawCircle(rnd.uniform(-430, 430), rnd.uniform(-620, 620), rnd.uniform(1, 4), P('#8A6A3A', a=rnd.randint(15, 60)))
    text(c, "L'ÉCHO DU LITTORAL", 0, -520, 64, '#3A2A1A', font='anton')
    c.drawLine(-400, -490, 400, -490, P('#3A2A1A', 'stroke', 4))
    text(c, '14 MARS 1994', 0, -440, 40, '#3A2A1A')
    if titre_on > 0:
        text(c, 'NAUFRAGE AU', 0, -310, 110, '#1E140A', alpha=int(255 * titre_on))
        text(c, 'PIED DU PHARE', 0, -190, 110, '#1E140A', alpha=int(255 * titre_on))
    c.drawRect(skia.Rect.MakeLTRB(-380, -140, 380, 220), P('#BFA77A'))  # photo du chalutier
    vgrad(c, skia.Rect.MakeLTRB(-380, -140, 380, 220), ['#CDB58A', '#9C8358'])
    c.drawPath(poly([(-250, 120), (230, 120), (170, 190), (-200, 190)]), P('#2A1E12'))
    c.drawRect(skia.Rect.MakeLTRB(-60, -40, -40, 120), P('#2A1E12'))
    c.drawPath(poly([(-40, -40), (110, 100), (-40, 100)]), P('#2A1E12'))
    text(c, '« MARIE-JEANNE »', 0, 270, 40, '#3A2A1A')
    text(c, '12 PÊCHEURS DISPARUS', 0, 380, 70, '#8A1E12')
    for k in range(6):
        c.drawLine(-380, 440 + k * 30, 380 - (k % 3) * 70, 440 + k * 30, P('#6A5236', 'stroke', 6, a=150))
    c.restore()


# ------------------------------------------------------------------ plans
def porte_cave(c, gt):
    E1.tour(c, 0, 0, gt)
    c.drawRect(skia.Rect.MakeLTRB(-200, 1600, W + 200, H + 300), P(NOIR))
    c.drawPath(rrect(300, 620, 480, 990, 40), P('#3A2A1E'))  # porte en bois
    for k in range(5):
        c.drawLine(300 + k * 96, 640, 300 + k * 96, 1600, P('#22160E', 'stroke', 6))
    for y in (800, 1300):
        c.drawRect(skia.Rect.MakeLTRB(300, y, 780, y + 40), P('#1A120A'))
    p = skia.Path(); p.moveTo(280, 1000); p.quadTo(540, 1180, 800, 1000)
    c.drawPath(p, P('#6A6470', 'stroke', 18))  # chaîne
    c.drawPath(rrect(500, 1080, 80, 90, 14), P('#8A8090'))  # cadenas
    c.drawPath(rrect(510, 1040, 60, 60, 30), P('#8A8090', 'stroke', 12))
    text(c, 'INTERDIT', 540, 760, 70, '#C2413A', alpha=210, rot=-4)


def s_hook(c, lt, gt):
    z = 1 + 0.08 * lt
    c.save(); c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
    porte_cave(c, gt)
    silhouette(c, 540, 2150, 900, 'toi', 'debout', t=gt, face=0, rim=OR)
    c.restore()
    titre(c, 'LE SOUS-SOL', 260, 150, '#FFFFFF')
    titre(c, 'INTERDIT', 420, 160, '#FF5A3C', glow='#FF2A00')


def s_interdit(c, lt, gt):
    E1.chambre(c, gt)
    silhouette(c, 380, 1700, 1100, 'pere', 'pointe', t=gt, face=1, rim='#FF9A3C', hands=[(620 + math.sin(gt * 9) * 25, 980), (300, 1290)])  # doigt qui gronde
    silhouette(c, 820, 1700, 620, 'toi', 'debout', t=gt, face=-1, rim='#FF9A3C')
    p = skia.Paint(Color=skia.Color(255, 210, 150, 45)); c.drawRect(skia.Rect.MakeWH(W, H), p)  # souvenir
    ti = wt('INTERDIT')
    if gt > ti - 0.1:
        titre(c, '« JAMAIS. »', 330, 150, '#FFFFFF', ti, gt)


def s_dehors(c, lt, gt):
    ciel(c, 'nuit', 1250)
    mer(c, gt, 1250, 'nuit')
    approach = 0.3 + 0.15 * ease(lt / 1.5)
    for k in range(8):
        x = 100 + k * 125
        h = 220 + (k % 3) * 40
        fy = 1250 + approach * 500 + (k % 2) * 40
        wl = fy - h * 0.36
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-200, -400, W + 200, wl))
        silhouette(c, x, fy, h, 'ombre', 'debout', yeux=0.5)
        c.restore()
    phare(c, 900, 1700, 900, gt, beam=None, lamp=0.0)
    titre(c, 'ILS AVANCENT', 330, 130, '#FFFFFF')


def s_descend(c, lt, gt):
    E1.grimpe(c, lt, gt, 40.0 - lt * 2.2, -1)
    lampe_tel(c, 460, 1080, 180, 1650, 340, a=0.35)


def s_batterie(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#05040A'))
    telephone(c, gt)
    te = wt('ÉVIDEMMENT')
    if gt > te - 0.1:
        titre(c, 'ÉVIDEMMENT.', 330, 120, '#FFFFFF', te, gt)


def s_bache(c, lt, gt):
    cave(c, gt)
    u = ease((lt - 0.8) / 0.8)  # la bâche glisse
    lamp_x, lamp_y = 600, 1500
    c.drawPath(rrect(lamp_x - 110, lamp_y - 260, 220, 280, 30), P('#B8321E'))  # lampe de secours
    c.drawPath(rrect(lamp_x - 80, lamp_y - 220, 160, 140, 60), P('#FFE6A6', a=120))
    c.drawPath(rrect(lamp_x - 40, lamp_y - 330, 80, 80, 20), P(NOIR, 'stroke', 16))
    bx = lerp(0, 700, u)
    c.drawPath(poly([(lamp_x - 260 + bx, lamp_y + 40), (lamp_x - 200 + bx, lamp_y - 360), (lamp_x + 220 + bx, lamp_y - 380), (lamp_x + 300 + bx, lamp_y + 40)]), P('#4A4A3A'))  # bâche
    for k in range(4):
        c.drawLine(lamp_x - 180 + k * 110 + bx, lamp_y - 340, lamp_x - 150 + k * 110 + bx, lamp_y + 20, P('#2E2E24', 'stroke', 6))
    silhouette(c, 250, 2250, 1100, 'toi', 'debout', t=gt, face=1, hands=[(lerp(lamp_x - 200, lamp_x + 300, u), lamp_y - 300), (420, 1650)])
    lampe_tel(c, 330, 1250, lamp_x, lamp_y - 120, 380, a=0.3)
    ts = wt('SECOURS')
    if gt > ts - 0.1:
        titre(c, 'LA LAMPE DE SECOURS', 330, 90, '#FFFFFF', ts, gt)


def s_colle(c, lt, gt):
    cave(c, gt)
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#000000', a=120))
    u = ease((lt - 0.3) / 0.8)  # tu décolles le journal plié sous la lampe
    c.save(); c.translate(540, 1150); c.rotate(lerp(8, -4, u)); c.translate(0, -u * 200)
    c.drawPath(rrect(-300, -200, 600, 400, 10), P(SEPIA))
    text(c, '1994', 0, 60, 200, '#3A2A1A')
    c.restore()
    c.drawPath(rrect(250, 1350 - u * 200, 200, 120, 40), P(NOIR))  # ta main
    lampe_tel(c, 760, 1700, 540, 1100, 360, a=0.15)
    t9 = wt('1994')
    if gt > t9 - 0.1:
        titre(c, '1994', 330, 180, JAUNE, t9, gt)


def s_journal(c, lt, gt):
    journal(c, gt, lt, zoom=1.0 + 0.1 * ease(lt / 3), titre_on=1.0)
    c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=int(60 + 30 * math.sin(gt * 2))))


def s_toc(c, lt, gt):
    cave(c, gt)
    knocks = [wt('TOC !', 22, 1), wt('TOC !', 22, 2), wt('TOC !', 22, 3)]
    shake = sum(clamp(1 - (gt - k) / 0.15) for k in knocks if gt >= k) * 12
    hublot(c, gt, 540, 820, 250, shake=shake)
    swing = ease((lt - 1.2) / 0.6)
    lampe_tel(c, 540, 1900, lerp(200, 540, swing), lerp(1500, 820, swing), 340, a=0.25)
    for i, k in enumerate(knocks):
        if gt >= k - 0.05:
            text(c, 'TOC', 260 + i * 280, 1260 - i * 40, 120, '#FFFFFF', LINE, 12, rot=-8 + i * 8, scale=back_out((gt - k + 0.05) / 0.15),
                 alpha=int(255 * clamp(1 - (gt - k - 0.5) / 0.6)))


def s_main(c, lt, gt):
    u = ease_out((lt - 0.1) / 0.4)
    def inside(cc, wl):
        main_plaquee(cc, 540, 880 + (1 - u) * 400, 1.6, '#05060C')
    hublot(c, gt, 540, 900, 380, inside=inside)
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#000000', a=40))
    tv = wt('VISAGE')
    if gt > tv - 0.1:
        titre(c, 'UN VISAGE.', 330, 150, '#FFFFFF', tv, gt)


def s_mere(c, lt, gt):
    z = 1.0 + 0.12 * ease(lt / 4)
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
    ap = ease(lt / 0.9)
    def inside(cc, wl):
        mere_eau(cc, 540, wl, 900, gt, approach=ap)
        main_plaquee(cc, 760, 1050, 1.2, '#05060C')
    hublot(c, gt, 540, 900, 400, inside=inside)
    c.restore()
    tm = wt('MÈRE', 30)
    if gt > tm - 0.1:
        titre(c, 'TA MÈRE.', 300, 160, '#FFFFFF', tm, gt, glow='#5B7BB0')
    to = wt('OUVRE-MOI')
    if gt > to - 0.1:
        titre(c, '« OUVRE-MOI. »', 1560, 110, '#CFE3FF', to, gt)


def s_pere_haut(c, lt, gt):
    vgrad(c, skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), ['#FFE6A6', '#8A5A3A', '#1A120E', '#05040A'], [0.0, 0.25, 0.55, 1.0])
    halo(c, 540, 200, 700, '#FFF3C4', 200)
    for k in range(9):  # marches vues d'en bas
        y = 1900 - k * 170
        w = 900 - k * 70
        c.drawRect(skia.Rect.MakeLTRB(540 - w / 2, y, 540 + w / 2, y + 40), P(NOIR))
    shout = math.sin(gt * 14) * 20
    silhouette(c, 540, 720, 640, 'pere', 'debout', t=gt, face=0, rim='#FFF3C4',
               hands=[(300, 420 + shout), (780, 420 - shout)])
    for x in (-40, 1120):
        c.drawRect(skia.Rect.MakeLTRB(x - 120, -200, x + 120, H + 300), P(NOIR))
    tr = wt('RALLUME')
    if gt > tr - 0.1:
        titre(c, 'RALLUME !', 1250, 170, '#FF5A3C', tr, gt, glow='#FF2A00')


def s_choix(c, lt, gt):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, 540, H))
    c.translate(-270, 0)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), P('#0E0C12'))
    halo(c, 540, 900, 500, '#FF9A3C', 200)
    c.drawPath(rrect(430, 700, 220, 280, 30), P('#B8321E'))
    c.drawPath(rrect(460, 740, 160, 140, 60), P('#FFE6A6'))
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(540, 0, W, H))
    c.translate(270, 0)
    def inside(cc, wl):
        mere_eau(cc, 540, wl, 800, gt, 1.0)
    hublot(c, gt, 540, 900, 300, inside=inside)
    c.restore()
    c.drawLine(540, 0, 540, H, P('#FFFFFF', 'stroke', 6, a=120))
    S.choice_buttons(c, gt, wt('RALLUMES') - 0.05, wt('OUVRES') - 0.05, 'RALLUMER ?', 'OUVRIR ?', V.end + 0.2)


def _c(word, after=0, nth=1, d=0.08):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'cut', False),
    (_c('LE', 3), s_interdit, 'fade', True),
    (_c('DEHORS'), s_dehors, 'wipe', True),
    (_c('ALORS'), s_descend, 'down', True),
    (_c('4 %'), s_batterie, 'cut', True),
    (_c('AU', 12.5), s_bache, 'fade', True),
    (_c('ET', 15.5), s_colle, 'cut', True),
    (_c('NAUFRAGE'), s_journal, 'flash', True),
    (_c('TOC !', 22, d=0.15), s_toc, 'cut', False),
    (_c('UNE', 26.5), s_main, 'cut', True),
    (_c('CELUI'), s_mere, 'fade', True),
    (_c('EN', 34.5), s_pere_haut, 'wipe', True),
    (_c('TU', 37.8), s_choix, 'wipe', True),
]


class Final(L.Ombres):
    def frame(self, c, t):
        super().frame(c, t)
        S.subscribe_cta(c, t, V.end + 0.4)


def build():
    ep = Final(HERE, V, PLAN, END, name='phare_p2',
               key_y={'PHARE', 'SOUS-SOL', 'LAMPE', 'TÉLÉPHONE', 'SECOURS', 'JOURNAL', '1994', 'NAUFRAGE', 'HUBLOT', 'VISAGE', 'MÈRE', 'CHÉRI', 'RALLUME', 'RALLUMES'},
               key_r={'INTERDIT', 'AVANCENT', '4 %', 'DISPARUS', 'PÊCHEURS', 'DOUZE', 'TOC !', 'MAIN', 'HURLE', 'VITE', 'OUVRE-MOI', 'OUVRES'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (cu[7], cu[8]), (cu[12] - 0.1, END + 1)]
    return ep


def events(ep):
    Lb = S.sfx_lib(); sfx = Lb['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(END)
    drone = (np.sin(2 * np.pi * 47 * t) + 0.4 * np.sin(2 * np.pi * 70.5 * t)) * 0.16 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.1 * t))
    eau = sfx._lp(sfx.rng.standard_normal(len(t)), 300) * 1.6 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * t))
    goutte = lambda: np.sin(2 * np.pi * 1800 * sfx._t(0.08)) * np.exp(-sfx._t(0.08) * 60) * 0.5
    ev = [(0.0, drone, 0.5), (0.0, 'impact', 0.6), (0.3, sfx.click(0.05), 0.6), (wt('INTERDIT') - 0.1, 'impact', 0.4),
          (cu[2] + 0.05, eau, 0.4)]
    for k in range(7):
        ev.append((cu[3] + 0.1 + k * 0.3, Lb['tick'](), 0.45))  # marches
    ev += [(cu[4] + 0.05, 'beep', 0.5), (cu[4] + 0.6, 'beep', 0.5), (cu[5] + 1.0, sfx.whoosh(0.6, 200, 1500), 0.5),
           (cu[6] + 0.4, 'scrub', 0.5), (cu[7], 'impact', 0.7), (wt('DISPARUS') - 0.1, 'heartbeat', 0.7)]
    for k in range(1, 4):
        ev.append((wt('TOC !', 22, k) - 0.02, Lb['knock'](), 1.0))
    for k in range(6):
        ev.append((cu[9] + k * 0.7, goutte(), 0.5))
    ev += [(wt('MAIN') - 0.05, Lb['thud'](), 0.6), (wt('MÈRE', 30) - 0.1, 'impact', 0.8), (wt('MÈRE', 30), 'heartbeat', 0.7),
           (wt('RALLUME') - 0.1, 'impact', 0.7), (wt('RALLUMES'), 'pop', 0.6), (wt('OUVRES'), 'pop', 0.6),
           (V.end + 0.2, 'ding', 0.4), (V.end + 0.4, 'pop', 0.6), (V.end + 0.5, 'ting', 0.5)]
    return ev


if __name__ == '__main__':
    ep = build()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'apercu'
    if cmd == 'apercu':
        n = len(PLAN)
        ts = [float(x) for x in sys.argv[2:]] or [(ep.cuts[i] + ep.cuts[i + 1]) / 2 if i + 1 < n else END - 0.6 for i in range(n)]
        print('coupes:', ep.cuts[:-1], 'fin', END)
        ep.apercu(ts)
        from PIL import Image
        cols, rows = 7, (len(ts) + 6) // 7
        s = Image.new('RGB', (cols * 240, rows * 427), 'white')
        for i, t in enumerate(ts):
            s.paste(Image.open(os.path.join(HERE, 'apercu', f'f_{t:05.2f}.png')).resize((240, 427)), ((i % cols) * 240, (i // cols) * 427))
        s.save(os.path.join(HERE, 'apercu', 'planche.png'))
    elif cmd == 'rendu':
        ep.rendu(events(ep))
