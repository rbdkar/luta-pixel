"""Recupera a grade de pixels de pixel art ampliada de forma irregular (ex.: gerada por IA)."""
import numpy as np
from scipy import ndimage as ndi

def edge_profile(img, axis):
    """img: HxWxC float. Retorna força de borda entre pixel i-1 e i ao longo do eixo (len = N+1)."""
    d = np.abs(np.diff(img, axis=axis)).sum(axis=2)
    prof = d.sum(axis=0) if axis == 1 else d.sum(axis=1)
    out = np.zeros(len(prof) + 2)
    out[1:-1] = prof
    # bordas borradas ocupam ~2px: suaviza levemente
    return ndi.gaussian_filter1d(out, 0.7)

def fit_lines(S, pitch=7.0, gmin=5, gmax=9, lam=None):
    """Escolhe linhas de grade (posições 0..N) maximizando força de borda com espaçamento em [gmin,gmax]."""
    N = len(S) - 1
    if lam is None:
        lam = S.mean() * 0.35
    best = np.full(N + 1, -1e18)
    prev = np.full(N + 1, -1, dtype=int)
    for x in range(0, gmax + 1):
        best[x] = S[x]
    for x in range(1, N + 1):
        for g in range(gmin, gmax + 1):
            p = x - g
            if p < 0:
                continue
            v = best[p] + S[x] - lam * (g - pitch) ** 2
            if v > best[x]:
                best[x] = v
                prev[x] = p
    # termina nas últimas gmax posições
    end = max(range(max(0, N - gmax), N + 1), key=lambda x: best[x])
    lines = [end]
    while prev[lines[-1]] >= 0:
        lines.append(prev[lines[-1]])
    return lines[::-1]

def sample_cells(rgba, xs, ys, inset=1):
    """Amostra cada célula com mediana do interior. rgba uint8 HxWx4. Retorna array (len(ys)-1, len(xs)-1, 4)."""
    H = len(ys) - 1; W = len(xs) - 1
    out = np.zeros((H, W, 4), dtype=np.uint8)
    for j in range(H):
        y0, y1 = ys[j], ys[j + 1]
        a0 = y0 + inset if y1 - y0 > 2 * inset + 1 else y0
        a1 = y1 - inset if y1 - y0 > 2 * inset + 1 else y1
        for i in range(W):
            x0, x1 = xs[i], xs[i + 1]
            b0 = x0 + inset if x1 - x0 > 2 * inset + 1 else x0
            b1 = x1 - inset if x1 - x0 > 2 * inset + 1 else x1
            cell = rgba[a0:a1, b0:b1].reshape(-1, 4).astype(int)
            alpha = np.median(cell[:, 3])
            if alpha < 128:
                out[j, i] = (0, 0, 0, 0)
            else:
                op = cell[cell[:, 3] >= 128]
                out[j, i, :3] = np.median(op[:, :3], axis=0)
                out[j, i, 3] = 255
    return out
