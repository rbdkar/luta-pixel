"""Rig da repaginada (25% a mais de resolução que a original).

As formas continuam dadas em unidades do jogo (os mesmos esqueletos e poses das versões originais) e
são calculadas numa grade 1,25× mais densa: o rig.py faz isso com rig.set_size(w, h, 1.25). Este
módulo só cuida do acabamento:

  - sombreamento de 5 tons (brilho, luz, base, sombra, sombra funda) pelo volume de cada parte,
    com a luz de cima à esquerda e bem de frente, como no resto do elenco;
  - sombra projetada: uma parte da frente escurece o que ficou embaixo/atrás dela;
  - linha interna onde uma parte da frente cobre outra;
  - contorno colorido: cada material ganha o contorno no tom escuro dele.

Cada pixel guarda o material e o tom, então a sombra projetada só desce tons da própria paleta.
"""
import math

import numpy as np
from scipy import ndimage

import rig
from rig import shift, dilate, hexc

LIGHT = np.array([-0.38, -0.58, 0.72])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
LIGHT_FACE = np.array([0.12, -0.5, 0.86])  # rosto: luz quase de frente, para os olhos ficarem claros
LIGHT_FACE = LIGHT_FACE / np.linalg.norm(LIGHT_FACE)
CUTS = (0.95, 0.85, 0.52, 0.18)  # brilho > luz > base > sombra > funda
FIXED = 5  # tom de pixels de detalhe (não mudam com a sombra projetada)


def size():
    return rig.W, rig.H


def scale():
    return getattr(rig, 'SCALE', 1.0)


def mix(a, b, t):
    a, b = hexc(a).astype(float), hexc(b).astype(float)
    return '#%02x%02x%02x' % tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


class Mat:
    """Material: 5 tons (do mais claro ao mais escuro) e a cor do contorno."""

    def __init__(self, tones, line):
        assert len(tones) == 5
        self.tones = [hexc(t) for t in tones]
        self.line = hexc(line)
        self.hex = list(tones)

    def darker(self, k=1):
        """O mesmo material um passo mais escuro (membros do lado de trás)."""
        t = self.hex
        return Mat(t[k:] + [mix(t[-1], '#000000', 0.25 * i) for i in range(1, k + 1)], '#%02x%02x%02x' % tuple(self.line[:3]))


def relief(mask, R):
    dist = ndimage.distance_transform_edt(mask)
    t = np.clip(dist / max(R, 0.5), 0, 1)
    h = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * R
    return ndimage.gaussian_filter(h, 0.85)


def intensity(mask, R, light):
    h = relief(mask, R)
    gy, gx = np.gradient(h)
    n = np.stack([-gx, -gy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n @ light


class Canvas:
    def __init__(self, outline='#140c10'):
        W, H = size()
        self.W, self.H = W, H
        self.img = np.zeros((H, W, 4), np.uint8)
        self.occ = np.zeros((H, W), bool)
        self.lines = np.zeros((H, W, 4), np.uint8)
        self.mid = np.full((H, W), -1, np.int16)
        self.tone = np.zeros((H, W), np.int8)
        self.mats = []
        self.outline = hexc(outline)

    # ------------------------------------------------------------ partes
    def _mat_id(self, mat):
        for i, m in enumerate(self.mats):
            if m is mat:
                return i
        self.mats.append(mat)
        return len(self.mats) - 1

    def part(self, mask, mat, light=None, R=None, inner=False, cast=0, bias=0.0, hl=True, keep=None,
             cuts=CUTS):
        """Pinta uma parte com sombreamento de 5 tons pelo volume dela.
        inner: linha (cor do contorno do material) no que já estava pintado em volta — separa a parte
        da frente do que ficou atrás. cast: tamanho da sombra que ela projeta embaixo/à direita.
        bias: soma na luz (negativo escurece a parte toda). keep: onde a parte não pinta por cima."""
        if keep is not None:
            mask = mask & ~keep
        if not mask.any():
            return mask
        light = LIGHT if light is None else light
        if cast:
            band = np.zeros_like(mask)
            for k in range(1, cast + 1):
                band |= shift(mask, k, k) | shift(mask, 0, k) | shift(mask, k - 1, k)
            band &= ~mask & self.occ & (self.mid >= 0) & (self.tone != FIXED)
            self.shade(band, 3)
        if inner:
            ring = dilate(mask) & ~mask & self.occ
            self.img[ring] = mat.line
            self.tone[ring] = FIXED
        if R is None:
            R = float(np.clip(ndimage.distance_transform_edt(mask).max(), 1.5, 9.0))
        I = intensity(mask, R, light) + bias
        idx = np.full(mask.shape, 4, np.int8)
        for k, c in enumerate(cuts):
            idx[(I > c) & (idx == 4)] = k
        if not hl:
            idx[idx == 0] = 1
        mi = self._mat_id(mat)
        for k in range(5):
            m = mask & (idx == k)
            self.img[m] = mat.tones[k]
        self.tone[mask] = idx[mask]
        self.mid[mask] = mi
        self.occ |= mask
        self.lines[mask] = mat.line
        return mask

    def shade(self, region, at_least):
        """Escurece uma região até pelo menos o tom dado, na paleta do material de cada pixel."""
        ys, xs = np.nonzero(region)
        for y, x in zip(ys, xs):
            m = self.mid[y, x]
            if m < 0 or self.tone[y, x] == FIXED:
                continue
            t = max(int(self.tone[y, x]), at_least)
            self.tone[y, x] = t
            self.img[y, x] = self.mats[m].tones[t]

    def lighten(self, region, at_most):
        ys, xs = np.nonzero(region)
        for y, x in zip(ys, xs):
            m = self.mid[y, x]
            if m < 0 or self.tone[y, x] == FIXED:
                continue
            t = min(int(self.tone[y, x]), at_most)
            self.tone[y, x] = t
            self.img[y, x] = self.mats[m].tones[t]

    def flat(self, mask, color, occupy=True, line=None):
        if not mask.any():
            return
        self.img[mask] = hexc(color)
        self.tone[mask] = FIXED
        if occupy:
            self.occ |= mask
            self.lines[mask] = hexc(line) if line else 0

    # ------------------------------------------------------------ pixels (coordenadas da arte)
    def put(self, x, y, color, within=None):
        if 0 <= x < self.W and 0 <= y < self.H and (within is None or within[y, x]):
            self.img[y, x] = hexc(color)
            self.tone[y, x] = FIXED
            return True
        return False

    def dot(self, x, y, color, line=None):
        """Pixel que ocupa (entra no contorno)."""
        if 0 <= x < self.W and 0 <= y < self.H:
            self.img[y, x] = hexc(color)
            self.occ[y, x] = True
            self.tone[y, x] = FIXED
            self.lines[y, x] = hexc(line) if line else 0

    def px(self, x, y, color, occupy=True):
        """Compatível com o Canvas original: x, y em unidades do jogo."""
        s = scale()
        X, Y = int(math.floor(x * s)), int(math.floor(y * s))
        if occupy:
            self.dot(X, Y, color)
        else:
            self.put(X, Y, color)

    # ------------------------------------------------------------ contorno
    def finish(self):
        W, H = self.W, self.H
        ring = dilate(self.occ) & ~self.occ
        out = self.img
        done = np.zeros_like(ring)
        for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
            take = ring & shift(self.occ, -dx, -dy) & ~done
            if not take.any():
                continue
            src = np.zeros_like(self.lines)
            ys, xs = slice(max(0, -dy), H + min(0, -dy)), slice(max(0, -dx), W + min(0, -dx))
            ys2, xs2 = slice(max(0, dy), H + min(0, dy)), slice(max(0, dx), W + min(0, dx))
            src[ys, xs] = self.lines[ys2, xs2]
            col = np.where(src[..., 3:4] > 0, src, self.outline)
            out[take] = col[take]
            done |= take
        out[ring, 3] = 255
        return out


def P(x, y):
    """Ponto em unidades do jogo → pixel da arte."""
    s = scale()
    return int(math.floor(x * s)), int(math.floor(y * s))


def curly(c, mask, mat, anchor, seed=0, spacing=3.5, r=2.15, light=None):
    """Cabelo cacheado em cachos: cada cacho é uma bolinha com luz própria (brilho em cima à esquerda,
    sombra embaixo à direita) e o vão entre eles fica escuro. O volume da massa toda decide o tom de
    base de cada cacho. A grade acompanha a cabeça (anchor, em pixels), então os cachos não "fervem"
    de um quadro para o outro. Cachos de baixo cobrem os de cima, como telhas."""
    if not mask.any():
        return mask
    light = LIGHT if light is None else light
    R = float(np.clip(ndimage.distance_transform_edt(mask).max(), 1.5, 9.0))
    I = intensity(mask, R, light)
    base = np.full(mask.shape, 4, np.int8)
    for k, cut in enumerate(CUTS):
        base[(I > cut) & (base == 4)] = k
    mi = c._mat_id(mat)
    gap = np.minimum(base + 1, 4)
    for k in range(5):
        c.img[mask & (gap == k)] = mat.tones[k]
    c.tone[mask] = gap[mask]
    c.mid[mask] = mi
    c.occ |= mask
    c.lines[mask] = mat.line
    H, W = mask.shape
    YY, XX = np.mgrid[0:H, 0:W]
    ys, xs = np.nonzero(mask)
    rh = spacing * 0.87
    ax, ay = anchor
    j0, j1 = int(math.floor((ys.min() - ay) / rh)) - 1, int(math.ceil((ys.max() - ay) / rh)) + 1
    i0, i1 = int(math.floor((xs.min() - ax) / spacing)) - 1, int(math.ceil((xs.max() - ax) / spacing)) + 1
    for j in range(j0, j1 + 1):
        for i in range(i0, i1 + 1):
            h = (i * 73856093 ^ j * 19349663 ^ seed * 83492791) & 0xffff
            cx = ax + i * spacing + (spacing / 2 if j % 2 else 0) + ((h % 5) - 2) * 0.25
            cy = ay + j * rh + (((h >> 4) % 5) - 2) * 0.2
            iy, ix = int(cy), int(cx)
            if not (0 <= iy < H and 0 <= ix < W) or not mask[iy, ix]:
                continue
            rr = r * (0.9 + 0.2 * ((h >> 8) % 3) / 2)
            nx, ny = (XX + 0.5 - cx) / rr, (YY + 0.5 - cy) / rr
            disc = (nx * nx + ny * ny <= 1.0) & mask
            if not disc.any():
                continue
            nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
            li = nx * light[0] + ny * light[1] + nz * light[2]
            off = np.where(li > 0.82, -1, np.where(li > 0.42, 0, np.where(li > 0.0, 1, 2)))
            b = int(base[iy, ix])
            t = np.clip(b + off, 0, 4).astype(np.int8)
            for k in range(5):
                c.img[disc & (t == k)] = mat.tones[k]
            c.tone[disc] = t[disc]
    return mask
