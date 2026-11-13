"""Pipeline completo de um quadro do NPC: segmentação, buracos, marcas, paleta e contorno."""
import json, sys
sys.path.insert(0, '/home/claude/tools')
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.cluster.vq import kmeans2
from clean_npc2 import segment
D = '/home/claude/work/npc/'
OUTLINE = np.array([16, 12, 14])

def load_cells(sheet, k):
    return np.load(f"{D}cells_{sheet}_{k:02d}.npy")

def base_mask(cells):
    op = segment(cells, t_seed=22, t_low=5, r=3)
    # tapa buracos pequenos totalmente cercados (miolo escuro da mochila)
    holes = ndi.binary_fill_holes(op) & ~op
    lab, n = ndi.label(holes)
    for i in range(1, n + 1):
        if (lab == i).sum() <= 4:
            op |= lab == i
    return op

def components(op):
    lab, n = ndi.label(op, structure=np.ones((3, 3)))
    sizes = ndi.sum(op, lab, range(1, n + 1))
    body = int(np.argmax(sizes)) + 1
    dist = ndi.distance_transform_edt(lab != body)
    comps = []
    for i in range(1, n + 1):
        if i == body:
            continue
        m = lab == i
        comps.append(dict(id=i, mask=m, size=int(m.sum()), dist=float(dist[m].min())))
    return lab, body, comps

def is_red(c):
    return c[0] > 90 and c[1] < 70 and c[2] < 70

def keep_mask(cells, op, policy):
    """policy: 'body' (só corpo + pedaços colados), 'red' (+ marcas vermelhas), 'all' (tudo)."""
    lab, body, comps = components(op)
    keep = lab == body
    for c in comps:
        col = cells[c['mask']].mean(0)
        if c['dist'] <= 1.5 and c['size'] >= 1:
            keep |= c['mask']            # pedaço do corpo separado só pela borda
        elif policy == 'all':
            keep |= c['mask']
        elif policy == 'red' and is_red(col):
            keep |= c['mask']
    return keep

def fit_palette(samples, K=24, seed=5):
    c, _ = kmeans2(samples.astype(float), K, minit='++', seed=seed)
    return c

def finalize(cells, keep, pal):
    h, w = keep.shape
    rgb = cells.copy()
    d = ((rgb[:, :, None, :] - pal[None, None]) ** 2).sum(-1)
    q = pal[d.argmin(-1)]
    out = np.zeros((h + 2, w + 2, 4), np.uint8)
    out[1:-1, 1:-1, :3] = np.where(keep[..., None], q, 0).clip(0, 255).astype(np.uint8)
    out[1:-1, 1:-1, 3] = keep * 255
    # contorno de 1px (4-vizinhos) onde a borda do corpo não é escura
    op = np.pad(keep, 1)
    br = np.zeros(op.shape); br[1:-1, 1:-1] = np.where(keep, q.max(2), 0)
    neigh_bright = np.zeros(op.shape, bool)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sh = np.roll(np.roll(op & (br > 45), dy, 0), dx, 1)
        neigh_bright |= sh
    ring = neigh_bright & ~op
    out[ring, :3] = OUTLINE
    out[ring, 3] = 255
    return out

def crop_alpha(f):
    a = f[..., 3] > 0
    rr = np.where(a.any(1))[0]; cc = np.where(a.any(0))[0]
    return f[rr[0]:rr[-1] + 1, cc[0]:cc[-1] + 1]
