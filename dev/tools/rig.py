"""Rig de pixel art: monta um lutador de ~34 px a partir de poses (ângulos das juntas).

Cada personagem é um "design" (cores, proporções, cabelo e acessórios); cada quadro é
uma pose. O desenho é feito pixel a pixel (sem suavização): membros como cápsulas,
tronco como polígono, cabeça como elipse; sombreado de 3 tons com luz vinda de cima
à esquerda, contorno interno nos membros da frente e contorno externo escuro de 1 px.
Quadros de 38×36 com os pés em y = 35, como o Encapuzado.
"""
import math
import numpy as np

W, H = 38, 36


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255], np.uint8)


YY, XX = np.mgrid[0:H, 0:W]
PX = XX + 0.5
PY = YY + 0.5


def set_size(w, h, scale=1.0):
    """Muda o tamanho do quadro (lutadores maiores, como o Corvo). scale: pixels de arte por unidade
    do jogo — com scale > 1 as formas (dadas em unidades do jogo) saem com mais pixels."""
    global W, H, YY, XX, PX, PY, SCALE
    W, H = w, h
    SCALE = scale
    YY, XX = np.mgrid[0:H, 0:W]
    PX = (XX + 0.5) / scale
    PY = (YY + 0.5) / scale


def d(a):
    """Vetor da direção a (graus): 0 = para baixo, 90 = para a frente (direita), 180 = para cima."""
    r = math.radians(a)
    return (math.sin(r), math.cos(r))


def add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k)


def capsule(p0, p1, r):
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    ll = dx * dx + dy * dy
    if ll < 1e-6:
        t = np.zeros_like(PX)
    else:
        t = np.clip(((PX - x0) * dx + (PY - y0) * dy) / ll, 0, 1)
    cx = x0 + t * dx
    cy = y0 + t * dy
    return (PX - cx) ** 2 + (PY - cy) ** 2 <= r * r


def ellipse(c, rx, ry, rot=0.0):
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    x = PX - c[0]
    y = PY - c[1]
    u = x * ca + y * sa
    v = -x * sa + y * ca
    return (u / rx) ** 2 + (v / ry) ** 2 <= 1.0


def poly(points):
    """Polígono (pontos em ordem); testa o centro de cada pixel."""
    inside = np.zeros((H, W), bool)
    n = len(points)
    for i in range(n):
        x0, y0 = points[i]
        x1, y1 = points[(i + 1) % n]
        cond = ((y0 > PY) != (y1 > PY))
        xint = (x1 - x0) * (PY - y0) / ((y1 - y0) + 1e-9) + x0
        inside ^= cond & (PX < xint)
    return inside


def shift(mask, dx, dy):
    out = np.zeros_like(mask)
    ys, xs = slice(max(0, dy), H + min(0, dy)), slice(max(0, dx), W + min(0, dx))
    ys2, xs2 = slice(max(0, -dy), H + min(0, -dy)), slice(max(0, -dx), W + min(0, -dx))
    out[ys, xs] = mask[ys2, xs2]
    return out


def dilate(mask):
    return mask | shift(mask, 1, 0) | shift(mask, -1, 0) | shift(mask, 0, 1) | shift(mask, 0, -1)


class Canvas:
    def __init__(self, outline):
        self.img = np.zeros((H, W, 4), np.uint8)
        self.occ = np.zeros((H, W), bool)
        self.outline = hexc(outline)

    def part(self, mask, tones, inner=None, band=False, light_rim=True):
        """Pinta uma parte com 3 tons (luz, base, sombra). inner: cor do contorno interno."""
        if not mask.any():
            return
        light, base, shade = (hexc(t) for t in tones)
        if inner is not None:
            ring = dilate(mask) & ~mask & self.occ
            self.img[ring] = hexc(inner)
        col = np.zeros((H, W, 4), np.uint8)
        col[mask] = base
        # sombra: borda de baixo/direita; luz: borda de cima/esquerda
        dark = mask & (~shift(mask, -1, -1) | ~shift(mask, -1, 0))
        if band:
            dark |= mask & ~shift(mask, -2, 0)
        col[dark] = shade
        if light_rim:
            lit = mask & ~shift(mask, 1, 1) & ~dark
            col[lit] = light
        self.img[mask] = col[mask]
        self.occ |= mask

    def flat(self, mask, color):
        if not mask.any():
            return
        self.img[mask] = hexc(color)
        self.occ |= mask

    def px(self, x, y, color, occupy=True):
        x, y = int(round(x - 0.5)), int(round(y - 0.5))
        if 0 <= x < W and 0 <= y < H:
            self.img[y, x] = hexc(color)
            if occupy:
                self.occ[y, x] = True

    def finish(self):
        ring = dilate(self.occ) & ~self.occ
        self.img[ring] = self.outline
        return self.img


# ---------------------------------------------------------------- pose padrão
BASE = {
    'hip': (19.0, 23.5), 'lean': 4, 'head': (0.5, 0.0), 'tilt': 0,
    'armF': (25, 70), 'armB': (-15, 60), 'legF': (14, -8), 'legB': (-14, 4),
    'handF': 'fist', 'handB': 'fist', 'footF': 0, 'footB': 0,
    'fx': [],
}


def pose(**kw):
    p = dict(BASE)
    p.update(kw)
    return p


def skeleton(p, D):
    L = D['len']
    hip = p['hip']
    chest = add(hip, d(180 - p['lean']), L['torso'])
    neck = add(chest, d(180 - p['lean']), 1.5)
    head = add(neck, d(180 - p['lean'] * 0.6 - p['tilt']), L['head'])
    head = (head[0] + p['head'][0], head[1] + p['head'][1])
    sf = add(chest, d(90 - p['lean']), 1.4)
    sb = add(chest, d(-90 - p['lean']), 1.4)
    sf = (sf[0], sf[1] + 1.2)
    sb = (sb[0], sb[1] + 1.2)
    ef = add(sf, d(p['armF'][0]), L['upper'])
    hf = add(ef, d(p['armF'][0] + p['armF'][1]), L['fore'])
    eb = add(sb, d(p['armB'][0]), L['upper'])
    hb = add(eb, d(p['armB'][0] + p['armB'][1]), L['fore'])
    hpf = (hip[0] + 1.2, hip[1])
    hpb = (hip[0] - 1.2, hip[1])
    kf = add(hpf, d(p['legF'][0]), L['thigh'])
    ff = add(kf, d(p['legF'][0] + p['legF'][1]), L['shin'])
    kb = add(hpb, d(p['legB'][0]), L['thigh'])
    fb = add(kb, d(p['legB'][0] + p['legB'][1]), L['shin'])
    return dict(hip=hip, chest=chest, neck=neck, head=head, sf=sf, sb=sb, ef=ef, hf=hf, eb=eb, hb=hb,
                hpf=hpf, hpb=hpb, kf=kf, ff=ff, kb=kb, fb=fb)


def render(p, D):
    """Desenha a pose p com o design D e devolve a imagem 38×36 RGBA."""
    s = skeleton(p, D)
    C = D['colors']
    c = Canvas(C['outline'])
    T = D['thick']

    def leg(hipj, knee, foot, tones, boot, back, foot_angle):
        k = 0.82 if back else 1.0
        c.part(capsule(hipj, knee, T['thigh'] * k) | capsule(knee, foot, T['shin'] * k), tones,
               inner=None if back else C['inner'])
        fa = foot_angle
        tip = add(foot, d(90 + fa), D['len']['foot'])
        c.part(capsule((foot[0] - 0.6, foot[1]), tip, 1.15), boot, inner=None if back else C['inner'], light_rim=False)

    def arm(sh, el, hand, tones, skin, back, style):
        k = 0.85 if back else 1.0
        sleeve = D.get('sleeve', 'long')
        if sleeve == 'long':
            c.part(capsule(sh, el, T['upper'] * k) | capsule(el, hand, T['fore'] * k), tones,
                   inner=None if back else C['inner'])
        else:
            c.part(capsule(sh, el, T['upper'] * k), tones, inner=None if back else C['inner'])
            c.part(capsule(el, hand, T['fore'] * k), skin, inner=None if back else C['inner'])
        if 'wrap' in C and not back:
            w = add(el, (hand[0] - el[0], hand[1] - el[1]), 0.62)
            c.part(capsule(w, add(w, (hand[0] - el[0], hand[1] - el[1]), 0.18), T['fore'] * k + 0.1), C['wrap'], light_rim=False)
        r = 1.55 if style == 'fist' else 1.3
        c.part(ellipse(hand, r, r), C['hand'], inner=None if back else C['inner'], light_rim=False)

    # efeitos atrás do corpo
    for fx in p['fx']:
        if fx[0] == 'behind':
            fx[1](c, s)

    # cabelo/acessórios de trás (rabo de cavalo, faixa, cachecol)
    D['back'](c, s, p)
    arm(s['sb'], s['eb'], s['hb'], C['sleeveB'], C['skinB'], True, p['handB'])
    leg(s['hpb'], s['kb'], s['fb'], C['legsB'], C['bootB'], True, p['footB'])
    # tronco
    hl, hr = add(s['hip'], d(-90 - p['lean']), D['hipw']), add(s['hip'], d(90 - p['lean']), D['hipw'])
    cl, cr = add(s['chest'], d(-90 - p['lean']), D['chestw']), add(s['chest'], d(90 - p['lean']), D['chestw'])
    torso = poly([cl, cr, hr, hl]) | capsule(s['chest'], s['hip'], D['chestw'] - 0.4)
    c.part(torso, C['torso'], band=True)
    D['torso'](c, s, p)
    leg(s['hpf'], s['kf'], s['ff'], C['legs'], C['boot'], False, p['footF'])
    D['waist'](c, s, p)
    # cabeça
    D['head'](c, s, p)
    arm(s['sf'], s['ef'], s['hf'], C['sleeve'], C['skin'], False, p['handF'])
    for fx in p['fx']:
        if fx[0] == 'front':
            fx[1](c, s)
    img = c.finish()
    for fx in p['fx']:
        if fx[0] == 'glow':
            fx[1](img, s)
    return img
