"""Ferramentas de pixel art de verdade para os sprites dos menus (usadas por pixelar_menus.py).

pixelize(): reduz um sprite liso/gerado para a grade lógica (cada pixel = 3 unidades do palco do menu),
com alfa binário (brilho e halo somem), paleta curta sem pontilhado (degradê vira faixas), sem pixels
soltos. Texto: bitmap exato da Jersey 10 (fonte pixel com grade de 75/1400 em), amostrado no centro de
cada pixel do desenho — nada de anti-aliasing.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'jersey-10-latin-400-normal.woff2')
_K = 8
_font = ImageFont.truetype(FONT, 1400 / 75 * _K)


def text_mask(s, tracking=1):
    """Máscara booleana do texto na Jersey 10 (1 pixel do desenho = 1 pixel); tracking: espaço extra."""
    glyphs = []
    for ch in s:
        if ch == ' ':
            glyphs.append(None)
            continue
        asc, desc = _font.getmetrics()
        w = int(_font.getlength(ch)) + _K * 4
        im = Image.new('L', (w, asc + desc + _K * 2), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = '1'
        d.text((_K, _K), ch, fill=255, font=_font)
        a = np.array(im) > 127
        glyphs.append((a[_K // 2::_K, _K // 2::_K], int(round(_font.getlength(ch) / _K))))
    # linha de base comum: todas as máscaras têm a mesma altura (mesma origem do texto)
    H = max(g[0].shape[0] for g in glyphs if g)
    cols = []
    for g in glyphs:
        if g is None:
            cols.append(np.zeros((H, 3), bool))
            continue
        m, adv = g
        xs = np.nonzero(m.any(0))[0]
        m = m[:, xs.min():xs.max() + 1] if len(xs) else m[:, :adv]
        cols.append(np.pad(m, ((0, H - m.shape[0]), (0, 0))))
        cols.append(np.zeros((H, tracking), bool))
    out = np.concatenate(cols[:-1] if cols and not cols[-1].any() else cols, 1)
    ys = np.nonzero(out.any(1))[0]
    return out, ys.min(), ys.max()


def cap_rows():
    """Linhas (na máscara) do topo e da base das maiúsculas sem acento: para alinhar textos diferentes."""
    m, y0, y1 = text_mask('H')
    return y0, y1


def premul_resize(img, size):
    a = np.array(img.convert('RGBA')).astype(np.float64) / 255.0
    pm = a.copy()
    pm[..., :3] *= pm[..., 3:4]
    big = Image.fromarray((pm * 255).round().astype(np.uint8), 'RGBA')
    sm = np.array(big.resize(size, Image.BOX)).astype(np.float64) / 255.0
    al = sm[..., 3:4]
    with np.errstate(divide='ignore', invalid='ignore'):
        rgb = np.where(al > 0, sm[..., :3] / np.maximum(al, 1e-6), 0)
    return np.clip(rgb * 255, 0, 255), al[..., 0]


def quantize(rgb, mask, k):
    px = rgb[mask].round().astype(np.uint8)
    if len(px) == 0:
        return rgb
    strip = Image.fromarray(px.reshape(-1, 1, 3))
    q = strip.quantize(colors=k, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:k * 3]).reshape(-1, 3)
    idx = np.array(q).ravel()
    out = rgb.copy()
    out[mask] = pal[idx]
    return out


def despeckle(rgba, passes=1):
    """Pixel com cor que nenhum dos 4 vizinhos tem vira a cor mais comum em volta (ruído some)."""
    a = rgba.copy()
    H, W = a.shape[:2]
    for _ in range(passes):
        key = (a[..., 0].astype(np.int64) << 24) | (a[..., 1].astype(np.int64) << 16) | (a[..., 2].astype(np.int64) << 8) | a[..., 3]
        new = a.copy()
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                if a[y, x, 3] == 0:
                    continue
                nb = [key[y - 1, x], key[y + 1, x], key[y, x - 1], key[y, x + 1]]
                if key[y, x] in nb:
                    continue
                vals, cnt = np.unique(nb, return_counts=True)
                if cnt.max() >= 3:
                    k = int(vals[cnt.argmax()])
                    if k & 255:
                        new[y, x] = ((k >> 24) & 255, (k >> 16) & 255, (k >> 8) & 255, k & 255)
        a = new
    return a


def pixelize(img, size, k=10, alpha_cut=0.5, despeckle_passes=1, min_island=2):
    rgb, al = premul_resize(img, size)
    amax = al.max() if al.max() > 0 else 1
    mask = al >= alpha_cut * amax
    lab, n = ndi.label(mask)
    if n > 1:
        sz = ndi.sum(mask, lab, range(1, n + 1))
        mask = np.isin(lab, 1 + np.nonzero(sz > min_island)[0])
    rgb = quantize(rgb, mask, k)
    out = np.zeros(rgb.shape[:2] + (4,), np.uint8)
    out[..., :3] = rgb.round().astype(np.uint8)
    out[..., 3] = mask * 255
    if despeckle_passes:
        out = despeckle(out, despeckle_passes)
    return out


def stamp_text(rgba, s, color, cx=None, cy=None, shadow=None, tracking=1, top=None, scale=1):
    """Escreve s (Jersey 10, bitmap) centrado em (cx, cy) — cy = meio da altura das maiúsculas.
    scale: cada pixel da fonte vira scale×scale pixels do sprite (títulos e selos grandes)."""
    m, y0, y1 = text_mask(s, tracking)
    c0, c1 = cap_rows()
    if scale > 1:
        m = np.kron(m, np.ones((scale, scale), bool))
        c0, c1 = c0 * scale, (c1 + 1) * scale - 1
    H, W = rgba.shape[:2]
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    ox = int(round(cx - m.shape[1] / 2))
    oy = int(round(cy - (c0 + c1 + 1) / 2)) if top is None else top - c0
    out = rgba.copy()
    for (dx, dy, col) in ([(0, scale, shadow)] if shadow is not None else []) + [(0, 0, color)]:
        ys, xs = np.nonzero(m)
        ys = ys + oy + dy
        xs = xs + ox + dx
        ok = (ys >= 0) & (ys < H) & (xs >= 0) & (xs < W)
        out[ys[ok], xs[ok], :3] = col
        out[ys[ok], xs[ok], 3] = 255
    return out


def save(rgba, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    op = rgba[..., 3] > 0
    cols, inv = np.unique(rgba[op][:, :3], axis=0, return_inverse=True)
    if len(cols) < 256:
        idx = np.full(op.shape, len(cols), np.uint8)
        idx[op] = inv.ravel()
        im = Image.fromarray(idx, 'P')
        im.putpalette(list(cols.ravel()) + [0, 0, 0])
        im.save(path, optimize=True, transparency=len(cols))
    else:
        Image.fromarray(rgba).save(path, optimize=True)


# ------------------------------------------------------------------ cores do tema
THEMES = {
    'vermelho': {'accent': '#ff3b3b', 'accent2': '#ff9a8a', 'deep': '#7a0d14'},
    'verde': {'accent': '#3bd46a', 'accent2': '#a6f0b8', 'deep': '#0e5a26'},
    'roxo': {'accent': '#b45cff', 'accent2': '#dcb4ff', 'deep': '#4a1678'},
    'marrom': {'accent': '#c9874a', 'accent2': '#ecc9a2', 'deep': '#5a3417'},
    'azul': {'accent': '#3aa8ff', 'accent2': '#b6dcff', 'deep': '#0d3d78'},
}


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def mix(a, b, t):
    return (np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t).round().astype(int)


def ramp(theme):
    """Rampa curta do tema (do contorno ao brilho), com o escuro puxado para um neutro frio."""
    t = THEMES[theme]
    A, A2, D = hexrgb(t['accent']), hexrgb(t['accent2']), hexrgb(t['deep'])
    ink = np.array([14, 9, 16], float)
    return {
        'outline': mix(ink, D, 0.18),
        'fill': mix(ink, D, 0.42),
        'fill_hi': mix(ink, D, 0.6),
        'fill_sel': mix(D, A, 0.18),
        'fill_sel_hi': mix(D, A, 0.42),
        'border': mix(D, A, 0.45),
        'border_sel': A.round().astype(int),
        'shine': mix(A, A2, 0.6),
        'text': mix(A2, [235, 228, 232], 0.55),
        'text_sel': mix([255, 255, 255], A2, 0.15),
        'shadow': mix(ink, D, 0.1),
    }


# fonte mínima 5 linhas para os rótulos das teclas (a Jersey 10 é grande demais para caber numa tecla)
TINY = {
    'E': ['###', '#..', '##.', '#..', '###'],
    'N': ['#..#', '##.#', '#.##', '#..#', '#..#'],
    'T': ['###', '.#.', '.#.', '.#.', '.#.'],
    'R': ['##.', '#.#', '##.', '#.#', '#.#'],
    'S': ['.##', '#..', '.#.', '..#', '##.'],
    'C': ['.##', '#..', '#..', '#..', '.##'],
    'P': ['##.', '#.#', '##.', '#..', '#..'],
    'A': ['.#.', '#.#', '###', '#.#', '#.#'],
    'O': ['.#.', '#.#', '#.#', '#.#', '.#.'],
    'J': ['..#', '..#', '..#', '#.#', '.#.'],
    'K': ['#.#', '#.#', '##.', '#.#', '#.#'],
    'L': ['#..', '#..', '#..', '#..', '###'],
    'I': ['###', '.#.', '.#.', '.#.', '###'],
    'U': ['#.#', '#.#', '#.#', '#.#', '###'],
}


def tiny_mask(s):
    cols = []
    for ch in s:
        g = TINY[ch]
        cols.append(np.array([[c == '#' for c in row] for row in g]))
        cols.append(np.zeros((5, 1), bool))
    return np.concatenate(cols[:-1], 1)
