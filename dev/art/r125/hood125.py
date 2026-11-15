"""Encapuzado repaginado: o moletom roxo de capuz, o rosto na sombra com o olho aceso, a calça
escura e o tênis de sola clara, refeitos no rig (25% a mais de resolução, acabamento do rig125).

A folha original (assets/sprites/hood.png, quadros de 38×36) veio de uma arte convertida; aqui o
desenho é feito pose a pose, com os mesmos 49 quadros na mesma ordem, então animações, tempos e
caixas de golpe continuam valendo. Quadros de 40×36 do jogo (50×45 de arte), pés em y = 36, corpo
centrado em x = 20 (a âncora passa de 19 para 20 porque o quadro ganhou 2 px de largura).
Sem rastro colorido nos golpes: a energia só aparece nos poderes (carga, bola, disparo, aura).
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

import ad_rig2  # noqa: E402,F401  (esqueleto)
import rig  # noqa: E402
from ad_rig2 import skeleton, add, d, lerp, unit  # noqa: E402

SC = DENSITY = 1.25
GW, GH = 40, 36                      # quadro em pixels do jogo
W, H = int(GW * SC), int(GH * SC)    # 50×45 de arte
rig.set_size(W, H, SC)
from rig import capsule, ellipse, poly, shift, dilate, hexc  # noqa: E402
from rig125 import Canvas, Mat, P, LIGHT  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
L = dict(torso=7.4, neck=0.5, shoulder=2.4, upper=4.4, fore=4.1, hipw=2.8, thigh=5.9, shin=5.8, foot=3.0)
T = dict(upper=2.0, fore=1.8, thigh=2.05, shin=1.75, hand=1.2, chest=3.8, hip=3.25)
SHOE_R = 1.1
FLOOR = 35.3

HOODIE = Mat(['#6a2fa0', '#57268a', '#462075', '#331660', '#230d44'], '#0b0311')
HOODIE_B = Mat(['#552a85', '#46216f', '#3a1a5e', '#2c1248', '#1e0b33'], '#0d0615')
PANTS = Mat(['#41225c', '#2e1644', '#221034', '#180b26', '#0e0617'], '#05020a')
PANTS_B = Mat(['#2e1644', '#221034', '#1a0c28', '#12081c', '#0a0410'], '#040108')
SHOE = Mat(['#54445f', '#362a40', '#241b2c', '#18121e', '#0e0a12'], '#050307')
SHOE_B = Mat(['#3c3046', '#2a2132', '#1d1724', '#140f19', '#0b080e'], '#040205')
SKIN = Mat(['#dcc3cf', '#bf9fae', '#a8849b', '#8c6c8e', '#6a5074'], '#2e1a33')
FACE = Mat(['#e4c6dc', '#c9a2bf', '#b386ad', '#93699a', '#6e4c7a'], '#1c0b26')
SKIN_B = Mat(['#bf9fae', '#a8849b', '#957490', '#7a5e80', '#5c4566'], '#28162c')
COL = {
    'void': '#0a0310', 'voidRim': '#1b0b29', 'eye': '#d696ff', 'eyeCore': '#f6e2ff', 'eyeHalo': '#4a1580',
    'sole': '#c4a9bd', 'soleB': '#8e7792', 'string': '#c9b1c2', 'stringTip': '#efe2ea',
    'rib': '#3e1966', 'ribDark': '#311452', 'pocket': '#2a1046',
}
ENERGY = ['#fbeaff', '#e2b0fb', '#c27cf2', '#a352e3', '#8435cb', '#6420a8', '#45137a']

BASE = {
    'hip': (20.0, 23.5), 'lean': 4, 'head': (0.0, 0.0),
    'armF': (14, 60), 'armB': (6, 60), 'legF': (8, -4), 'legB': (-8, 4),
    'footF': 0, 'footB': 0, 'handF': 'fist', 'handB': 'fist', 'fx': [],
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
    heel = add(ankle, foot, -0.9)
    m = capsule(heel, tip, SHOE_R) | capsule((ankle[0], ankle[1] - 0.5), heel, 0.9)
    c.part(m, SHOE_B if back else SHOE, inner=not back)
    sole = m & ~shift(m, 0, -1)
    c.flat(sole, COL['soleB'] if back else COL['sole'], occupy=False)
    if not back:
        tx, ty = P(*add(tip, foot, -0.6))
        c.put(tx, ty - 1, SHOE.hex[0], m)


def leg(c, s, p, side, back):
    k = 0.92 if back else 1.0
    hp, kn, f = s['hp' + side], s['k' + side], s['f' + side]
    m = capsule(hp, kn, T['thigh'] * k) | capsule(kn, f, T['shin'] * k)
    c.part(m, PANTS_B if back else PANTS, inner=not back)
    if not back:
        # brilho roxo na frente da coxa e dobra atrás do joelho
        for t in (0.35, 0.6):
            x, y = P(*add(lerp(hp, kn, t), unit(hp, kn), 0))
            c.put(x + 1, y, PANTS.hex[1], m)
        kx, ky = P(*kn)
        c.put(kx, ky, PANTS.hex[0], m)
        bx, by = P(*lerp(kn, f, 0.8))
        c.put(bx, by, PANTS.hex[4], m)
    shoe(c, f, p['foot' + side.upper()], back)


def hand(c, s, p, side, back):
    el, ha = s['e' + side], s['h' + side]
    kind = p.get('hand' + side.upper(), 'fist')
    if kind == 'pocket':
        return
    skin = SKIN_B if back else SKIN
    u = unit(el, ha)
    if kind == 'open':
        m = capsule(ha, add(ha, u, 1.5), 0.95) | ellipse(add(ha, u, 0.4), 1.15, 1.15)
        c.part(m, skin, inner=not back)
    else:
        m = ellipse(ha, T['hand'], T['hand'])
        c.part(m, skin, inner=not back)
        if not back:
            kx, ky = P(*add(ha, u, 0.55))
            c.put(kx, ky - 1, SKIN.hex[3], m)


def arm(c, s, p, side, back):
    sh, el, ha = s['s' + side], s['e' + side], s['h' + side]
    k = 0.92 if back else 1.0
    pocket = p.get('hand' + side.upper()) == 'pocket'
    end = ha
    m = capsule(sh, el, T['upper'] * k) | capsule(el, end, T['fore'] * k)
    c.part(m, HOODIE_B if back else HOODIE, inner=not back, cast=0 if back else 1, bias=0 if back else 0.16)
    if not pocket:
        cuff = capsule(lerp(el, ha, 0.74), lerp(el, ha, 0.96), T['fore'] * k) & m
        c.flat(cuff, COL['ribDark'] if back else COL['rib'], occupy=False)
    if not back:
        u = unit(sh, el)
        fx, fy = P(*add(el, u, -1.3))
        c.put(fx, fy, HOODIE.hex[3], m)
    hand(c, s, p, side, back)


def pocket_center(s):
    return add(add(s['hip'], s['fwd'], 2.5), s['up'], 1.9)


def torso_mask(s):
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    hip, chest = s['hip'], s['chest']
    cl, cr = add(chest, fwd, -T['chest']), add(chest, fwd, T['chest'] - 0.3)
    hl = add(add(hip, fwd, -T['hip'] - 0.5), down, 2.1)
    hr = add(add(hip, fwd, T['hip'] + 0.5), down, 2.1)
    return poly([add(cl, up, 0.8), add(cr, up, 0.8), hr, hl]) | capsule(chest, hip, T['chest'] - 0.6)


def torso_details(c, s, m):
    up, fwd = s['up'], s['fwd']
    hip = s['hip']
    # barra canelada
    hem = m & ~shift(m, 0, -2)
    c.flat(hem, COL['rib'], occupy=False)
    ys, xs = np.nonzero(hem)
    for y, x in zip(ys, xs):
        if x % 2 == 0:
            c.img[y, x] = hexc(COL['ribDark'])
    # bolso canguru: a boca do bolso (diagonal) e a costura de cima
    p0 = add(add(hip, fwd, 0.4), up, 3.0)
    for t in np.linspace(0, 1, 7):
        q = add(add(p0, fwd, 2.4 * t), up, -1.6 * t)
        x, y = P(*q)
        c.put(x, y, COL['pocket'], m)
    for t in np.linspace(0, 1, 6):
        x, y = P(*add(p0, fwd, -2.6 * t))
        c.put(x, y, HOODIE.hex[3], m)


def hood_mask(s, p):
    """Capuz como o da arte original: largo, com a aba passando da testa e o caimento arredondado
    atrás, emendando nos ombros (capuz e moletom são uma peça só)."""
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    hc = add(add(s['neck'], up, 4.3), fwd, 0.3)
    hc = (hc[0] + p['head'][0], hc[1] + p['head'][1])
    s['headC'] = hc
    tilt = p['lean']
    skull = ellipse(add(hc, fwd, -0.5), 5.7, 4.4, tilt + 26)
    brim = ellipse(add(add(hc, up, 1.2), fwd, 2.5), 3.4, 2.7, tilt + 12)      # aba saindo para a frente
    crown = ellipse(add(add(hc, up, 2.6), fwd, -2.0), 3.2, 2.0, tilt + 20)    # alto do capuz, puxado para trás
    drape = poly([add(add(hc, fwd, -6.1), up, 0.3), add(add(hc, fwd, -6.2), down, 2.7),
                  add(add(s['neck'], fwd, -3.7), down, 1.8), add(add(s['neck'], fwd, 2.0), down, 1.4),
                  add(add(hc, fwd, 3.5), down, 3.3)])
    return skull | brim | crown | drape


def hood_details(c, s, p, mass):
    """A boca na sombra e só a parte de baixo do rosto aparecendo, clara."""
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    hc = s['headC']
    # boca do capuz: funda e escura; a borda de cima pega luz, a de baixo fica na sombra
    oc = add(add(hc, fwd, 3.1), down, 1.1)
    mouth = ellipse(oc, 2.7, 3.3) & mass & ~shift(~mass, -1, 0)
    rim = dilate(mouth) & ~mouth & mass
    c.lighten(rim & shift(mouth, 1, 1) & ~shift(mouth, -1, -1), 0)
    c.shade(rim & shift(mouth, -1, -1), 3)
    c.flat(mouth, COL['void'], occupy=False)
    # rosto: bochecha e queixo claros embaixo da sombra da aba (sem olho aceso, como no original)
    fc = add(add(hc, fwd, 3.5), down, 2.1)
    face = ellipse(fc, 2.5, 2.1) & mouth
    if p.get('hurt'):
        face = shift(face, -1, 0) & mouth
    c.part(face, FACE, light=np.array([0.2, -0.45, 0.87]))
    if face.any():
        top = face & ~shift(face, 0, 1)
        c.flat(top, FACE.hex[4], occupy=False)        # sombra da aba na testa
        top2 = face & ~shift(face, 0, 2) & ~top
        c.shade(top2, 2)
    # mecha escura da franja cortando o rosto na diagonal
    fx_, fy_ = P(*add(add(hc, fwd, 2.4), down, 1.2))
    for k in range(3):
        c.put(fx_ + k, fy_ + k // 2, COL['voidRim'], face)
    # cordão do capuz caindo no peito
    for k, dx in enumerate((0.9, 2.1)):
        top = add(add(s['neck'], fwd, dx), down, 0.6)
        for j in range(3):
            x, y = P(*add(top, down, j * 0.8))
            col = COL['stringTip'] if j == 2 else COL['string']
            if 0 <= x < W and 0 <= y < H and c.occ[y, x]:
                c.put(x, y, col)
    return mass


# ---------------------------------------------------------------- energia
def orb(c, center, r, glow=True):
    """Bola de energia: esfera com luz própria, núcleo claro e faíscas."""
    cx, cy = center[0] * SC, center[1] * SC
    YY, XX = np.mgrid[0:H, 0:W]
    nx, ny = (XX + 0.5 - cx) / r, (YY + 0.5 - cy) / r
    rr = nx * nx + ny * ny
    m = rr <= 1.0
    if glow:
        halo = (rr <= (1 + 1.6 / r) ** 2) & ~m
        for y, x in zip(*np.nonzero(halo)):
            c.dot(x, y, ENERGY[5], ENERGY[6])
    nz = np.sqrt(np.clip(1 - rr, 0, 1))
    li = nx * -0.4 + ny * -0.55 + nz * 0.73
    for y, x in zip(*np.nonzero(m)):
        v = li[y, x]
        k = 0 if v > 0.9 else 1 if v > 0.75 else 2 if v > 0.5 else 3 if v > 0.2 else 4
        c.dot(x, y, ENERGY[k], ENERGY[6])


def sparks(c, center, n, spread, seed):
    cx, cy = center[0] * SC, center[1] * SC
    for i in range(n):
        h = (i * 73856093 ^ seed * 19349663) & 0xffff
        a = (h % 360) * math.pi / 180
        rr = spread * (0.6 + ((h >> 9) % 5) / 10)
        x, y = int(round(cx + math.cos(a) * rr)), int(round(cy + math.sin(a) * rr))
        c.dot(x, y, ENERGY[1] if i % 2 else ENERGY[0], ENERGY[5])


def fx_charge(c, s, p):
    mid = lerp(s['hf'], s['hb'], 0.5)
    orb(c, add(mid, s['fwd'], 0.8), 1.9)
    sparks(c, mid, 4, 4.0, 3)


def fx_charged(c, s, p):
    mid = lerp(s['hf'], s['hb'], 0.5)
    orb(c, add(mid, s['fwd'], 2.6), 3.4)
    sparks(c, add(mid, s['fwd'], 2.6), 6, 6.2, 7)


def fx_fire(c, s, p):
    """Clarão do disparo saindo das palmas (não é rastro: some no quadro seguinte)."""
    fwd = s['fwd']
    base = add(lerp(s['hf'], s['hb'], 0.5), fwd, 1.6)
    orb(c, base, 2.6)
    for k, (ang, ln) in enumerate(((0, 5.5), (-28, 3.6), (28, 3.6), (-55, 2.4), (55, 2.4))):
        a = math.radians(ang)
        v = (fwd[0] * math.cos(a) - fwd[1] * math.sin(a), fwd[0] * math.sin(a) + fwd[1] * math.cos(a))
        for t in np.linspace(2.0, ln, 6):
            x, y = P(*add(base, v, t))
            c.dot(x, y, ENERGY[1] if t < ln * 0.7 else ENERGY[3], ENERGY[6])


def fx_aura_glow(img, s, p):
    """Aura escura em volta do corpo, com chamas subindo (desenhada por trás do lutador)."""
    body = img[..., 3] > 0
    ring1 = dilate(body) & ~body
    ring2 = dilate(dilate(body)) & ~body & ~ring1
    out = img.copy()
    for m, col in ((ring2, ENERGY[6]), (ring1, ENERGY[4])):
        out[m] = hexc(col)
    ys, xs = np.nonzero(body)
    for x in range(int(xs.min()), int(xs.max()) + 1, 3):
        col = np.nonzero(body[:, x])[0]
        if not len(col):
            continue
        top = col.min()
        h = 2 + ((x * 7) % 4)
        for j in range(1, h + 3):
            y = top - j
            if 0 <= y < H and out[y, x, 3] == 0:
                out[y, x] = hexc(ENERGY[3] if j <= h else ENERGY[5])
    # o corpo por cima
    out[body] = img[body]
    return out


# ---------------------------------------------------------------- montagem
def ground(p):
    s = skeleton(p, L)
    low = max(s['ff'][1], s['fb'][1]) + SHOE_R
    q = dict(p)
    q['hip'] = (p['hip'][0], p['hip'][1] + (FLOOR - low))
    return q


def render_body(p):
    s = skeleton(p, L)
    c = Canvas('#0d0614')
    for fx in p['fx']:
        if fx[0] == 'behind':
            fx[1](c, s, p)
    swap = p.get('swapArms')
    if not swap:
        arm(c, s, p, 'b', back=True)
    leg(c, s, p, 'b', back=True)
    raised = p['legF'][0] > 50
    if not raised:
        leg(c, s, p, 'f', back=False)
    tm = torso_mask(s)
    hm = hood_mask(s, p)
    c.part(tm | hm, HOODIE, cast=1, bias=-0.08)
    torso_details(c, s, tm & ~hm)
    if raised:
        leg(c, s, p, 'f', back=False)
    keep = (c.img.copy(), c.tone.copy(), c.mid.copy(), c.lines.copy())
    hood_details(c, s, p, hm)
    if swap:
        arm(c, s, p, 'f', back=True)
        arm(c, s, p, 'b', back=False)
    else:
        arm(c, s, p, 'f', back=False)
    if p.get('handF') == 'pocket':
        pocket = ellipse(pocket_center(s), 2.3, 1.7) & (keep[2] >= 0)
        c.img[pocket], c.tone[pocket], c.mid[pocket], c.lines[pocket] = (keep[0][pocket], keep[1][pocket],
                                                                         keep[2][pocket], keep[3][pocket])
    for fx in p['fx']:
        if fx[0] == 'front':
            fx[1](c, s, p)
    img = c.finish()
    for fx in p['fx']:
        if fx[0] == 'glow':
            img = fx[1](img, s, p)
    return img, s


def rotate(img, k, dx=0.0):
    r = np.rot90(img, k).copy()
    ys, xs = np.nonzero(r[..., 3] > 0)
    crop = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    out = np.zeros((H, W, 4), np.uint8)
    h, w = crop.shape[:2]
    x0 = int(round(W / 2 - w / 2 + dx * SC))
    y0 = H - h
    xs0, xs1 = max(0, x0), min(W, x0 + w)
    out[max(0, y0):, xs0:xs1] = crop[max(0, -y0):, xs0 - x0:xs1 - x0]
    return out


def render(p):
    q = ground(p) if p.get('ground', True) else p
    img, s = render_body(q)
    if q.get('spin'):
        img = rotate(img, q['spin'], q.get('spinDx', 0))
    return img, s


# ---------------------------------------------------------------- poses (índice = quadro da folha original)
FRONT = lambda f: ('front', f)
GLOW = lambda f: ('glow', f)


def walk(i):
    """Andar com as mãos no bolso: 24 fases de um ciclo, quadril subindo no meio do passo."""
    t = 2 * math.pi * i / 24
    sw = math.sin(t)
    bend_f = -6 - 26 * max(0.0, math.cos(t))
    bend_b = -6 - 26 * max(0.0, -math.cos(t))
    bob = -0.45 * abs(math.cos(t))
    return pose(hip=(20.0, 23.5 + bob), lean=5, legF=(22 * sw, bend_f), legB=(-22 * sw, bend_b),
                footF=8 * max(0.0, -sw), footB=8 * max(0.0, sw),
                armF=(-24 + 3 * sw, 84), armB=(-30 - 3 * sw, 86), handF='pocket', handB='pocket')


def guard(**kw):
    base = dict(hip=(19.0, 23.5), lean=24, legF=(40, -32), legB=(-44, 20), footF=-4, footB=12,
                armF=(40, 92), armB=(20, 104))
    base.update(kw)
    return pose(**base)


def frame_poses():
    F = {}
    F[0] = pose(lean=3, armF=(-24, 84), armB=(-30, 86), handF='pocket', handB='pocket')
    F[1] = pose(lean=3, hip=(20.0, 23.8), armF=(-24, 86), armB=(-30, 88), handF='pocket', handB='pocket')
    for i in range(24):
        F[2 + i] = walk(i)
    F[26] = pose(lean=8, legF=(62, -84), legB=(-22, -44), armF=(58, 70), armB=(-34, 56), footF=-10, footB=20)
    F[27] = pose(lean=6, legF=(26, -36), legB=(-14, -28), armF=(70, 40), armB=(-40, 50), footF=10, footB=16)
    F[28] = guard()
    F[29] = guard(hip=(19.2, 23.85), armF=(50, 110), armB=(26, 116))
    F[30] = guard(armF=(40, 128), lean=11)
    F[31] = guard(hip=(21.0, 23.5), lean=18, legF=(38, -14), legB=(-38, 8), armF=(88, 2), armB=(26, 122))
    F[32] = guard(hip=(20.3, 23.5), lean=15, armF=(70, 60))
    F[33] = guard(hip=(18.6, 23.5), lean=6, armF=(40, 120), armB=(4, 128))
    F[34] = guard(hip=(21.4, 23.5), lean=22, legF=(40, -12), legB=(-40, 4), swapArms=True,
                  armB=(90, 2), armF=(24, 140))
    F[35] = guard(hip=(20.2, 23.5), lean=14, swapArms=True, armB=(66, 60), armF=(30, 126))
    F[36] = guard(hip=(19.0, 23.5), lean=-2, legF=(112, -128), legB=(-4, 6), footB=4, armF=(46, 116), armB=(20, 120))
    F[37] = guard(hip=(18.2, 23.5), lean=-24, legF=(118, -6), legB=(-8, 8), footF=-14, footB=6,
                  armF=(-30, 70), armB=(40, 96))
    F[38] = guard(hip=(18.6, 23.5), lean=-16, legF=(104, -18), legB=(-8, 8), footF=-8, footB=6,
                  armF=(-20, 70), armB=(44, 98))
    F[39] = guard(hip=(19.4, 23.5), lean=4, legF=(56, -70), legB=(-12, 10), footB=6)
    F[40] = guard(lean=6, armF=(18, 104), armB=(4, 116), handF='open', handB='open', fx=[FRONT(fx_charge)])
    F[41] = guard(lean=10, armF=(76, 26), armB=(70, 34), handF='open', handB='open', fx=[FRONT(fx_charged)])
    F[42] = guard(hip=(20.4, 23.5), lean=14, legF=(36, -16), legB=(-38, 8), armF=(90, 0), armB=(86, 4),
                  handF='open', handB='open', fx=[FRONT(fx_fire)])
    F[43] = pose(lean=-2, legF=(22, -6), legB=(-22, 6), footF=-6, footB=6, armF=(-16, 34), armB=(-26, 30),
                 head=(0.0, -0.4), fx=[GLOW(fx_aura_glow)])
    F[44] = pose(hip=(19.4, 23.5), lean=-12, head=(-0.6, 0.2), legF=(16, -6), legB=(-18, 12), footB=10,
                 armF=(36, 40), armB=(12, 46), hurt=True)
    F[45] = pose(hip=(19.0, 23.5), lean=-24, head=(-1.0, 0.4), legF=(30, -30), legB=(-10, -16), footF=10,
                 armF=(130, 30), armB=(150, 20), hurt=True)
    F[46] = pose(lean=0, legF=(12, -16), legB=(-6, -10), armF=(10, 10), armB=(-8, 12), hurt=True,
                 spin=1, spinDx=0)
    F[47] = guard(hip=(19.2, 25.5), lean=22, legF=(70, -104), legB=(-12, -70), footF=-2, footB=14,
                  armF=(40, 96), armB=(22, 106))
    F[48] = guard(hip=(17.0, 27.0), lean=30, legF=(82, -2), legB=(-64, 4), footF=-6, footB=-12,
                  armF=(36, 50), armB=(12, 86))
    return [F[i] for i in range(49)]


def old_def():
    js = ("global.window = global; global.Game = {}; require(%r); "
          "process.stdout.write(JSON.stringify(Game.sprites.hood))") % os.path.join(ROOT, 'js', 'sprites.js')
    return json.loads(subprocess.check_output(['node', '-e', js]))


def anims():
    """Animações pelo nome (para as prévias), com os quadros e tempos da definição do jogo."""
    F = frame_poses()
    od = old_def()
    return {n: [(F[f], a['durations'][i]) for i, f in enumerate(a['frames'])] for n, a in od['animations'].items()}
