import os
"""Desenha os lutadores novos (Gélida e Trovão) com o rig e monta os sprite sheets.

  python3 make_fighters.py            gera assets/sprites/gelida.png e trovao.png
  python3 make_fighters.py preview    só gera prévias ampliadas em /home/claude/work/review
"""
import math
import sys
import numpy as np
from PIL import Image
from rig import (W, H, render, pose, skeleton, capsule, ellipse, poly, add, d, hexc, dilate)

OUT = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/'
REVIEW = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'
FOOT_Y = 34.6


def grounded(p, D):
    """Ajusta o quadril para o pé mais baixo encostar no chão (y = 35)."""
    s = skeleton(p, D)
    low = max(s['ff'][1], s['fb'][1])
    p = dict(p)
    p['hip'] = (p['hip'][0], p['hip'][1] + (FOOT_Y - low))
    return p


# ================================================================ GÉLIDA
def gelida_design():
    C = {
        'outline': '#0c1326', 'inner': '#26365e',
        'skin': ('#ffe6d2', '#f4c7a7', '#c98f74'), 'skinB': ('#e8b896', '#d9a585', '#b07a62'),
        'hand': ('#ffe6d2', '#f4c7a7', '#c98f74'),
        'torso': ('#ffffff', '#dbe7f6', '#98aed0'),
        'sleeve': ('#ffffff', '#dbe7f6', '#98aed0'), 'sleeveB': ('#c9d7ec', '#a8bbd9', '#7c91b6'),
        'legs': ('#4a62a8', '#33488a', '#22325f'), 'legsB': ('#33488a', '#27386c', '#1a2648'),
        'boot': ('#f2f8ff', '#bcd0ea', '#7f98bc'), 'bootB': ('#bcd0ea', '#98aed0', '#6b82a8'),
        'hair': ('#ffffff', '#d4ebff', '#8db6e2'), 'hairDark': '#6a93c8',
        'scarf': ('#7cc4ff', '#3f88e6', '#2457ad'),
        'eye': '#1c3c80', 'eyeHi': '#a8f2ff', 'trim': '#3f88e6', 'belt': '#2457ad',
    }

    def back(c, s, p):
        h = s['head']
        fl = p.get('flutter', 0)
        # rabo de cavalo
        base = (h[0] - 3.6, h[1] - 2.2)
        mid = (h[0] - 7.4, h[1] + 0.2 + fl * 0.6)
        tip = (h[0] - 9.6 - fl * 0.4, h[1] + 4.6 + fl)
        c.part(capsule(base, mid, 1.9) | capsule(mid, tip, 1.3), C['hair'])
        # ponta do cachecol voando
        n = s['neck']
        a = (n[0] - 1.8, n[1] + 1.0)
        b = (n[0] - 6.5, n[1] + 2.4 + fl * 0.5)
        e = (n[0] - 9.5, n[1] + 4.6 - fl * 0.6)
        c.part(capsule(a, b, 1.2) | capsule(b, e, 0.9), C['scarf'])

    def torso(c, s, p):
        ch, hp = s['chest'], s['hip']
        # gola cruzada do quimono (faixa azul na diagonal)
        a = add(ch, d(90 - p['lean']), 1.6)
        b = add(hp, d(-90 - p['lean']), 0.6)
        c.flat(capsule(a, (b[0] + 1.5, b[1] - 2), 0.55), C['trim'])
        # cachecol no pescoço
        n = s['neck']
        c.part(ellipse((n[0] + 0.4, n[1] + 0.9), 3.6, 1.7), C['scarf'], light_rim=False)

    def waist(c, s, p):
        hp = s['hip']
        # faixa (obi) e abas do casaco sobre as coxas
        l = add(hp, d(-90 - p['lean']), 3.6)
        r = add(hp, d(90 - p['lean']), 3.6)
        up = d(180 - p['lean'])
        c.flat(poly([add(l, up, 1.6), add(r, up, 1.6), add(r, up, 0.2), add(l, up, 0.2)]), C['belt'])
        flap = poly([add(l, up, 0.2), add(r, up, 0.2), (r[0] + 0.6, r[1] + 3.2), (l[0] - 0.8, l[1] + 3.6)])
        c.part(flap, C['torso'], inner=C['inner'])

    def head(c, s, p):
        h = s['head']
        # massa de cabelo atrás, rosto, franja por cima
        c.part(ellipse((h[0] - 0.7, h[1] - 0.6), 5.4, 5.6), C['hair'], band=True)
        c.part(ellipse((h[0] + 1.5, h[1] + 1.3), 3.6, 3.9), C['skin'], light_rim=False)
        bang = poly([(h[0] - 3.8, h[1] - 3.4), (h[0] + 2.0, h[1] - 5.2), (h[0] + 4.9, h[1] - 2.6),
                     (h[0] + 4.6, h[1] - 0.2), (h[0] + 3.4, h[1] - 1.6), (h[0] + 2.6, h[1] + 0.2),
                     (h[0] + 1.5, h[1] - 1.4), (h[0] + 0.2, h[1] + 1.4), (h[0] - 1.2, h[1] - 0.6)])
        c.part(bang, C['hair'], inner=C['hairDark'])
        # mecha lateral caindo na frente da orelha
        c.part(capsule((h[0] - 0.4, h[1] + 0.2), (h[0] - 0.8, h[1] + 4.2), 0.9), C['hair'], light_rim=False)
        ex, ey = h[0] + 2.7, h[1] + 1.3
        c.px(ex, ey, C['eye'])
        c.px(ex, ey + 1, C['eye'])
        c.px(ex + 1, ey, C['eyeHi'])
        c.px(h[0] + 3.6, h[1] + 3.2, '#e89a8a')  # bochecha

    return {
        'colors': C,
        'len': {'torso': 7.4, 'head': 5.4, 'upper': 4.5, 'fore': 4.3, 'thigh': 5.6, 'shin': 5.8, 'foot': 2.4},
        'thick': {'thigh': 1.7, 'shin': 1.4, 'upper': 1.3, 'fore': 1.2},
        'chestw': 3.4, 'hipw': 3.0, 'sleeve': 'long',
        'back': back, 'torso': torso, 'waist': waist, 'head': head,
    }


# ================================================================ TROVÃO
def trovao_design():
    C = {
        'outline': '#120a08', 'inner': '#3a2216',
        'skin': ('#f6c08c', '#dc9a62', '#a96b3d'), 'skinB': ('#d48f58', '#bf7d4a', '#8e5a32'),
        'hand': ('#f6c08c', '#dc9a62', '#a96b3d'),
        'torso': ('#565668', '#33333f', '#1d1d26'),
        'sleeve': ('#f6c08c', '#dc9a62', '#a96b3d'), 'sleeveB': ('#d48f58', '#bf7d4a', '#8e5a32'),
        'legs': ('#6a82b4', '#4a5f8f', '#334266'), 'legsB': ('#4a5f8f', '#3a4c74', '#283552'),
        'boot': ('#5a4b40', '#342b25', '#1c1714'), 'bootB': ('#3e342d', '#2a221d', '#16120f'),
        'hair': ('#fff6b0', '#ffd23f', '#d6921a'), 'hairDark': '#b0700f',
        'band': ('#ff7a6a', '#e0352b', '#a3221c'),
        'wrap': ('#ffffff', '#e8e2d6', '#b4ab9a'),
        'eye': '#2a1206', 'trim': '#ffd23f', 'belt': '#1d1d26',
    }

    def back(c, s, p):
        h = s['head']
        fl = p.get('flutter', 0)
        k = (h[0] - 4.2, h[1] - 1.0)
        c.part(capsule(k, (h[0] - 8.6, h[1] + 0.8 + fl), 0.9) | capsule(k, (h[0] - 7.6, h[1] + 3.4 + fl * 0.5), 0.8), C['band'])

    def torso(c, s, p):
        ch, hp = s['chest'], s['hip']
        # colete aberto: faixa de pele no peito e acabamento em raio amarelo
        a = add(ch, d(90 - p['lean']), 1.2)
        b = add(hp, d(90 - p['lean']), 0.8)
        c.part(capsule((a[0], a[1] + 0.6), (b[0], b[1] - 1.6), 0.9), C['skin'], light_rim=False)
        zig = [add(a, d(-90 - p['lean']), 0.9)]
        for i in range(1, 5):
            t = i / 4
            q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            zig.append(add(q, d(-90 - p['lean']), 1.6 if i % 2 else 0.6))
        for i in range(len(zig) - 1):
            c.flat(capsule(zig[i], zig[i + 1], 0.45), C['trim'])

    def waist(c, s, p):
        hp = s['hip']
        l = add(hp, d(-90 - p['lean']), 3.4)
        r = add(hp, d(90 - p['lean']), 3.4)
        up = d(180 - p['lean'])
        c.flat(poly([add(l, up, 1.4), add(r, up, 1.4), add(r, up, 0.1), add(l, up, 0.1)]), C['belt'])
        bx = add(hp, d(90 - p['lean']), 1.0)
        c.px(bx[0] + 0.5, bx[1] - 0.2, C['trim'])
        c.px(bx[0] + 1.5, bx[1] - 0.2, C['trim'])

    def head(c, s, p):
        h = s['head']
        # cabelo espetado para cima e para trás
        spikes = [
            [(h[0] - 4.4, h[1] - 0.2), (h[0] - 9.6, h[1] - 1.2), (h[0] - 3.8, h[1] - 3.0)],
            [(h[0] - 4.2, h[1] - 2.6), (h[0] - 9.0, h[1] - 6.6), (h[0] - 1.6, h[1] - 4.6)],
            [(h[0] - 2.6, h[1] - 3.8), (h[0] - 4.6, h[1] - 8.6), (h[0] + 0.6, h[1] - 4.8)],
            [(h[0] - 0.4, h[1] - 4.6), (h[0] + 1.4, h[1] - 8.2), (h[0] + 2.8, h[1] - 4.0)],
            [(h[0] + 2.0, h[1] - 3.8), (h[0] + 6.6, h[1] - 3.2), (h[0] + 3.8, h[1] - 1.6)],
        ]
        hair = ellipse((h[0] - 0.6, h[1] - 1.8), 5.0, 4.2)
        for sp in spikes:
            hair |= poly(sp)
        c.part(hair, C['hair'], band=True)
        c.part(ellipse((h[0] + 1.2, h[1] + 1.4), 3.7, 3.9), C['skin'], light_rim=False)
        # costeleta e orelha: dão volume ao rosto
        c.part(poly([(h[0] - 2.6, h[1] - 1.6), (h[0] - 0.4, h[1] - 1.8), (h[0] - 0.8, h[1] + 2.6), (h[0] - 2.4, h[1] + 1.8)]), C['hair'], light_rim=False)
        c.part(ellipse((h[0] - 0.2, h[1] + 1.4), 1.0, 1.3), C['skin'], light_rim=False)
        c.px(h[0] + 3.5, h[1] + 3.8, '#a96b3d')  # boca
        # faixa vermelha na testa
        band = poly([(h[0] - 4.7, h[1] - 2.2), (h[0] + 4.9, h[1] - 3.3), (h[0] + 5.0, h[1] - 1.8), (h[0] - 4.5, h[1] - 0.7)])
        c.part(band, C['band'], inner=C['inner'], light_rim=False)
        ex, ey = h[0] + 2.9, h[1] + 1.1
        c.px(ex, ey, C['eye'])
        c.px(ex, ey + 1, C['eye'])
        c.px(ex - 1, ey - 1, C['eye'])  # sobrancelha brava
        c.px(ex + 1, ey - 1, '#7a3a1c')

    return {
        'colors': C,
        'len': {'torso': 7.6, 'head': 5.2, 'upper': 4.6, 'fore': 4.4, 'thigh': 5.6, 'shin': 5.8, 'foot': 2.7},
        'thick': {'thigh': 1.8, 'shin': 1.5, 'upper': 1.6, 'fore': 1.45},
        'chestw': 4.0, 'hipw': 3.0, 'sleeve': 'none',
        'back': back, 'torso': torso, 'waist': waist, 'head': head,
    }


def preview(frames, name, scale=8):
    n = len(frames)
    o = Image.new('RGBA', (n * (W * scale + 6), H * scale), (60, 80, 110, 255))
    for i, f in enumerate(frames):
        im = Image.fromarray(f).resize((W * scale, H * scale), Image.NEAREST)
        o.alpha_composite(im, (i * (W * scale + 6), 0))
    o.save(REVIEW + name)


if __name__ == '__main__':
    G = gelida_design()
    T = trovao_design()
    test = [grounded(pose(), G), grounded(pose(lean=8, armF=(60, 40), armB=(30, 80), legF=(28, -14), legB=(-24, 8)), G)]
    preview([render(p, G) for p in test] + [render(grounded(pose(), T), T),
             render(grounded(pose(lean=8, armF=(60, 40), armB=(30, 80), legF=(28, -14), legB=(-24, 8)), T), T)], 'rig_test.png')
