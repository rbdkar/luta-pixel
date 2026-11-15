"""Ademoir repaginado: as duas formas da original (dev/art/ademoir/ad_forms.py) com 25% a mais de
resolução (quadros de 120×80 px de arte = 96×64 do jogo) e o acabamento do rig125.

  base      o andarilho: cabelo vermelho espetado, barba, casaco comprido aberto com a camisa clara,
            calça escura, tênis claros e o cajado de forquilha. A cabeça, que na original era um
            recorte da arte enviada em 1×, agora é desenhada na resolução nova com o mesmo visual.
  armadura  a Armadura de Carvalho Sagrado nos 3 estados (inteira, rachada, quase quebrando).

Esqueleto, proporções e poses são os da original (ad_poses), e a numeração dos quadros é a mesma
do ad_build2, então animações, tempos e caixas de golpe continuam valendo.
"""
import math
import os
import sys

os.environ['LUTA_ART_SCALE'] = '1.25'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'ademoir'))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

from ad_rig2 import W, H, SC, capsule, ellipse, poly, add, d, shift, dilate, hexc, lerp, unit, skeleton, pose  # noqa: E402
import ad_forms as AF  # noqa: E402
from ad_forms import CA, L_BASE, T_BASE, L_ARMOR, T_ARMOR  # noqa: E402
from rig125 import Canvas, Mat, P, mix, LIGHT_FACE, FIXED  # noqa: E402

assert SC == 1.25, 'o Ademoir repaginado precisa de LUTA_ART_SCALE=1.25 antes de importar o ad_rig2'
DENSITY = SC

SKIN = Mat(['#fde3d0', '#f9d2b8', '#e9a68c', '#c97a66', '#9c5548'], '#3a1610')
SKIN_B = Mat(['#f2c2a8', '#e9a68c', '#d38f78', '#b56a58', '#8a4a3e'], '#33130e')
COAT = Mat(['#8c7470', '#7a6461', '#57443f', '#3c2c2c', '#291c1e'], '#120808')
COAT_B = Mat(['#665350', '#57443f', '#463633', '#33262a', '#211618'], '#0e0606')
SHIRT = Mat(['#fbf4ee', '#ece0d6', '#c6b0a4', '#957b72', '#6e5852'], '#2a1e1c')
PANTS = Mat(['#62504f', '#4e3c3c', '#33252a', '#261a1e', '#1a1014'], '#0a0507')
PANTS_B = Mat(['#4a3a3c', '#3a2c2e', '#261a1e', '#1c1216', '#120a0d'], '#070304')
SHOE = Mat(['#f8f2ec', '#e6dcd4', '#b3a29b', '#8a7871', '#6e5c56'], '#2a1e1c')
SHOE_B = Mat(['#cbbfb8', '#b9aca4', '#8a7a74', '#6a5c58', '#544642'], '#221816')
WOOD = Mat(['#e8a878', '#d08a58', '#9c5e3a', '#6a3a25', '#45241a'], '#1e0e08')
HAIR = Mat(['#f08068', '#d65a48', '#b63c34', '#862a28', '#5a1618'], '#1c0606')
HAIR_D = Mat(['#c04a3c', '#a63a32', '#86292a', '#681e20', '#4a1214'], '#1c0606')
BEARD = Mat(['#c47452', '#a75b3c', '#8c4a32', '#7c3d2a', '#55271c'], '#2a120c')
GLOW = CA['glow']


class Compat(Canvas):
    """Canvas do rig125 que aceita as chamadas do rig original (tons em tupla, inner como cor):
    as funções de desenho da original (elmo, capa, ombreiras, manoplas, botas) rodam sem mudança e
    ganham o sombreamento de 5 tons e o contorno colorido."""
    _cache = {}

    def part(self, mask, tones, inner=None, band=False, light_rim=True, rim2=False, cast=0, bias=0.0, **kw):
        if not isinstance(tones, Mat):
            tones = to_mat(tones)
        if isinstance(inner, str):
            inner = True
        hl = kw.pop('hl', light_rim)
        return super().part(mask, tones, inner=bool(inner), hl=hl, cast=cast, bias=bias, **kw)

    def paste(self, rgba, x0, y0, inner=None):
        m = rgba[..., 3] > 0
        hh, ww = m.shape
        for y, x in zip(*np.nonzero(m)):
            X, Y = x + x0, y + y0
            if 0 <= X < W and 0 <= Y < H:
                self.dot(X, Y, '#%02x%02x%02x' % tuple(rgba[y, x, :3]))
        return m


def to_mat(tones):
    key = tuple(tones)
    if key not in Compat._cache:
        t = list(tones)
        if len(t) == 3:
            t = t + [mix(t[2], '#000000', 0.32)]
        five = [mix(t[0], '#ffffff', 0.22)] + t[:4]
        Compat._cache[key] = Mat(five, mix(t[3], '#000000', 0.5))
    return Compat._cache[key]


# ---------------------------------------------------------------- cabeça (base)
def spike(base, a, length, width):
    """Mecha espetada: triângulo da base (largura) até a ponta, na direção a (graus do rig)."""
    u = d(a)
    n = (u[1], -u[0])
    tip = add(base, u, length)
    return poly([add(base, n, width), add(base, n, -width), tip])


def head125(c, s, p):
    """Cabeça do andarilho na resolução nova: a massa de cabelo vermelho espetado (mais para trás e
    para cima), o rosto virado para a frente com o olho aparecendo sob a franja e a barba ruiva.
    O queixo fica no ponto da cabeça do esqueleto, como o recorte da arte original."""
    C = s['head']
    up, fwd, down, back = (0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)
    at = lambda x, y: (C[0] + x, C[1] + y)
    HC = at(-1.8, -7.6)
    s['headTop'] = (C[0], C[1] - 16.0)
    # massa de trás (nuca) e a massa principal
    nape = ellipse(at(-5.6, -3.8), 4.4, 4.2)
    mass = ellipse(HC, 8.6, 6.0) | nape
    rim_r = lambda a: 1.0 / math.sqrt((d(a)[0] / 8.6) ** 2 + (d(a)[1] / 6.0) ** 2)
    spikes = np.zeros((H, W), bool)
    for k, a in enumerate(range(136, 346, 13)):
        h = (k * 2654435761) & 0xffff
        ln = (2.5 + (h % 7) * 0.3) * (1.15 if 175 < a < 285 else 0.85)
        w = 1.15 + ((h >> 5) % 3) * 0.2
        r = rim_r(a) - 1.0
        spikes |= spike(add(HC, d(a), r), a + (8 if a > 200 else -6) + ((h >> 9) % 5) - 2, ln, w)
    # pontas soltas da nuca
    for a, ln in ((300, 3.2), (322, 2.8), (344, 2.2)):
        spikes |= spike(add(at(-5.6, -3.8), d(a), 3.4), a, ln, 1.3)
    hair = mass | spikes
    c.part(hair, HAIR_D, bias=-0.1)
    # mechas: cada uma com luz própria (brilho em cima à esquerda), saindo do alto da cabeça para as pontas
    root = at(-1.0, -9.6)
    for k, a in enumerate(range(140, 340, 20)):
        h = (k * 2246822519) & 0xffff
        tip = add(HC, d(a + (h % 7) - 3), rim_r(a) + 1.4)
        wdt = 1.7 + (h >> 6) % 3 * 0.25
        lock = (poly([add(root, d(a + 90), wdt * 0.6), add(root, d(a - 90), wdt * 0.6), tip]) |
                ellipse(lerp(root, tip, 0.45), wdt, wdt)) & hair
        c.part(lock, HAIR, bias=-0.04 - 0.05 * (k % 2))
    # rosto
    fc = at(2.0, -3.4)
    face = ellipse(fc, 4.3, 4.0) | ellipse(at(1.2, -1.0), 3.0, 2.2)
    c.part(face, SKIN, light=LIGHT_FACE, inner=True, cast=1, cuts=(0.97, 0.78, 0.3, -0.1))
    # franja: mechas descendo sobre a testa, na frente do rosto
    bangs = np.zeros((H, W), bool)
    for bx, by, a, ln, w in ((-0.6, -7.0, 22, 3.2, 1.9), (1.6, -7.4, 30, 3.6, 1.9), (3.8, -7.0, 40, 3.2, 1.7),
                             (5.6, -6.4, 52, 2.4, 1.4), (-2.6, -6.6, 12, 3.6, 1.8)):
        bangs |= spike(at(bx, by), a, ln, w)
    bangs |= ellipse(at(1.4, -7.6), 4.6, 1.6)
    c.part(bangs, HAIR, cast=1)
    # costeleta na frente da orelha (o lado de trás do rosto fica no cabelo)
    side = spike(at(-2.4, -5.6), 6, 4.2, 1.7) | ellipse(at(-2.2, -4.4), 1.5, 2.0)
    c.part(side, HAIR, bias=-0.06)
    skin = face & ~bangs & ~side
    # olho (branco, íris escura com brilho) e a sobrancelha saindo da franja
    ex, ey = P(*at(3.3, -4.2))
    put = lambda x, y, col: c.put(x, y, col, skin)
    if p.get('blink') or p.get('hurt'):
        for dx in (-1, 0, 1, 2):
            put(ex + dx, ey + 1, '#2a1410')
    else:
        put(ex - 1, ey, '#f2e8e2'); put(ex, ey, '#2a1410'); put(ex + 1, ey, '#2a1410'); put(ex + 2, ey, '#f2e8e2')
        put(ex - 1, ey + 1, '#e2d0c6'); put(ex, ey + 1, '#2a1410'); put(ex + 1, ey + 1, '#4a2018')
        put(ex + 1, ey, '#f8f0ea')                  # brilho
    for dx in (-1, 0, 1, 2):
        put(ex + dx, ey - 2, '#5a1618')
    nx, ny = P(*at(5.9, -2.9))
    put(nx, ny, SKIN.hex[3])
    # barba ruiva no queixo e na mandíbula (cobre a boca)
    beard = (ellipse(at(1.6, -0.3), 2.8, 1.4) | ellipse(at(-0.4, -1.4), 1.4, 1.5)) & dilate(face)
    c.part(beard, BEARD, cast=1)
    if p.get('mouth') or p.get('shout') or p.get('hurt'):
        mx, my = P(*at(3.0, -1.2))
        c.put(mx, my, '#3a1410', beard)
        c.put(mx + 1, my, '#3a1410', beard)
    # fios da barba
    for k in range(3):
        bx, by = P(*at(0.2 + k * 1.2, 0.1))
        c.put(bx, by, BEARD.hex[3], beard)
    return hair | face


# ---------------------------------------------------------------- cajado e tênis (base)
def draw_staff(c, s, p):
    bottom, top = AF.staff_line(s, p)
    s['staffTop'], s['staffBottom'] = top, bottom
    u = unit(bottom, top)
    ang = math.degrees(math.atan2(u[0], u[1]))
    shaft = capsule(bottom, top, 0.95)
    knot = ellipse(lerp(bottom, top, 0.62), 1.25, 1.25)
    c.part(shaft | knot, WOOD)
    fork = np.zeros((H, W), bool)
    for da, ln in ((28, 4.4), (-24, 3.8), (4, 2.4)):
        base = add(top, u, -0.6)
        tipp = add(base, d(ang + da), ln)
        fork |= capsule(base, tipp, 0.72)
        if ln > 4:
            fork |= capsule(lerp(base, tipp, 0.6), add(lerp(base, tipp, 0.6), d(ang + da - 50), 1.8), 0.55)
    c.part(fork, WOOD)
    # veios: risquinhos escuros ao longo do cajado
    for t in np.linspace(0.08, 0.92, 9):
        x, y = P(*add(lerp(bottom, top, t), (u[1], -u[0]), 0.3))
        c.put(x, y, WOOD.hex[3], shaft)
    s['staffMask'] = shaft | fork | knot


def staff_glow(c, s, kind):
    """Brilho verde na forquilha (Raiz de Corte, super, domínio), desenhado em pixels da arte."""
    gx, gy = P(*s['staffTop'])
    pts = [(0, 0, 0), (1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (2, -1, 2), (-2, 1, 2), (1, -2, 2),
           (-1, -2, 2), (2, 2, 2)]
    if kind == 'staff2':
        pts += [(3, 1, 1), (-3, -1, 1), (0, -4, 0), (0, -3, 1), (4, 0, 2), (-4, 1, 2), (1, 3, 1), (-2, 3, 2)]
    for dx, dy, k in pts:
        c.dot(gx + dx, gy + dy, GLOW[k], '#2c5420')


def shoe(c, ankle, ang, back):
    tip = add(ankle, d(90 + ang), L_BASE['foot'])
    heel = add(ankle, d(90 + ang), -1.0)
    m = capsule(heel, tip, 1.25) | capsule((ankle[0], ankle[1] - 0.6), heel, 1.0)
    mat = SHOE_B if back else SHOE
    c.part(m, mat, inner=not back)
    sole = m & ~shift(m, 0, -1)
    c.flat(sole, mat.hex[3], occupy=False)
    if not back:
        lx, ly = P(*lerp(ankle, tip, 0.45))
        c.put(lx, ly - 1, SHOE.hex[3], m)
        c.put(lx + 1, ly - 1, SHOE.hex[3], m)


# ---------------------------------------------------------------- forma base
def render_base(p):
    s = skeleton(p, L_BASE)
    c = Compat('#170b0c')
    T = T_BASE
    for fx in p['fx']:
        if fx[0] == 'behind':
            fx[1](c, s, p)
    if p['staff'] and p['staff'].get('layer') == 'back':
        draw_staff(c, s, p)
    c.part(capsule(s['sb'], s['eb'], T['upper'] * 0.92) | capsule(s['eb'], s['hb'], T['fore'] * 0.92), COAT_B)
    c.part(ellipse(s['hb'], T['hand'], T['hand']), SKIN_B, hl=False)
    c.part(capsule(s['hpb'], s['kb'], T['thigh'] * 0.9) | capsule(s['kb'], s['fb'], T['shin'] * 0.9), PANTS_B)
    shoe(c, s['fb'], p['footB'], True)
    hip = s['hip']
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    fl = p['flutter']
    wl = add(hip, fwd, -(T['hip'] + 0.6))
    wr = add(hip, fwd, T['hip'] + 0.2)
    hem_r = add(add(wr, down, 6.8), fwd, 0.6)
    hem_m = add(add(lerp(wl, wr, 0.4), down, 7.6 - fl * 1.2), fwd, -fl * 2.0)
    hem_l = add(add(wl, down, 6.6 - fl * 2.8), fwd, -(1.4 + fl * 4.2))
    skirt = poly([add(wl, up, 1.0), add(wr, up, 1.0), hem_r, hem_m, hem_l])
    c.part(skirt, COAT_B, hl=False)
    # vinco da aba
    for t in np.linspace(0.2, 0.9, 5):
        x, y = P(*lerp(lerp(wl, wr, 0.45), hem_m, t))
        c.put(x, y, COAT_B.hex[4], skirt)
    cl, cr = add(s['chest'], fwd, -T['chest']), add(s['chest'], fwd, T['chest'] - 0.4)
    hl, hr = add(hip, fwd, -T['hip']), add(hip, fwd, T['hip'])
    torso = poly([add(cl, up, 0.8), add(cr, up, 0.8), hr, hl]) | capsule(s['chest'], hip, T['chest'] - 0.6)
    c.part(torso, COAT, cast=1)
    a0 = add(add(s['chest'], fwd, T['chest'] - 2.4), up, 0.6)
    a1 = add(add(s['chest'], fwd, T['chest'] - 0.6), up, 0.6)
    b1 = add(hip, fwd, T['hip'] - 0.6)
    b0 = add(hip, fwd, T['hip'] - 2.0)
    shirt = poly([a0, a1, b1, b0]) & torso
    c.part(shirt, SHIRT, hl=False)
    lap = dilate(shirt) & torso & ~shirt
    c.flat(lap & shift(shirt, -1, 0), COAT.hex[4], occupy=False)
    # botões e o bolso do casaco
    for t in (0.3, 0.6):
        x, y = P(*add(lerp(a0, b0, t), fwd, -0.6))
        c.put(x, y, '#c6b0a4', torso)
    px0, py0 = P(*add(add(hip, fwd, -1.8), up, 2.2))
    for dx in range(3):
        c.put(px0 + dx, py0, COAT.hex[4], torso)
    c.part(capsule(s['hpf'], s['kf'], T['thigh']) | capsule(s['kf'], s['ff'], T['shin']), PANTS, inner=True)
    kx, ky = P(*s['kf'])
    c.put(kx, ky, PANTS.hex[0])
    shoe(c, s['ff'], p['footF'], False)
    # gola alta do casaco em volta do pescoço, por trás do queixo
    hd = s['head']
    collar = poly([(hd[0] - 3.6, hd[1] - 1.4), (hd[0] + 2.4, hd[1] - 1.0), (hd[0] + 3.4, hd[1] + 2.6),
                   (hd[0] - 4.2, hd[1] + 2.8)]) | ellipse((hd[0] - 0.4, hd[1] + 1.2), 3.6, 2.0)
    c.part(collar, COAT, cast=1)
    head125(c, s, p)
    staff_front = p['staff'] and p['staff'].get('layer', 'front') == 'front'
    if staff_front:
        draw_staff(c, s, p)
    if p['staff'] and p['staff'].get('two') and staff_front:
        c.part(ellipse(s['hb'], T['hand'], T['hand']), SKIN_B, inner=True, hl=False)
    c.part(capsule(s['sf'], s['ef'], T['upper']) | capsule(s['ef'], s['hf'], T['fore']), COAT, inner=True, cast=1,
           bias=0.06)
    ex, ey = P(*add(s['ef'], unit(s['sf'], s['ef']), -1.2))
    c.put(ex, ey, COAT.hex[3])
    hm = ellipse(s['hf'], T['hand'], T['hand'])
    c.part(hm, SKIN, inner=True, hl=False)
    if p.get('glow') and 'staffTop' in s:
        staff_glow(c, s, p['glow'])
    for fx in p['fx']:
        if fx[0] == 'front':
            fx[1](c, s, p)
    img = c.finish()
    for fx in p['fx']:
        if fx[0] == 'glow':
            fx[1](img, s, p)
    return img, s


# ---------------------------------------------------------------- armadura
def helmet(c, s, p):
    """Elmo da original (coroa de galhos, mechas, domo, protetor e viseira) com os olhos de seiva,
    os respiros e o brilho desenhados em pixels da arte."""
    C = CA
    up, fwd = s['up'], s['fwd']
    lean = p['lean']
    hc = add(add(s['neck'], up, 6.2), fwd, 0.8)
    hc = (hc[0] + p['head'][0], hc[1] + p['head'][1])
    s['helm'] = hc
    down = (-up[0], -up[1])
    for side in (-1, 1):
        b = add(add(hc, up, 4.2), fwd, side * 2.4 + 0.4)
        a1 = 180 - lean + side * 34
        m1 = add(b, d(a1), 4.2)
        a2 = a1 + side * 22
        tip = add(m1, d(a2), 3.6)
        fork = add(m1, d(a1 - side * 30), 3.0)
        br = capsule(b, m1, 1.15) | capsule(m1, tip, 0.85) | capsule(m1, fork, 0.75)
        c.part(br, C['bark'][:3])
        AF._leaf(c, tip, a2 + side * 10, 3.4, C['leaf'], 1.3)
        AF._leaf(c, fork, a1 - side * 40, 2.8, C['leaf'], 1.1)
        AF._leaf(c, lerp(b, m1, 0.5), a1 + side * 70, 2.4, C['leaf'], 1.0)
    AF._leaf(c, add(add(hc, up, 5.6), fwd, 0.2), 180 - lean - 10, 3.6, C['leaf'], 1.4)
    fl = p['flutter']
    for k, (a, ln) in enumerate(((-118, 6.0), (-100, 7.0), (-82, 5.6))):
        b = add(add(hc, fwd, -4.4), down, 1.4 + k * 1.3)
        tip = add(b, d(a - lean - fl * 12), ln + fl * 1.5)
        m = capsule(b, tip, 0.9) | capsule(b, lerp(b, tip, 0.45), 1.4)
        c.part(m, HAIR)
    dome = ellipse(hc, 6.8, 6.3, rot=-lean * 0.5)
    c.part(dome, C['bark'][:3], cast=1)
    AF._grain(c, dome & ~ellipse(add(hc, fwd, 2.6), 5.4, 4.6), C['bark'][2], every=4, x0=int(hc[0] * SC))
    face_c = add(add(hc, fwd, 3.0), up, -1.0)
    guard = ellipse(face_c, 4.4, 4.8, rot=-lean * 0.5) & dome
    c.part(guard, C['heart'], inner=True)
    vis_c = add(add(hc, fwd, 3.4), up, -0.2)
    visor = ellipse(vis_c, 3.6, 1.1, rot=-lean * 0.5) & guard
    c.flat(visor, C['dark'], occupy=False)
    for dx in (1.2, 3.6):
        ex, ey = P(*add(add(hc, fwd, dx + 0.4), up, -0.2))
        c.put(ex, ey, GLOW[0])
        c.put(ex - 1, ey, GLOW[1])
        c.put(ex + 1, ey, GLOW[2], visor)
    for k in range(3):
        x, y = P(*add(add(hc, fwd, 2.8 + k * 1.2), up, -2.9))
        c.put(x, y, C['heart'][3], guard)
        c.put(x, y + 1, C['heart'][3], guard)
    moss = ellipse(add(add(hc, up, 5.4), fwd, -0.6), 3.0, 1.0) & dilate(dome)
    c.part(moss, C['moss'])


def crack(c, start, steps):
    """Racha em pixels da arte: miolo escuro e a borda iluminada, seguindo os passos (em px do jogo)."""
    x, y = start[0] * SC, start[1] * SC
    k = 0
    for dx, dy in steps:
        nx, ny = x + dx * SC, y + dy * SC
        for t in np.linspace(0, 1, 4)[1:]:
            X, Y = int(math.floor(x + (nx - x) * t)), int(math.floor(y + (ny - y) * t))
            if 0 <= X < W and 0 <= Y < H and c.occ[Y, X]:
                c.put(X, Y, '#2a180b')
                if k % 2 == 0 and X - 1 >= 0 and c.occ[Y, X - 1]:
                    c.put(X - 1, Y, '#f8e6b8')
                k += 1
        x, y = nx, ny


def cracks(c, s, p, level):
    up, fwd = s['up'], s['fwd']
    hip, chest = s['hip'], s['chest']
    zig = [(0.6, 1), (-0.4, 1), (0.8, 1), (0.2, 1), (-0.6, 1)]
    crack(c, add(lerp(chest, hip, 0.2), fwd, -2.4), zig)
    if 'helm' in s:
        crack(c, add(add(s['helm'], up, 3.4), fwd, -3.0), [(0.5, 1), (-0.3, 1), (0.6, 1)])
    crack(c, lerp(s['hpf'], s['kf'], 0.3), [(0.4, 1), (-0.5, 1), (0.6, 1)])
    if level <= 1:
        crack(c, add(lerp(chest, hip, 0.55), fwd, 0.8), [(-0.6, 1), (0.5, 1), (-0.4, 1), (0.7, 1)])
        crack(c, add(s['sf'], up, 2.0), [(0.8, 0.6), (0.8, 0.6), (0.6, 0.8)])
        crack(c, lerp(s['kb'], s['fb'], 0.3), [(0.4, 1), (-0.4, 1)])
        for q in (add(add(s['helm'], up, 1.0), fwd, -4.6) if 'helm' in s else None, add(lerp(chest, hip, 0.75), fwd, -3.4)):
            if q is None:
                continue
            X0, Y0 = P(*q)
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0)):
                X, Y = X0 + dx, Y0 + dy
                if 0 <= X < W and 0 <= Y < H and c.occ[Y, X]:
                    c.put(X, Y, '#1e1006' if (dx, dy) != (2, 0) else '#5a3a1c')


def render_armor(p, level=3):
    s = skeleton(p, L_ARMOR)
    C = CA
    c = Compat(C['outline'])
    T = T_ARMOR
    up, fwd = s['up'], s['fwd']
    down = (-up[0], -up[1])
    hip = s['hip']
    for fx in p['fx']:
        if fx[0] == 'behind':
            fx[1](c, s, p)
    AF._cape(c, s, p)
    AF._pauldron(c, s['sb'], s, p, True)
    AF._arm_armor(c, s['sb'], s['eb'], s['hb'], True)
    c.part(capsule(s['hpb'], s['kb'], T['thigh'] * 0.9) | capsule(s['kb'], s['fb'], T['shin'] * 0.9), C['barkB'][:3])
    AF._boot(c, s['fb'], p['footB'], True)
    wl, wr = add(hip, fwd, -(T['hip'] + 0.4)), add(hip, fwd, T['hip'] + 0.4)
    for k, t0 in enumerate((0.0, 0.36, 0.68)):
        a0 = lerp(wl, wr, t0)
        a1 = lerp(wl, wr, t0 + 0.36)
        dl = 5.4 - k * 0.4 - (p['flutter'] * 1.2 if k == 0 else 0)
        plate = poly([add(a0, up, 0.6), add(a1, up, 0.6), add(add(a1, down, dl), fwd, 0.4),
                      add(add(a0, down, dl + 0.6), fwd, -0.4 - (p['flutter'] * 1.6 if k == 0 else 0))])
        c.part(plate, C['heart'][:3] if k == 1 else C['bark'][:3], inner=True)
    cl, cr = add(s['chest'], fwd, -T['chest']), add(s['chest'], fwd, T['chest'] - 0.6)
    hl, hr = add(hip, fwd, -T['hip']), add(hip, fwd, T['hip'])
    torso = poly([add(cl, up, 1.0), add(cr, up, 1.0), hr, hl]) | capsule(s['chest'], hip, T['chest'] - 0.8)
    c.part(torso, C['bark'][:3], cast=1)
    AF._grain(c, torso, C['bark'][2], every=4, x0=int(hip[0] * SC), phase=3)
    top_l = add(add(s['chest'], fwd, -3.6), up, 1.0)
    top_r = add(add(s['chest'], fwd, T['chest'] - 0.4), up, 1.0)
    bot_r = add(add(hip, fwd, T['hip'] - 0.2), up, 1.4)
    bot_m = add(add(hip, fwd, -0.4), up, 0.4)
    bot_l = add(add(hip, fwd, -3.0), up, 1.8)
    breast = poly([top_l, top_r, bot_r, bot_m, bot_l]) & torso
    c.part(breast, C['heart'], inner=True)
    # sulco no meio do peitoral e a folha sagrada brilhando (desenho em pixels da arte)
    lx, ly = P(*add(lerp(s['chest'], hip, 0.4), fwd, -0.6))
    leaf = ["..1..", ".101.", "10001", ".202.", "..1..", "..2.."]
    for j, row in enumerate(leaf):
        for i, ch in enumerate(row):
            if ch != '.':
                c.put(lx - 2 + i, ly - 3 + j, GLOW[int(ch)])
    belt = capsule(add(hip, fwd, -T['hip'] - 0.2), add(hip, fwd, T['hip'] + 0.2), 0.9)
    belt &= torso | dilate(torso)
    c.part(belt, C['vine'])
    ac = add(add(hip, fwd, 1.6), up, 0.2)
    c.part(ellipse(ac, 1.3, 1.5), C['heart'][:3])
    c.part(ellipse(add(ac, up, 1.0), 1.4, 0.7), C['bark'][:3], light_rim=False)
    thigh = capsule(s['hpf'], s['kf'], T['thigh'])
    shin = capsule(s['kf'], s['ff'], T['shin'])
    c.part(thigh | shin, C['bark'][:3], inner=True)
    AF._grain(c, thigh, C['bark'][2], every=4, x0=int(s['kf'][0] * SC), phase=1)
    AF._grain(c, shin, C['bark'][2], every=4, x0=int(s['kf'][0] * SC), phase=2)
    gr = capsule(lerp(s['kf'], s['ff'], 0.55), lerp(s['kf'], s['ff'], 0.68), T['shin']) & shin
    c.flat(gr, C['heart'][1], occupy=False)
    c.flat(gr & ~shift(gr, 1, 1), C['heart'][0], occupy=False)
    knee = ellipse(add(s['kf'], fwd, 0.6), 2.1, 1.9)
    c.part(knee, C['heart'], inner=True)
    AF._boot(c, s['ff'], p['footF'], False)
    AF._pauldron(c, s['sf'], s, p, False)
    if p.get('armsBack'):
        AF._arm_armor(c, s['sf'], s['ef'], s['hf'], False)
        helmet(c, s, p)
    else:
        helmet(c, s, p)
        AF._arm_armor(c, s['sf'], s['ef'], s['hf'], False)
    s['fist'] = s['hf']
    if level < 3:
        cracks(c, s, p, level)
    g = p.get('glow')
    if g in ('fist', 'fist2'):
        hx, hy = P(*s['hf'])
        pts = [(0, -1, 0), (1, -2, 1), (-1, -2, 1), (3, 0, 2), (-3, 0, 2), (0, -3, 1), (4, -2, 2), (2, -3, 2)]
        if g == 'fist2':
            pts += [(-4, -2, 2), (1, 2, 1), (0, -6, 0), (-1, -4, 2), (5, 1, 1), (-2, 3, 2)]
        for dx, dy, k in pts:
            c.dot(hx + dx, hy + dy, GLOW[k], '#2c5420')
    elif g == 'body':
        for q in (s['hf'], s['hb'], s['kf'], add(s['chest'], up, 1.0)):
            qx, qy = P(*q)
            for dx, dy, k in ((2, -3, 1), (-3, -1, 2), (0, -4, 0), (3, 1, 2)):
                c.dot(qx + dx, qy + dy, GLOW[k], '#2c5420')
    for fx in p['fx']:
        if fx[0] == 'front':
            fx[1](c, s, p)
    img = c.finish()
    for fx in p['fx']:
        if fx[0] == 'glow':
            fx[1](img, s, p)
    return img, s


# ---------------------------------------------------------------- montagem
def rotate(img, k, dx=0.0, lift=0.0):
    r = np.rot90(img, k).copy()
    ys, xs = np.nonzero(r[..., 3] > 0)
    crop = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    out = np.zeros((H, W, 4), np.uint8)
    h, w = crop.shape[:2]
    x0 = int(round(W / 2 - w / 2 + dx * SC))
    y0 = H - h - int(round(lift * SC))
    ys0, ys1 = max(0, y0), min(H, y0 + h)
    xs0, xs1 = max(0, x0), min(W, x0 + w)
    out[ys0:ys1, xs0:xs1] = crop[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    return out


def render(p, form, level=3):
    q = AF.grounded(p, form)
    if form == 'base':
        img, s = render_base(q)
    else:
        q = dict(q)
        q['level'] = level
        img, s = render_armor(q, level)
    if q.get('spin'):
        img = rotate(img, q['spin'], q.get('spinDx', 0), q.get('spinLift', 0))
    return img, s


def vines(img, y_cut, seed, strength=1.0):
    """Cipós na faixa da transformação (como na original, em pixels da arte)."""
    a = img[..., 3] > 0
    rng = np.random.default_rng(seed)
    cols = [hexc(c) for c in ('#bfe676', '#7ab943', '#40802d')]
    for y in range(max(0, int(y_cut) - 2), min(H, int(y_cut) + 3)):
        xs = np.nonzero(a[y])[0]
        if not len(xs):
            continue
        for x in range(xs.min() - 1, xs.max() + 2):
            if 0 <= x < W and ((x + y * 2 + seed) % 3 != 0) and rng.random() < 0.85 * strength:
                img[y, x] = cols[(x + y) % 3]
    for _ in range(int(8 * strength)):
        y = int(y_cut) - int(rng.integers(2, 12))
        x = int(rng.integers(45, 78))
        if 0 <= y < H and 0 <= x < W and img[y, x, 3] == 0:
            img[y, x] = cols[int(rng.integers(0, 3))]


def morph_frames():
    """A transformação (8 quadros) da original: o cajado brilha, vira raízes que sobem pelo corpo
    e viram a armadura, de baixo para cima."""
    out = []
    pb = pose(lean=6, legF=(20, -16), legB=(-18, 10), armF=(54, 60), armB=(40, 80),
              staff=dict(angle=178, t=0.62, hand='F'), flutter=0.2)
    pa = pose(hip=(48.0, 48.0), lean=6, legF=(20, -16), legB=(-18, 10), armF=(54, 60), armB=(40, 80), flutter=0.3)
    steps = [('base', None, 0, 'glow'), ('base', None, 0, 'glow2'), ('mix', 56, 1, 'glow2'), ('mix', 48, 2, None),
             ('mix', 40, 3, None), ('mix', 32, 4, None), ('armor', None, 5, 'body'), ('armor', None, 6, None)]
    for kind, cut, k, glow in steps:
        b = dict(pb)
        if k >= 2:
            st = dict(b['staff'])
            st['len'] = max(6, 36 - (k - 1) * 9)
            st['t'] = min(0.95, 22.0 / st['len']) if st['len'] > 22 else 0.9
            b['staff'] = st
        if glow:
            b['glow'] = 'staff2' if glow == 'glow2' else 'staff'
        imgB, _ = render(b, 'base')
        a = dict(pa)
        if glow == 'body':
            a['glow'] = 'body'
            a['flutter'] = 0.9
        imgA, _ = render(a, 'armor')
        if kind == 'base':
            img = imgB
        elif kind == 'armor':
            img = imgA
        else:
            cy = int(round(cut * SC))
            img = imgB.copy()
            img[cy:] = imgA[cy:]
            vines(img, cy, k, 1.0)
        out.append((img, 0.04 if k < 6 else 0.08))
    return out


def anims(form='base'):
    import ad_poses
    return ad_poses.base_anims() if form == 'base' else ad_poses.armor_anims()
