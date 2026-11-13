"""Ampulheta (tempo e areia) e Órbita (gravidade): desenhados do zero com o rig,
no mesmo tamanho da Gélida e do Trovão (quadros de 38×36, pés na linha de baixo).

  python3 make_newfighters.py          gera ampulheta.png e orbita.png e imprime os índices
  python3 make_newfighters.py review   só as prévias
"""
import json
import math
import sys

import numpy as np
from PIL import Image

from rig import W, H, render, pose, skeleton, capsule, ellipse, poly, add, d, hexc, dilate
from make_fighters import grounded, preview, OUT, REVIEW
from fighter_poses import fx_aura, walk_cycle


# ------------------------------------------------------------------ efeitos no quadro
def fx_sand(where, n=4):
    """Grãos de areia dourada girando em volta de uma mão."""
    def f(c, s):
        x, y = s[where]
        pts = [(-3, -1), (2, -3), (3, 2), (-2, 3), (0, -4), (-4, 2)][:n]
        for i, (dx, dy) in enumerate(pts):
            c.px(x + dx, y + dy, '#ffe9a8' if i % 2 else '#f2c14e', occupy=False)
        c.px(x, y, '#fffbe8', occupy=False)
    return ('front', f)


def fx_clock(where, r=3.2):
    """Mostrador de relógio aceso na mão (anel turquesa com ponteiros)."""
    def f(c, s):
        x, y = s[where]
        steps = 14
        for i in range(steps):
            a = i / steps * 2 * math.pi
            c.px(x + math.cos(a) * r, y + math.sin(a) * r, '#9ffff0' if i % 3 else '#ffffff', occupy=False)
        c.px(x, y - 1, '#ffffff', occupy=False)
        c.px(x + 1, y, '#ffffff', occupy=False)
    return ('front', f)


def fx_grav(where, r=2.6):
    """Esfera de gravidade rosa na mão (miolo escuro)."""
    def f(c, s):
        x, y = s[where]
        for i in range(12):
            a = i / 12 * 2 * math.pi
            c.px(x + math.cos(a) * r, y + math.sin(a) * r, '#ff9ae6' if i % 2 else '#ff5fd2', occupy=False)
        c.px(x, y, '#1a0b2e', occupy=False)
        c.px(x + 1, y, '#3a1a5e', occupy=False)
    return ('front', f)


def fx_star(where, size=3):
    """Estrela (super Supernova) entre as mãos."""
    def f(c, s):
        x, y = s[where]
        for k in range(-size, size + 1):
            c.px(x + k, y, '#ffffff' if abs(k) < 2 else '#ffe9ff', occupy=False)
            c.px(x, y + k, '#ffffff' if abs(k) < 2 else '#ff9ae6', occupy=False)
        for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
            c.px(x + dx, y + dy, '#fff3b0', occupy=False)
    return ('front', f)


# ================================================================ AMPULHETA
def ampulheta_design():
    C = {
        'outline': '#120c0a', 'inner': '#3a2a22',
        'skin': ('#e3ab80', '#c58a5e', '#93603d'), 'skinB': ('#b9805a', '#a87250', '#7c4e32'),
        'hand': ('#e3ab80', '#c58a5e', '#93603d'),
        'torso': ('#6ff5dd', '#2fbfa8', '#1c7f72'),
        'sleeve': ('#6ff5dd', '#2fbfa8', '#1c7f72'), 'sleeveB': ('#3fb7a3', '#2a9a89', '#1a6a60'),
        'legs': ('#3d5f7f', '#2a4560', '#1a2d40'), 'legsB': ('#2f4b66', '#22384d', '#152433'),
        'boot': ('#a8754a', '#7a5032', '#4e311d'), 'bootB': ('#8a5f3c', '#634129', '#3e2817'),
        'hair': ('#5a4440', '#33262a', '#1a1214'), 'hairDark': '#0e090a',
        'sash': ('#fff1b8', '#f2c14e', '#b8862f'),
        'gold': '#f2c14e', 'goldHi': '#fff1b8', 'eye': '#2a1606', 'eyeHi': '#ffcf5a',
    }

    def back(c, s, p):
        h = s['head']
        fl = p.get('flutter', 0)
        # coque grande no alto da cabeça, preso com um prendedor dourado
        c.part(ellipse((h[0] - 3.4, h[1] - 5.2 + fl * 0.1), 3.4, 3.0), C['hair'], band=True)
        # faixa dourada da cintura voando atrás
        hp = s['hip']
        a = (hp[0] - 2.4, hp[1] - 0.6)
        b = (hp[0] - 7.0, hp[1] + 1.4 + fl * 0.6)
        e = (hp[0] - 10.0, hp[1] + 4.0 - fl * 0.8)
        c.part(capsule(a, b, 1.1) | capsule(b, e, 0.8), C['sash'])

    def torso(c, s, p):
        ch, hp = s['chest'], s['hip']
        # gola em V dourada e um pingente de ampulheta no peito
        a = add(ch, d(90 - p['lean']), 1.4)
        c.flat(capsule((a[0] - 1.6, a[1] + 0.2), (a[0], a[1] + 2.4), 0.45), C['gold'])
        c.flat(capsule((a[0] + 1.4, a[1] + 0.2), (a[0], a[1] + 2.4), 0.45), C['gold'])
        px_ = (a[0], a[1] + 3.6)
        c.px(px_[0], px_[1], C['goldHi'])
        c.px(px_[0], px_[1] + 1, '#ffe9a8')

    def waist(c, s, p):
        hp = s['hip']
        lean = p['lean']
        l = add(hp, d(-90 - lean), 3.4)
        r = add(hp, d(90 - lean), 3.4)
        up = d(180 - lean)
        # faixa dourada na cintura
        c.part(poly([add(l, up, 1.6), add(r, up, 1.6), add(r, up, 0.1), add(l, up, 0.1)]), C['sash'], light_rim=False)
        # saia-casaco turquesa sobre as coxas
        flap = poly([add(l, up, 0.1), add(r, up, 0.1), (r[0] + 0.8, r[1] + 3.6), (l[0] - 1.2, l[1] + 4.0)])
        c.part(flap, C['torso'], inner=C['inner'])
        # ampulheta pendurada no quadril (moldura dourada, areia)
        hx, hy = add(hp, d(90 - lean), 2.6)
        hy += 2.0
        for dy, row in enumerate(['GGG', '.s.', '.y.', '.s.', 'GGG']):
            for dx, ch in enumerate(row):
                col = {'G': C['gold'], 's': '#cfe9ff', 'y': '#ffd166'}.get(ch)
                if col:
                    c.px(hx - 1 + dx, hy + dy, col)

    def head(c, s, p):
        h = s['head']
        # cabelo crespo armado (volume atrás e em cima), rosto, franjinha
        c.part(ellipse((h[0] - 1.2, h[1] - 1.2), 5.4, 5.0), C['hair'], band=True)
        c.part(ellipse((h[0] + 1.4, h[1] + 1.4), 3.6, 3.8), C['skin'], light_rim=False)
        bang = poly([(h[0] - 3.6, h[1] - 3.0), (h[0] + 1.6, h[1] - 5.0), (h[0] + 4.6, h[1] - 2.8),
                     (h[0] + 4.2, h[1] - 1.0), (h[0] + 2.4, h[1] - 1.8), (h[0] + 0.6, h[1] - 0.6), (h[0] - 1.4, h[1] - 0.2)])
        c.part(bang, C['hair'], inner=C['hairDark'])
        # cachos laterais
        c.part(ellipse((h[0] - 1.0, h[1] + 2.0), 1.5, 2.2), C['hair'], light_rim=False)
        # prendedor dourado do coque
        c.px(h[0] - 1.6, h[1] - 4.4, C['gold'])
        c.px(h[0] - 0.6, h[1] - 4.8, C['goldHi'])
        ex, ey = h[0] + 2.8, h[1] + 1.3
        c.px(ex, ey, C['eye'])
        c.px(ex, ey + 1, C['eye'])
        c.px(ex + 1, ey, C['eyeHi'])
        c.px(h[0] + 3.6, h[1] + 3.4, '#a8604a')  # boca

    return {
        'colors': C,
        'len': {'torso': 7.4, 'head': 5.4, 'upper': 4.5, 'fore': 4.3, 'thigh': 5.6, 'shin': 5.8, 'foot': 2.5},
        'thick': {'thigh': 1.7, 'shin': 1.4, 'upper': 1.3, 'fore': 1.2},
        'chestw': 3.4, 'hipw': 3.0, 'sleeve': 'long',
        'back': back, 'torso': torso, 'waist': waist, 'head': head,
    }


# ================================================================ ÓRBITA
def orbita_design():
    C = {
        'outline': '#0a0812', 'inner': '#26244a',
        'skin': ('#a8714c', '#87573a', '#5e3a24'), 'skinB': ('#7e5236', '#6e472f', '#4c3020'),
        'hand': ('#ffffff', '#d8dcef', '#9aa0c0'),
        'torso': ('#5a6cc0', '#33418a', '#1f2858'),
        'sleeve': ('#5a6cc0', '#33418a', '#1f2858'), 'sleeveB': ('#3d4c96', '#2a3672', '#1a2148'),
        'legs': ('#4a5aa8', '#2c3778', '#1b224c'), 'legsB': ('#36428a', '#252f66', '#161c40'),
        'boot': ('#ffffff', '#cfd4ea', '#8e94b6'), 'bootB': ('#cfd4ea', '#a8aed0', '#737a9c'),
        'hair': ('#4a3d63', '#2a2140', '#150f22'), 'hairDark': '#0b0714',
        'scarf': ('#ffb3ee', '#ff5fd2', '#b02a8e'),
        'star': '#ffffff', 'starDim': '#b9c2ff', 'eye': '#ff5fd2', 'eyeHi': '#ffffff',
    }

    def back(c, s, p):
        n = s['neck']
        fl = p.get('flutter', 0)
        # cachecol rosa comprido flutuando (sem gravidade, sobe um pouco)
        a = (n[0] - 1.8, n[1] + 1.0)
        b = (n[0] - 7.0, n[1] + 0.4 - fl * 0.6)
        e = (n[0] - 11.0, n[1] - 1.4 + fl * 0.8)
        c.part(capsule(a, b, 1.3) | capsule(b, e, 1.0), C['scarf'])

    def torso(c, s, p):
        ch, hp = s['chest'], s['hip']
        lean = p['lean']
        # estrelinhas no macacão espacial e um emblema de planeta no peito
        for t, off in ((0.25, -1.4), (0.6, 1.6), (0.85, -0.6)):
            q = (ch[0] + (hp[0] - ch[0]) * t, ch[1] + (hp[1] - ch[1]) * t)
            q = add(q, d(90 - lean), off)
            c.px(q[0], q[1], C['starDim'])
        e = add(ch, d(90 - lean), 1.8)
        e = (e[0], e[1] + 1.8)
        c.px(e[0], e[1], '#ffd166')
        c.px(e[0] - 1, e[1], '#ff5fd2')
        c.px(e[0] + 1, e[1], '#ff5fd2')
        # cachecol no pescoço
        n = s['neck']
        c.part(ellipse((n[0] + 0.4, n[1] + 0.9), 3.6, 1.7), C['scarf'], light_rim=False)

    def waist(c, s, p):
        hp = s['hip']
        lean = p['lean']
        l = add(hp, d(-90 - lean), 3.4)
        r = add(hp, d(90 - lean), 3.4)
        up = d(180 - lean)
        c.flat(poly([add(l, up, 1.4), add(r, up, 1.4), add(r, up, 0.1), add(l, up, 0.1)]), '#1a1f40')
        bx = add(hp, d(90 - lean), 0.8)
        c.px(bx[0], bx[1] - 0.4, '#ff5fd2')
        c.px(bx[0] + 1, bx[1] - 0.4, '#ffb3ee')

    def head(c, s, p):
        h = s['head']
        # cabelo com twists curtos para cima, uma mecha rosa
        hair = ellipse((h[0] - 0.4, h[1] - 1.6), 5.0, 4.4)
        for (x0, y0, x1, y1) in ((-4.2, -2.0, -6.4, -6.6), (-2.0, -3.6, -2.8, -8.2), (0.6, -4.0, 1.0, -8.6), (3.0, -3.2, 4.4, -7.2)):
            hair |= capsule((h[0] + x0, h[1] + y0), (h[0] + x1, h[1] + y1), 1.25)
        c.part(hair, C['hair'], band=True)
        c.flat(capsule((h[0] + 1.0, h[1] - 4.2), (h[0] + 1.2, h[1] - 7.8), 0.6), '#ff5fd2')
        c.part(ellipse((h[0] + 1.3, h[1] + 1.4), 3.7, 3.9), C['skin'], light_rim=False)
        c.part(poly([(h[0] - 2.4, h[1] - 1.6), (h[0] - 0.2, h[1] - 1.8), (h[0] - 0.6, h[1] + 2.0), (h[0] - 2.2, h[1] + 1.6)]), C['hair'], light_rim=False)
        ex, ey = h[0] + 2.9, h[1] + 1.2
        c.px(ex, ey, C['eye'])
        c.px(ex, ey + 1, '#b02a8e')
        c.px(ex + 1, ey, C['eyeHi'])
        c.px(h[0] + 3.6, h[1] + 3.6, '#4a2a18')

    return {
        'colors': C,
        'len': {'torso': 7.6, 'head': 5.2, 'upper': 4.6, 'fore': 4.4, 'thigh': 5.6, 'shin': 5.8, 'foot': 2.6},
        'thick': {'thigh': 1.75, 'shin': 1.45, 'upper': 1.45, 'fore': 1.3},
        'chestw': 3.8, 'hipw': 3.0, 'sleeve': 'long',
        'back': back, 'torso': torso, 'waist': waist, 'head': head,
    }


# ================================================================ poses comuns
def common_poses(D, fxw, aura):
    """Quadros 0–34 na mesma ordem da Gélida/Trovão (parada ... chute)."""
    G = lambda **k: grounded(pose(**k), D)
    A = {}
    A['idle'] = [G(lean=3, armF=(14, 44), armB=(-10, 40), legF=(10, -4), legB=(-10, 2)),
                 G(lean=5, armF=(16, 48), armB=(-8, 44), legF=(10, -5), legB=(-10, 2), head=(0.5, 0.6), flutter=0.8)]
    A['stance'] = [G(lean=9, armF=(56, 88), armB=(38, 102), legF=(26, -11), legB=(-24, 6)),
                   G(lean=10, armF=(54, 92), armB=(36, 106), legF=(26, -12), legB=(-24, 6), head=(0.3, 0.6), flutter=1)]
    A['walk'] = walk_cycle(D)
    A['jump'] = [pose(hip=(19, 21), lean=6, legF=(72, -122), legB=(26, -96), armF=(66, 50), armB=(-40, 60), flutter=-1.5)]
    A['fall'] = [pose(hip=(19, 22), lean=2, legF=(22, -26), legB=(-12, -12), armF=(100, 20), armB=(-70, 30), flutter=1.5)]
    A['block'] = [G(lean=-6, armF=(120, 80), armB=(102, 94), legF=(20, -12), legB=(-24, 8), head=(-0.4, 0.6))]
    A['crouch'] = [G(lean=18, armF=(62, 86), armB=(40, 104), legF=(78, -128), legB=(28, -112), head=(0.4, 0.5))]
    A['hurt'] = [G(lean=-16, tilt=-14, armF=(-30, 34), armB=(-50, 40), legF=(18, -10), legB=(-26, 4), head=(-0.6, 0.4))]
    A['hurtHeavy'] = [G(lean=-28, tilt=-22, armF=(-56, 20), armB=(-72, 20), legF=(28, -16), legB=(-20, 2), head=(-1, 0.6))]
    A['knockFly'] = [pose(hip=(21, 24), lean=-58, tilt=-16, armF=(-150, 30), armB=(-170, 20), legF=(64, -30), legB=(40, -20), flutter=2)]
    A['lie'] = [pose(hip=(20.5, 32.4), lean=-90, tilt=-4, armF=(-176, 6), armB=(-160, 16), legF=(90, -2), legB=(84, -6))]
    A['getup'] = [G(lean=34, armF=(20, 10), armB=(10, 20), legF=(80, -140), legB=(10, -120)), A['stance'][0]]
    A['dizzy'] = [G(lean=-6, tilt=-14, armF=(-10, 24), armB=(-20, 20), legF=(10, -6), legB=(-12, 4)),
                  G(lean=8, tilt=12, armF=(10, 34), armB=(-10, 20), legF=(14, -8), legB=(-8, 2))]
    A['win'] = [G(lean=0, armF=(168, 8), armB=(-20, 50), legF=(12, -4), legB=(-12, 2), handF='open', fx=[fxw('hf')]),
                G(lean=2, armF=(172, 4), armB=(-22, 52), legF=(12, -4), legB=(-12, 2), handF='open', flutter=1.2, fx=[fxw('hf')])]
    A['jab'] = [G(lean=9, armF=(42, 104), armB=(34, 108), legF=(26, -11), legB=(-24, 6)),
                G(lean=15, armF=(87, 5), armB=(24, 100), legF=(28, -11), legB=(-26, 6)),
                G(lean=11, armF=(64, 54), armB=(32, 106), legF=(26, -11), legB=(-24, 6))]
    A['cross'] = [G(lean=4, armF=(30, 100), armB=(48, 90), legF=(20, -8), legB=(-24, 6)),
                  G(lean=22, armF=(88, 2), armB=(10, 60), legF=(40, -14), legB=(-30, 8), handF='open', fx=[fxw('hf')]),
                  G(lean=16, armF=(72, 30), armB=(20, 70), legF=(36, -14), legB=(-28, 8))]
    A['kick'] = [G(lean=-4, armF=(70, 60), armB=(-40, 60), legF=(32, -64), legB=(-6, 2)),
                 G(lean=-18, armF=(40, 50), armB=(-72, 40), legF=(98, -4), legB=(-4, 0), fx=[fxw('ff')]),
                 G(lean=-14, armF=(50, 50), armB=(-62, 40), legF=(88, -10), legB=(-4, 0)),
                 G(lean=4, armF=(56, 76), armB=(30, 96), legF=(26, -10), legB=(-22, 6))]
    A['airKick'] = [pose(hip=(19, 20), lean=12, armF=(70, 60), armB=(-50, 50), legF=(72, -120), legB=(28, -100)),
                    pose(hip=(19, 20), lean=-6, armF=(40, 50), armB=(-70, 40), legF=(64, -6), legB=(20, -90), fx=[fxw('ff')])]
    A['grab'] = [G(lean=12, armF=(80, 20), armB=(70, 30), legF=(30, -12), legB=(-22, 6), handF='open'),
                 G(lean=6, armF=(60, 70), armB=(50, 80), legF=(26, -10), legB=(-22, 6))]
    return A


def ampulheta_poses(D):
    G = lambda **k: grounded(pose(**k), D)
    A = common_poses(D, lambda w: fx_sand(w, 3), None)
    # Bolha do Tempo: joga a ampulheta de areia por baixo
    A['bubbleCast'] = [G(lean=2, armF=(-30, 60), armB=(40, 100), legF=(24, -10), legB=(-24, 6), handF='open', fx=[fx_sand('hf', 4)]),
                       G(lean=14, armF=(78, 10), armB=(20, 80), legF=(34, -14), legB=(-28, 8), handF='open', fx=[fx_clock('hf', 2.6)]),
                       G(lean=10, armF=(66, 26), armB=(24, 84), legF=(30, -12), legB=(-26, 6), handF='open')]
    # Rebobinar: gira o braço ao contrário com o relógio aceso
    A['rewind'] = [G(lean=-4, armF=(150, -30), armB=(20, 60), legF=(20, -8), legB=(-22, 6), handF='open', flutter=-1, fx=[fx_clock('hf', 3.2)]),
                   G(lean=-2, armF=(60, -20), armB=(-20, 60), legF=(20, -8), legB=(-22, 6), handF='open', flutter=1,
                     fx=[fx_clock('hf', 3.6), fx_aura('#9ffff0', '#ffffff')])]
    # Parada do Tempo (super): palma para cima, braço erguido
    A['superPose'] = [G(lean=-4, armF=(160, 20), armB=(-150, -20), legF=(20, -8), legB=(-22, 6), handF='open', flutter=2,
                        fx=[fx_clock('hf', 3.6), fx_sand('hb', 4), fx_aura('#9ffff0', '#ffffff')]),
                      G(lean=-6, armF=(165, 16), armB=(-155, -16), legF=(20, -8), legB=(-22, 6), handF='open', flutter=-1,
                        fx=[fx_clock('hf', 3.2), fx_sand('hb', 3), fx_aura('#f2c14e', '#ffffff')])]
    A['snap'] = [G(lean=6, armF=(120, 30), armB=(-20, 50), legF=(22, -8), legB=(-22, 6), handF='open', fx=[fx_clock('hf', 2.8)])]
    A['domain'] = [G(lean=0, armF=(118, 108), armB=(104, 118), legF=(16, -6), legB=(-16, 4), flutter=1, fx=[fx_aura('#9ffff0', '#ffffff')])]
    A['sweep'] = [pose(hip=(16.5, 30.6), lean=30, armF=(66, 34), armB=(-6, 10), legF=(75, 0), legB=(-60, 138), flutter=1.5,
                       fx=[fx_sand('ff', 4)])]
    return A


def orbita_poses(D):
    G = lambda **k: grounded(pose(**k), D)
    A = common_poses(D, lambda w: fx_grav(w, 2.2), None)
    # flutuando (pulo com gravidade baixa): pernas juntas, braços abertos
    A['float'] = [pose(hip=(19, 22), lean=0, legF=(14, -20), legB=(4, -26), armF=(110, -20), armB=(-110, 20), flutter=-2),
                  pose(hip=(19, 21.4), lean=0, legF=(16, -22), legB=(6, -28), armF=(116, -24), armB=(-116, 24), flutter=2)]
    # Buraco Negro: palma para a frente com a esfera rosa
    A['holeCast'] = [G(lean=4, armF=(40, 110), armB=(30, 110), legF=(26, -12), legB=(-26, 6), fx=[fx_grav('hf', 1.6)]),
                     G(lean=14, armF=(90, 0), armB=(80, 10), legF=(34, -14), legB=(-30, 8), handF='open', fx=[fx_grav('hf', 3.0)]),
                     G(lean=10, armF=(76, 24), armB=(66, 30), legF=(32, -12), legB=(-28, 6), handF='open')]
    # Antigravidade: as duas palmas sobem
    A['liftCast'] = [G(lean=10, armF=(60, -40), armB=(50, -30), legF=(30, -30), legB=(-20, -10), handF='open', fx=[fx_grav('hf', 1.8)]),
                     G(lean=-6, armF=(150, -10), armB=(140, 0), legF=(20, -8), legB=(-22, 6), handF='open', flutter=-2,
                       fx=[fx_grav('hf', 2.6), fx_grav('hb', 2.0)])]
    # Supernova (super): a estrela nasce entre as mãos, em cima da cabeça
    A['superPose'] = [G(lean=-4, armF=(168, -24), armB=(-168, 24), legF=(22, -8), legB=(-22, 6), handF='open', flutter=2,
                        fx=[fx_star('hf', 3), fx_aura('#ff5fd2', '#ffffff')]),
                      G(lean=-6, armF=(172, -28), armB=(-172, 28), legF=(22, -8), legB=(-22, 6), handF='open', flutter=-1,
                        fx=[fx_star('hf', 4), fx_aura('#ffb3ee', '#ffffff')])]
    A['hurl'] = [G(lean=18, armF=(92, -4), armB=(84, 6), legF=(36, -14), legB=(-30, 8), handF='open', fx=[fx_star('hf', 2)])]
    A['domain'] = [G(lean=0, armF=(118, 108), armB=(104, 118), legF=(18, -6), legB=(-18, 4), flutter=1, fx=[fx_aura('#ff5fd2', '#ffffff')])]
    A['sweep'] = [pose(hip=(16.5, 30.6), lean=30, armF=(66, 34), armB=(-6, 10), legF=(75, 0), legB=(-60, 138), flutter=1.5,
                       fx=[fx_grav('ff', 1.8)])]
    return A


def build(design, poses_fn):
    D = design()
    A = poses_fn(D)
    frames, index = [], {}
    for name, plist in A.items():
        index[name] = []
        for p in plist:
            img = render(p, D)
            for i, f in enumerate(frames):
                if np.array_equal(f, img):
                    index[name].append(i)
                    break
            else:
                index[name].append(len(frames))
                frames.append(img)
    return np.concatenate(frames, axis=1), index, frames


if __name__ == '__main__':
    review = len(sys.argv) > 1 and sys.argv[1] == 'review'
    out = {}
    for key, design, fn in (('ampulheta', ampulheta_design, ampulheta_poses), ('orbita', orbita_design, orbita_poses)):
        sheet, index, frames = build(design, fn)
        for i in range(0, len(frames), 16):
            preview(frames[i:i + 16], '%s_frames_%d.png' % (key, i // 16), scale=5)
        if not review:
            Image.fromarray(sheet).save(OUT + key + '.png')
        out[key] = index
        print(key, len(frames), 'quadros')
    print(json.dumps(out))
