import os
"""Corvo: o lutador de cabelo branco, máscara preta e olho vermelho (imagem enviada).

A cabeça (cabelo, olho, máscara) vem pixel a pixel da imagem original, na resolução
nativa (cada pixel da arte ocupava 3×3 na imagem). O corpo (casaco preto comprido
com forro e detalhes vermelhos, calça e botas) é desenhado com o rig na mesma
paleta, para ter todas as poses de luta. Quadros de 60×52, pés em y = 51.

  python3 make_corvo.py          gera assets/sprites/corvo.png e imprime os índices
  python3 make_corvo.py review   só as prévias
"""
import json
import math
import sys
from collections import deque

import numpy as np
from PIL import Image

import rig
rig.set_size(60, 52)
from rig import capsule, ellipse, poly, add, d, hexc, dilate, Canvas  # noqa: E402

W, H = rig.W, rig.H
FOOT_Y = 50.6
SRC = '/mnt/user-data/uploads/981c0f8b-image.png'
OUT = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/corvo.png'
REVIEW = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'

# ------------------------------------------------------------------ cabeça da imagem
HEAD_PAL = {
    # cabelo
    'h0': '#f6f3f3', 'h1': '#e3dede', 'h2': '#c9c5cb', 'h3': '#a6a5b2', 'h4': '#87889b', 'h5': '#66667b', 'h6': '#46444f',
    # pele
    's0': '#fff3e6', 's1': '#f8c4ac', 's2': '#e8977f', 's3': '#b97467',
    # olho e marca vermelha
    'r0': '#e0141e', 'r1': '#9e000a', 'r2': '#6e1c22', 'r3': '#a85a5a', 'r4': '#33181d',
    # máscara e contorno
    'k0': '#060509', 'k1': '#121117', 'k2': '#1f1d24', 'k3': '#2b2931',
}


def load_head():
    im = np.array(Image.open(SRC).convert('RGBA')).astype(int)
    nat = im[1::3, 1::3].copy()
    a = nat[:, :, 3]
    rgb = nat[:, :, :3]
    cand = ((rgb.min(axis=2) > 225) & (a >= 128)) | (a < 128)
    h, w = cand.shape
    bg = np.zeros_like(cand)
    q = deque()
    for y in range(h):
        for x in (0, w - 1):
            if cand[y, x]:
                bg[y, x] = True
                q.append((y, x))
    for x in range(w):
        for y in (0, h - 1):
            if cand[y, x] and not bg[y, x]:
                bg[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and cand[ny, nx] and not bg[ny, nx]:
                bg[ny, nx] = True
                q.append((ny, nx))
    frame = nat[31:80, 41:67].copy()
    fbg = bg[31:80, 41:67]
    head = frame[0:17, 3:26].copy()
    hbg = fbg[0:17, 3:26]
    pal = {k: np.array(hexc(v)[:3], int) for k, v in HEAD_PAL.items()}
    keys = list(pal)
    arr = np.array([pal[k] for k in keys])
    out = np.zeros((17, 23, 4), np.uint8)
    for y in range(17):
        for x in range(23):
            if hbg[y, x]:
                continue
            c = head[y, x, :3]
            # distância com peso para o vermelho não virar cinza
            dd = ((arr - c) ** 2 * np.array([1.2, 1.0, 0.8])).sum(axis=1)
            k = keys[int(np.argmin(dd))]
            out[y, x] = hexc(HEAD_PAL[k])
    # a gola da máscara (linha de baixo) fica só no meio
    for x in range(23):
        if x < 8 or x > 17:
            if out[16, x, 3] and out[16, x, :3].sum() < 120:
                pass
    return out


HEAD = load_head()
HEAD_ANCHOR = (13.5, 16.0)   # ponto do pescoço dentro da imagem da cabeça
EYE = (15, 12)               # olho vermelho (coordenadas da cabeça)


def head_variant(kind):
    img = HEAD.copy()
    if kind == 'glow':
        img[12, 15] = hexc('#ff4848')
        img[13, 15] = hexc('#ff2020')
        img[12, 16] = hexc('#ff9a9a') if img[12, 16, 3] else img[12, 16]
    elif kind == 'hurt':
        # olho apertado: o vermelho vira um traço escuro
        img[12, 15] = hexc('#6e1c22')
        img[13, 15] = hexc('#33181d')
    return img


def rotate_stamp(img, ang, anchor):
    """Gira a cabeça (vizinho mais próximo) em volta do pescoço. ang em graus (horário)."""
    if abs(ang) < 0.5:
        return img, anchor
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    h, w = img.shape[:2]
    ax, ay = anchor
    pad = 8
    out = np.zeros((h + pad * 2, w + pad * 2, 4), np.uint8)
    for y in range(out.shape[0]):
        for x in range(out.shape[1]):
            # ponto de destino relativo ao âncora (centro do pixel)
            dx = x + 0.5 - (ax + pad)
            dy = y + 0.5 - (ay + pad)
            sx = ca * dx + sa * dy + ax
            sy = -sa * dx + ca * dy + ay
            ix, iy = int(math.floor(sx)), int(math.floor(sy))
            if 0 <= ix < w and 0 <= iy < h and img[iy, ix, 3]:
                out[y, x] = img[iy, ix]
    return out, (ax + pad, ay + pad)


def paste(dst, src, x0, y0):
    h, w = src.shape[:2]
    for y in range(h):
        ty = y0 + y
        if ty < 0 or ty >= dst.shape[0]:
            continue
        for x in range(w):
            tx = x0 + x
            if 0 <= tx < dst.shape[1] and src[y, x, 3]:
                dst[ty, tx] = src[y, x]


# ------------------------------------------------------------------ corpo
C = {
    'outline': '#07060a', 'inner': '#2c2933',
    'coat': ('#46414f', '#1f1d25', '#111015'),
    'coatB': ('#2b2832', '#16141a', '#0c0b0f'),
    'lining': ('#e0303a', '#a3212b', '#6a1820'),
    'pants': ('#33303a', '#1a181e', '#0e0d11'),
    'pantsB': ('#211f26', '#131116', '#0a090c'),
    'boot': ('#3b3843', '#19171d', '#0a090d'),
    'bootB': ('#26232b', '#121015', '#08070a'),
    'skin': ('#fde6d6', '#f2bfa8', '#c98a73'),
    'skinB': ('#e8c4b2', '#d9a891', '#a8705e'),
    'cuff': ('#d8323a', '#9a1f28', '#5e141a'),
    'zip': '#a3212b', 'zipHi': '#e0303a', 'belt': '#0b0a0e', 'buckle': '#8e8a96',
}
LEN = {'torso': 12.6, 'head': 1.0, 'upper': 6.8, 'fore': 6.2, 'thigh': 7.9, 'shin': 7.7, 'foot': 3.3}
THICK = {'thigh': 2.7, 'shin': 2.2, 'upper': 2.4, 'fore': 2.0}
CHESTW, HIPW = 6.0, 5.0

BASE = {
    'hip': (30.0, 33.5), 'lean': 4, 'tilt': 0, 'head': (0.0, 0.0),
    'armF': (25, 70), 'armB': (-15, 60), 'legF': (14, -8), 'legB': (-14, 4),
    'handF': 'fist', 'handB': 'fist', 'footF': 0, 'footB': 0,
    'coat': 0.0, 'flutter': 0.0, 'face': 'normal', 'fx': [], 'headRot': None,
}


def pose(**kw):
    p = dict(BASE)
    p.update(kw)
    return p


def skel(p):
    L = LEN
    hip = p['hip']
    lean = p['lean']
    chest = add(hip, d(180 - lean), L['torso'])
    neck = add(chest, d(180 - lean), 1.4)
    sf = add(chest, d(90 - lean), 1.6)
    sb = add(chest, d(-90 - lean), 2.6)
    sf = (sf[0], sf[1] + 2.0)
    sb = (sb[0], sb[1] + 1.8)
    ef = add(sf, d(p['armF'][0]), L['upper'])
    hf = add(ef, d(p['armF'][0] + p['armF'][1]), L['fore'])
    eb = add(sb, d(p['armB'][0]), L['upper'])
    hb = add(eb, d(p['armB'][0] + p['armB'][1]), L['fore'])
    hpf = (hip[0] + 1.3, hip[1])
    hpb = (hip[0] - 1.3, hip[1])
    kf = add(hpf, d(p['legF'][0]), L['thigh'])
    ff = add(kf, d(p['legF'][0] + p['legF'][1]), L['shin'])
    kb = add(hpb, d(p['legB'][0]), L['thigh'])
    fb = add(kb, d(p['legB'][0] + p['legB'][1]), L['shin'])
    return dict(hip=hip, chest=chest, neck=neck, sf=sf, sb=sb, ef=ef, hf=hf, eb=eb, hb=hb,
                hpf=hpf, hpb=hpb, kf=kf, ff=ff, kb=kb, fb=fb)


def grounded(p):
    s = skel(p)
    low = max(s['ff'][1], s['fb'][1])
    p = dict(p)
    p['hip'] = (p['hip'][0], p['hip'][1] + (FOOT_Y - low))
    return p


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def render(p):
    s = skel(p)
    lean = p['lean']
    up = d(180 - lean)
    fwd = d(90 - lean)
    back = d(-90 - lean)
    swing = p['coat']
    fl = p['flutter']

    # ---------------- camada de trás e corpo
    c = Canvas(C['outline'])
    for fx in p['fx']:
        if fx[0] == 'behind':
            fx[1](c, s)

    # saia do casaco: painel de trás (atrás das pernas). swing > 0 abre para trás
    def panel(top_a, top_b, ang, length, widen=0.0):
        dv = d(180 + ang - lean * 0.6)  # 0 = reto para baixo, + para trás
        dv = (-dv[0] if False else dv[0], dv[1])
        bot_a = (top_a[0] + dv[0] * length - widen, top_a[1] - dv[1] * length)
        bot_b = (top_b[0] + dv[0] * length + widen * 0.3, top_b[1] - dv[1] * length)
        return poly([top_a, top_b, bot_b, bot_a])
    hipU = add(s['hip'], up, 1.4)
    back_ang = 8 + swing + fl * 2
    bp = panel(add(hipU, back, HIPW + 0.3), add(hipU, fwd, 1.5), back_ang, 11.5 + abs(swing) * 0.05, widen=1.0 + swing * 0.05)
    c.part(bp, C['coatB'], light_rim=False)
    if swing > 10:
        # forro vermelho aparece na borda da aba que abriu
        edge = bp & ~rig.shift(bp, 1, 0) & ~rig.shift(bp, 0, -1)
        c.part(edge | (bp & ~rig.shift(bp, 0, -1) & ~rig.shift(bp, 0, -2)), C['lining'], light_rim=False)

    # braço de trás
    def arm(sh, el, hand, back_side, style):
        k = 0.88 if back_side else 1.0
        sleeve = C['coatB'] if back_side else C['coat']
        cv = c if back_side else front
        cv.part(capsule(sh, el, THICK['upper'] * k) | capsule(el, lerp(el, hand, 0.78), THICK['fore'] * k), sleeve,
                inner=None if back_side else C['inner'])
        cuff_a = lerp(el, hand, 0.62)
        cuff_b = lerp(el, hand, 0.84)
        cv.part(capsule(cuff_a, cuff_b, THICK['fore'] * k + 0.25), C['cuff'], light_rim=False)
        r = 1.65 if style == 'fist' else 1.35
        cv.part(ellipse(hand, r, r), C['skinB'] if back_side else C['skin'], inner=None if back_side else C['inner'], light_rim=False)

    front = Canvas(C['outline'])
    arm(s['sb'], s['eb'], s['hb'], True, p['handB'])

    def leg(hj, knee, foot, back_side, fa):
        k = 0.9 if back_side else 1.0
        c.part(capsule(hj, knee, THICK['thigh'] * k) | capsule(knee, foot, THICK['shin'] * k),
               C['pantsB'] if back_side else C['pants'], inner=None if back_side else C['inner'])
        tipf = add(foot, d(90 + fa), LEN['foot'])
        c.part(capsule((foot[0] - 0.8, foot[1] - 0.2), tipf, 1.35) | capsule(foot, lerp(knee, foot, 0.72), THICK['shin'] * k + 0.25),
               C['bootB'] if back_side else C['boot'], inner=None if back_side else C['inner'], light_rim=False)

    leg(s['hpb'], s['kb'], s['fb'], True, p['footB'])

    # tronco (casaco)
    hl, hr = add(s['hip'], back, HIPW), add(s['hip'], fwd, HIPW)
    cl, cr = add(s['chest'], back, CHESTW), add(s['chest'], fwd, CHESTW - 0.4)
    torso = poly([cl, cr, hr, hl]) | capsule(s['chest'], s['hip'], CHESTW - 0.6)
    c.part(torso, C['coat'], band=True)
    # zíper vermelho (um pouco à frente do meio, como na imagem)
    za = add(add(s['chest'], fwd, 1.6), up, 1.0)
    zb = add(s['hip'], fwd, 1.9)
    c.flat(capsule(za, lerp(za, zb, 0.62), 0.45), C['zip'])
    c.px(*lerp(za, zb, 0.18), C['zipHi'])
    # cinto escuro com fivela
    bl, br = add(s['hip'], back, HIPW + 0.2), add(s['hip'], fwd, HIPW + 0.2)
    c.flat(poly([add(bl, up, 1.8), add(br, up, 1.8), add(br, up, 0.4), add(bl, up, 0.4)]), C['belt'])
    bk = add(add(s['hip'], fwd, 1.2), up, 1.1)
    c.px(bk[0], bk[1], C['buckle'])

    leg(s['hpf'], s['kf'], s['ff'], False, p['footF'])

    # painel da frente: acompanha a coxa da frente só até certo ponto (no chute a perna sai pela abertura)
    lf = p['legF'][0]
    front_ang = max(-28, min(30, -lf * 0.55)) - fl * 1.5
    fp = panel(add(hipU, fwd, HIPW + 0.4), add(hipU, back, 1.2), front_ang, 10.5, widen=-0.5)
    c.part(fp, C['coat'], inner=C['inner'])
    if lf > 55:
        edge = fp & ~rig.shift(fp, 0, -1)
        c.part(edge, C['lining'], light_rim=False)

    body = c.finish()

    # ---------------- cabeça (imagem original)
    face = p['face']
    hv = head_variant(face)
    rot = p['headRot'] if p['headRot'] is not None else -lean * 0.35 + p['tilt']
    if abs(rot) >= 80:
        k = int(round(rot / 90.0)) % 4
        img = np.rot90(hv, k=-k if rot > 0 else (4 - k) % 4).copy() if False else hv
    img, anc = rotate_stamp(hv, rot, HEAD_ANCHOR)
    nx, ny = s['neck']
    hx = int(round(nx - anc[0] + p['head'][0]))
    hy = int(round(ny - anc[1] + p['head'][1] + 0.6))
    out = body.copy()
    paste(out, img, hx, hy)

    # ---------------- braço da frente por cima de tudo
    arm(s['sf'], s['ef'], s['hf'], False, p['handF'])
    for fx in p['fx']:
        if fx[0] == 'front':
            fx[1](front, s)
    farm = front.finish()
    a = farm[:, :, 3] > 0
    out[a] = farm[a]
    for fx in p['fx']:
        if fx[0] == 'glow':
            fx[1](out, s, (hx, hy))
    return out


def preview(frames, name, scale=6):
    n = len(frames)
    o = Image.new('RGBA', (n * (W * scale + 6), H * scale), (70, 92, 128, 255))
    for i, f in enumerate(frames):
        im = Image.fromarray(f).resize((W * scale, H * scale), Image.NEAREST)
        o.alpha_composite(im, (i * (W * scale + 6), 0))
    o.save(REVIEW + name)


if __name__ == '__main__':
    G = lambda **k: grounded(pose(**k))
    test = [
        G(),
        G(lean=8, armF=(58, 92), armB=(36, 110), legF=(26, -12), legB=(-24, 6), coat=6),
        G(lean=14, armF=(88, 4), armB=(24, 100), legF=(30, -12), legB=(-28, 6), coat=10),
        G(lean=-14, armF=(40, 50), armB=(-70, 40), legF=(98, -6), legB=(-4, 0), coat=24),
        G(lean=-16, tilt=-14, armF=(-30, 40), armB=(-50, 40), legF=(18, -10), legB=(-26, 4), face='hurt'),
    ]
    preview([render(p) for p in test], 'corvo_test.png')


# ================================================================== poses e folha
def fx_eyeflare(length=6, color='#ff3030', core='#ffd0d0'):
    """Rastro vermelho saindo do olho (Olho Rubro)."""
    def f(img, s, hp):
        ex, ey = hp[0] + EYE[0], hp[1] + EYE[1]
        for i in range(1, length + 1):
            x = ex - i
            y = ey + (1 if i > length * 0.6 else 0)
            if 0 <= x < W and 0 <= y < H:
                img[y, x] = hexc(color if i > 1 else core)
        if 0 <= ex + 1 < W:
            img[ey, ex + 1] = hexc(core)
    return ('glow', f)


def fx_aura(color, color2):
    def f(img, s, hp):
        a = img[:, :, 3] > 0
        ring = dilate(a) & ~a
        ys, xs = np.nonzero(ring)
        for y, x in zip(ys, xs):
            img[y, x] = hexc(color if (x + y) % 3 else color2)
    return ('glow', f)


def fx_kunai(where):
    """Kunai na mão (lâmina cinza e fita vermelha)."""
    def f(c, s):
        x, y = s[where]
        for i in range(4):
            c.px(x + 1 + i, y - 1 - i * 0.5, '#c9c6d2' if i < 3 else '#ffffff', occupy=False)
        c.px(x - 1, y + 1, '#d8323a', occupy=False)
        c.px(x - 2, y + 2, '#a3212b', occupy=False)
    return ('front', f)


def fx_glowhand(where, a='#ffffff', b='#ff4a4a'):
    """Mão acesa (energia copiada)."""
    def f(c, s):
        x, y = s[where]
        for dx, dy in ((0, -2), (2, 0), (0, 2), (-2, 0), (1, -1), (-1, 1)):
            c.px(x + dx, y + dy, b, occupy=False)
        c.px(x, y, a, occupy=False)
    return ('front', f)


def walk_cycle(n=8, stride=24):
    out = []
    for i in range(n):
        t = i / n * 2 * math.pi
        a = stride * math.sin(t)
        b = stride * math.sin(t + math.pi)
        kf = -6 - 24 * max(0.0, math.cos(t))
        kb = -6 - 24 * max(0.0, math.cos(t + math.pi))
        p = pose(lean=8, legF=(a + 4, kf), legB=(b + 4, kb),
                 armF=(-20 * math.sin(t) + 14, 38), armB=(20 * math.sin(t) - 8, 40),
                 coat=6 + 3 * math.sin(t * 2), flutter=math.sin(t) * 1.0)
        p = grounded(p)
        p['hip'] = (p['hip'][0], p['hip'][1] - 0.8 * abs(math.sin(t)))
        out.append(p)
    return out


def corvo_poses():
    G = lambda **k: grounded(pose(**k))
    A = {}
    stance = dict(lean=9, armF=(58, 100), armB=(40, 112), legF=(28, -12), legB=(-26, 6), coat=5)
    A['idle'] = [G(lean=3, armF=(10, 26), armB=(-8, 22), legF=(10, -4), legB=(-10, 2), coat=2),
                 G(lean=4, armF=(12, 30), armB=(-6, 26), legF=(10, -5), legB=(-10, 2), head=(0, 0.6), coat=3, flutter=0.6)]
    A['stance'] = [G(**stance), G(**dict(stance, armF=(56, 104), head=(0, 0.6), coat=7, flutter=0.8))]
    A['walk'] = walk_cycle()
    A['jump'] = [pose(hip=(30, 30), lean=8, legF=(74, -124), legB=(28, -98), armF=(66, 70), armB=(-40, 60), coat=16, flutter=-1)]
    A['fall'] = [pose(hip=(30, 31), lean=3, legF=(24, -28), legB=(-12, -14), armF=(96, 30), armB=(-66, 34), coat=-6, flutter=1.5)]
    A['block'] = [G(lean=-6, armF=(124, 86), armB=(104, 100), legF=(22, -12), legB=(-26, 8), head=(-0.5, 0.8), coat=3)]
    A['crouch'] = [G(lean=20, armF=(64, 92), armB=(40, 104), legF=(82, -130), legB=(30, -114), head=(0.5, 0.6), coat=-4)]
    A['hurt'] = [G(lean=-16, tilt=-12, armF=(-30, 40), armB=(-50, 40), legF=(18, -10), legB=(-26, 4), head=(-0.6, 0.4), face='hurt', coat=10)]
    A['hurtHeavy'] = [G(lean=-28, tilt=-20, armF=(-58, 20), armB=(-74, 20), legF=(28, -16), legB=(-20, 2), head=(-1, 0.6), face='hurt', coat=16)]
    A['knockFly'] = [pose(hip=(31, 34), lean=-58, tilt=-12, armF=(-150, 30), armB=(-170, 20), legF=(64, -30), legB=(40, -20), face='hurt', coat=20, flutter=2)]
    A['lie'] = [pose(hip=(37, 45.4), lean=-90, headRot=-90, head=(0, -2.4), armF=(-112, 20), armB=(-80, -6), legF=(90, -2), legB=(84, -6), face='hurt', coat=0)]
    A['getup'] = [G(lean=36, armF=(22, 10), armB=(10, 20), legF=(82, -140), legB=(10, -120), coat=-6), A['stance'][0]]
    A['dizzy'] = [G(lean=-6, tilt=-14, armF=(-10, 24), armB=(-20, 24), legF=(10, -6), legB=(-12, 4), face='hurt', coat=4),
                  G(lean=8, tilt=12, armF=(10, 34), armB=(-10, 24), legF=(14, -8), legB=(-8, 2), face='hurt', coat=6)]
    # vitória: mão na frente da máscara, olho aceso
    A['win'] = [G(lean=0, armF=(150, 152), armB=(-14, 30), legF=(14, -5), legB=(-14, 3), face='glow', coat=4, fx=[fx_eyeflare(5)]),
                G(lean=1, armF=(150, 152), armB=(-14, 30), legF=(14, -5), legB=(-14, 3), face='glow', coat=8, flutter=1.2, fx=[fx_eyeflare(8)])]
    # golpes: soco rápido, golpe de mão em faca e chute alto giratório
    A['jab'] = [G(lean=10, armF=(42, 110), armB=(36, 112), legF=(28, -12), legB=(-26, 6), coat=5),
                G(lean=16, armF=(88, 4), armB=(26, 104), legF=(30, -12), legB=(-28, 6), coat=8),
                G(lean=12, armF=(66, 56), armB=(36, 112), legF=(28, -12), legB=(-26, 6), coat=6)]
    A['cross'] = [G(lean=4, armF=(30, 120), armB=(50, 96), legF=(22, -10), legB=(-26, 6), coat=4),
                  G(lean=22, armF=(92, -4), armB=(10, 60), legF=(40, -14), legB=(-32, 8), handF='open', coat=14),
                  G(lean=16, armF=(74, 26), armB=(18, 70), legF=(36, -14), legB=(-30, 8), handF='open', coat=10)]
    A['kick'] = [G(lean=-6, armF=(64, 80), armB=(-30, 70), legF=(44, -96), legB=(-4, 2), coat=10),
                 G(lean=-22, armF=(34, 60), armB=(-80, 40), legF=(104, 6), legB=(-2, 0), coat=26),
                 G(lean=-18, armF=(40, 60), armB=(-70, 40), legF=(98, -4), legB=(-2, 0), coat=22),
                 G(**dict(stance, coat=10))]
    A['airKick'] = [pose(hip=(30, 30), lean=10, armF=(70, 60), armB=(-50, 50), legF=(74, -120), legB=(28, -100), coat=14),
                    pose(hip=(30, 30), lean=-8, armF=(40, 50), armB=(-70, 40), legF=(66, -8), legB=(20, -90), coat=24)]
    A['grab'] = [G(lean=14, armF=(84, 18), armB=(74, 28), legF=(32, -12), legB=(-24, 6), handF='open', handB='open', coat=8),
                 G(lean=6, armF=(60, 82), armB=(50, 92), legF=(28, -10), legB=(-24, 6), coat=6)]
    # Kunai Rubra: puxa a kunai atrás da cabeça e arremessa
    A['kunai'] = [G(lean=-4, armF=(160, -50), armB=(60, 60), legF=(26, -10), legB=(-26, 6), coat=6, fx=[fx_kunai('hf')]),
                  G(lean=18, armF=(96, -4), armB=(10, 50), legF=(36, -14), legB=(-30, 8), handF='open', coat=14),
                  G(lean=12, armF=(70, 30), armB=(20, 70), legF=(32, -12), legB=(-28, 6), handF='open', coat=10)]
    # Leitura (contra-ataque): postura com o olho aceso; corte depois de aparecer atrás
    A['counter'] = [G(lean=-2, armF=(118, 128), armB=(16, 40), legF=(30, -14), legB=(-26, 6), face='glow', coat=8, fx=[fx_eyeflare(4)]),
                    G(lean=-3, armF=(120, 130), armB=(16, 40), legF=(30, -14), legB=(-26, 6), face='glow', coat=12, flutter=1, fx=[fx_eyeflare(9)])]
    A['slash'] = [G(lean=26, armF=(40, 130), armB=(20, 60), legF=(52, -40), legB=(-34, 10), coat=18, face='glow'),
                  G(lean=26, armF=(98, -6), armB=(-10, 40), legF=(44, -16), legB=(-38, 10), handF='open', coat=26, face='glow', fx=[fx_eyeflare(10)]),
                  G(lean=14, armF=(128, 10), armB=(-6, 40), legF=(40, -14), legB=(-34, 8), handF='open', coat=16)]
    # golpes copiados (poses genéricas): mão para a frente, mão para cima, mão no chão, gancho
    A['charge'] = [G(lean=6, armF=(30, 120), armB=(20, 120), legF=(26, -12), legB=(-26, 6), coat=6, fx=[fx_glowhand('hf')])]
    A['charged'] = [G(lean=6, armF=(30, 120), armB=(20, 120), legF=(26, -12), legB=(-26, 6), coat=9, flutter=1, fx=[fx_glowhand('hf'), fx_aura('#ff4a4a', '#ffffff')])]
    A['push'] = [G(lean=4, armF=(40, 110), armB=(30, 110), legF=(26, -12), legB=(-26, 6), coat=6),
                 G(lean=14, armF=(90, 0), armB=(82, 8), legF=(34, -14), legB=(-30, 8), handF='open', handB='open', coat=14, face='glow'),
                 G(lean=10, armF=(78, 24), armB=(70, 30), legF=(32, -12), legB=(-28, 6), handF='open', handB='open', coat=10)]
    A['raise'] = [G(lean=-4, armF=(172, 6), armB=(30, 100), legF=(26, -10), legB=(-26, 6), handF='open', coat=8, face='glow', fx=[fx_glowhand('hf')]),
                  G(lean=12, armF=(98, 0), armB=(30, 100), legF=(30, -12), legB=(-28, 6), handF='open', coat=12)]
    A['ground'] = [G(lean=26, armF=(64, 40), armB=(30, 60), legF=(52, -74), legB=(-20, -10), coat=4, face='glow', fx=[fx_glowhand('hf')]),
                   G(lean=44, armF=(40, -10), armB=(20, 40), legF=(66, -100), legB=(-16, -20), handF='open', coat=0)]
    A['rise'] = [G(lean=24, armF=(50, 120), armB=(30, 100), legF=(60, -90), legB=(-10, -40), coat=4),
                 G(lean=-6, armF=(168, -10), armB=(-30, 60), legF=(30, -50), legB=(-10, -10), coat=-10, face='glow'),
                 pose(hip=(30, 31), lean=-4, armF=(172, -4), armB=(-40, 60), legF=(40, -90), legB=(10, -60), coat=-14, face='glow'),
                 pose(hip=(30, 31), lean=4, legF=(24, -30), legB=(-12, -14), armF=(96, 30), armB=(-66, 34), coat=-6)]
    A['vanish'] = [G(lean=22, armF=(30, 60), armB=(10, 60), legF=(60, -100), legB=(10, -60), coat=-2, face='glow'),
                   G(lean=10, armF=(40, 60), armB=(20, 60), legF=(30, -20), legB=(-20, 0), coat=12, fx=[fx_aura('#ff4a4a', '#2a0a10')])]
    # super (Revoada) e sinal de mão do domínio
    A['superPose'] = [G(lean=-4, armF=(150, 30), armB=(-150, -30), legF=(24, -8), legB=(-24, 6), coat=20, flutter=2, face='glow',
                        fx=[fx_eyeflare(7), fx_aura('#ff3030', '#ffffff')]),
                      G(lean=-6, armF=(155, 24), armB=(-155, -24), legF=(24, -8), legB=(-24, 6), coat=26, flutter=-1, face='glow',
                        fx=[fx_eyeflare(10), fx_aura('#a3212b', '#ffd0d0')])]
    A['domain'] = [G(lean=0, armF=(118, 110), armB=(104, 120), legF=(18, -6), legB=(-18, 4), coat=10, flutter=1, face='glow',
                     fx=[fx_eyeflare(8), fx_aura('#ff3030', '#ffffff')])]
    # rasteira: joelho de trás no chão, perna da frente varrendo, casaco abrindo (forro vermelho)
    A['sweep'] = [pose(hip=(27.0, 44.4), lean=30, armF=(66, 34), armB=(-6, 10), legF=(75, 0), legB=(-60, 138), coat=24, flutter=1.5)]
    return A


def build():
    A = corvo_poses()
    frames, index = [], {}
    for name, plist in A.items():
        index[name] = []
        for p in plist:
            img = render(p)
            for i, f in enumerate(frames):
                if np.array_equal(f, img):
                    index[name].append(i)
                    break
            else:
                index[name].append(len(frames))
                frames.append(img)
    return np.concatenate(frames, axis=1), index, frames
