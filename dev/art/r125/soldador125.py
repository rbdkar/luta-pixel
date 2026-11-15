"""Soldador redesenhado do zero: o mesmo modelo do Óculos (oculos125.py) com o equipamento de solda,
como na arte original — máscara de ferro levantada sobre a cabeça (abaixada no rosto nos quadros
do maçarico), luvas de couro, cachinhos na nuca, garrafinha de tampa vermelha na mochila e o
maçarico de latão na mão.

Mesma numeração da folha original (assets/sprites/welder.png, 56 quadros): 0–48 são as poses do
Óculos, 49 é a guarda de máscara abaixada, 50 o maçarico esticado, 51 recolhendo, 52–55 os chutes.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import oculos125 as O  # noqa: E402
from oculos125 import Mat, P, add, capsule, ellipse, poly, d, lerp, unit, shift  # noqa: E402

SC = DENSITY = O.SC
GW, GH, W, H = O.GW, O.GH, O.W, O.H
STEEL = Mat(['#93a0ac', '#6b7782', '#4a535d', '#30363d', '#1c2025'], '#0b0d10')
LENS = {'dark': '#12291b', 'mid': '#2d6a45', 'hi': '#a6f0c2'}
BRASS = Mat(['#ffe08a', '#ecc760', '#b8862f', '#8a5f1d', '#5c3d10'], '#2a1a05')
COPPER = Mat(['#e08d5a', '#c06c3a', '#a55a2e', '#7a3d1c', '#52260f'], '#260f04')


def mask_up(c, s, p):
    """Máscara de solda levantada: casco de ferro em cima da cabeça e a viseira virada para cima,
    com a janela verde na frente."""
    at, lean = s['headAt'], s['headLean']
    shell = ellipse(at(-0.3, -5.6), 7.6, 5.0, lean) & poly([at(-9, -0.6), at(9, -2.6), at(9, -13), at(-9, -13)])
    c.part(shell, STEEL, cast=1)
    rim = shell & ~shift(shell, 0, -1)
    c.shade(rim, 3)
    visor = poly([at(0.8, -11.0), at(7.8, -9.0), at(7.6, -5.4), at(1.0, -6.6)])
    c.part(visor, STEEL, inner=True)
    win = poly([at(2.9, -9.7), at(7.0, -8.5), at(6.8, -6.9), at(2.9, -7.8)]) & visor
    c.flat(win, LENS['dark'], occupy=False)
    ys, xs = np.nonzero(win)
    if len(xs):
        c.put(int(xs.max()) - 1, int(ys.min()) + 1, LENS['hi'])
        c.put(int(xs.max()) - 2, int(ys.min()) + 1, LENS['mid'])
    # rebite da dobradiça
    hx, hy = P(*at(1.6, -5.8))
    c.dot(hx, hy, STEEL.hex[0])


def mask_down(c, s, p):
    """Máscara abaixada cobrindo o rosto (janela verde na altura dos olhos); o cabelo aparece atrás."""
    at, lean = s['headAt'], s['headLean']
    box = poly([at(-2.2, -5.0), at(6.0, -4.8), at(8.8, -1.2), at(8.6, 3.4), at(6.2, 5.8), at(-0.4, 5.6), at(-2.6, 1.2)])
    c.part(box, STEEL, cast=1, inner=True)
    win = poly([at(2.6, -1.6), at(8.0, -1.2), at(8.0, 0.9), at(2.6, 0.7)]) & box
    c.flat(win, LENS['dark'], occupy=False)
    ys, xs = np.nonzero(win)
    if len(xs):
        c.put(int(xs.max()) - 1, int(ys.min()), LENS['hi'])
        c.put(int(xs.max()) - 2, int(ys.min()), LENS['mid'])
        c.put(int(xs.max()) - 3, int(ys.min()) + 1, LENS['mid'])
    # faixa da cabeça segurando a máscara
    strap = capsule(at(-0.8, -2.6), at(-3.6, -1.6), 0.55)
    c.flat(strap & ~box, STEEL.hex[3], occupy=False)


def curls(c, s, p):
    """Cachinhos na nuca, embaixo da máscara."""
    at, lean = s['headAt'], s['headLean']
    m = ellipse(at(-4.6, 0.6), 1.2, 1.3, lean) | ellipse(at(-4.2, 2.4), 1.1, 1.2, lean) | ellipse(at(-5.2, -1.0), 1.0, 1.1, lean)
    O.curly(c, m, O.HAIR, P(*at(-4.6, 0.6)), seed=9, spacing=1.6, r=1.0)


def torch(c, s, p, flame=False):
    """Maçarico de latão na mão da frente, com o bico de cobre (e a chama azul quando aceso)."""
    el, ha = s['ef'], s['hf']
    u = unit(el, ha)
    a = add(ha, u, 0.6)
    b = add(ha, u, 3.2)
    c.part(capsule(a, b, 0.62), BRASS, inner=True)
    tip = capsule(b, add(b, u, 1.0), 0.48)
    c.part(tip, COPPER, inner=True)
    if flame:
        f0 = add(b, u, 1.4)
        for k, (col, ln) in enumerate((('#ffffff', 1.0), ('#9fe8ff', 2.0), ('#3f9cff', 2.8))):
            for t in np.linspace(0, ln, 4):
                x, y = P(*add(f0, u, t))
                c.dot(x, y, col, '#123a66')


def gear(kind):
    """Callback de extras do oculos125.render: o que vai em cada etapa do desenho."""
    def f(c, s, p, stage):
        if stage == 'head':
            curls(c, s, p)
            (mask_down if kind in ('down', 'torch', 'torchLit') else mask_up)(c, s, p)
        elif stage == 'front' and kind in ('torch', 'torchLit', 'torchUp'):
            torch(c, s, p, flame=(kind == 'torchLit'))
    return f


def frame_specs():
    """(pose, extras) para cada um dos 56 quadros da folha do Soldador."""
    F = O.frame_poses()
    out = []
    for i in range(56):
        if i <= 48:
            p = dict(F[i]); kind = 'up'
            if i in (46, 47):
                kind = 'torchUp'
        elif i == 49:
            p = dict(F[45]); kind = 'down'
        elif i == 50:
            p = dict(F[47]); kind = 'torchLit'
        elif i == 51:
            p = dict(F[46]); kind = 'torch'
        else:
            p = dict(F[i - 3]); kind = 'up'
        p['glove'] = True
        p['bottle'] = True
        p['gear'] = kind
        out.append((p, kind))
    return out


def frame_poses():
    return [p for p, _k in frame_specs()]


def render(p, kind=None):
    return O.render(p, gear(kind or p.get('gear', 'up')))
