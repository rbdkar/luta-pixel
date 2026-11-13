"""Marionete (fios de teatro) e Pavio (bombas): desenhados do zero com o rig, no mesmo
tamanho da Ampulheta e do Órbita (quadros de 38×36, pés na linha de baixo).

  python3 make_newfighters2.py          gera marionete.png e pavio.png e imprime os índices
  python3 make_newfighters2.py review   só as prévias
"""
import json
import math
import sys

import numpy as np
from PIL import Image

from rig import W, H, render, pose, capsule, ellipse, poly, add, d
from make_fighters import grounded, preview, OUT
from fighter_poses import fx_aura
from make_newfighters import common_poses, build


# ------------------------------------------------------------------ efeitos no quadro
def fx_strings(where, up=True, n=3, length=7, color='#fff0f4'):
    """Fios de marionete saindo dos dedos (para cima ou para a frente)."""
    def f(c, s):
        x, y = s[where]
        for i in range(n):
            ox = (i - (n - 1) / 2) * 1.4
            for k in range(length):
                if up:
                    px, py = x + ox + k * 0.12 * (i - 1), y - 1 - k
                else:
                    px, py = x + 1 + k, y + ox * 0.6 + k * 0.08 * (i - 1)
                c.px(px, py, color if k % 3 else '#ffb3c4', occupy=False)
    return ('front', f)


def fx_sparkle(where, color='#ffb3c4'):
    """Brilho em cruz na ponta dos dedos."""
    def f(c, s):
        x, y = s[where]
        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
            c.px(x + dx, y + dy - 2, '#ffffff' if (dx, dy) == (0, 0) else color, occupy=False)
    return ('front', f)


def fx_bomb(where, r=2.2, lit=True, dy=-0.5):
    """Bomba redonda preta na mão, com pavio e faísca."""
    def f(c, s):
        x, y = s[where]
        y += dy
        m = ellipse((x, y), r, r)
        c.part(m, ('#5a5560', '#2a2630', '#141218'), light_rim=True)
        c.px(x - 0.8, y - 0.8, '#9a94a4', occupy=False)  # brilho
        # bocal e pavio
        c.px(x + 0.6, y - r - 0.4, '#8a8290')
        c.px(x + 1.4, y - r - 1.2, '#c8a070', occupy=False)
        if lit:
            c.px(x + 2.2, y - r - 2.0, '#fff1b8', occupy=False)
            c.px(x + 3.0, y - r - 2.4, '#ffd166', occupy=False)
            c.px(x + 2.2, y - r - 3.0, '#ff9a3c', occupy=False)
    return ('front', f)


def fx_spark(where):
    """Faísca do pavio (sem a bomba): para o isqueiro da super."""
    def f(c, s):
        x, y = s[where]
        for dx, dy, col in ((0, -2, '#ffffff'), (1, -3, '#fff1b8'), (-1, -3, '#ffd166'), (2, -1, '#ff9a3c'), (-2, -1, '#ff9a3c'), (0, -4, '#ffd166')):
            c.px(x + dx, y + dy, col, occupy=False)
    return ('front', f)


# ================================================================ MARIONETE
def marionete_design():
    C = {
        'outline': '#140a12', 'inner': '#3c1828',
        'skin': ('#fff0e8', '#efd2c4', '#c39a8c'), 'skinB': ('#dcbcae', '#c9a596', '#9e7a6e'),
        'hand': ('#ffffff', '#ece6f0', '#aca4b8'),
        'torso': ('#ff6a80', '#de3550', '#8e1a32'),
        'sleeve': ('#ff6a80', '#de3550', '#8e1a32'), 'sleeveB': ('#b82a44', '#9a2038', '#681428'),
        'legs': ('#4a3a52', '#2a1f30', '#160f1a'), 'legsB': ('#3a2c42', '#221828', '#120a16'),
        'boot': ('#ff6a80', '#de3550', '#8e1a32'), 'bootB': ('#b82a44', '#9a2038', '#681428'),
        'hair': ('#3e2e46', '#211628', '#0e0812'), 'hairDark': '#06030a',
        'black': ('#4a3a52', '#2a1f30', '#160f1a'),
        'ruff': ('#ffffff', '#ece6f0', '#b4aac2'),
        'eye': '#1e1424', 'eyeHi': '#ffffff', 'tear': '#de3550',
    }

    def back(c, s, p):
        n = s['neck']
        fl = p.get('flutter', 0)
        # capinha preta curta, forro carmim, voando atrás
        a = (n[0] - 1.6, n[1] + 0.8)
        b = (n[0] - 6.0, n[1] + 4.0 + fl * 0.4)
        e = (n[0] - 8.6, n[1] + 9.0 - fl * 0.6)
        cape = poly([a, (n[0] + 1.0, n[1] + 1.4), (b[0] + 1.6, b[1] + 3.0), (e[0] + 2.2, e[1] + 1.0), e, b])
        c.part(cape, C['black'])
        c.flat(capsule((b[0] + 0.6, b[1] + 0.8), (e[0] + 1.4, e[1] - 0.2), 0.5), '#9a2038')

    def torso(c, s, p):
        ch, hp = s['chest'], s['hip']
        lean = p['lean']
        # losangos pretos de arlequim no corpete carmim
        for t, off in ((0.22, -1.6), (0.22, 1.8), (0.55, 0.1), (0.85, -1.6), (0.85, 1.8)):
            q = (ch[0] + (hp[0] - ch[0]) * t, ch[1] + (hp[1] - ch[1]) * t)
            q = add(q, d(90 - lean), off)
            for dx, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
                c.px(q[0] + dx, q[1] + dy, '#2a1f30')
        # botões dourados no meio
        for t in (0.38, 0.7):
            q = (ch[0] + (hp[0] - ch[0]) * t, ch[1] + (hp[1] - ch[1]) * t)
            q = add(q, d(90 - lean), 0.1)
            c.px(q[0], q[1], '#ffd166')
        # gola de babado branca (de pierrô) no pescoço
        n = s['neck']
        ruff = ellipse((n[0] + 0.3, n[1] + 0.9), 4.0, 1.9)
        c.part(ruff, C['ruff'], light_rim=False)
        for k in (-3, -1, 1, 3):
            c.px(n[0] + 0.3 + k, n[1] + 2.4, '#b4aac2')

    def waist(c, s, p):
        hp = s['hip']
        lean = p['lean']
        fl = p.get('flutter', 0)
        l = add(hp, d(-90 - lean), 3.6)
        r = add(hp, d(90 - lean), 3.6)
        up = d(180 - lean)
        # saiote pontudo de arlequim: pontas carmim e pretas alternadas
        top_l, top_r = add(l, up, 1.2), add(r, up, 1.2)
        pts = [top_l, top_r]
        nseg = 4
        for i in range(nseg, -1, -1):
            t = i / nseg
            base = (l[0] + (r[0] - l[0]) * t, l[1] + (r[1] - l[1]) * t)
            drop = 3.4 if i % 2 == 0 else 1.6
            pts.append((base[0] + (t - 0.5) * 1.6 - fl * 0.2, base[1] + drop))
        c.part(poly(pts), C['torso'], inner=C['inner'])
        for i in range(0, nseg + 1, 2):
            t = i / nseg
            base = (l[0] + (r[0] - l[0]) * t, l[1] + (r[1] - l[1]) * t)
            c.px(base[0] + (t - 0.5) * 1.6, base[1] + 2.4, '#2a1f30')
        c.flat(capsule(add(l, up, 1.2), add(r, up, 1.2), 0.55), '#2a1f30')

    def head(c, s, p):
        h = s['head']
        # cabelo preto em chanel com franja reta
        c.part(ellipse((h[0] - 0.6, h[1] + 0.2), 5.0, 5.2), C['hair'], band=True)
        c.part(ellipse((h[0] + 1.4, h[1] + 1.4), 3.6, 3.8), C['skin'], light_rim=False)
        bang = poly([(h[0] - 3.4, h[1] - 3.4), (h[0] + 4.6, h[1] - 3.4), (h[0] + 4.8, h[1] - 0.6),
                     (h[0] + 1.0, h[1] - 0.8), (h[0] - 1.6, h[1] + 0.6)])
        c.part(bang, C['hair'], inner=C['hairDark'])
        # mecha lateral até o queixo
        c.part(poly([(h[0] - 1.8, h[1] - 0.4), (h[0] + 0.4, h[1] + 0.6), (h[0] + 0.2, h[1] + 4.6), (h[0] - 1.6, h[1] + 4.2)]),
               C['hair'], light_rim=False)
        # cartolinha preta inclinada com faixa carmim
        hx, hy = h[0] + 1.0, h[1] - 4.4
        brim = capsule((hx - 2.8, hy + 0.9), (hx + 3.0, hy - 0.1), 0.65)
        crown = poly([(hx - 1.6, hy + 0.4), (hx + 2.0, hy - 0.2), (hx + 2.4, hy - 3.6), (hx - 0.9, hy - 3.2)])
        c.part(crown | brim, C['black'])
        c.flat(capsule((hx - 1.4, hy - 0.4), (hx + 2.0, hy - 1.0), 0.5), '#de3550')
        c.px(hx + 1.8, hy - 2.8, '#6a5a72')
        # olho carmim, lágrima de arlequim e boca vermelha
        ex, ey = h[0] + 2.8, h[1] + 1.2
        c.px(ex, ey, C['eye'])
        c.px(ex, ey + 1, C['eye'])
        c.px(ex + 1, ey, C['eyeHi'])
        c.px(ex + 0.2, ey + 2.6, C['tear'])         # losango de arlequim embaixo do olho
        c.px(h[0] + 3.8, h[1] + 3.9, '#de3550')     # boca
        c.px(h[0] + 0.9, h[1] + 2.7, '#ffc4cc')     # bochecha

    return {
        'colors': C,
        'len': {'torso': 7.4, 'head': 5.3, 'upper': 4.6, 'fore': 4.4, 'thigh': 5.8, 'shin': 6.0, 'foot': 2.6},
        'thick': {'thigh': 1.55, 'shin': 1.3, 'upper': 1.25, 'fore': 1.15},
        'chestw': 3.3, 'hipw': 2.9, 'sleeve': 'long',
        'back': back, 'torso': torso, 'waist': waist, 'head': head,
    }


def marionete_poses(D):
    G = lambda **k: grounded(pose(**k), D)
    A = common_poses(D, lambda w: fx_sparkle(w), None)
    # parada de marionetista: mãos no alto, dedos para baixo, segurando fios invisíveis
    A['idle'] = [G(lean=2, armF=(60, 70), armB=(40, 92), legF=(10, -4), legB=(-10, 2), handF='open', handB='open',
                   fx=[fx_strings('hf', True, 2, 5)]),
                 G(lean=3, armF=(64, 66), armB=(44, 88), legF=(10, -5), legB=(-10, 2), handF='open', handB='open', head=(0.4, 0.5),
                   flutter=0.8, fx=[fx_strings('hf', True, 2, 6)])]
    A['stance'] = [G(lean=8, armF=(70, 74), armB=(50, 96), legF=(26, -11), legB=(-24, 6), handF='open', handB='open',
                     fx=[fx_strings('hf', True, 2, 5)]),
                   G(lean=9, armF=(72, 70), armB=(52, 92), legF=(26, -12), legB=(-24, 6), handF='open', handB='open', head=(0.3, 0.6),
                     flutter=1, fx=[fx_strings('hf', True, 2, 6)])]
    A['getup'] = [A['getup'][0], A['stance'][0]]
    # vitória: reverência de teatro
    A['win'] = [G(lean=28, tilt=10, armF=(40, 30), armB=(-120, 20), legF=(16, -6), legB=(-20, 4), handF='open', handB='open',
                  flutter=1),
                G(lean=-2, armF=(132, 4), armB=(-134, -6), legF=(12, -4), legB=(-12, 2), handF='open', handB='open', flutter=1.2,
                  fx=[fx_sparkle('hf'), fx_sparkle('hb')])]
    # Fio: estala a mão para a frente e o fio sai dos dedos
    A['threadCast'] = [G(lean=2, armF=(150, -60), armB=(30, 90), legF=(22, -9), legB=(-24, 6), handF='open', fx=[fx_sparkle('hf')]),
                       G(lean=16, armF=(88, 0), armB=(14, 86), legF=(36, -14), legB=(-30, 8), handF='open',
                         fx=[fx_strings('hf', False, 3, 9)]),
                       G(lean=12, armF=(78, 16), armB=(20, 90), legF=(32, -12), legB=(-28, 6), handF='open')]
    # Puxão: braço esticado agarra o fio e puxa com força para trás
    A['yank'] = [G(lean=14, armF=(86, 2), armB=(20, 90), legF=(34, -13), legB=(-28, 6), fx=[fx_strings('hf', False, 2, 8)]),
                 G(lean=-18, tilt=-6, armF=(40, 120), armB=(-40, 60), legF=(30, -8), legB=(-36, 10), flutter=2,
                   fx=[fx_strings('hf', False, 2, 6)])]
    # Fios Trocados: cruza as mãos na frente e abre de uma vez
    A['tangle'] = [G(lean=10, armF=(70, 80), armB=(90, 60), legF=(26, -10), legB=(-24, 6), handF='open', handB='open',
                     fx=[fx_sparkle('hf'), fx_sparkle('hb')]),
                   G(lean=4, armF=(130, -20), armB=(40, -10), legF=(30, -12), legB=(-26, 6), handF='open', handB='open', flutter=-1.5,
                     fx=[fx_strings('hf', False, 3, 7), fx_strings('hb', True, 3, 6)])]
    # Espetáculo (super): braços no alto conduzindo os fios
    A['superPose'] = [G(lean=-4, armF=(128, 14), armB=(-136, -10), legF=(20, -8), legB=(-22, 6), handF='open', handB='open', flutter=2,
                        fx=[fx_strings('hf', True, 2, 6), fx_strings('hb', True, 2, 6), fx_aura('#de3550', '#ffb3c4')]),
                      G(lean=-6, armF=(134, 6), armB=(-128, -18), legF=(20, -8), legB=(-22, 6), handF='open', handB='open', flutter=-1,
                        fx=[fx_strings('hf', True, 2, 5), fx_strings('hb', True, 2, 7), fx_aura('#ff6a80', '#ffffff')])]
    A['conduct'] = [G(lean=-2, armF=(118, 26), armB=(-140, -4), legF=(20, -8), legB=(-22, 6), handF='open', handB='open', flutter=1,
                      fx=[fx_strings('hf', True, 3, 10), fx_strings('hb', True, 3, 8)]),
                    G(lean=-2, armF=(138, -4), armB=(-118, -26), legF=(20, -8), legB=(-22, 6), handF='open', handB='open', flutter=-1,
                      fx=[fx_strings('hf', True, 3, 8), fx_strings('hb', True, 3, 10)])]
    A['domain'] = [G(lean=0, armF=(118, 108), armB=(104, 118), legF=(16, -6), legB=(-16, 4), flutter=1, handF='open', handB='open',
                     fx=[fx_aura('#ff6a80', '#ffffff')])]
    A['sweep'] = [pose(hip=(16.5, 30.6), lean=30, armF=(66, 34), armB=(-6, 10), legF=(75, 0), legB=(-60, 138), flutter=1.5,
                       handF='open', fx=[fx_sparkle('ff')])]
    return A


# ================================================================ PAVIO
def pavio_design():
    C = {
        'outline': '#140a04', 'inner': '#3e2412',
        'skin': ('#c88e5c', '#9e6638', '#6a4020'), 'skinB': ('#8e5c34', '#7e5030', '#56361c'),
        'hand': ('#f6d8a4', '#d8aa66', '#966a32'),
        'torso': ('#ffb35a', '#ff8a2a', '#b45a12'),
        'sleeve': ('#5a6c96', '#38476e', '#212b46'), 'sleeveB': ('#46557a', '#2e3a5a', '#1a2236'),
        'legs': ('#566894', '#36446a', '#1e2740'), 'legsB': ('#46557a', '#2e3a5a', '#1a2236'),
        'boot': ('#5a5450', '#36322e', '#1e1c1a'), 'bootB': ('#46423e', '#2c2826', '#181614'),
        'helmet': ('#ffe873', '#f2c230', '#a87e16'),
        'hair': ('#3a2a1e', '#22180e', '#100a06'),
        'bomb': ('#5a5560', '#2a2630', '#141218'),
        'eye': '#1a0e06', 'eyeHi': '#ffffff',
    }

    def back(c, s, p):
        hp = s['hip']
        lean = p['lean']
        fl = p.get('flutter', 0)
        # banana de dinamite saindo da bolsa de trás + rolo de pavio
        b = add(hp, d(-90 - lean), 3.4)
        for k, col in ((0, '#d8322a'), (1.6, '#b82a22')):
            top = (b[0] - 0.6 + k * 0.4, b[1] - 3.4 - k * 0.3)
            c.part(capsule(top, (b[0] - 0.2 + k * 0.4, b[1] + 0.6), 0.75), ('#ff5a4a', col, '#7a1610'))
            c.px(top[0], top[1] - 1.0, '#c8a070', occupy=False)
        c.px(b[0] - 0.6, b[1] - 5.6 + fl * 0.3, '#ffd166', occupy=False)

    def torso(c, s, p):
        ch, hp = s['chest'], s['hip']
        lean = p['lean']
        # faixas refletivas do colete
        for t in (0.42, 0.72):
            q = (ch[0] + (hp[0] - ch[0]) * t, ch[1] + (hp[1] - ch[1]) * t)
            a0 = add(q, d(-90 - lean), 3.4)
            a1 = add(q, d(90 - lean), 3.6)
            c.flat(capsule(a0, a1, 0.5), '#fff6c8')
        # gola da camisa azul
        n = s['neck']
        c.flat(capsule((n[0] - 1.6, n[1] + 1.2), (n[0] + 1.8, n[1] + 1.2), 0.7), '#38476e')
        # cartucheira na diagonal com três bombinhas
        a = add(ch, d(-90 - lean), 2.6)
        b = add(hp, d(90 - lean), 2.4)
        c.flat(capsule(a, b, 0.7), '#5a3a1e')
        for t in (0.25, 0.55, 0.85):
            q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            c.part(ellipse(q, 1.25, 1.25), C['bomb'], light_rim=False)
            c.px(q[0] + 0.6, q[1] - 1.6, '#c8a070', occupy=False)
        # bolso com zíper no peito
        pk = add(ch, d(90 - lean), 1.6)
        c.px(pk[0], pk[1] + 1.4, '#b45a12')
        c.px(pk[0] + 1, pk[1] + 1.4, '#b45a12')

    def waist(c, s, p):
        hp = s['hip']
        lean = p['lean']
        l = add(hp, d(-90 - lean), 3.5)
        r = add(hp, d(90 - lean), 3.5)
        up = d(180 - lean)
        # cinto de ferramentas com bolsinhas e fivela
        belt = poly([add(l, up, 1.5), add(r, up, 1.5), add(r, up, -0.2), add(l, up, -0.2)])
        c.part(belt, ('#8a6a44', '#6a4c2c', '#3e2a16'), light_rim=False)
        bx = add(hp, d(90 - lean), 0.9)
        c.px(bx[0], bx[1] - 0.6, '#ffd166')
        c.px(bx[0] + 0.9, bx[1] - 0.6, '#c89a40')
        pouch = add(hp, d(-90 - lean), 1.4)
        c.part(ellipse((pouch[0], pouch[1] + 1.2), 1.3, 1.5), ('#9a7a4c', '#7a5a34', '#4a321a'), light_rim=False)

    def head(c, s, p):
        h = s['head']
        # cabelo curto aparecendo atrás, rosto, bigode farto e fuligem
        c.part(ellipse((h[0] - 1.6, h[1] + 0.6), 3.6, 4.0), C['hair'], band=True)
        c.part(ellipse((h[0] + 1.2, h[1] + 1.4), 3.8, 3.9), C['skin'], light_rim=False)
        # capacete de mineiro amarelo com lanterna
        dome = ellipse((h[0] + 0.2, h[1] - 1.6), 5.0, 3.6) & (np.indices((H, W))[0] + 0.5 <= h[1] - 0.4)
        brim = capsule((h[0] - 4.8, h[1] - 0.6), (h[0] + 5.6, h[1] - 0.8), 0.75)
        c.part(dome | brim, C['helmet'], band=True)
        c.flat(capsule((h[0] - 1.0, h[1] - 4.6), (h[0] + 0.6, h[1] - 4.8), 0.5), '#fff6b8')
        lx, ly = h[0] + 4.0, h[1] - 2.6
        c.part(ellipse((lx, ly), 1.4, 1.4), ('#ffffff', '#cfd4dc', '#7a8090'), light_rim=False)
        c.px(lx + 0.4, ly, '#fff6b8')
        c.px(lx + 0.4, ly - 0.6, '#ffffff')
        # óculos de proteção presos no capacete
        c.flat(capsule((h[0] - 3.6, h[1] - 2.2), (h[0] + 2.0, h[1] - 2.4), 0.5), '#3a2a1a')
        for gx in (h[0] - 0.8, h[0] + 1.4):
            c.px(gx, h[1] - 2.4, '#7fd8ff')
            c.px(gx + 0.8, h[1] - 2.4, '#cff4ff')
        # olho, sobrancelha grossa, bigode e fuligem
        ex, ey = h[0] + 2.9, h[1] + 1.4
        c.px(ex, ey, C['eye'])
        c.px(ex + 1, ey, C['eyeHi'])
        c.px(ex - 0.4, ey - 1.2, '#22180e')
        c.px(ex + 0.6, ey - 1.2, '#22180e')
        must = poly([(h[0] + 1.6, h[1] + 3.0), (h[0] + 5.0, h[1] + 2.6), (h[0] + 5.2, h[1] + 3.8), (h[0] + 3.4, h[1] + 3.6),
                     (h[0] + 2.0, h[1] + 4.2)])
        c.part(must, ('#4a3626', '#2a1c10', '#120a04'), light_rim=False)
        c.px(h[0] + 0.4, h[1] + 2.4, '#5e4630')  # fuligem na bochecha
        c.px(h[0] + 1.2, h[1] + 2.9, '#6e5238')

    return {
        'colors': C,
        'len': {'torso': 7.2, 'head': 5.1, 'upper': 4.5, 'fore': 4.3, 'thigh': 5.6, 'shin': 5.7, 'foot': 2.8},
        'thick': {'thigh': 1.95, 'shin': 1.65, 'upper': 1.6, 'fore': 1.5},
        'chestw': 4.1, 'hipw': 3.4, 'sleeve': 'short',
        'back': back, 'torso': torso, 'waist': waist, 'head': head,
    }


def pavio_poses(D):
    G = lambda **k: grounded(pose(**k), D)
    A = common_poses(D, lambda w: fx_spark(w), None)
    # parada: joga uma bomba para cima e pega (a mão de trás no cinto)
    A['idle'] = [G(lean=4, armF=(40, 80), armB=(-12, 40), legF=(12, -4), legB=(-12, 2), handF='open', fx=[fx_bomb('hf', 2.0, True, -2.4)]),
                 G(lean=5, armF=(46, 86), armB=(-10, 44), legF=(12, -5), legB=(-12, 2), handF='open', head=(0.4, 0.6), flutter=0.8,
                   fx=[fx_bomb('hf', 2.0, True, -4.4)])]
    A['win'] = [G(lean=-2, armF=(166, 10), armB=(-20, 50), legF=(14, -4), legB=(-14, 2), handF='open', fx=[fx_bomb('hf', 2.6, True, -2.8)]),
                G(lean=0, armF=(170, 6), armB=(-24, 52), legF=(14, -4), legB=(-14, 2), handF='open', flutter=1.2,
                  fx=[fx_bomb('hf', 2.6, True, -3.4), fx_spark('hf')])]
    # Bomba: arremesso por cima do ombro (em arco)
    A['bombThrow'] = [G(lean=-12, armF=(-70, -70), armB=(60, 60), legF=(24, -10), legB=(-26, 6), handF='open',
                        fx=[fx_bomb('hf', 2.2, True, 0)]),
                      G(lean=18, armF=(120, -30), armB=(-30, 60), legF=(38, -14), legB=(-30, 8), handF='open'),
                      G(lean=12, armF=(80, 20), armB=(-20, 60), legF=(32, -12), legB=(-28, 6), handF='open')]
    # Bomba-relógio: gruda a bomba com um tapa
    A['plant'] = [G(lean=6, armF=(30, 110), armB=(20, 60), legF=(26, -10), legB=(-24, 6), fx=[fx_bomb('hf', 2.0, True, 0)]),
                  G(lean=20, armF=(84, 6), armB=(10, 60), legF=(40, -14), legB=(-30, 8), handF='open')]
    # Barril de Pólvora (super): acende o pavio do barril e chuta
    A['superPose'] = [G(lean=4, armF=(60, 90), armB=(30, 100), legF=(20, -8), legB=(-22, 6), handF='open', flutter=1.5,
                        fx=[fx_spark('hf'), fx_aura('#ff9a3c', '#ffffff')]),
                      G(lean=2, armF=(64, 86), armB=(34, 96), legF=(20, -8), legB=(-22, 6), handF='open', flutter=-1,
                        fx=[fx_spark('hf'), fx_aura('#ffd166', '#ffffff')])]
    A['barrelKick'] = [G(lean=-20, armF=(30, 50), armB=(-80, 40), legF=(96, -2), legB=(-4, 0)),
                       G(lean=-8, armF=(50, 60), armB=(-60, 40), legF=(60, -30), legB=(-6, 2))]
    A['domain'] = [G(lean=0, armF=(118, 108), armB=(104, 118), legF=(18, -6), legB=(-18, 4), flutter=1, fx=[fx_aura('#ff9a3c', '#ffffff')])]
    A['sweep'] = [pose(hip=(16.5, 30.6), lean=30, armF=(66, 34), armB=(-6, 10), legF=(75, 0), legB=(-60, 138), flutter=1.5,
                       fx=[fx_spark('ff')])]
    return A


if __name__ == '__main__':
    review = len(sys.argv) > 1 and sys.argv[1] == 'review'
    out = {}
    for key, design, fn in (('marionete', marionete_design, marionete_poses), ('pavio', pavio_design, pavio_poses)):
        sheet, index, frames = build(design, fn)
        for i in range(0, len(frames), 16):
            preview(frames[i:i + 16], '%s_frames_%d.png' % (key, i // 16), scale=5)
        if not review:
            Image.fromarray(sheet).save(OUT + key + '.png')
        out[key] = index
        print(key, len(frames), 'quadros')
    print(json.dumps(out))
