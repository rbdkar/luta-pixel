"""Ampliação cuidadosa de 25% para as folhas de arte convertida (Óculos, Soldador, cabeça do Corvo).

Pixel art não aguenta escala de 1,25 no vizinho mais próximo (uma linha a cada 4 sairia dobrada).
Aqui cada cor vira uma camada, as camadas são ampliadas 5× com interpolação suave e cada pixel
fica com a cor de maior peso (as bordas em escada viram curvas e diagonais limpas, sem inventar
cores); depois a imagem 5× é reduzida 4× pela cor mais frequente de cada bloco. O contorno escuro
é tirado antes e refeito no fim com 1 pixel, na cor escura do material vizinho, então ele fica fino
e contínuo em vez de engrossar e afinar ao acaso.
"""
import numpy as np
from scipy import ndimage

UP = 5      # ampliação intermediária
DOWN = 4    # 5/4 = 1,25


def luma(rgb):
    rgb = rgb.astype(float)
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def _shift(m, dx, dy):
    out = np.zeros_like(m)
    H, W = m.shape[:2]
    out[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H + min(0, -dy), max(0, -dx):W + min(0, -dx)]
    return out


def _dilate(m):
    return m | _shift(m, 1, 0) | _shift(m, -1, 0) | _shift(m, 0, 1) | _shift(m, 0, -1)


def _erode(m):
    return m & _shift(m, 1, 0) & _shift(m, -1, 0) & _shift(m, 0, 1) & _shift(m, 0, -1)


def strip_outline(img, dark=58):
    """Separa o contorno de fora (pixels escuros na borda da silhueta) do resto."""
    op = img[..., 3] > 0
    edge = op & ~_erode(op)
    ol = edge & (luma(img[..., :3]) < dark)
    inner = img.copy()
    inner[ol] = 0
    return inner, ol


def upscale(img, smooth=0.0, order=3):
    """img RGBA (h, w) → RGBA (h·1,25, w·1,25); h e w múltiplos de 4."""
    h, w = img.shape[:2]
    assert h % DOWN == 0 and w % DOWN == 0, (w, h)
    flat = img.reshape(-1, 4)
    flat = np.where(flat[:, 3:4] > 0, flat, 0)
    cols, lab = np.unique(flat, axis=0, return_inverse=True)
    lab = lab.reshape(h, w)
    H5, W5 = h * UP, w * UP
    best = np.full((H5, W5), -1.0)
    out5 = np.zeros((H5, W5), np.int32)
    for k in range(len(cols)):
        ind = (lab == k).astype(float)
        if smooth:
            ind = ndimage.gaussian_filter(ind, smooth, mode='constant')
        z = ndimage.zoom(ind, UP, order=order, mode='nearest', grid_mode=True)
        better = z > best
        out5[better] = k
        best[better] = z[better]
    # 5× → 1,25×: cor mais frequente de cada bloco 4×4
    hh, ww = H5 // DOWN, W5 // DOWN
    blocks = out5.reshape(hh, DOWN, ww, DOWN).transpose(0, 2, 1, 3).reshape(hh, ww, DOWN * DOWN)
    res = np.zeros((hh, ww), np.int32)
    for y in range(hh):
        for x in range(ww):
            v, c = np.unique(blocks[y, x], return_counts=True)
            res[y, x] = v[np.argmax(c)]
    return cols[res].astype(np.uint8)


def outline(img, line_of, fallback):
    """Contorno de 1 px por fora da silhueta, na cor escura do pixel vizinho de dentro."""
    op = img[..., 3] > 0
    ring = _dilate(op) & ~op
    out = img.copy()
    done = np.zeros_like(ring)
    for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
        take = ring & _shift(op, -dx, -dy) & ~done
        if not take.any():
            continue
        src = _shift(img, -dx, -dy)
        ys, xs = np.nonzero(take)
        for y, x in zip(ys, xs):
            out[y, x] = line_of(tuple(int(v) for v in src[y, x, :3]))
        done |= take
    return out


def make_line_of(palette_dark):
    """Escolhe a cor do contorno para cada cor de dentro: a mais escura das cores de contorno da arte
    original que tenha o matiz mais parecido (cabelo preto → quase preto, pele → marrom escuro...)."""
    pd = np.array(palette_dark, float)
    cache = {}

    def line_of(rgb):
        if rgb not in cache:
            c = np.array(rgb, float)
            if len(pd):
                # mesma direção de cor, bem mais escura
                target = c * 0.28
                i = int(np.argmin(((pd - target) ** 2).sum(1)))
                cache[rgb] = (*pd[i].astype(int), 255)
            else:
                cache[rgb] = (*(c * 0.28).astype(int), 255)
        return cache[rgb]
    return line_of


def amplia(img, pad=(1, 1, 1, 0), dark=58):
    """Frame inteiro: acolchoa (esq, cima, dir, baixo em px do jogo) até múltiplos de 4, tira o
    contorno, amplia 1,25× e refaz o contorno."""
    l, t, r, b = pad
    h, w = img.shape[:2]
    big = np.zeros((h + t + b, w + l + r, 4), np.uint8)
    big[t:t + h, l:l + w] = img
    inner, ol = strip_outline(big, dark)
    dark_cols = [tuple(int(v) for v in c) for c in np.unique(big[ol][:, :3], axis=0)] if ol.any() else []
    up = upscale(inner)
    return outline(up, make_line_of(dark_cols), (12, 8, 10, 255)) if ol.any() else up
