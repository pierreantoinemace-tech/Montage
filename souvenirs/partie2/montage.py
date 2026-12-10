"""LES SOUVENIRS — Épisode final : un souvenir par soir.
python3 montage.py apercu [t...] | rendu
"""
import importlib.util, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SERIE = os.path.dirname(HERE)
ROOT = os.path.dirname(SERIE)
sys.path.insert(0, SERIE)
sys.path.insert(0, os.path.join(ROOT, 'survie'))
import skia
import serie as S
import dessin as D
from dessin import W, H, P, shape, rrect, oval, poly, text, lerp, clamp, ease, ease_out, back_out, LINE, ST
import persos as PS
import lieux as LX
from lieux import OR, halo, bille, bocal, flou

_spec = importlib.util.spec_from_file_location('souv1', os.path.join(SERIE, 'partie1', 'montage.py'))
P1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P1)
titre, cam, m_maman, SAFE_CX = P1.titre, P1.cam, P1.m_maman, P1.SAFE_CX
JAUNE = ST['key']
ROSE = '#FF8FB1'
PS.CAST['maman_agee'] = dict(PS.CAST['maman'], cheveux=('#A8968C', 'chignon'), lunettes='#8C5A3C')


def _fix(words):
    out = []
    for w in words:
        if w['t'] == '':
            if out:
                out[-1]['brk'] = True
            continue
        if w['t'] in (',920', '920') and out and out[-1]['t'] == '2':
            out[-1]['t'] = '2 920'; out[-1]['e'] = w['e']
            continue
        out.append(w)
    words[:] = out


V = S.Voix(HERE, fix={'RAPPELLES': 'RAPPEL', 'ELLES': 'ELLE', 'AVAIENT': 'AVAIT', 'LÀ-DEDANS': 'LA DENT', 'AVALÉ': 'AVALÉE', 'BILLES': 'BILLE'}, fix_fn=_fix)
wt = V.wt
END = round(V.end + 3.2, 2)


# ------------------------------------------------------------------ petits souvenirs
def m_bain(c, x, y, r, gt):
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), P('#BFE3F2'))
    shape(c, rrect(x - r * 0.8, y + r * 0.05, r * 1.6, r * 0.6, r * 0.3), '#FFFFFF', 4)
    for k in range(6):
        c.drawCircle(x - r * 0.5 + k * r * 0.2, y + r * 0.05 - (k % 2) * r * 0.08, r * 0.12, P('#FFFFFF')); c.drawCircle(x - r * 0.5 + k * r * 0.2, y + r * 0.05 - (k % 2) * r * 0.08, r * 0.12, P('#9FD0E8', 'stroke', 2))
    PS.perso(c, x, y + r * 0.3, r * 0.75, 'enfant', 'fier', t=gt, ombre=False, mains=[(x - r * 0.3, y - r * 0.15), (x + r * 0.3, y - r * 0.15)])
    shape(c, rrect(x - r * 0.8, y + r * 0.2, r * 1.6, r * 0.5, r * 0.25), '#FFFFFF', 4)


def m_noir(c, x, y, r, gt):
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), P('#1E2A52'))
    for k in range(8):
        c.drawCircle(x - r + (k * 37 % 100) / 50 * r, y - r + (k * 53 % 100) / 80 * r, r * 0.03, P('#FFFFFF'))
    shape(c, rrect(x - r * 0.8, y + r * 0.1, r * 1.6, r * 0.7, r * 0.35), '#7FD3FF', 4)  # couette
    c.drawPath(poly([(x + r * 0.1, y + r * 0.1), (x + r * 0.9, y - r * 0.5), (x + r * 0.9, y + r * 0.3)]), P('#FFF3C4', a=160))  # lampe torche
    for s in (-1, 1):
        c.drawCircle(x - r * 0.15 + s * r * 0.12, y + r * 0.05, r * 0.07, P('#FFFFFF')); c.drawCircle(x - r * 0.15 + s * r * 0.12, y + r * 0.05, r * 0.03, P(LINE))


def m_dent(c, x, y, r, gt):
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), P('#FFE6A6'))
    PS.perso(c, x, y + r * 0.95, r * 1.5, 'enfant', 'choc', t=gt, ombre=False, mains=[(x - r * 0.3, y - r * 0.1), (x + r * 0.35, y - r * 0.05)])
    shape(c, rrect(x + r * 0.45, y - r * 0.6, r * 0.18, r * 0.22, r * 0.06), '#FFFFFF', 3)


def m_premier_mot(c, x, y, r, gt):
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), P('#FFD9E6'))
    PS.perso(c, x + r * 0.25, y + r * 0.9, r * 1.6, 'maman', 'fier', t=gt, ombre=False, mains=[(x - r * 0.05, y + r * 0.2), (x + r * 0.5, y + r * 0.2)])
    PS.perso(c, x - r * 0.1, y + r * 0.45, r * 0.6, 'enfant', 'fier', t=gt + 1, ombre=False)


def m_nous(c, x, y, r, gt):
    c.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y), P('#BFE3F2'))
    c.drawRect(skia.Rect.MakeLTRB(x - r, y, x + r, y + r), P('#8BC37A'))
    PS.perso(c, x - r * 0.3, y + r * 0.75, r * 1.3, 'maman_agee', 'fier', t=gt, ombre=False)
    PS.perso(c, x + r * 0.32, y + r * 0.75, r * 1.35, 'toi', 'fier', t=gt + 1, ombre=False)


def bulle_souvenir(c, x, y, r, gt, scene, prog=1.0):
    if prog <= 0:
        return
    s = back_out(prog)
    c.save(); c.translate(x, y); c.scale(s, s)
    halo(c, 0, 0, r * 1.6, OR, 90, add=True)
    clip = skia.Path(); clip.addCircle(0, 0, r)
    c.drawCircle(0, 0, r + 10, P(OR))
    c.save(); c.clipPath(clip, doAntiAlias=True); scene(c, 0, 0, r, gt); c.restore()
    c.drawCircle(0, 0, r + 10, P(LINE, 'stroke', 7))
    c.restore()


# ------------------------------------------------------------------ plans
def s_hook(c, lt, gt):
    c.save(); cam(c, 540, 1000, 1.05 + 0.04 * lt)
    LX.boutique(c, gt)
    PS.perso(c, 780, 1720, 950, 'vendeuse', 'fier', mains=[(700, 1360), (850, 1360)], t=gt, look=-1)
    LX.comptoir(c, 560, 1120, 1520, gt)
    info = PS.perso(c, 300, 2080, 1200, 'toi', 'triste', t=gt, casque=True, mains=[(300, 1500), (420, 1480)])
    x, hcy, r = info['head']
    for k in range(4):  # tes souvenirs d'elle quittent ta tête un à un
        u = ((lt * 0.8 + k / 4) % 1)
        bx, by = lerp(x + r * 1.65, 960, u), lerp(hcy - r * 1.8, 440, u) - math.sin(u * math.pi) * 120
        bille(c, bx, by, 30, OR, gt, m_maman if k % 2 == 0 else None, seed=k)
    c.restore()
    LX.finition(c)
    titre(c, 'TU AS VENDU', 330, 100)
    titre(c, "TES SOUVENIRS D'ELLE", 470, 100, JAUNE)


def s_rappel(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#3E2E52'))
    c.save(); cam(c, 540, 900, 1.7, 260 - lt * 200, 0)
    for k, y in enumerate((650, 1030)):
        LX.etagere(c, y, -200, 1300, gt, 6, 1.0, seed=k * 6 + 2)
    c.restore()
    LX.finition(c)
    sp = clamp(lt / 0.2)
    c.save(); c.translate(SAFE_CX, 300); c.rotate(-6); c.scale(back_out(sp), back_out(sp))
    c.drawPath(rrect(-230, -90, 460, 130, 14), P('#FFFFFF', a=230)); c.drawPath(rrect(-230, -90, 460, 130, 14), P(ST['accent'], 'stroke', 10))
    text(c, 'RAPPEL', 0, 20, 110, ST['accent'])
    c.restore()


def s_operation(c, lt, gt):
    c.save(); cam(c, 540, 1100, 1.05 + 0.04 * lt)
    LX.hopital(c, gt)
    shape(c, rrect(520, 1180, 540, 230, 20), '#FFFFFF', 7)
    PS.perso(c, 790, 1420, 520, 'enfant', 'neutre', t=gt, blink=True)
    shape(c, rrect(520, 1270, 540, 160, 30), '#9FD0E8', 6)
    info = PS.perso(c, 300, 1900, 1150, 'maman', 'triste', mains=[(470, 1470), (560, 1330)], t=gt, look=1, casque=True)
    x, hcy, r = info['head']
    u = ease(lt / 1.6)
    bille(c, lerp(x + r * 1.65, 820, u), lerp(hcy - r * 1.8, 380, u), lerp(30, 100, u), OR, gt, m_maman)
    c.restore()
    p = skia.Paint(Color=skia.Color(255, 200, 140, 50)); p.setBlendMode(skia.BlendMode.kMultiply)
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    LX.finition(c, chaleur=0.2)


def s_retient(c, lt, gt):
    c.save(); cam(c, 540, 1100, 1.25 + 0.05 * lt)
    LX.boutique(c, gt)
    LX.comptoir(c, 100, 1100, 1650, gt)
    grab = ease((gt - wt('VENDEUSE') + 0.2) / 0.4)
    bocal(c, 520, 1560, 1.6, OR, gt, scene=m_maman, seed=4)
    PS.perso(c, 230, 2250, 1150, 'toi', 'neutre' if grab < 0.5 else 'choc', mains=[(450, 1480), (560, 1480)], t=gt, look=1)
    PS.perso(c, 840, 2200, 1150, 'vendeuse', 'decide', mains=[(lerp(760, 590, grab), lerp(1650, 1480, grab)), (930, 1650)], t=gt, look=-1)
    c.restore()
    LX.finition(c)


def s_regle(c, lt, gt):
    c.save(); cam(c, 540, 900, 1.35 + 0.05 * lt)
    LX.boutique(c, gt)
    PS.perso(c, 560, 2200, 1350, 'vendeuse', 'decide', mains=[(380, 1520), (720, 1150)], t=gt)  # elle lève un doigt
    c.restore()
    LX.finition(c)
    ts = wt('SOUVENIR', 13)
    if gt > ts - 0.1:
        D.bubble(c, 90, 170, 820, 200, (500, 520), (gt - ts + 0.1) / 0.2)
        text(c, '« UN SOUVENIR PAR SOIR. »', SAFE_CX, 300, 66, LINE)
    elif gt > wt('COUP') - 0.2:
        D.bubble(c, 90, 170, 820, 200, (500, 520), 1.0)
        text(c, '« PAS D\'UN COUP. »', SAFE_CX, 300, 70, LINE)


def s_2920(c, lt, gt):
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 300), P('#2A1E3E'))
    halo(c, SAFE_CX, 800, 800, OR, 110, add=True)
    n = int(lerp(1, 2920, ease(lt / 0.9)))
    for k in range(6):  # pages de calendrier qui s'envolent
        u = ((lt * 1.5 + k / 6) % 1)
        c.save(); c.translate(lerp(SAFE_CX, SAFE_CX + (k - 2.5) * 260, u), lerp(800, -200, u)); c.rotate(u * 200 * (1 if k % 2 else -1))
        shape(c, rrect(-60, -70, 120, 140, 8), '#F7EEDC', 3); c.drawRect(skia.Rect.MakeLTRB(-60, -70, 60, -40), P(ST['accent']))
        c.restore()
    c.save(); c.translate(SAFE_CX, 860)
    shape(c, rrect(-330, -260, 660, 470, 30), '#F7EEDC', 10)
    c.drawRect(skia.Rect.MakeLTRB(-330, -260, 330, -150), P(ST['accent'])); c.drawRect(skia.Rect.MakeLTRB(-330, -260, 330, -150), P(LINE, 'stroke', 8))
    text(c, 'SOIRS', 0, -180, 70, '#FFFFFF')
    text(c, f'{n:,}'.replace(',', ' '), 0, 130, 210, LINE)
    c.restore()
    LX.finition(c)


def salon_soir(c, gt):
    LX.appart(c, gt, nuit=True)
    shape(c, rrect(120, 1250, 840, 280, 60), '#8C4A5A', 7)  # canapé
    shape(c, rrect(150, 1150, 780, 180, 60), '#A85A6E', 7)


def s_soir(c, lt, gt):
    c.save(); cam(c, 540, 1150, 1.1 + 0.04 * lt)
    salon_soir(c, gt)
    info = PS.perso(c, 380, 1820, 980, 'maman', 'fier', mains=[(330, 1500), (470, 1500)], t=gt, casque=True, look=1)
    PS.perso(c, 700, 1820, 920, 'toi', 'neutre', mains=[(640, 1500), (780, 1500)], t=gt, look=-1)
    shape(c, rrect(100, 1530, 880, 120, 40), '#8C4A5A', 7)
    x, hcy, r = info['head']
    u = ease(lt / 1.2)
    bille(c, lerp(850, x + r * 1.65, u), lerp(600, hcy - r * 1.8, u), lerp(50, 24, u), OR, gt, m_maman)  # la bille du soir entre dans le casque
    c.restore()
    LX.finition(c, chaleur=0.8)


def s_raconte(c, lt, gt):
    c.save(); cam(c, 540, 1150, 1.0)
    salon_soir(c, gt)
    PS.perso(c, 300, 1950, 1150, 'maman', 'fier', mains=[(150, 1300), (420, 1300)], t=gt, look=1, mouth=0.4 if int(gt * 7) % 2 else None)
    PS.perso(c, 760, 1950, 1050, 'toi', 'fier', mains=[(700, 1620), (840, 1620)], t=gt, look=-1)
    c.restore()
    LX.finition(c, chaleur=0.8)
    keys = [('BAIN', m_bain, 'TON PREMIER BAIN'), ('NOIR', m_noir, 'TA PEUR DU NOIR'), ('DENT', m_dent, 'LA DENT AVALÉE')]
    for k, (key, scene, lab) in enumerate(keys):
        try:
            tk = wt(key, 20)
        except KeyError:
            continue
        if gt > tk - 0.2:
            bx = [210, SAFE_CX, 790][k]
            bulle_souvenir(c, bx, 520, 150, gt, scene, (gt - tk + 0.2) / 0.3)
            text(c, lab, bx, 740, 40, '#FFFFFF', LINE, 8)


def s_decouvre(c, lt, gt):
    c.save(); cam(c, 540, 1100, 1.15 + 0.05 * lt)
    salon_soir(c, gt)
    PS.perso(c, 400, 1850, 1050, 'maman', 'fier', mains=[(520, 1350), (600, 1300)], t=gt, look=1)
    PS.perso(c, 660, 1850, 1000, 'toi', 'fier', mains=[(560, 1350), (500, 1360)], t=gt, look=-1)
    shape(c, rrect(100, 1560, 880, 120, 40), '#8C4A5A', 7)
    c.save(); c.translate(540, 1330); c.rotate(-4)  # l'album photo entre vous deux
    shape(c, rrect(-150, -100, 300, 200, 10), '#C9A06A', 6)
    c.drawRect(skia.Rect.MakeLTRB(-130, -80, -10, 80), P('#FFE6A6')); c.drawRect(skia.Rect.MakeLTRB(10, -80, 130, 80), P('#BFE3F2'))
    c.restore()
    c.restore()
    for k in range(10):  # petites lumières dorées qui flottent
        a = gt * 0.6 + k
        c.drawCircle(540 + math.cos(a * 1.3) * 380, 900 + math.sin(a) * 300, 10 + (k % 3) * 4, P(OR, a=180))
    LX.finition(c, chaleur=0.9)
    te = wt('ENFANCE')
    if gt > te - 0.1:
        titre(c, 'TON ENFANCE', 300, 120, JAUNE, te, gt)
        titre(c, 'EN MÊME TEMPS QU\'ELLE', 430, 80, '#FFFFFF', te + 0.3, gt)


def s_huit_ans(c, lt, gt):
    c.save(); cam(c, 540, 1100, 1.1)
    LX.appart(c, gt, nuit=(int(lt * 5) % 2 == 0))  # jours et nuits qui défilent
    shape(c, rrect(560, 1150, 400, 380, 12), '#7A4E2E', 6)  # étagère : les billes vides s'accumulent
    nb = int(lerp(2, 18, ease(lt / 2.6)))
    for k in range(nb):
        bille(c, 610 + (k % 6) * 60, 1220 + (k // 6) * 100, 24, '#FFFFFF' if k % 2 else '#F7EEDC', gt, seed=k)
    age = ease(lt / 2.6)
    PS.perso(c, 300, 1850, 1050, 'maman' if age < 0.5 else 'maman_agee', 'fier', t=gt, look=1)
    c.restore()
    LX.finition(c, chaleur=0.6)
    t8 = wt('HUIT', 27)
    if gt > t8 - 0.1:
        titre(c, '8 ANS PLUS TARD', 300, 120, '#FFFFFF', t8, gt)


def s_maman(c, lt, gt):
    c.save(); cam(c, 540, 900, 1.0 + 0.1 * ease(lt / 2.2))
    salon_soir(c, gt)
    info = PS.perso(c, SAFE_CX, 2500, 1700, 'maman_agee', 'fier', t=gt, look=0, ombre=False)
    c.restore()
    LX.finition(c, chaleur=1.0)
    bulle_souvenir(c, SAFE_CX, 420, 210, gt, m_premier_mot, clamp(lt / 0.4))
    tm = wt('MAMAN', 31)
    if gt > tm - 0.1:
        titre(c, '« MAMAN. »', 760, 150, ROSE, tm, gt)


def s_nouveau(c, lt, gt):
    c.save(); cam(c, 540, 1100, 1.05 + 0.04 * lt)
    LX.vgrad(c, skia.Rect.MakeLTRB(-200, -200, W + 200, 1300), ['#8FD3F4', '#DFF3FB'])  # un parc, au soleil
    halo(c, 820, 300, 500, '#FFF3C4', 200, add=True); c.drawCircle(820, 300, 90, P('#FFE58A'))
    for k, (x, y, r) in enumerate(((120, 1150, 220), (420, 1200, 260), (900, 1160, 240))):
        shape(c, oval(x, y, r, r * 0.8), '#6FB56A', 6)
    LX.vgrad(c, skia.Rect.MakeLTRB(-200, 1250, W + 200, H + 300), ['#8BC37A', '#6FA85E'])
    shape(c, rrect(140, 1520, 760, 50, 20), '#8C5A3C', 5)  # banc
    for x in (200, 840):
        c.drawRect(skia.Rect.MakeLTRB(x - 15, 1570, x + 15, 1720), P(LINE))
    gl = [(470, 1420), (590, 1420)]  # deux glaces, tenues en main
    PS.perso(c, 330, 1900, 1050, 'maman_agee', 'fier', mains=[(250, 1560), (gl[0][0], gl[0][1] + 70)], t=gt, look=1)
    PS.perso(c, 730, 1900, 1050, 'toi', 'fier', mains=[(gl[1][0], gl[1][1] + 70), (810, 1560)], t=gt, look=-1)
    for x, y in gl:
        shape(c, poly([(x - 30, y + 20), (x + 30, y + 20), (x, y + 120)]), '#E0A243', 4)
        c.drawCircle(x, y, 36, P(ROSE)); c.drawCircle(x, y, 36, P(LINE, 'stroke', 4))
    tf = wt('FABRIQUÉ')
    if gt > tf - 0.3:  # le nouveau souvenir se forme au-dessus d'eux
        u = ease((gt - tf + 0.3) / 1.0)
        bille(c, SAFE_CX, lerp(1300, 620, u), lerp(20, 120, u), ROSE, gt, m_nous if u > 0.6 else None, seed=9)
    c.restore()
    LX.finition(c, chaleur=0.6)
    te = wt('ENSEMBLE')
    if gt > te - 0.1:
        titre(c, 'ENSEMBLE.', 300, 150, '#FFFFFF', te, gt)


def s_fin(c, lt, gt):
    c.save(); cam(c, 540, 1100, 1.0)
    LX.appart(c, gt, nuit=False)
    shape(c, rrect(260, 1100, 560, 40, 10), '#7A4E2E', 5)  # étagère avec LA bille rose
    bocal(c, SAFE_CX, 1100, 2.2, ROSE, gt, scene=m_nous, seed=11)
    shape(c, rrect(SAFE_CX - 170, 1150, 340, 70, 10), '#F7EEDC', 4)
    text(c, 'NOUS — JOUR 1', SAFE_CX, 1198, 40, LINE)
    c.restore()
    LX.finition(c, chaleur=0.6)
    titre(c, 'FIN', 330, 220, '#FFFFFF', gt - lt, gt)


def _c(word, after=0, nth=1, d=0.08):
    return wt(word, after, nth) - d


PLAN = [
    (0.0, s_hook, 'left', False),
    (_c('RAPPEL'), s_rappel, 'up', True),
    (_c('ELLE', 5), s_operation, 'left', True),
    (_c('MAIS', 7.5), s_retient, 'up', True),
    (_c('ON', 10.5), s_regle, 'left', True),
    (_c('2 920'), s_2920, 'up', True),
    (_c('ALORS', 17), s_soir, 'left', True),
    (_c('TON', 20), s_raconte, 'up', True),
    (_c('TOI', 23.8), s_decouvre, 'left', True),
    (_c('HUIT', 27), s_huit_ans, 'up', True),
    (_c('TON', 30.5), s_maman, 'up', True),
    (_c('LE', 32.7), s_nouveau, 'left', True),
    (_c('ABONNE-TOI'), s_fin, 'up', True),
]


class Final(P1.Final):
    def frame(self, c, t):
        S.Episode.frame(self, c, t)
        tc = wt('ABONNE-TOI') - 0.1
        if t > tc:
            c.save(); c.translate(SAFE_CX - 540, 0)
            S.subscribe_cta(c, t, tc, y=1340, sub="POUR D'AUTRES HISTOIRES")
            c.restore()


def build():
    ep = Final(HERE, V, PLAN, END, name='souvenirs_p2', cap_y=1280,
               key_y={'SOUVENIRS', 'MÈRE', 'BILLE', 'DORÉE', 'SOIR', 'CASQUE', 'BAIN', 'NOIR', 'ENFANCE', 'SOURIT', 'NOUVEAU', 'ENSEMBLE'},
               key_r={'VENDU', 'VENDENT', 'OPÉRATION', 'RETIENT', 'COUP', '2 920', 'SOIRS', 'DENT', 'AVALÉE', 'MAMAN'})
    cu = ep.cuts
    ep.no_cap = [(0, cu[1] - 0.1), (cu[5], cu[6] - 0.1), (cu[12] - 0.1, END + 1)]
    return ep


def events(ep):
    L = S.sfx_lib(); sfx = L['sfx']; cu = ep.cuts; SR = sfx.SR
    t = sfx._t(END)
    pad = (np.sin(2 * np.pi * 196 * t) + 0.6 * np.sin(2 * np.pi * 247 * t) + 0.4 * np.sin(2 * np.pi * 294 * t)) * 0.04 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.1 * t))
    pad[int(cu[6] * SR):] *= 1.6  # la douceur monte vers la fin
    ev = [(0.0, pad, 0.6), (0.0, 'sparkle', 0.6), (cu[1], 'impact', 0.4), (cu[2] + 0.1, 'heartbeat', 0.5),
          (wt('RETIENT') - 0.1, 'impact', 0.6), (wt('COUP') - 0.1, 'ding', 0.3), (cu[5], 'scrub', 0.6), (cu[5] + 0.9, 'impact', 0.7),
          (cu[6] + 0.3, 'sparkle', 0.5)]
    for k in ('BAIN', 'NOIR', 'DENT'):
        try:
            ev.append((wt(k, 20) - 0.15, 'pop', 0.5))
        except KeyError:
            pass
    ev += [(cu[9], 'flip', 0.6), (cu[9] + 0.5, 'flip', 0.5), (cu[9] + 1.0, 'flip', 0.4), (wt('MAMAN', 31) - 0.1, 'ding', 0.5),
           (wt('FABRIQUÉ'), 'sparkle', 0.7), (wt('ENSEMBLE'), 'ting', 0.5), (wt('ABONNE-TOI') - 0.1, 'pop', 0.6), (wt('ABONNE-TOI') + 0.1, 'ting', 0.5)]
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
