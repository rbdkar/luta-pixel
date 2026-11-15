"""Óculos redesenhado do zero (25% a mais de resolução), com o visual da arte original: o garoto de
cabelo crespo alto, óculos de armação preta e lente clara, camiseta branca de manga curta com a alça
da mochila, calça cinza-escura, tênis branco e a mochila preta nas costas.

A folha original (assets/sprites/npc.png, quadros de 50×43) veio de uma arte convertida; aqui cada
quadro é uma pose do rig, com os mesmos 53 quadros na mesma ordem, então animações, tempos e caixas
de golpe continuam valendo. Quadro novo de 52×44 do jogo (65×55 de arte): o desenho anda 1 px para a
direita e 1 px para baixo (âncora 26, 44). O Soldador (soldador125.py) é este mesmo modelo com o
equipamento de solda.
"""
import json
import math
import os
import subprocess
import sys

os.environ['LUTA_ART_SCALE'] = '1.25'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'ademoir'))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import ad_rig2  # noqa: E402,F401
import rig  # noqa: E402
from ad_rig2 import skeleton, add, d, lerp, unit  # noqa: E402

SC = DENSITY = 1.25
GW, GH = 52, 44
W, H = int(GW * SC), int(GH * SC)    # 65×55 de arte
rig.set_size(W, H, SC)
from rig import capsule, ellipse, poly, shift, dilate, hexc  # noqa: E402
from rig125 import Canvas, Mat, P, curly  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
L = dict(torso=6.6, neck=0.5, shoulder=2.5, upper=4.3, fore=4.0, hipw=3.0, thigh=5.9, shin=5.7, foot=3.1)
T = dict(upper=1.65, fore=1.4, thigh=2.3, shin=2.05, hand=1.35, chest=3.5, hip=3.1)
SHOE_R = 1.3
FLOOR = 43.3

SKIN = Mat(['#c38c75', '#a8644a', '#8f503a', '#6d3b2a', '#4a2418'], '#170804')
SKIN_B = Mat(['#a15d44', '#8a4e38', '#74412f', '#572d20', '#3a1a10'], '#140703')
HAIR = Mat(['#625754', '#433a38', '#2a2322', '#1b1615', '#110d0d'], '#040202')
SHIRT = Mat(['#ffffff', '#ece8e8', '#d3cdcb', '#aaa3a1', '#7f7876'], '#2c2827')
SHIRT_B = Mat(['#d9d4d2', '#c6c0be', '#a8a19f', '#857e7c', '#625c5a'], '#262221')
PANTS = Mat(['#5e5959', '#4a4646', '#383537', '#2b292b', '#1d1b1d'], '#0b090b')
PANTS_B = Mat(['#474343', '#383537', '#2b292b', '#201e20', '#161416'], '#080608')
SHOE = Mat(['#ffffff', '#efebea', '#d6d0ce', '#aea7a5', '#847d7b'], '#262222')
SHOE_B = Mat(['#d9d4d2', '#c6c0be', '#a8a19f', '#857e7c', '#625c5a'], '#201c1c')
PACK = Mat(['#4a474d', '#333136', '#242226', '#18171a', '#0f0e10'], '#040304')
COL = {'frame': '#0b0909', 'lens': '#eef0f2', 'lensHi': '#ffffff', 'lensSh': '#c3c8cf', 'pupil': '#120a08',
       'strap': '#161417', 'strapHi': '#38353a', 'sole': '#cfc9c7', 'soleB': '#9f9896', 'lace': '#8e8886',
       'mouth': '#2e120a', 'zip': '#5b585e'}

BASE = {
    'hip': (26.0, 31.0), 'lean': 4, 'head': (0.0, 0.0), 'tilt': 0,
    'armF': (10, 20), 'armB': (-8, 18), 'legF': (8, -4), 'legB': (-8, 4),
    'footF': 0, 'footB': 0, 'handF': 'fist', 'handB': 'fist', 'fx': [], 'mouth': None,
}


def pose(**kw):
    p = dict(BASE)
    p['fx'] = list(kw.pop('fx', []))
    p.update(kw)
    return p


# ---------------------------------------------------------------- partes
def shoe(c, ankle, ang, back):
    foot = d(90 + ang)
    tip = add(ankle, foot, L['foot'])
    heel = add(ankle, foot, -1.0)
    m = capsule(heel, tip, SHOE_R) | capsule((ankle[0], ankle[1] - 0.6), heel, 1.0) | ellipse(add(tip, foot, -0.6), 1.45, 1.2)
    c.part(m, SHOE_B if back else SHOE, inner=not back)
    sole = m & ~shift(m, 0, -1)
    c.flat(sole, COL['soleB'] if back else COL['sole'], occupy=False)
    if not back:
        # cadarço: dois traços no peito do pé
        for t in (0.35, 0.6):
            x, y = P(*add(add(ankle, foot, L['foot'] * t), (0, -1), 0.7))
            c.put(x, y, COL['lace'], m)


def leg(c, s, p, side, back):
    k = 0.93 if back else 1.0
    hp, kn, f = s['hp' + side], s['k' + side], s['f' + side]
    m = capsule(hp, kn, T['thigh'] * k) | capsule(kn, f, T['shin'] * k) | ellipse(lerp(kn, f, 0.82), T['shin'] * k + 0.25, T['shin'] * k + 0.1)
    c.part(m, PANTS_B if back else PANTS, inner=not back, cast=0 if back else 1)
    if not back:
        # dobra atrás do joelho e vinco da calça
        kx, ky = P(*add(kn, unit(hp, kn), -0.4))
        c.put(kx, ky, PANTS.hex[4], m)
        for t in (0.3, 0.6):
            x, y = P(*lerp(hp, kn, t))
            c.put(x + 1, y, PANTS.hex[1], m)
    shoe(c, f, p['foot' + side.upper()], back)


GLOVE = Mat(['#efcf8a', '#d2a560', '#ad7c40', '#83582b', '#5a3a1b'], '#2a180a')
GLOVE_B = Mat(['#d2a560', '#b8894c', '#946635', '#6c4723', '#482d14'], '#221307')


def hand(c, s, p, side, back):
    el, ha = s['e' + side], s['h' + side]
    kind = p.get('hand' + side.upper(), 'fist')
    skin = (GLOVE_B if back else GLOVE) if p.get('glove') else (SKIN_B if back else SKIN)
    u = unit(el, ha)
    if kind == 'open':
        m = capsule(ha, add(ha, u, 1.6), 1.0) | ellipse(add(ha, u, 0.3), 1.25, 1.2)
    else:
        m = ellipse(add(ha, u, 0.2), T['hand'], T['hand'] * 0.95)
    if p.get('glove'):
        m = m | capsule(add(ha, u, -0.9), add(ha, u, -0.1), T['fore'] + 0.35)   # punho da luva
    c.part(m, skin, inner=not back)
    if not back and kind != 'open':
        kx, ky = P(*add(ha, u, 0.9))
        c.put(kx, ky - 1, skin.hex[3], m)       # dedos dobrados


def arm(c, s, p, side, back):
    sh, el, ha = s['s' + side], s['e' + side], s['h' + side]
    k = 0.92 if back else 1.0
    skin = SKIN_B if back else SKIN
    m = capsule(lerp(sh, el, 0.3), el, T['upper'] * k) | capsule(el, ha, T['fore'] * k)
    c.part(m, skin, inner=not back, cast=0 if back else 1)
    # manga curta da camiseta: cobre o ombro e o começo do braço
    sleeve = capsule(add(sh, unit(sh, el), -0.4), lerp(sh, el, 0.48), T['upper'] * k + 0.55)
    c.part(sleeve, SHIRT_B if back else SHIRT, inner=not back, cast=0 if back else 1)
    hand(c, s, p, side, back)


def backpack(c, s, p):
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    top = add(add(s['chest'], fwd, -T['chest'] - 0.6), up, 0.6)
    bot = add(add(s['hip'], fwd, -T['hip'] - 0.9), up, 1.4)
    m = capsule(top, bot, 2.3) | ellipse(add(lerp(top, bot, 0.45), fwd, -0.5), 2.6, 3.4, p['lean'])
    if p.get('bottle'):
        b0 = add(add(top, fwd, -1.2), up, 0.4)
        bottle = capsule(b0, add(b0, up, 2.2), 0.75)
        c.part(bottle, Mat(['#e8f7fc', '#bfe3f0', '#8cc3d6', '#5f93a8', '#3e6b7d'], '#14303a'))
        cap = capsule(add(b0, up, 2.4), add(b0, up, 3.0), 0.7)
        c.part(cap, Mat(['#ff8a73', '#ff6b52', '#d33a2c', '#a02418', '#6e150c'], '#3a0a05'))
    c.part(m, PACK, cast=1)
    for t in np.linspace(0.2, 0.8, 5):
        x, y = P(*add(lerp(top, bot, t), fwd, -1.5))
        c.put(x, y, COL['zip'], m)
    return m


def torso_mask(s):
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    hip, chest = s['hip'], s['chest']
    cl, cr = add(add(chest, fwd, -T['chest']), up, 1.0), add(add(chest, fwd, T['chest'] - 0.4), up, 1.0)
    hl = add(add(hip, fwd, -T['hip'] - 0.4), down, 1.2)
    hr = add(add(hip, fwd, T['hip'] + 0.2), down, 1.2)
    return poly([cl, cr, hr, hl]) | capsule(chest, hip, T['chest'] - 0.5)


def torso(c, s, p):
    up, fwd = s['up'], s['fwd']
    m = torso_mask(s)
    c.part(m, SHIRT, cast=1, bias=-0.06)
    # barra da camiseta e a alça da mochila descendo do ombro
    hem = m & ~shift(m, 0, -1)
    c.shade(hem, 3)
    a = add(add(s['chest'], fwd, -T['chest'] + 1.6), up, 1.2)
    b = add(add(s['hip'], fwd, -T['hip'] + 1.7), up, 2.2)
    strap = capsule(a, b, 0.62) & m
    c.flat(strap, COL['strap'], occupy=False)
    edge = strap & ~shift(strap, 1, 0)
    c.flat(edge, COL['strapHi'], occupy=False)
    # gola
    gx, gy = P(*add(add(s['neck'], up, -0.9), fwd, 0.6))
    for dx in (-1, 0, 1):
        c.put(gx + dx, gy, SHIRT.hex[3], m)
    return m


def head(c, s, p):
    """Cabeça grande (quase metade da altura, como na arte original): cabelo crespo alto com mais volume
    em cima e atrás, rosto de 3/4 com orelha, óculos de armação preta e lente clara, nariz e boca."""
    lean = p['lean'] * 0.55 + p.get('tilt', 0)
    hu, hf = d(180 - lean), d(90 - lean)
    base = add(add(s['neck'], hu, 6.6), hf, 1.2)
    C = (base[0] + p['head'][0], base[1] + p['head'][1])
    s['headC'] = C
    at = lambda x, y: add(add(C, hf, x), hu, -y)    # x para a frente, y para baixo
    s['headAt'], s['headLean'] = at, lean
    skull = ellipse(at(0.0, -0.8), 6.5, 6.3, lean)
    jaw = ellipse(at(2.4, 4.0), 4.1, 2.8, lean)
    face = skull | jaw
    top = ellipse(at(-0.6, -4.6), 6.9, 4.0, lean) | ellipse(at(0.4, -6.9), 6.0, 2.4, lean)
    nape = ellipse(at(-3.4, -1.2), 3.4, 3.6, lean)
    keep = poly([at(8.2, -2.6), at(2.2, -2.4), at(-0.6, -1.3), at(-1.8, 1.0), at(-2.6, 2.8),
                 at(-9, 2.8), at(-9, -13), at(9, -13)])
    hair = (top | nape) & keep
    c.part(face, SKIN, cast=1, light=np.array([0.15, -0.5, 0.85]))
    curly(c, hair, HAIR, P(*at(0, -4)), seed=5, spacing=2.0, r=1.25)
    # topo crespo irregular (pontas do cabelo alto)
    for k, xx in enumerate((-4.6, -2.6, -0.6, 1.4, 3.4, 5.0)):
        tx, ty = P(*at(xx, -9.3 + (0.5 if k % 2 else 0) + (0.6 if abs(xx) > 4 else 0)))
        if 0 <= ty + 1 < H and 0 <= tx < W and c.occ[ty + 1, tx]:
            c.dot(tx, ty, HAIR.hex[2])
    ear = ellipse(at(-1.3, 1.1), 1.3, 1.7, lean)
    c.part(ear, SKIN, inner=True)
    ex, ey = P(*at(-1.1, 1.2))
    c.put(ex, ey, SKIN.hex[3], ear)

    def lens(cx, cy, w, h):
        x0, y0 = P(*at(cx - w / 2, cy - h / 2))
        x1, y1 = P(*at(cx + w / 2, cy + h / 2))
        xa, xb, ya, yb = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                border = y in (ya, yb) or x in (xa, xb)
                c.dot(x, y, COL['frame'] if border else (COL['lensSh'] if y == yb - 1 else COL['lens']))
        return xa, xb, ya, yb
    xa, xb, ya, yb = lens(3.2, 0.2, 3.5, 2.9)
    fa, fb, fy0, fy1 = lens(6.15, 0.2, 1.7, 2.9)
    for x in range(xb, fa + 1):
        c.dot(x, ya + 1, COL['frame'])
    hx0, hy0 = P(*at(-0.4, -0.2))
    for x in range(min(hx0, xa), max(hx0, xa)):
        c.dot(x, ya + 1, COL['frame'])
    if p.get('hurt'):
        for x in range(xa + 1, xb):
            c.put(x, (ya + yb) // 2 + 1, COL['pupil'])
    else:
        c.put(xb - 1, (ya + yb) // 2, COL['pupil'])
        c.put(fa + 1, (fy0 + fy1) // 2, COL['pupil'])
        c.put(xa + 1, ya + 1, COL['lensHi'])
    nx, ny = P(*at(6.1, 1.9))
    c.dot(nx + 1, ny, SKIN.hex[2])
    c.put(nx, ny + 1, SKIN.hex[4], face)
    mx, my = P(*at(4.5, 4.0))
    if p.get('mouth') == 'open':
        for dy in (0, 1):
            for dx in (0, 1):
                c.put(mx + dx, my + dy, COL['mouth'], face)
    else:
        c.put(mx, my, COL['mouth'], face)
        c.put(mx + 1, my, COL['mouth'], face)
    return face | hair


# ---------------------------------------------------------------- montagem
def skel(p):
    """Esqueleto do rig; reachF/reachB/legReachF/legReachB esticam um membro (golpes de alcance longo)."""
    s = skeleton(p, L)
    for side, key in (('f', 'reachF'), ('b', 'reachB')):
        k = p.get(key, 1.0)
        if k != 1.0:
            a = p['arm' + side.upper()]
            s['e' + side] = add(s['s' + side], d(a[0]), L['upper'] * k)
            s['h' + side] = add(s['e' + side], d(a[0] + a[1]), L['fore'] * k)
    for side, key in (('f', 'legReachF'), ('b', 'legReachB')):
        k = p.get(key, 1.0)
        if k != 1.0:
            a = p['leg' + side.upper()]
            s['k' + side] = add(s['hp' + side], d(a[0]), L['thigh'] * k)
            s['f' + side] = add(s['k' + side], d(a[0] + a[1]), L['shin'] * k)
    return s


def ground(p):
    s = skel(p)
    low = max(s['ff'][1], s['fb'][1]) + SHOE_R
    q = dict(p)
    q['hip'] = (p['hip'][0], p['hip'][1] + (FLOOR - low))
    return q


def render_body(p, extra=None):
    s = skel(p)
    c = Canvas('#070506')
    for fx in p['fx']:
        if fx[0] == 'behind':
            fx[1](c, s, p)
    swap = p.get('swapArms')
    if not swap:
        arm(c, s, p, 'b', back=True)
    leg(c, s, p, 'b', back=True)
    backpack(c, s, p)
    raised = p['legF'][0] > 50
    if not raised:
        leg(c, s, p, 'f', back=False)
    torso(c, s, p)
    if raised:
        leg(c, s, p, 'f', back=False)
    head(c, s, p)
    if extra:
        extra(c, s, p, 'head')
    if swap:
        arm(c, s, p, 'f', back=True)
        arm(c, s, p, 'b', back=False)
    else:
        arm(c, s, p, 'f', back=False)
    if extra:
        extra(c, s, p, 'front')
    for fx in p['fx']:
        if fx[0] == 'front':
            fx[1](c, s, p)
    img = c.finish()
    return img, s


def rotate(img, k):
    """Gira o quadro inteiro em k graus (tombos no ar) em volta do centro do corpo, sem suavizar."""
    from scipy import ndimage
    out = ndimage.rotate(img, k, reshape=False, order=0, mode='constant')
    return out


def render(p, extra=None):
    q = ground(p) if p.get('ground', True) else p
    img, s = render_body(q, extra)
    if q.get('spin'):
        img = rotate(img, q['spin'])
    if q.get('dropTo') is not None:
        ys = np.nonzero(img[..., 3] > 0)[0]
        if len(ys):
            dy = int(round(q['dropTo'] * SC)) - 1 - int(ys.max())
            out = np.zeros_like(img)
            if dy >= 0:
                out[dy:] = img[:H - dy]
            else:
                out[:H + dy] = img[-dy:]
            img = out
    return img, s


# ---------------------------------------------------------------- poses (índice = quadro da folha original)
def fx_alert(c, s, p):
    """O "!" de susto em cima da cabeça (quadro de alerta/pulo, como na arte original)."""
    hx, hy = P(*add(s['headC'], (7.6, -9.5), 1.0))
    for k in range(4):
        c.dot(hx, hy + k, '#fff6d0', '#3a2a10')
    c.dot(hx, hy + 5, '#fff6d0', '#3a2a10')
    c.dot(hx + 2, hy + 1, '#ffd36a', '#3a2a10')


def walk(i):
    """Andar de 10 fases: braços balançando ao contrário das pernas, quadril subindo no meio do passo."""
    t = 2 * math.pi * i / 10
    sw = math.sin(t)
    bend_f = -6 - 30 * max(0.0, math.cos(t))
    bend_b = -6 - 30 * max(0.0, -math.cos(t))
    return pose(hip=(26.0, 31.0 - 0.5 * abs(math.cos(t))), lean=4,
                legF=(24 * sw, bend_f), legB=(-24 * sw, bend_b), footF=8 * max(0.0, -sw), footB=8 * max(0.0, sw),
                armF=(4 - 20 * sw, 24 + 6 * max(0.0, -sw)), armB=(4 + 20 * sw, 24 + 6 * max(0.0, sw)))


def guard(**kw):
    base = dict(lean=10, legF=(26, -22), legB=(-24, 14), footF=-2, footB=8, armF=(78, 96), armB=(52, 116))
    base.update(kw)
    return pose(**base)


def lying(**kw):
    base = dict(lean=92, tilt=38, legF=(-92, 4), legB=(-96, 2), footF=-80, footB=-84,
                armF=(96, 20), armB=(84, 24), ground=False, dropTo=FLOOR, hurt=True)
    base.update(kw)
    return pose(**base)


def flying(**kw):
    base = dict(ground=False, dropTo=41.5, hurt=True, mouth='open')
    base.update(kw)
    return pose(**base)


def frame_poses():
    F = {}
    F[0] = pose(lean=2, armF=(6, 16), armB=(-10, 14), legF=(8, -3), legB=(-8, 4))
    F[1] = pose(lean=2, hip=(26.0, 31.3), armF=(7, 19), armB=(-9, 17), legF=(8, -4), legB=(-8, 5))
    for i in range(10):
        F[2 + i] = walk(i)
    F[12] = pose(lean=-4, armF=(-6, 10), armB=(-18, 12), legF=(7, -2), legB=(-8, 2), mouth='open', fx=[('front', fx_alert)])
    F[13] = pose(lean=22, armF=(40, 80), armB=(20, 70), legF=(16, -24), legB=(-18, -6), hurt=True)
    F[14] = pose(lean=28, armF=(30, 70), armB=(10, 60), legF=(20, -30), legB=(-14, -10), hurt=True)
    F[15] = pose(lean=-16, tilt=-10, armF=(140, 30), armB=(60, 60), legF=(20, -10), legB=(-20, 6), hurt=True, mouth='open')
    F[16] = pose(lean=40, armF=(30, 60), armB=(10, 50), legF=(24, -40), legB=(-10, -30), hurt=True)
    F[17] = pose(lean=34, legF=(70, -110), legB=(30, -120), armF=(40, 40), armB=(20, 30), hurt=True)
    F[18] = pose(lean=55, legF=(40, -70), legB=(-6, -50), armF=(10, 10), armB=(0, 10), hurt=True)
    F[19] = pose(lean=60, legF=(36, -60), legB=(-8, -40), armF=(0, 0), armB=(-6, 0), hurt=True)
    F[20] = pose(lean=50, legF=(30, -50), legB=(-10, -30), armF=(10, 20), armB=(0, 10), hurt=True)
    F[21] = pose(lean=34, legF=(24, -36), legB=(-14, -16), armF=(16, 30), armB=(6, 20))
    F[22] = pose(lean=20, legF=(16, -20), legB=(-14, -6), armF=(14, 24), armB=(0, 18))
    F[23] = pose(lean=10, legF=(10, -8), legB=(-10, 2), armF=(10, 20), armB=(-6, 16))
    F[24] = pose(lean=4, legF=(8, -4), legB=(-9, 4), armF=(8, 18), armB=(-8, 16))
    F[25] = pose(lean=2, legF=(6, -2), legB=(-7, 3), armF=(4, 12), armB=(-8, 12))
    F[26] = pose(lean=-24, tilt=-14, armF=(120, 40), armB=(80, 30), legF=(24, -10), legB=(-16, 4), hurt=True, mouth='open')
    F[27] = flying(lean=-50, legF=(60, -20), legB=(40, -30), armF=(150, 30), armB=(110, 20))
    F[28] = flying(lean=-80, legF=(110, -30), legB=(95, -40), armF=(160, 20), armB=(130, 30))
    F[29] = flying(lean=-95, legF=(115, -20), legB=(100, -50), armF=(170, 30), armB=(140, 20))
    F[30] = flying(lean=-100, legF=(120, -30), legB=(110, -10), armF=(160, 10), armB=(180, 20))
    F[31] = flying(lean=-110, legF=(125, -10), legB=(115, -40), armF=(150, 40), armB=(170, 20))
    F[32] = flying(lean=-95, legF=(130, -50), legB=(110, -20), armF=(190, 20), armB=(150, 30))
    F[33] = pose(lean=60, legF=(60, -110), legB=(10, -100), armF=(60, 20), armB=(40, 30), handF='open', handB='open', hurt=True)
    F[34] = lying(lean=80, tilt=24, legF=(-70, 20), legB=(-80, 10), armF=(60, 30), armB=(40, 40))
    F[35] = lying(lean=88, tilt=32, legF=(-85, 10), legB=(-90, 5), armF=(80, 30), armB=(60, 30))
    F[36] = lying()
    F[37] = lying(armF=(98, 22), legF=(-94, 6))
    F[38] = lying(armF=(94, 18), legB=(-98, 4))
    F[39] = lying(lean=84, tilt=30, armF=(60, 60), armB=(50, 50), legF=(-88, 8))
    F[40] = pose(lean=75, legF=(-10, -100), legB=(-30, -90), armF=(20, 0), armB=(10, 0), handF='open', handB='open')
    F[41] = pose(lean=30, legF=(70, -120), legB=(20, -130), armF=(40, 20), armB=(20, 10), handF='open')
    F[42] = pose(lean=30, legF=(40, -60), legB=(-10, -30), armF=(20, 30), armB=(10, 20))
    F[43] = pose(lean=4, legF=(8, -4), legB=(-10, 4), armF=(10, 20), armB=(-8, 16))
    F[44] = guard(lean=6, armF=(104, 70), armB=(84, 84))
    F[45] = guard()
    F[46] = guard(lean=12, armF=(86, 8), reachF=1.3)
    F[47] = guard(lean=12, legF=(30, -20), legB=(-30, 14), armF=(88, 2), armB=(52, 116), reachF=1.85)
    F[48] = guard(hip=(26.0, 31.4), armF=(76, 100), armB=(50, 118))
    F[49] = guard(lean=0, legF=(84, -86), legB=(-4, 4), footB=4)
    F[50] = guard(lean=-6, legF=(88, -2), legB=(-4, 4), footB=4, armF=(60, 110), armB=(-24, 70), legReachF=1.45)
    F[51] = guard(lean=40, legF=(64, -4), legB=(-70, 22), footF=-10, footB=-30, armF=(40, 22), armB=(60, 86),
                  legReachF=1.5, handF='open')
    F[52] = guard(lean=-14, legF=(60, -4), legB=(20, -110), armF=(70, 100), armB=(-30, 80), legReachF=1.35)
    return [F[i] for i in range(53)]


def old_def():
    js = ("global.window = global; global.Game = {}; require(%r); "
          "process.stdout.write(JSON.stringify(Game.sprites.npc))") % os.path.join(ROOT, 'js', 'sprites.js')
    return json.loads(subprocess.check_output(['node', '-e', js]))
