"""Fundo preto -> transparente com histerese: sementes claras + células escuras dentro do contorno fechado."""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
D = '/home/claude/work/npc/'
meta = json.load(open(D + 'frames_meta.json'))

def disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return (x * x + y * y) <= r * r + 0.5

def segment(cells, t_seed=22, t_low=5, r=2):
    br = cells.max(2)
    seed = br >= t_seed
    pad = r + 2
    s = np.pad(seed, pad)
    closed = ndi.binary_erosion(ndi.binary_dilation(s, disk(r)), disk(r))[pad:-pad, pad:-pad]
    closed = ndi.binary_fill_holes(closed | seed)
    opaque = seed | (closed & (br > t_low))
    return opaque

def render(cells, opaque, scale=6):
    h, w = opaque.shape
    img = np.zeros((h, w, 3), np.uint8); img[:] = (110, 180, 235)
    img[opaque] = cells[opaque].clip(0, 255).astype(np.uint8)
    return Image.fromarray(img).resize((w * scale, h * scale), Image.NEAREST)

def review(sheet, ks, path, **kw):
    tiles = []
    for k in ks:
        cells = np.load(f"{D}cells_{sheet}_{k:02d}.npy")
        tiles.append((render(cells, segment(cells, **kw)), k))
    W = max(t.width for t, _ in tiles); H = max(t.height for t, _ in tiles)
    out = Image.new('RGB', ((W + 10) * len(tiles), H + 18), (40, 40, 40))
    d = ImageDraw.Draw(out)
    for i, (t, k) in enumerate(tiles):
        out.paste(t, (i * (W + 10), 16 + H - t.height)); d.text((i * (W + 10) + 2, 2), f'{sheet} {k}', fill=(255, 255, 0))
    out.save(path)

if __name__ == '__main__':
    review('walk', [0, 1, 4, 10, 13, 17], D + 'seg_walk_r2.png', r=2)
    review('walk', [0, 1, 4, 10, 13, 17], D + 'seg_walk_r3.png', r=3)
    print('ok')
