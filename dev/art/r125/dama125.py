"""Dama repaginada: o desenho da original (dev/art/dama/dm_forms.py) com 25% a mais de resolução
(quadros de 120×80 px de arte = 96×64 do jogo, densidade 1,25) e acabamento novo (rig125):
sombreamento de 5 tons pelo volume, sombra projetada, contorno colorido, cachos que seguem a luz,
rosto pixel a pixel, moletom com barra e punhos canelados, jeans com costura, tênis com sola.

Esqueleto, proporções e poses são os mesmos da original (dm_poses), então o tamanho no jogo, as
caixas de golpe e os tempos não mudam.
"""
import math
import os
import sys

os.environ['LUTA_ART_SCALE'] = '1.25'
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('ademoir', 'dama'):
    sys.path.insert(0, os.path.join(HERE, '..', sub))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

from ad_rig2 import W, H, SC, capsule, ellipse, poly, add, d, shift, dilate, hexc, lerp, unit, skeleton  # noqa: E402
import dm_forms  # noqa: E402  (proporções, aterramento e giro da original)
from rig125 import Canvas, Mat, P, LIGHT_FACE, FIXED, curly  # noqa: E402

assert SC == 1.25, 'a Dama repaginada precisa de LUTA_ART_SCALE=1.25 antes de importar o ad_rig2'
DENSITY = SC
L_DAMA, T_DAMA = dm_forms.L_DAMA, dm_forms.T_DAMA

SKIN = Mat(['#f4d2b8', '#e2b496', '#c9987a', '#a8765c', '#7a5240'], '#3e2216')
SKIN_B = Mat(['#d8a888', '#c9987a', '#b2836a', '#94654f', '#6e4634'], '#3a1f14')
HAIR = Mat(['#a2806a', '#7c5c4b', '#4c3830', '#33251f', '#1e1513'], '#120a08')
HAIR_B = Mat(['#5e4539', '#4a372f', '#382a25', '#281e1a', '#1a1210'], '#0e0806')
SWEAT = Mat(['#fff7f9', '#ffe6ec', '#f2c4cf', '#d99aab', '#b8798c'], '#5a2a3c')
SWEAT_B = Mat(['#f2c8d2', '#e2b0bd', '#cc93a3', '#b07d8e', '#946678'], '#4a2232')
JEANS = Mat(['#566c9e', '#3d4f78', '#25324f', '#1b253d', '#121a2c'], '#0a0e1c')
JEANS_B = Mat(['#3a4c74', '#2a3858', '#1a2440', '#141c33', '#0e1424'], '#080b16')
SHOE = Mat(['#6e6878', '#4a4652', '#2c2832', '#201d25', '#141218'], '#0a080c')
SHOE_B = Mat(['#4a4652', '#38343e', '#24202a', '#1a171e', '#121014'], '#08060a')
COL = {
    'sole': '#efe9eb', 'soleB': '#b9b1b4', 'rib': '#d99aab', 'ribDark': '#c4879a', 'ribB': '#b98395',
    'eye': '#2a1a14', 'eyeHi': '#fbf4ee', 'lash': '#1a0f0c', 'brow': '#2e1d16', 'mouth': '#93564a',
    'mouthIn': '#4a1e1c', 'teeth': '#f6eee8', 'blush': '#e09484', 'print': ('#2a2228', '#f4ede8'),
}


# ---------------------------------------------------------------- peças de xadrez (resolução nova)
PIECES = {
    'pawn': ["..www..", "..www..", ".wwwww.", "..www..", "..www..", ".wwwww.", "wwwwwww"],
    'knight': ["..w.w..", ".wwwww.", "wwkwwww", "wwwwwww", "w..wwww", "...wwww", "..wwwww", "wwwwwww"],
    'queen': ["w..w..w", "ww.w.ww", "wwwwwww", ".wwwww.", "..www..", "..www..", ".wwwww.", "wwwwwww"],
}


def piece_fx(name, at='hf', dx=0.0, dy=-3.0, glow=0):
    """Mesma assinatura e posição da peça original (dm_poses.piece_fx), desenhada em pixels da arte."""
    def fx(c, s, p):
        rows = PIECES[name]
        h, w = len(rows), len(rows[0])
        hx, hy = s[at]
        x0 = int(round((hx + dx) * SC - w / 2))
        y0 = int(round((hy + dy) * SC)) - (h - 1)
        solid = {(i, j) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch != '.'}
        if glow:
            ring = '#ffc2d6' if glow == 2 else '#ff7fa8'
            for (i, j) in solid:
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (i + di, j + dj) not in solid:
                        c.dot(x0 + i + di, y0 + j + dj, ring, '#7a2448')
            sx, sy = x0 + w + (1 if glow == 2 else 0), y0 - 2
            for ox, oy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if glow == 2 else ((0, 0),):
                c.dot(sx + ox, sy + oy, '#fff8fa', '#7a2448')
        for (i, j) in solid:
            ch = rows[j][i]
            if ch == 'k':
                col = '#2a1a14'
            else:
                right_edge = (i + 1, j) not in solid
                col = '#f2c4cf' if right_edge or j == h - 1 else '#fff4f6'
                if j > 0 and (i - 1, j) not in solid and (i, j - 1) not in solid:
                    col = '#ffffff'
            c.dot(x0 + i, y0 + j, col, '#5c2238')
    return ('front', fx)


def anims():
    """As animações da Dama original, com as peças desenhadas na resolução nova."""
    import dm_poses
    dm_poses.piece_fx = piece_fx
    return dm_poses.anims()


# ---------------------------------------------------------------- cabelo
def bumps(center, rx, ry, n, r, start=0.0, end=2 * math.pi):
    m = np.zeros((H, W), bool)
    for k in range(n):
        a = start + (end - start) * (k + 0.5) / n
        m |= ellipse((center[0] + math.cos(a) * rx, center[1] + math.sin(a) * ry), r, r)
    return m


def curls(c, mask, mat, seed=0):
    """Anéis de cacho numa grade desencontrada de 4 px. A cor de cada anel vem do tom que o
    sombreamento deu ali: no claro o arco fica mais claro, na sombra sobra só o miolo escuro."""
    ys, xs = np.nonzero(mask)
    if not len(ys):
        return
    T = mat.hex
    inside = mask & ~dilate(~mask)
    for gy in range(int(ys.min()) - 4, int(ys.max()) + 4, 4):
        row = (gy // 4) % 2
        for gx in range(int(xs.min()) - 4, int(xs.max()) + 4, 4):
            h = (gx * 73856093 ^ gy * 19349663 ^ seed * 83492791) & 0xffff
            x = gx + row * 2 + (h % 2)
            y = gy + ((h >> 3) % 2)
            if not (1 <= x < W - 2 and 1 <= y < H - 2) or not inside[y, x]:
                continue
            t = int(c.tone[y, x]) if c.tone[y, x] != FIXED else 2
            if t >= 4:
                c.put(x, y + 1, T[4], mask)
                continue
            arc = T[max(0, t - 1)]
            c.put(x - 1, y, T[t], mask)
            c.put(x, y, arc, mask)
            c.put(x + 1, y, arc if t <= 1 else T[t], mask)
            c.put(x - 1, y + 1, T[min(4, t + 1)], mask)
            c.put(x, y + 1, T[4], mask)


def head_geo(s, p):
    up, fwd = s['up'], s['fwd']
    hc = add(add(s['neck'], up, 4.4), fwd, 0.4)
    hc = (hc[0] + p['head'][0], hc[1] + p['head'][1])
    s['headC'] = hc
    down = (-up[0], -up[1])
    return hc, up, fwd, down


def hair_back(c, s, p):
    hc, up, fwd, down = head_geo(s, p)
    fl = p.get('flutter', 0.0)
    top = add(add(hc, up, 1.2), fwd, -1.8)
    tail_c = add(add(hc, down, 4.6), fwd, -2.8 - fl * 1.5)
    mass = ellipse(top, 6.4, 5.4) | ellipse(tail_c, 4.6, 4.2)
    mass |= poly([add(top, fwd, -6.0), add(top, fwd, 3.0), add(tail_c, fwd, 3.6), add(tail_c, fwd, -4.4)])
    mass |= bumps(tail_c, 4.4, 4.0, 9, 1.5, start=math.pi * 0.05, end=math.pi * 1.15)
    mass |= bumps(top, 6.2, 5.2, 8, 1.5, start=math.pi * 0.7, end=math.pi * 1.3)
    curly(c, mass, HAIR_B, P(*hc), seed=1)


def head_front(c, s, p):
    hc, up, fwd, down = head_geo(s, p)
    fl = p.get('flutter', 0.0)
    face_c = add(add(hc, fwd, 1.3), down, 1.0)
    crown_c = add(add(hc, up, 1.6), fwd, -0.9)
    crown = ellipse(crown_c, 6.2, 4.8) | bumps(crown_c, 6.0, 4.6, 11, 1.55, start=math.pi * 0.95, end=math.pi * 2.05)
    side_c = add(add(hc, fwd, -3.4), down, 2.6)
    side = ellipse(side_c, 3.4, 5.0) | bumps(side_c, 3.2, 4.8, 7, 1.5, start=math.pi * 0.35, end=math.pi * 1.45)
    curly(c, crown | side, HAIR, P(*hc), seed=3)
    lt = add(add(face_c, fwd, 2.6), up, 2.0)
    lb = add(add(face_c, fwd, 2.6 - fl), down, 4.2)
    lock = capsule(lt, lb, 1.3) | bumps(lerp(lt, lb, 0.55), 1.3, 3.2, 4, 1.15, start=-0.5 * math.pi, end=0.5 * math.pi)
    curly(c, lock, HAIR, P(*hc), seed=7, spacing=3.0, r=1.8)
    face = ellipse(face_c, 3.6, 4.0) | ellipse(add(face_c, down, 1.6), 2.6, 2.6)
    c.part(face, SKIN, light=LIGHT_FACE, inner=True, cast=1, cuts=(0.97, 0.78, 0.3, -0.1))
    fr_c = add(add(hc, up, 1.9), fwd, 1.0)
    fringe = ellipse(fr_c, 4.6, 1.9) | bumps(add(fr_c, down, 0.7), 4.0, 1.2, 5, 1.2, start=0.05 * math.pi, end=0.95 * math.pi)
    fringe &= ~ellipse(add(face_c, down, 0.9), 4.0, 2.9)
    c.part(fringe, HAIR, cast=1)
    curly(c, fringe, HAIR, P(*hc), seed=5, spacing=3.0, r=1.8)
    features(c, p, face_c, up, fwd, face & ~fringe)


def features(c, p, face_c, up, fwd, skin):
    """Rosto pixel a pixel, só onde a pele aparece. Posições como na original (ao longo da
    inclinação do corpo), desenho na resolução nova."""
    at = lambda f, u: P(*add(add(face_c, fwd, f), up, u))
    put = lambda xy, col, dx=0, dy=0: c.put(xy[0] + dx, xy[1] + dy, col, skin)
    hurt, blink, shout = p.get('hurt'), p.get('blink'), p.get('shout')
    e1 = at(1.6, 0.2)   # olho da frente
    e0 = at(-1.3, 0.2)  # olho de trás
    if blink or hurt:
        for dx in (-1, 0, 1):
            put(e1, COL['lash'], dx, 1)
        put(e0, COL['lash'], 0, 1)
        if hurt:  # olho apertado: um tracinho para baixo
            put(e1, COL['lash'], 1, 0)
            put(e0, COL['lash'], -1, 0)
    else:
        put(e1, COL['eye']); put(e1, COL['eyeHi'], 1, 0)
        put(e1, COL['eye'], 0, 1); put(e1, COL['eye'], 1, 1)
        put(e1, COL['lash'], 2, 0)                  # canto do olho
        put(e0, COL['eye']); put(e0, COL['eye'], 0, 1)
    b = 3 if not shout else 4
    put(e1, COL['brow'], -1, -b); put(e1, COL['brow'], 0, -b); put(e1, COL['brow'], 1, -b + 1)
    put(e0, COL['brow'], 0, -b)
    n = at(3.0, -1.0)
    put(n, SKIN.hex[3])
    m = at(1.1, -2.7)
    if shout or hurt:
        put(m, COL['mouthIn']); put(m, COL['mouthIn'], 1, 0)
        if shout:
            put(m, COL['teeth'], 0, -1)
        put(m, COL['mouth'], 0, 1); put(m, COL['mouth'], 1, 1)
    elif p.get('smile'):
        put(m, COL['mouth'], -1, -1); put(m, COL['mouth']); put(m, COL['mouth'], 1, 0); put(m, COL['mouth'], 2, -1)
    else:
        put(m, COL['mouth']); put(m, COL['mouth'], 1, 0)
    bl = at(-0.5, -1.3)
    put(bl, COL['blush']); put(bl, COL['blush'], 1, 0)


# ---------------------------------------------------------------- corpo
def shoe(c, ankle, ang, back):
    mat = SHOE_B if back else SHOE
    foot = d(90 + ang)
    tip = add(ankle, foot, L_DAMA['foot'])
    heel = add(ankle, foot, -1.0)
    m = capsule(heel, tip, 1.2) | capsule((ankle[0], ankle[1] - 0.6), heel, 0.95)
    c.part(m, mat, inner=not back)
    sole = m & ~shift(m, 0, -1)
    c.flat(sole, COL['soleB'] if back else COL['sole'], occupy=False)
    if not back:
        tx, ty = P(*add(tip, foot, -0.7))
        c.put(tx, ty - 1, SHOE.hex[0], m)          # biqueira com brilho
        lx, ly = P(*add(lerp(ankle, tip, 0.4), (0, -1), 0.4))
        c.put(lx, ly, '#e2dce6', m)                 # cadarço
        c.put(lx + 1, ly + 1, '#a8a2b2', m)


def arm(c, s, p, side, back):
    T = T_DAMA
    sh, el, ha = s['s' + side], s['e' + side], s['h' + side]
    k = 0.92 if back else 1.0
    m = capsule(sh, el, T['upper'] * k) | capsule(el, ha, T['fore'] * k)
    c.part(m, SWEAT_B if back else SWEAT, inner=not back, cast=0 if back else 1)
    if not back:
        # dobra da manga no lado de dentro do cotovelo
        u = unit(sh, el)
        fx, fy = P(*add(el, u, -1.4))
        c.put(fx, fy, SWEAT.hex[3], m); c.put(fx + 1, fy, SWEAT.hex[3], m)
    cuff = capsule(lerp(el, ha, 0.76), lerp(el, ha, 0.97), T['fore'] * k) & m
    c.flat(cuff, COL['ribB'] if back else COL['rib'], occupy=False)
    if not back:
        ys, xs = np.nonzero(cuff)
        for y, x in zip(ys, xs):
            if x % 2 == 0:
                c.img[y, x] = hexc(COL['ribDark'])
    skin = SKIN_B if back else SKIN
    if p.get('hand' + side.upper(), 'fist') == 'open':
        u = unit(el, ha)
        c.part(capsule(ha, add(ha, u, 1.6), 1.0), skin, inner=not back)
    else:
        hm = ellipse(ha, T['hand'], T['hand'])
        c.part(hm, skin, inner=not back)
        if not back:
            u = unit(el, ha)
            kx, ky = P(*add(ha, u, 0.6))
            c.put(kx, ky - 1, SKIN.hex[3], hm)      # vão entre os dedos


def torso(c, s, p):
    T = T_DAMA
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    hip, chest = s['hip'], s['chest']
    cl, cr = add(chest, fwd, -T['chest']), add(chest, fwd, T['chest'] - 0.2)
    hl, hr = add(add(hip, fwd, -T['hip'] - 0.6), down, 2.4), add(add(hip, fwd, T['hip'] + 0.4), down, 2.4)
    m = poly([add(cl, up, 0.9), add(cr, up, 0.9), hr, hl]) | capsule(chest, hip, T['chest'] - 0.5)
    c.part(m, SWEAT, cast=1)
    # barra canelada (2 px) com riscos verticais
    hem = m & ~shift(m, 0, -2)
    c.flat(hem, COL['rib'], occupy=False)
    ys, xs = np.nonzero(hem)
    for y, x in zip(ys, xs):
        if x % 2 == 0:
            c.img[y, x] = hexc(COL['ribDark'])
    # gola: arco mais escuro onde o pescoço entra
    nx, ny = P(*add(s['neck'], down, 0.5))
    for dx in (-2, -1, 0, 1, 2):
        c.put(nx + dx, ny + (1 if abs(dx) == 2 else 0), COL['ribDark'], m)
    # dobras do tecido sobrando na cintura
    for k in (-1.5, 1.7):
        bx, by = P(*add(add(hip, fwd, k), up, 1.4))
        c.put(bx, by, SWEAT.hex[3], m)
        c.put(bx + (1 if k > 0 else -1), by + 1, SWEAT.hex[3], m)
    # estampa: tabuleirinho 5×5
    x0, y0 = P(*add(lerp(chest, hip, 0.30), fwd, 0.4))
    x0, y0 = x0 - 2, y0 - 3
    for j in range(5):
        for i in range(5):
            c.put(x0 + i, y0 + j, COL['print'][(i + j) % 2], m)
    return m


def leg(c, s, p, side, back):
    T = T_DAMA
    k = 0.92 if back else 1.0
    hp, kn, f = s['hp' + side], s['k' + side], s['f' + side]
    m = capsule(hp, kn, T['thigh'] * k) | capsule(kn, f, T['shin'] * k)
    c.part(m, JEANS_B if back else JEANS, inner=not back)
    if not back:
        for t in (0.3, 0.55, 0.8):  # costura
            x, y = P(*lerp(hp, kn, t))
            c.put(x + 1, y, JEANS.hex[1], m)
        kx, ky = P(*kn)
        c.put(kx, ky, JEANS.hex[0], m)              # brilho no joelho
        ax, ay = P(*lerp(kn, f, 0.82))              # dobra do jeans sobre o tênis
        c.put(ax, ay, JEANS.hex[3], m); c.put(ax + 1, ay, JEANS.hex[3], m)
    shoe(c, f, p['foot' + side.upper()], back)


def render_dama(p):
    s = skeleton(p, L_DAMA)
    c = Canvas('#140c10')
    for fx in p['fx']:
        if fx[0] == 'behind':
            fx[1](c, s, p)
    hair_back(c, s, p)
    swap = p.get('swapArms')
    if not swap:
        arm(c, s, p, 'b', back=True)
    leg(c, s, p, 'b', back=True)
    raised = p['legF'][0] > 50  # chute: a coxa passa na frente do moletom
    if not raised:
        leg(c, s, p, 'f', back=False)
    torso(c, s, p)
    if raised:
        leg(c, s, p, 'f', back=False)
    head_front(c, s, p)
    if swap:
        arm(c, s, p, 'f', back=True)
        arm(c, s, p, 'b', back=False)
    else:
        arm(c, s, p, 'f', back=False)
    for fx in p['fx']:
        if fx[0] == 'front':
            fx[1](c, s, p)
    img = c.finish()
    for fx in p['fx']:
        if fx[0] == 'glow':
            fx[1](img, s, p)
    return img, s


def render(p):
    q = dm_forms.grounded(p)
    img, s = render_dama(q)
    if q.get('spin'):
        img = dm_forms._rotate_frame(img, q['spin'], q.get('spinDx', 0), q.get('spinLift', 0))
    return img, s
