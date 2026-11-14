"""Rig do Ademoir (quadros de 96×64, pés na linha de baixo, corpo centrado em x = 48).

Duas formas desenhadas pose a pose, pixel a pixel (sem suavização):
  base     o andarilho: a cabeça é a da arte enviada (cabelo vermelho, barba), o corpo é do rig:
           casaco comprido aberto com a camisa clara, calça escura, tênis claros e o cajado de
           ponta em forquilha.
  armadura a forma de Armadura de Carvalho Sagrado (sem o cajado, que virou a armadura): elmo com
           coroa de galhos e folhas, viseira com olhos de seiva, ombreiras de casca em camadas,
           peitoral de cerne com a folha sagrada, cinto de cipó com fivela de bolota, saiote de
           placas, manoplas grandes, caneleiras com joelheira e botas de raiz, capa de folhas atrás.

Uma pose é um dicionário de ângulos (graus; 0 = para baixo, 90 = para a frente, 180 = para cima).
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import rig
from rig import capsule, ellipse, poly, add, d, shift, dilate, hexc

SC = float(os.environ.get('LUTA_ART_SCALE', '1'))  # pixels de arte por unidade do jogo (1 = folhas atuais)
W, H = int(round(96 * SC)), int(round(64 * SC))
rig.set_size(W, H, SC)
HERE = os.path.dirname(os.path.abspath(__file__))


def G():
    """Grade de centros de pixel (depois do set_size)."""
    return rig.PX, rig.PY


# ---------------------------------------------------------------- tela
class Canvas:
    def __init__(self, outline):
        self.img = np.zeros((H, W, 4), np.uint8)
        self.occ = np.zeros((H, W), bool)
        self.outline = hexc(outline)

    def part(self, mask, tones, inner=None, band=False, light_rim=True, rim2=False):
        """Pinta uma parte com tons (luz, base, sombra[, sombra funda]); inner: contorno interno
        onde a parte encosta no que já foi pintado (deixa a parte da frente legível)."""
        if not mask.any():
            return
        tones = [hexc(t) for t in tones]
        light, base, shade = tones[0], tones[1], tones[2]
        deep = tones[3] if len(tones) > 3 else shade
        if inner is not None:
            ring = dilate(mask) & ~mask & self.occ
            self.img[ring] = hexc(inner)
        col = np.zeros((H, W, 4), np.uint8)
        col[mask] = base
        dark = mask & (~shift(mask, -1, -1) | ~shift(mask, -1, 0))
        if band:
            dark |= mask & ~shift(mask, -2, 0)
        col[dark] = shade
        if rim2:
            deepm = mask & (~shift(mask, 0, -1)) & dark
            col[deepm] = deep
        if light_rim:
            lit = mask & ~shift(mask, 1, 1) & ~dark
            col[lit] = light
        self.img[mask] = col[mask]
        self.occ |= mask

    def flat(self, mask, color, occupy=True):
        if not mask.any():
            return
        self.img[mask] = hexc(color)
        if occupy:
            self.occ |= mask

    def px(self, x, y, color, occupy=True):
        x, y = int(math.floor(x * SC)), int(math.floor(y * SC))
        if 0 <= x < W and 0 <= y < H:
            self.img[y, x] = hexc(color)
            if occupy:
                self.occ[y, x] = True

    def paste(self, rgba, x0, y0, inner=None):
        """Cola um sprite (RGBA) com o canto em (x0, y0)."""
        h, w = rgba.shape[:2]
        a = rgba[..., 3] > 0
        m = np.zeros((H, W), bool)
        ys, xs = np.nonzero(a)
        for y, x in zip(ys, xs):
            X, Y = x + x0, y + y0
            if 0 <= X < W and 0 <= Y < H:
                m[Y, X] = True
                self.img[Y, X] = rgba[y, x]
        if inner is not None:
            ring = dilate(m) & ~m & self.occ
            self.img[ring] = hexc(inner)
        self.occ |= m
        return m

    def finish(self):
        ring = dilate(self.occ) & ~self.occ
        self.img[ring] = self.outline
        return self.img


def seg_mask(p0, p1, r):
    return capsule(p0, p1, r)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    return (dx / L, dy / L)


# ---------------------------------------------------------------- esqueleto
def skeleton(p, L):
    hip = p['hip']
    lean = p['lean']
    up = d(180 - lean)
    chest = add(hip, up, L['torso'])
    neck = add(chest, up, L['neck'])
    fwd = d(90 - lean)
    sf = add(chest, fwd, L['shoulder'])
    sb = add(chest, fwd, -L['shoulder'] * 0.6)
    sf = (sf[0], sf[1] + 1.0)
    sb = (sb[0], sb[1] + 1.0)
    ef = add(sf, d(p['armF'][0]), L['upper'])
    hf = add(ef, d(p['armF'][0] + p['armF'][1]), L['fore'])
    eb = add(sb, d(p['armB'][0]), L['upper'])
    hb = add(eb, d(p['armB'][0] + p['armB'][1]), L['fore'])
    hpf = add(hip, fwd, L['hipw'] * 0.45)
    hpb = add(hip, fwd, -L['hipw'] * 0.45)
    kf = add(hpf, d(p['legF'][0]), L['thigh'])
    ff = add(kf, d(p['legF'][0] + p['legF'][1]), L['shin'])
    kb = add(hpb, d(p['legB'][0]), L['thigh'])
    fb = add(kb, d(p['legB'][0] + p['legB'][1]), L['shin'])
    head = (neck[0] + p['head'][0], neck[1] + p['head'][1])
    return dict(hip=hip, chest=chest, neck=neck, head=head, sf=sf, sb=sb, ef=ef, hf=hf, eb=eb, hb=hb,
                hpf=hpf, hpb=hpb, kf=kf, ff=ff, kb=kb, fb=fb, up=up, fwd=fwd)


BASE_POSE = {
    'hip': (48.0, 51.5), 'lean': 3, 'head': (0.0, 0.0),
    'armF': (20, 60), 'armB': (-12, 50), 'legF': (10, -6), 'legB': (-8, 4),
    'footF': 0, 'footB': 0, 'handF': 'fist', 'handB': 'fist',
    'staff': None, 'flutter': 0.0, 'fx': [], 'rot': 0, 'blink': False, 'mouth': False,
}


def pose(**kw):
    p = dict(BASE_POSE)
    p.update(kw)
    return p


# ---------------------------------------------------------------- base: cabeça da arte enviada
def load_head():
    """Cabeça do Ademoir tirada do quadro parado sem o cajado (38 px): cabelo, rosto e barba."""
    sys.path.insert(0, HERE)
    from ad_pal import PALETTE, RAMP_IDX
    idx = np.load(os.path.join(HERE, 'idle38_nostaff.npy'))
    keep = set(RAMP_IDX['hair'] + RAMP_IDX['skin'] + RAMP_IDX['beard'] + RAMP_IDX['eye'] + RAMP_IDX['shirt'] + [0])
    top = 17
    h = idx[:top + 1].copy()
    m = np.isin(h, list(keep)) & (h >= 0)
    # nas duas últimas linhas só o queixo (pele/barba), sem os ombros
    for y in (top - 1, top):
        for x in range(h.shape[1]):
            if h[y, x] in RAMP_IDX['shirt'] or (h[y, x] == 0 and not (9 <= x <= 16)):
                m[y, x] = False
    rgba = np.zeros(h.shape + (4,), np.uint8)
    for y, x in zip(*np.nonzero(m)):
        r, g, b = PALETTE[h[y, x]][:3]
        rgba[y, x] = (r, g, b, 255)
    # contorno de 1 px em volta da cabeça
    a = rgba[..., 3] > 0
    big = np.zeros((a.shape[0] + 2, a.shape[1] + 2), bool)
    big[1:-1, 1:-1] = a
    ring = (np.roll(big, 1, 0) | np.roll(big, -1, 0) | np.roll(big, 1, 1) | np.roll(big, -1, 1)) & ~big
    out = np.zeros(big.shape + (4,), np.uint8)
    out[1:-1, 1:-1] = rgba
    out[ring] = (0x17, 0x0b, 0x0c, 255)
    # âncora: o meio do queixo (pescoço), em coordenadas do sprite com a borda
    return out, (13 + 1, 15 + 1)


HEAD_BASE = None


def head_base():
    global HEAD_BASE
    if HEAD_BASE is None:
        HEAD_BASE = load_head()
    return HEAD_BASE
