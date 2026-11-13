"""As duas formas do Ademoir desenhadas no rig (ad_rig2): base (com o cajado) e armadura."""
import math

import numpy as np

from ad_rig2 import (Canvas, W, H, capsule, ellipse, poly, add, d, shift, dilate, hexc, lerp, unit,
                     skeleton, head_base)

# ================================================================ BASE: o andarilho com o cajado
CB = {
    'outline': '#170b0c', 'inner': '#2a1718',
    'skin': ('#f9d2b8', '#e9a68c', '#c97a66'), 'skinB': ('#e9a68c', '#c97a66', '#9c5548'),
    'coat': ('#7a6461', '#57443f', '#3c2c2c', '#291c1e'),
    'coatB': ('#57443f', '#3c2c2c', '#291c1e'),
    'shirt': ('#ece0d6', '#c6b0a4', '#957b72'),
    'pants': ('#4e3c3c', '#33252a', '#1e1418'),
    'pantsB': ('#3a2c2e', '#261a1e', '#150d10'),
    'shoe': ('#e6dcd4', '#b3a29b', '#6e5c56'),
    'shoeB': ('#b9aca4', '#8a7a74', '#544642'),
    'wood': ('#d08a58', '#9c5e3a', '#6a3a25', '#45241a'),
}
L_BASE = dict(torso=8.6, neck=0.8, shoulder=2.4, upper=5.0, fore=4.8, hipw=3.0, thigh=6.0, shin=6.0, foot=3.4)
T_BASE = dict(upper=1.8, fore=1.6, thigh=2.2, shin=2.0, hand=1.55, chest=3.6, hip=3.3)


def _shoe(c, ankle, ang, tones, back, inner, L):
    tip = add(ankle, d(90 + ang), L)
    heel = add(ankle, d(90 + ang), -1.0)
    m = capsule(heel, tip, 1.25) | capsule((ankle[0], ankle[1] - 0.6), heel, 1.0)
    c.part(m, tones, inner=None if back else inner, light_rim=True)
    # sola escura
    sole = m & ~shift(m, 0, -1)
    c.img[sole] = hexc(tones[2])


def staff_line(s, p):
    """Pontas do cajado (baixo, cima) para a pose: segurado por uma mão (ângulo e ponto de pega) ou
    pelas duas (a reta passa pelas duas mãos)."""
    st = p['staff']
    Ls = st.get('len', 36)
    if st.get('two'):
        hb, hf = s['hb'], s['hf']
        u = unit(hb, hf)
        if st.get('flip'):
            u = (-u[0], -u[1])
            front = add(hb, u, st.get('ext', 16))
            back = add(hf, u, -st.get('back', Ls - st.get('ext', 16) - 5))
        else:
            front = add(hf, u, st.get('ext', 16))
            back = add(hb, u, -st.get('back', Ls - st.get('ext', 16) - 5))
        # a forquilha fica na ponta indicada (por padrão a da frente)
        return (back, front) if st.get('fork', 'front') == 'front' else (front, back)
    grip = s['hf'] if st.get('hand', 'F') == 'F' else s['hb']
    u = d(st['angle'])
    t = st.get('t', 0.4)
    return add(grip, u, -Ls * t), add(grip, u, Ls * (1 - t))


def draw_staff(c, s, p):
    """O cajado: pau de madeira avermelhada com um nó e a ponta em forquilha (três galhinhos)."""
    bottom, top = staff_line(s, p)
    s['staffTop'], s['staffBottom'] = top, bottom
    wood = CB['wood']
    u = unit(bottom, top)
    ang = math.degrees(math.atan2(u[0], u[1]))  # no padrão do rig: 0 = baixo, 90 = frente
    shaft = capsule(bottom, top, 0.95)
    knot = ellipse(lerp(bottom, top, 0.62), 1.25, 1.25)
    c.part(shaft | knot, wood[:3], light_rim=True)
    fork = np.zeros((H, W), bool)
    for da, ln in ((28, 4.4), (-24, 3.8), (4, 2.4)):
        base = add(top, u, -0.6)
        tipp = add(base, d(ang + da), ln)
        fork |= capsule(base, tipp, 0.72)
        if ln > 4:
            fork |= capsule(lerp(base, tipp, 0.6), add(lerp(base, tipp, 0.6), d(ang + da - 50), 1.8), 0.55)
    c.part(fork, wood[:3], light_rim=True)
    s['staffMask'] = shaft | fork | knot


def render_base(p):
    s = skeleton(p, L_BASE)
    C = CB
    c = Canvas(C['outline'])
    T = T_BASE
    for fx in p['fx']:
        if fx[0] == 'behind':
            fx[1](c, s, p)
    if p['staff'] and p['staff'].get('layer') == 'back':
        draw_staff(c, s, p)
    # braço de trás (manga mais escura)
    c.part(capsule(s['sb'], s['eb'], T['upper'] * 0.92) | capsule(s['eb'], s['hb'], T['fore'] * 0.92), C['coatB'])
    c.part(ellipse(s['hb'], T['hand'], T['hand']), C['skinB'], light_rim=False)
    # perna de trás
    c.part(capsule(s['hpb'], s['kb'], T['thigh'] * 0.9) | capsule(s['kb'], s['fb'], T['shin'] * 0.9), C['pantsB'])
    _shoe(c, s['fb'], p['footB'], C['shoeB'], True, C['inner'], L_BASE['foot'])
    # aba do casaco (atrás das pernas da frente): cai da cintura até o meio da coxa e voa com o movimento
    hip, lean = s['hip'], p['lean']
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    fl = p['flutter']
    wl = add(hip, fwd, -(T['hip'] + 0.6))
    wr = add(hip, fwd, T['hip'] + 0.2)
    hem_r = add(add(wr, down, 6.8), fwd, 0.6)
    hem_m = add(add(lerp(wl, wr, 0.4), down, 7.6 - fl * 1.2), fwd, -fl * 2.0)
    hem_l = add(add(wl, down, 6.6 - fl * 2.8), fwd, -(1.4 + fl * 4.2))
    skirt = poly([add(wl, up, 1.0), add(wr, up, 1.0), hem_r, hem_m, hem_l])
    c.part(skirt, C['coat'][1:] + (C['coat'][3],), band=True, light_rim=False)
    # tronco: casaco
    cl, cr = add(s['chest'], fwd, -T['chest']), add(s['chest'], fwd, T['chest'] - 0.4)
    hl, hr = add(hip, fwd, -T['hip']), add(hip, fwd, T['hip'])
    torso = poly([add(cl, up, 0.8), add(cr, up, 0.8), hr, hl]) | capsule(s['chest'], hip, T['chest'] - 0.6)
    c.part(torso, C['coat'][:3], band=True)
    # camisa clara aparecendo pela frente aberta do casaco
    a0 = add(add(s['chest'], fwd, T['chest'] - 2.4), up, 0.6)
    a1 = add(add(s['chest'], fwd, T['chest'] - 0.6), up, 0.6)
    b1 = add(hip, fwd, T['hip'] - 0.6)
    b0 = add(hip, fwd, T['hip'] - 2.0)
    shirt = poly([a0, a1, b1, b0]) & torso
    c.part(shirt, C['shirt'], light_rim=False)
    # lapela: risca escura entre a camisa e o casaco
    lap = dilate(shirt) & torso & ~shirt
    lap &= ~shift(torso, -1, 0) | shift(shirt, 1, 0)
    c.img[lap & shift(shirt, -1, 0)] = hexc(C['coat'][3])
    # perna da frente
    c.part(capsule(s['hpf'], s['kf'], T['thigh']) | capsule(s['kf'], s['ff'], T['shin']), C['pants'], inner=C['inner'])
    _shoe(c, s['ff'], p['footF'], C['shoe'], False, C['inner'], L_BASE['foot'])
    # cabeça (arte enviada)
    head, (ax, ay) = head_base()
    hx = int(round(s['head'][0] - ax + 0.5))
    hy = int(round(s['head'][1] - ay + 0.5))
    if p.get('rot'):
        head = np.rot90(head, p['rot'] // 90).copy()
    c.paste(head, hx, hy)
    s['headTop'] = (s['head'][0], hy + 1)
    # braço da frente e o cajado
    staff_front = p['staff'] and p['staff'].get('layer', 'front') == 'front'
    if staff_front:
        draw_staff(c, s, p)
    if p['staff'] and p['staff'].get('two') and staff_front:
        # a mão de trás também segura o cajado (por cima dele)
        c.part(ellipse(s['hb'], T['hand'], T['hand']), C['skinB'], inner=C['inner'], light_rim=False)
    c.part(capsule(s['sf'], s['ef'], T['upper']) | capsule(s['ef'], s['hf'], T['fore']), C['coat'][:3], inner=C['inner'])
    c.part(ellipse(s['hf'], T['hand'], T['hand']), C['skin'], inner=C['inner'], light_rim=False)
    # brilho verde na forquilha (Raiz de Corte, super, domínio)
    if p.get('glow') and 'staffTop' in s:
        g = s['staffTop']
        pts = ((0, 0, '#f4ffc4'), (1, 0, '#c4f76c'), (-1, 0, '#c4f76c'), (0, 1, '#c4f76c'), (0, -1, '#c4f76c'),
               (2, -1, '#78d44a'), (-2, 1, '#78d44a'), (1, -2, '#78d44a'))
        if p['glow'] == 'staff2':
            pts += ((2, 1, '#c4f76c'), (-2, -1, '#c4f76c'), (0, -3, '#f4ffc4'), (3, 0, '#78d44a'))
        for dx, dy, col in pts:
            c.px(g[0] + dx, g[1] + dy, col, occupy=False)
    for fx in p['fx']:
        if fx[0] == 'front':
            fx[1](c, s, p)
    img = c.finish()
    for fx in p['fx']:
        if fx[0] == 'glow':
            fx[1](img, s, p)
    return img, s


# ================================================================ ARMADURA DE CARVALHO SAGRADO
CA = {
    'outline': '#1a0e08', 'inner': '#33200f',
    'bark': ('#a8743f', '#77502c', '#50331b', '#2e1c0e'),
    'barkB': ('#77502c', '#5a3b20', '#3c2614', '#24160b'),
    'heart': ('#f6dc9c', '#dcaa60', '#aa763a', '#714a24'),
    'heartB': ('#c99a58', '#a87a40', '#7c5428', '#52361a'),
    'leaf': ('#bfe676', '#7ab943', '#40802d', '#23481b'),
    'leafB': ('#86b84f', '#56903a', '#2f6123', '#1a3a14'),
    'moss': ('#a9d466', '#6aa23e', '#3e6e2a'),
    'glow': ('#f4ffc4', '#c4f76c', '#78d44a'),
    'vine': ('#8cc455', '#4f8a32', '#2c5420'),
    'hair': ('#ec7a62', '#cc4b40', '#9c302c', '#6a1b1c'),
    'dark': '#1d1208',
}
L_ARMOR = dict(torso=11.6, neck=1.0, shoulder=3.4, upper=5.8, fore=5.6, hipw=3.6, thigh=7.6, shin=7.2, foot=4.4)
T_ARMOR = dict(upper=2.6, fore=2.5, fist=2.9, thigh=2.9, shin=2.7, chest=5.4, hip=4.4)


def _grain(c, mask, tone, every=3, x0=0, phase=0):
    """Veios verticais quebrados na casca."""
    ys, xs = np.nonzero(mask)
    for y, x in zip(ys, xs):
        if (x - x0) % every == 0 and ((y + (x * 7 + phase) % 5) // 3) % 4 != 3:
            if mask[y - 1, x] if y > 0 else False:
                c.img[y, x] = hexc(tone)


def _leaf(c, base, ang, ln, tones, width=1.4):
    """Folha de carvalho pequena: base, ponta, nervura."""
    tip = add(base, d(ang), ln)
    m = ellipse(lerp(base, tip, 0.5), ln * 0.55, width, rot=90 - ang)
    c.part(m, tones[:3], light_rim=True)
    # nervura
    for k in range(1, int(ln)):
        q = lerp(base, tip, k / ln)
        c.px(q[0], q[1], tones[2], occupy=False)
    return m


def _boot(c, ankle, ang, back):
    C = CA
    tones = C['barkB'] if back else C['bark']
    tip = add(ankle, d(90 + ang), L_ARMOR['foot'])
    heel = add(ankle, d(90 + ang), -1.6)
    m = capsule(heel, tip, 1.7) | capsule((ankle[0], ankle[1] - 1.0), heel, 1.5)
    c.part(m, tones[:3], inner=None if back else C['inner'], light_rim=True)
    sole = m & ~shift(m, 0, -1)
    c.img[sole] = hexc(tones[3])
    if not back:
        # biqueira de cerne e as "raízes" (dedos) na ponta
        cap = m & ellipse(tip, 1.9, 1.9)
        c.img[cap & ~sole] = hexc(C['heart'][1])
        c.img[cap & ~sole & ~shift(cap, 0, 1)] = hexc(C['heart'][0])
        for k in (-1, 1):
            c.px(tip[0] + 1.4, tip[1] + 0.6 + k * 0.6, tones[2])


def _arm_armor(c, sh, el, hand, back):
    C, T = CA, T_ARMOR
    k = 0.9 if back else 1.0
    bark = C['barkB'] if back else C['bark']
    heart = C['heartB'] if back else C['heart']
    inner = None if back else C['inner']
    up = capsule(sh, el, T['upper'] * k)
    c.part(up, bark[:3], inner=inner)
    # braçadeira de cerne no antebraço
    fore = capsule(el, hand, T['fore'] * k)
    c.part(fore, heart[:3], inner=inner)
    # tiras escuras da braçadeira
    for t in (0.25, 0.7):
        q = lerp(el, hand, t)
        band = capsule(add(q, unit(el, hand), -0.4), add(q, unit(el, hand), 0.4), T['fore'] * k) & fore
        c.img[band] = hexc(heart[3])
    # manopla: punho grande de casca com os nós dos dedos de cerne
    fist = ellipse(hand, T['fist'] * k, T['fist'] * k * 0.92)
    c.part(fist, bark[:3], inner=inner, light_rim=True)
    if not back:
        u = unit(el, hand)
        kn = capsule(add(hand, u, 1.2), add(add(hand, u, 1.2), (u[1], -u[0]), 1.6), 1.0) & fist
        c.img[kn] = hexc(heart[1])
        c.img[kn & ~shift(kn, 1, 1)] = hexc(heart[0])
    return fist


def _pauldron(c, sh, s, p, back):
    """Ombreira grande de casca em camadas (cerne por cima), com musgo e folhas: alarga os ombros."""
    C = CA
    fwd, up = s['fwd'], s['up']
    bark = C['barkB'] if back else C['bark']
    heart = C['heartB'] if back else C['heart']
    side = 1 if not back else -1
    ctr = add(add(sh, up, 0.4), fwd, 1.8 * side)
    # duas camadas de casca; a de cima com aro de cerne
    low = ellipse(add(ctr, up, -1.2), 3.9, 2.3)
    top = ellipse(add(ctr, up, 0.6), 3.4, 2.5)
    inner = None if back else C['inner']
    c.part(low, bark[:3], inner=inner, light_rim=True)
    c.part(top, bark, inner=bark[3], light_rim=True, rim2=True)
    rim = top & ~ellipse(add(ctr, up, 0.9), 2.6, 1.7)
    rim &= ~shift(top, 0, -1) | ~shift(top, 1, 0) | ~shift(top, -1, 0)
    c.img[rim & ~(top & ~shift(top, 0, 1))] = hexc(heart[1])
    c.img[rim & ~shift(top, 0, 1)] = hexc(heart[0])
    if not back:
        moss = ellipse(add(ctr, up, 2.8), 2.4, 0.9)
        c.part(moss, C['moss'], light_rim=True)
        _leaf(c, add(add(ctr, up, 3.0), fwd, -1.8), 205 + p['lean'], 3.0, C['leaf'], 1.1)
        _leaf(c, add(add(ctr, up, 2.8), fwd, 1.6), 140 + p['lean'], 2.6, C['leaf'], 1.0)


def _helmet(c, s, p):
    """Elmo de carvalho: domo de casca, protetor de rosto de cerne com a viseira e os olhos de seiva,
    as mechas do cabelo vermelho escapando pela nuca e a coroa de galhos (como chifres) com folhas."""
    C = CA
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    lean = p['lean']
    hc = add(add(s['neck'], up, 6.2), fwd, 0.8)
    hc = (hc[0] + p['head'][0], hc[1] + p['head'][1])
    s['helm'] = hc
    # coroa: dois galhos grandes que se abrem como chifres (com forquilha e folhas) e um broto no meio
    for side in (-1, 1):
        b = add(add(hc, up, 4.2), fwd, side * 2.4 + 0.4)
        a1 = 180 - lean + side * 34
        m1 = add(b, d(a1), 4.2)
        a2 = a1 + side * 22
        tip = add(m1, d(a2), 3.6)
        fork = add(m1, d(a1 - side * 30), 3.0)
        br = capsule(b, m1, 1.15) | capsule(m1, tip, 0.85) | capsule(m1, fork, 0.75)
        c.part(br, C['bark'][:3], light_rim=True)
        _leaf(c, tip, a2 + side * 10, 3.4, C['leaf'], 1.3)
        _leaf(c, fork, a1 - side * 40, 2.8, C['leaf'], 1.1)
        _leaf(c, lerp(b, m1, 0.5), a1 + side * 70, 2.4, C['leaf'], 1.0)
    sprout = add(add(hc, up, 5.6), fwd, 0.2)
    _leaf(c, sprout, 180 - lean - 10, 3.6, C['leaf'], 1.4)
    # mechas vermelhas escapando pela nuca, voando para trás
    fl = p['flutter']
    for k, (a, ln) in enumerate(((-118, 6.0), (-100, 7.0), (-82, 5.6))):
        b = add(add(hc, fwd, -4.4), down, 1.4 + k * 1.3)
        tip = add(b, d(a - lean - fl * 12), ln + fl * 1.5)
        m = capsule(b, tip, 0.9) | capsule(b, lerp(b, tip, 0.45), 1.4)
        c.part(m, C['hair'][:3], light_rim=True)
    # domo do elmo
    dome = ellipse(hc, 6.8, 6.3, rot=-lean * 0.5)
    c.part(dome, C['bark'][:3], band=True)
    _grain(c, dome & ~ellipse(add(hc, fwd, 2.6), 5.4, 4.6), C['bark'][2], every=3, x0=int(hc[0]))
    # brilho no alto do domo
    hl = ellipse(add(add(hc, up, 3.8), fwd, -1.6), 2.2, 1.0) & dome
    c.img[hl] = hexc(C['bark'][0])
    # protetor de rosto de cerne (frente do elmo)
    face_c = add(add(hc, fwd, 3.0), up, -1.0)
    guard = ellipse(face_c, 4.4, 4.8, rot=-lean * 0.5) & dome
    c.part(guard, C['heart'], inner=C['bark'][3], light_rim=True, rim2=True)
    # viseira: fenda escura com dois olhos de seiva
    vis_c = add(add(hc, fwd, 3.4), up, -0.2)
    visor = ellipse(vis_c, 3.6, 1.1, rot=-lean * 0.5) & guard
    c.flat(visor, C['dark'])
    for dx in (1.2, 3.6):
        e = add(add(hc, fwd, dx + 0.4), up, -0.2)
        c.px(e[0], e[1], C['glow'][0])
        c.px(e[0] - 1, e[1], C['glow'][2])
    # respiros (três riscas) no queixo
    for k in range(3):
        q = add(add(hc, fwd, 2.8 + k * 1.2), up, -2.9)
        c.px(q[0], q[1], C['heart'][3])
    # musgo na borda do domo
    moss = ellipse(add(add(hc, up, 5.4), fwd, -0.6), 3.0, 1.0) & dilate(dome)
    c.part(moss, C['moss'], light_rim=True)


def _cape(c, s, p):
    """Capa de folhas presa nos ombros, caindo atrás até a canela e voando com o movimento."""
    C = CA
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    fl = p['flutter']
    n = s['neck']
    top_r = add(add(n, fwd, 0.5), down, 0.6)
    top_l = add(add(n, fwd, -5.2), down, 1.2)
    hip = s['hip']
    hem_r = add(add(hip, down, 10.5 - fl * 2.5), fwd, -(2.0 + fl * 3.0))
    hem_l = add(add(hip, down, 8.0 - fl * 6.0), fwd, -(9.0 + fl * 8.0))
    hem_m = add(lerp(hem_l, hem_r, 0.5), down, 1.4)
    back_m = add(add(lerp(top_l, hem_l, 0.45), fwd, -2.0 - fl * 2.0), down, 0.0)
    pts = [top_r, add(add(hip, fwd, -1.0), down, 3.0), hem_r, hem_m, hem_l, back_m, top_l]
    cape = poly(pts)
    c.part(cape, C['leafB'][:3], band=True)
    # folhas em escamas: Vs escuros em fileiras
    ys, xs = np.nonzero(cape)
    for y, x in zip(ys, xs):
        if y % 3 == 0 and (x + (y // 3) * 2) % 4 == 0 and cape[y - 1, x] and cape[y + 1, x]:
            c.img[y, x] = hexc(C['leafB'][3])
            for dx in (-1, 1):
                if 0 <= x + dx < W and cape[y - 1, x + dx]:
                    c.img[y - 1, x + dx] = hexc(C['leafB'][2])
        elif y % 3 == 1 and (x + (y // 3) * 2) % 4 == 2 and cape[y, x]:
            c.img[y, x] = hexc(C['leafB'][0])
    # pontas de folha na bainha
    for t in np.linspace(0.05, 0.95, 5):
        q = lerp(hem_l, hem_r, t)
        q = add(q, down, 1.2)
        _leaf(c, q, 0 + (t - 0.5) * 40, 2.2, C['leafB'], 0.9)


def _crack_line(c, start, steps, light='#f8e6b8', dark='#2a180b'):
    x, y = start
    for k, (dx, dy) in enumerate(steps):
        x += dx
        y += dy
        X, Y = int(math.floor(x)), int(math.floor(y))
        if 0 <= X < W and 0 <= Y < H and c.occ[Y, X]:
            c.img[Y, X] = hexc(light if k % 2 == 0 else dark)
            if k % 2 == 0 and 0 <= X + 1 < W and c.occ[Y, X + 1]:
                c.img[Y, X + 1] = hexc(dark)


def _cracks(c, s, p, level):
    """Rachaduras da casca: 2 = rachada, 1 = quase quebrando (mais rachas e lascas faltando)."""
    up, fwd = s['up'], s['fwd']
    hip, chest = s['hip'], s['chest']
    zig = [(0.6, 1), (-0.4, 1), (0.8, 1), (0.2, 1), (-0.6, 1)]
    _crack_line(c, add(lerp(chest, hip, 0.2), fwd, -2.4), zig)
    if 'helm' in s:
        _crack_line(c, add(add(s['helm'], up, 3.4), fwd, -3.0), [(0.5, 1), (-0.3, 1), (0.6, 1)])
    _crack_line(c, lerp(s['hpf'], s['kf'], 0.3), [(0.4, 1), (-0.5, 1), (0.6, 1)])
    if level <= 1:
        _crack_line(c, add(lerp(chest, hip, 0.55), fwd, 0.8), [(-0.6, 1), (0.5, 1), (-0.4, 1), (0.7, 1)])
        _crack_line(c, add(s['sf'], up, 2.0), [(0.8, 0.6), (0.8, 0.6), (0.6, 0.8)])
        _crack_line(c, lerp(s['kb'], s['fb'], 0.3), [(0.4, 1), (-0.4, 1)])
        # lascas que caíram: buracos escuros na casca
        for q in (add(add(s['helm'], up, 1.0), fwd, -4.6) if 'helm' in s else None, add(lerp(chest, hip, 0.75), fwd, -3.4)):
            if q is None:
                continue
            for dx, dy in ((0, 0), (1, 0), (0, 1)):
                X, Y = int(q[0] + dx), int(q[1] + dy)
                if 0 <= X < W and 0 <= Y < H and c.occ[Y, X]:
                    c.img[Y, X] = hexc('#2a180b')


def render_armor(p, level=3):
    s = skeleton(p, L_ARMOR)
    C = CA
    c = Canvas(C['outline'])
    T = T_ARMOR
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    hip = s['hip']
    for fx in p['fx']:
        if fx[0] == 'behind':
            fx[1](c, s, p)
    _cape(c, s, p)
    # braço e perna de trás
    _pauldron(c, s['sb'], s, p, True)
    _arm_armor(c, s['sb'], s['eb'], s['hb'], True)
    c.part(capsule(s['hpb'], s['kb'], T['thigh'] * 0.9) | capsule(s['kb'], s['fb'], T['shin'] * 0.9), C['barkB'][:3])
    _boot(c, s['fb'], p['footB'], True)
    # saiote de placas (atrás da perna da frente)
    wl, wr = add(hip, fwd, -(T['hip'] + 0.4)), add(hip, fwd, T['hip'] + 0.4)
    for k, t0 in enumerate((0.0, 0.36, 0.68)):
        a0 = lerp(wl, wr, t0)
        a1 = lerp(wl, wr, t0 + 0.36)
        dl = 5.4 - k * 0.4 - (p['flutter'] * 1.2 if k == 0 else 0)
        plate = poly([add(a0, up, 0.6), add(a1, up, 0.6), add(add(a1, down, dl), fwd, 0.4), add(add(a0, down, dl + 0.6), fwd, -0.4 - (p['flutter'] * 1.6 if k == 0 else 0))])
        c.part(plate, C['heart'][:3] if k == 1 else C['bark'][:3], inner=C['inner'], light_rim=True)
    # tronco: casca nos lados e atrás; peitoral de cerne (escudo arredondado) na frente
    cl, cr = add(s['chest'], fwd, -T['chest']), add(s['chest'], fwd, T['chest'] - 0.6)
    hl, hr = add(hip, fwd, -T['hip']), add(hip, fwd, T['hip'])
    torso = poly([add(cl, up, 1.0), add(cr, up, 1.0), hr, hl]) | capsule(s['chest'], hip, T['chest'] - 0.8)
    c.part(torso, C['bark'][:3], band=True)
    pc = add(lerp(s['chest'], hip, 0.42), fwd, 1.4)
    top_l = add(add(s['chest'], fwd, -3.6), up, 1.0)
    top_r = add(add(s['chest'], fwd, T['chest'] - 0.4), up, 1.0)
    bot_r = add(add(hip, fwd, T['hip'] - 0.2), up, 1.4)
    bot_m = add(add(hip, fwd, -0.4), up, 0.4)
    bot_l = add(add(hip, fwd, -3.0), up, 1.8)
    breast = poly([top_l, top_r, bot_r, bot_m, bot_l]) & torso
    c.part(breast, C['heart'], inner=C['heart'][3], light_rim=True, rim2=True)
    # sulco no meio do peitoral e a folha sagrada brilhando
    lc = add(lerp(s['chest'], hip, 0.4), fwd, -0.6)
    for dx, dy, col in ((0, -2, 1), (-1, -1, 1), (0, -1, 0), (1, -1, 1), (-1, 0, 2), (0, 0, 0), (1, 0, 2), (0, 1, 1), (0, 2, 2)):
        q = add(add(lc, fwd, dx), up, -dy)
        c.px(q[0], q[1], C['glow'][col])
    # cinto de cipó com fivela de bolota
    belt = capsule(add(hip, fwd, -T['hip'] - 0.2), add(hip, fwd, T['hip'] + 0.2), 0.9)
    belt &= torso | dilate(torso)
    c.part(belt, C['vine'], light_rim=True)
    ac = add(add(hip, fwd, 1.6), up, 0.2)
    c.part(ellipse(ac, 1.3, 1.5), C['heart'][:3], light_rim=True)
    c.part(ellipse(add(ac, up, 1.0), 1.4, 0.7), C['bark'][:3], light_rim=False)
    # perna da frente: coxa de casca, joelheira de cerne, caneleira
    thigh = capsule(s['hpf'], s['kf'], T['thigh'])
    shin = capsule(s['kf'], s['ff'], T['shin'])
    c.part(thigh | shin, C['bark'][:3], inner=C['inner'])
    _grain(c, thigh, C['bark'][2], every=3, x0=int(s['kf'][0]), phase=1)
    _grain(c, shin, C['bark'][2], every=3, x0=int(s['kf'][0]), phase=2)
    gr = capsule(lerp(s['kf'], s['ff'], 0.55), lerp(s['kf'], s['ff'], 0.68), T['shin']) & shin
    c.img[gr] = hexc(C['heart'][1])
    c.img[gr & ~shift(gr, 1, 1)] = hexc(C['heart'][0])
    knee = ellipse(add(s['kf'], fwd, 0.6), 2.1, 1.9)
    c.part(knee, C['heart'], inner=C['inner'], light_rim=True, rim2=True)
    _boot(c, s['ff'], p['footF'], False)
    # ombreira da frente, elmo por cima e o braço da frente (por trás do elmo quando erguido)
    _pauldron(c, s['sf'], s, p, False)
    if p.get('armsBack'):
        fist = _arm_armor(c, s['sf'], s['ef'], s['hf'], False)
        _helmet(c, s, p)
    else:
        _helmet(c, s, p)
        fist = _arm_armor(c, s['sf'], s['ef'], s['hf'], False)
    s['fist'] = s['hf']
    if level < 3:
        _cracks(c, s, p, level)
    g = p.get('glow')
    if g in ('fist', 'fist2'):
        h = s['hf']
        pts = ((0, 0, 0), (1, -1, 1), (-1, -1, 1), (2, 1, 2), (-2, 1, 2), (0, -2, 1), (3, -1, 2))
        if g == 'fist2':
            pts += ((-3, -1, 2), (1, 2, 1), (0, -4, 0), (-1, -3, 2))
        for dx, dy, k in pts:
            c.px(h[0] + dx, h[1] + dy - 1, C['glow'][k], occupy=False)
    elif g == 'body':
        for q in (s['hf'], s['hb'], s['kf'], add(s['chest'], up, 1.0)):
            for dx, dy, k in ((2, -2, 1), (-2, -1, 2), (0, -3, 0)):
                c.px(q[0] + dx, q[1] + dy, C['glow'][k], occupy=False)
    for fx in p['fx']:
        if fx[0] == 'front':
            fx[1](c, s, p)
    img = c.finish()
    for fx in p['fx']:
        if fx[0] == 'glow':
            fx[1](img, s, p)
    return img, s


# ================================================================ pose no chão, giros e rachaduras
SHOE_R = {'base': 1.2, 'armor': 1.6}


def grounded(p, form):
    """Desce/sobe o quadril para o pé mais baixo encostar no chão (linha 63)."""
    if not p.get('ground', True):
        return p
    L = L_BASE if form == 'base' else L_ARMOR
    s = skeleton(p, L)
    low = max(s['ff'][1], s['fb'][1]) + SHOE_R[form]
    q = dict(p)
    q['hip'] = (p['hip'][0], p['hip'][1] + (63.2 - low))
    return q


def _rotate_frame(img, k, dx=0, lift=0):
    """Gira o quadro inteiro de 90° (k vezes, anti-horário) e deita o desenho no chão, centrado."""
    r = np.rot90(img, k).copy()
    a = r[..., 3] > 0
    ys, xs = np.nonzero(a)
    crop = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    out = np.zeros((H, W, 4), np.uint8)
    h, w = crop.shape[:2]
    x0 = int(round(48 - w / 2 + dx))
    y0 = 64 - h - lift
    out[max(0, y0):y0 + h, max(0, x0):x0 + w] = crop[max(0, -y0):, max(0, -x0):][:min(h, H - max(0, y0)), :min(w, W - max(0, x0))]
    return out


def render(p, form, level=3):
    q = grounded(p, form)
    if form == 'base':
        img, s = render_base(q)
    else:
        q = dict(q)
        q['level'] = level
        img, s = render_armor(q, level)
    if q.get('spin'):
        img = _rotate_frame(img, q['spin'], q.get('spinDx', 0), q.get('spinLift', 0))
    return img, s
