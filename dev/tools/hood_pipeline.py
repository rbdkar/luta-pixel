"""Quadros finais do encapuzado: alfa binário, paleta comum às 2 folhas e contorno de 1px."""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.cluster.vq import kmeans2
D = '/home/claude/work/hood/'
OUTLINE = np.array([18, 10, 26])
meta = json.load(open(D + 'meta.json'))

import colorsys

def recolor_walk(rgb):
    """Leva o roxo da folha de andar para o da folha de luta (mesma matiz, +38% saturação)."""
    out = rgb.copy()
    h, w = rgb.shape[:2]
    for y in range(h):
        for x in range(w):
            r, g, b = rgb[y, x] / 255.
            hh, ss, vv = colorsys.rgb_to_hsv(r, g, b)
            skin = hh > 0.85 or (ss < 0.25 and vv > 0.5)
            if 0.6 < hh <= 0.85 and not skin and vv > 0.06:
                ss = min(1.0, ss * 1.38)
                vv = min(1.0, vv * (1.0 + 0.12 * max(0.0, (vv - 0.3) / 0.3)))  # realce leve nas luzes
                out[y, x] = np.array(colorsys.hsv_to_rgb(hh, ss, vv)) * 255
    return out

def load(sheet, k):
    rgb, cov = np.load(f'{D}rgb_{sheet}_{k:02d}.npy'), np.load(f'{D}cov_{sheet}_{k:02d}.npy')
    if sheet == 'walk':
        rgb = recolor_walk(rgb)
    return rgb, cov

def mask_of(rgb, cov, thr=0.45):
    m = cov >= thr
    # remove poeira solta (1-2 células isoladas)
    lab, n = ndi.label(m, structure=np.ones((3, 3)))
    if n > 1:
        sizes = ndi.sum(m, lab, range(1, n + 1))
        for i, s in enumerate(sizes, 1):
            if s <= 2:
                m &= lab != i
    return m

def is_effect(c):
    """Cores do brilho roxo (energia), que não ganham contorno escuro."""
    r, g, b = c
    return (b > 150 and b - g > 55 and r > 95) or (min(c) > 165 and b > g + 15)

def build_palette(K=26):
    samples = []
    for sheet in ['walk', 'fight']:
        for m in meta[sheet]:
            rgb, cov = load(sheet, m['k'])
            samples.append(rgb[mask_of(rgb, cov)])
    pal, _ = kmeans2(np.concatenate(samples).astype(float), K, minit='++', seed=11)
    np.save(D + 'palette.npy', pal)
    return pal

def finalize(rgb, keep, pal):
    h, w = keep.shape
    d = ((rgb[:, :, None, :] - pal[None, None]) ** 2).sum(-1)
    q = pal[d.argmin(-1)]
    out = np.zeros((h + 2, w + 2, 4), np.uint8)
    out[1:-1, 1:-1, :3] = np.where(keep[..., None], q, 0).clip(0, 255).astype(np.uint8)
    out[1:-1, 1:-1, 3] = keep * 255
    op = np.pad(keep, 1)
    body = np.zeros(op.shape, bool)
    qq = np.zeros(op.shape + (3,)); qq[1:-1, 1:-1] = q
    lum = qq @ [0.3, 0.55, 0.15]
    for y, x in zip(*np.where(op)):
        if lum[y, x] > 45 and not is_effect(qq[y, x]):
            body[y, x] = True
    ring = np.zeros(op.shape, bool)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ring |= np.roll(np.roll(body, dy, 0), dx, 1)
    ring &= ~op
    out[ring, :3] = OUTLINE
    out[ring, 3] = 255
    return out

def crop_alpha(f):
    a = f[..., 3] > 0
    rr = np.where(a.any(1))[0]; cc = np.where(a.any(0))[0]
    return f[rr[0]:rr[-1] + 1, cc[0]:cc[-1] + 1]

def frame(sheet, k, pal, cut=None):
    rgb, cov = load(sheet, k)
    keep = mask_of(rgb, cov)
    if cut is not None:
        keep = cut(keep, rgb)
    return crop_alpha(finalize(rgb, keep, pal))

def review(sheet, pal, path, s=5, frames_fn=None):
    tiles = []
    for m in meta[sheet]:
        f = frames_fn(sheet, m['k']) if frames_fn else frame(sheet, m['k'], pal)
        img = Image.new('RGBA', (f.shape[1], f.shape[0]), (110, 180, 235, 255))
        img.alpha_composite(Image.fromarray(f))
        tiles.append(img.resize((f.shape[1] * s, f.shape[0] * s), Image.NEAREST))
    W = max(t.width for t in tiles); H = max(t.height for t in tiles)
    out = Image.new('RGB', ((W + 8) * 8, (H + 16) * 3), (40, 40, 40))
    d = ImageDraw.Draw(out)
    for i, t in enumerate(tiles):
        x = (i % 8) * (W + 8); y = (i // 8) * (H + 16)
        out.paste(t, (x, y + 14 + H - t.height)); d.text((x + 2, y + 1), f'{sheet} {i}', fill=(255, 255, 0))
    out.save(path)
    return out.size
