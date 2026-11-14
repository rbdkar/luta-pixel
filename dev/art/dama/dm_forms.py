import os
"""Dama: lutadora de cabelo cacheado volumoso com franja, moletom rosa, calça jeans escura e tênis.

Desenhada no rig de pixel art do Ademoir (ad_rig2): quadros de 96×64, pés na linha de baixo, corpo
centrado em x = 48. A cabeça é desenhada por código: rosto, franja de cachos, a massa de cachos
caindo até o peito (silhueta "fofa" de bolinhas) e a textura de cachos (pequenos "c" claros).
"""
import math
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ademoir'))
from ad_rig2 import (Canvas, W, H, SC, capsule, ellipse, poly, add, d, shift, dilate, hexc, lerp, unit,
                     skeleton, pose)

C = {
    'outline': '#1c1216', 'inner': '#3a2228',
    'skin': ('#e2b496', '#c9987a', '#a8765c', '#7a5240'),
    'skinB': ('#c9987a', '#a8765c', '#875a45'),
    'hair': ('#8e6c58', '#4c3830', '#2e2220', '#1b1312'),
    'hairB': ('#47352f', '#2e2220', '#1b1312'),
    'sweat': ('#ffe6ec', '#f2c4cf', '#d99aab', '#b8798c'),
    'sweatB': ('#e8b6c2', '#cc93a3', '#a97284'),
    'cuff': '#cf93a4',
    'jeans': ('#3d4f78', '#25324f', '#172036'),
    'jeansB': ('#2a3858', '#1a2440', '#10172a'),
    'shoe': ('#4a4652', '#2c2832', '#18161c'),
    'sole': '#ece6e8',
    'eye': '#2a1a14', 'eyeHi': '#f6efe8', 'mouth': '#93564a', 'blush': '#d88f80',
    'print': ('#2a2228', '#f4ede8', '#e05a7e'),
}
L_DAMA = dict(torso=9.0, neck=1.0, shoulder=2.3, upper=4.7, fore=4.4, hipw=2.6, thigh=5.6, shin=5.5, foot=3.2)
T_DAMA = dict(upper=1.95, fore=1.75, thigh=2.05, shin=1.8, hand=1.35, chest=3.9, hip=3.3)
SHOE_R = 1.2


def _shoe(c, ankle, ang, back):
    tones = C['shoe']
    tip = add(ankle, d(90 + ang), L_DAMA['foot'])
    heel = add(ankle, d(90 + ang), -1.0)
    m = capsule(heel, tip, 1.2) | capsule((ankle[0], ankle[1] - 0.6), heel, 0.95)
    c.part(m, tones if not back else ('#38343e', '#24202a', '#141218'), inner=None if back else C['inner'], light_rim=True)
    sole = m & ~shift(m, 0, -1)
    c.img[sole] = hexc(C['sole'] if not back else '#b9b1b4')


def _bumps(center, rx, ry, n, r, rot=0.0, start=0.0, end=2 * math.pi):
    """Bolinhas na borda de uma elipse: a silhueta fofa dos cachos."""
    m = np.zeros((H, W), bool)
    for k in range(n):
        a = start + (end - start) * (k + 0.5) / n
        x = center[0] + math.cos(a + rot) * rx
        y = center[1] + math.sin(a + rot) * ry
        m |= ellipse((x, y), r, r)
    return m


def _curl_texture(c, mask, seed=0, light_dir=(-0.6, -0.8), center=None):
    """Cachos: pequenos anéis (um "c" claro com o miolo escuro) numa grade desencontrada de 3 px. No lado
    iluminado (cima/trás) o anel é mais claro; embaixo fica só o miolo escuro."""
    A, B, Cc, D = (hexc(t) for t in C['hair'])
    ys, xs = np.nonzero(mask)
    if not len(ys):
        return
    cy, cx = (center[1], center[0]) if center else (ys.mean(), xs.mean())
    span = max(4.0, (ys.max() - ys.min()) / 2)
    for gy in range(int(ys.min()) - 3, int(ys.max()) + 3, 3):
        row = (gy // 3) % 2
        for gx in range(int(xs.min()) - 3, int(xs.max()) + 3, 3):
            h = (gx * 73856093 ^ gy * 19349663 ^ seed * 83492791) & 0xffff
            x = gx + row + (h % 2)
            y = gy + ((h >> 3) % 2)
            if not (1 <= x < W - 2 and 0 <= y < H - 2) or not mask[y, x]:
                continue
            lit = ((x - cx) * light_dir[0] + (y - cy) * light_dir[1]) / span
            hi = A if lit > 0.1 else B
            # o anel: luz em cima, lados médios e o miolo escuro
            if mask[y, x + 1]:
                c.img[y, x] = hi
                c.img[y, x + 1] = hi if lit > 0.45 else B
            if mask[y + 1, x]:
                c.img[y + 1, x] = D if lit < 0.6 else Cc
            if x - 1 >= 0 and mask[y + 1, x - 1] and lit > -0.2:
                c.img[y + 1, x - 1] = B


def draw_head(c, s, p, behind):
    """behind=True: a massa de cachos atrás dos ombros; False: topo, rosto, franja e cachos da frente."""
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    hc = add(add(s['neck'], up, 4.4), fwd, 0.4)
    hc = (hc[0] + p['head'][0], hc[1] + p['head'][1])
    s['headC'] = hc
    fl = p.get('flutter', 0.0)
    hair_t = C['hair'][1:]
    if behind:
        top = add(add(hc, up, 1.2), fwd, -1.8)
        tail_c = add(add(hc, down, 4.6), fwd, -2.8 - fl * 1.5)
        mass = ellipse(top, 6.4, 5.4) | ellipse(tail_c, 4.6, 4.2)
        mass |= poly([add(top, fwd, -6.0), add(top, fwd, 3.0), add(tail_c, fwd, 3.6), add(tail_c, fwd, -4.4)])
        mass |= _bumps(tail_c, 4.4, 4.0, 9, 1.5, start=math.pi * 0.05, end=math.pi * 1.15)
        mass |= _bumps(top, 6.2, 5.2, 8, 1.5, start=math.pi * 0.7, end=math.pi * 1.3)
        c.part(mass, ('#47352f', '#2e2220', '#1b1312'), band=True, light_rim=False)
        _curl_texture(c, mass & ~dilate(~mass), seed=1, center=hc)
        return
    face_c = add(add(hc, fwd, 1.3), down, 1.0)
    # 1) cabelo atrás do rosto: topo volumoso e o lado de trás caindo até o ombro
    crown_c = add(add(hc, up, 1.6), fwd, -0.9)
    crown = ellipse(crown_c, 6.2, 4.8) | _bumps(crown_c, 6.0, 4.6, 11, 1.55, start=math.pi * 0.95, end=math.pi * 2.05)
    side_c = add(add(hc, fwd, -3.4), down, 2.6)
    side = ellipse(side_c, 3.4, 5.0) | _bumps(side_c, 3.2, 4.8, 7, 1.5, start=math.pi * 0.35, end=math.pi * 1.45)
    c.part(crown | side, C['hair'][:3], light_rim=True)
    _curl_texture(c, (crown | side) & ~dilate(~(crown | side)), seed=3, center=hc)
    # 2) cacho do lado de lá: aparece além da bochecha e cai até o ombro
    lt = add(add(face_c, fwd, 2.6), up, 2.0)
    lb = add(add(face_c, fwd, 2.6 - fl), down, 4.2)
    lock = capsule(lt, lb, 1.3) | _bumps(lerp(lt, lb, 0.55), 1.3, 3.2, 4, 1.15, start=-0.5 * math.pi, end=0.5 * math.pi)
    c.part(lock, C['hair'][:3], light_rim=True)
    _curl_texture(c, lock & ~dilate(~lock), seed=7, center=hc)
    # 3) rosto
    face = ellipse(face_c, 3.6, 4.0) | ellipse(add(face_c, down, 1.6), 2.6, 2.6)
    c.part(face, C['skin'][:3], inner=C['inner'], light_rim=True)
    e1 = add(add(face_c, fwd, 1.6), up, 0.2)
    e0 = add(add(face_c, fwd, -1.3), up, 0.2)
    if p.get('blink') or p.get('hurt'):
        c.px(e1[0], e1[1] + 1, C['eye']); c.px(e1[0] + 1, e1[1] + 1, C['eye'])
        c.px(e0[0], e0[1] + 1, C['eye'])
    else:
        for e, hi in ((e1, True), (e0, False)):
            c.px(e[0], e[1], C['eye']); c.px(e[0], e[1] + 1, C['eye'])
            if hi:
                c.px(e[0] + 1, e[1], C['eyeHi'])
    nose = add(add(face_c, fwd, 3.0), down, 1.0)
    c.px(nose[0], nose[1], C['skin'][2])
    m = add(add(face_c, fwd, 1.0), down, 2.6)
    if p.get('shout'):
        c.px(m[0], m[1], C['eye']); c.px(m[0] + 1, m[1], C['eye']); c.px(m[0], m[1] + 1, C['mouth'])
    else:
        c.px(m[0], m[1], C['mouth']); c.px(m[0] + 1, m[1], C['mouth'])
    ch = add(add(face_c, fwd, -0.6), down, 1.4)
    c.px(ch[0], ch[1], C['blush'])
    # 4) franja de cachos sobre a testa (para logo acima das sobrancelhas)
    fr_c = add(add(hc, up, 1.9), fwd, 1.0)
    fringe = ellipse(fr_c, 4.6, 1.9) | _bumps(add(fr_c, down, 0.7), 4.0, 1.2, 5, 1.2, start=0.05 * math.pi, end=0.95 * math.pi)
    fringe &= ~ellipse(add(face_c, down, 0.9), 4.0, 2.9)
    ring = dilate(fringe) & ~fringe & face
    c.part(fringe, C['hair'][:3], light_rim=True)
    c.img[ring & ~fringe] = hexc(C['skin'][3])
    _curl_texture(c, fringe & ~dilate(~fringe), seed=5, center=hc)


def _arm(c, s, p, side, back):
    """Braço com a manga larga do moletom, punho canelado e a mão (fechada ou aberta)."""
    T = T_DAMA
    sh, el, ha = s['s' + side], s['e' + side], s['h' + side]
    k = 0.92 if back else 1.0
    arm = capsule(sh, el, T['upper'] * k) | capsule(el, ha, T['fore'] * k)
    if back:
        c.part(arm, C['sweatB'])
    else:
        c.part(arm, C['sweat'][:3], inner=C['inner'])
    cuff = capsule(lerp(el, ha, 0.78), lerp(el, ha, 0.96), T['fore'] * k)
    c.img[cuff & arm] = hexc('#b98395' if back else C['cuff'])
    tones = C['skinB'] if back else C['skin'][:3]
    inner = None if back else C['inner']
    if p.get('hand' + side.upper(), 'fist') == 'open':
        u = unit(el, ha)
        c.part(capsule(ha, add(ha, u, 1.6), 1.0), tones, inner=inner, light_rim=False)
    else:
        c.part(ellipse(ha, T['hand'], T['hand']), tones, inner=inner, light_rim=False)


def render_dama(p):
    s = skeleton(p, L_DAMA)
    c = Canvas(C['outline'])
    T = T_DAMA
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    hip = s['hip']
    for fx in p['fx']:
        if fx[0] == 'behind':
            fx[1](c, s, p)
    # cabelo comprido por trás de tudo
    draw_head(c, s, p, True)
    swap = p.get('swapArms')  # direto de trás: o ombro gira e o braço de trás passa pela frente
    if not swap:
        _arm(c, s, p, 'b', back=True)
    # perna de trás
    c.part(capsule(s['hpb'], s['kb'], T['thigh'] * 0.92) | capsule(s['kb'], s['fb'], T['shin'] * 0.92), C['jeansB'])
    _shoe(c, s['fb'], p['footB'], True)
    # tronco: moletom largo que passa um pouco do quadril, gola redonda e a estampa
    cl, cr = add(s['chest'], fwd, -T['chest']), add(s['chest'], fwd, T['chest'] - 0.2)
    hl, hr = add(add(hip, fwd, -T['hip'] - 0.6), down, 2.4), add(add(hip, fwd, T['hip'] + 0.4), down, 2.4)
    torso = poly([add(cl, up, 0.9), add(cr, up, 0.9), hr, hl]) | capsule(s['chest'], hip, T['chest'] - 0.5)
    c.part(torso, C['sweat'][:3], band=True)
    hem = torso & ~shift(torso, 0, -1)
    c.img[hem] = hexc(C['cuff'])
    # estampa: um tabuleirinho 4×4 no peito
    pc = add(lerp(s['chest'], hip, 0.30), fwd, 0.4)
    x0, y0 = int(round(pc[0] * SC)) - 1, int(round(pc[1] * SC)) - 2
    for j in range(4):
        for i in range(4):
            X, Y = x0 + i, y0 + j
            if 0 <= X < W and 0 <= Y < H and torso[Y, X]:
                c.img[Y, X] = hexc(C['print'][0] if (i + j) % 2 else C['print'][1])
    # perna da frente
    c.part(capsule(s['hpf'], s['kf'], T['thigh']) | capsule(s['kf'], s['ff'], T['shin']), C['jeans'], inner=C['inner'])
    _shoe(c, s['ff'], p['footF'], False)
    # cabeça (rosto, franja, cachos da frente)
    draw_head(c, s, p, False)
    if swap:
        _arm(c, s, p, 'f', back=True)
        _arm(c, s, p, 'b', back=False)
    else:
        _arm(c, s, p, 'f', back=False)
    for fx in p['fx']:
        if fx[0] == 'front':
            fx[1](c, s, p)
    img = c.finish()
    for fx in p['fx']:
        if fx[0] == 'glow':
            fx[1](img, s, p)
    return img, s


def grounded(p):
    if not p.get('ground', True):
        return p
    s = skeleton(p, L_DAMA)
    low = max(s['ff'][1], s['fb'][1]) + SHOE_R
    q = dict(p)
    q['hip'] = (p['hip'][0], p['hip'][1] + (63.2 - low))
    return q


def _rotate_frame(img, k, dx=0, lift=0):
    r = np.rot90(img, k).copy()
    a = r[..., 3] > 0
    ys, xs = np.nonzero(a)
    crop = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    out = np.zeros((H, W, 4), np.uint8)
    h, w = crop.shape[:2]
    x0 = int(round(W / 2 - w / 2 + dx * SC))
    y0 = H - h - int(round(lift * SC))
    out[max(0, y0):y0 + h, max(0, x0):x0 + w] = crop[max(0, -y0):, max(0, -x0):][:min(h, H - max(0, y0)), :min(w, W - max(0, x0))]
    return out


def render(p):
    q = grounded(p)
    img, s = render_dama(q)
    if q.get('spin'):
        img = _rotate_frame(img, q['spin'], q.get('spinDx', 0), q.get('spinLift', 0))
    return img, s
