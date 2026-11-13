import os
"""Acrescenta quadros de luta (apanhar, caído, agachado) às folhas do Garoto e do Encapuzado,
e de ataque/defesa às do Óculos. Os quadros novos vão para o fim (índices antigos não mudam)."""
import sys, json
sys.path.insert(0, '/home/claude/tools')
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
G = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/'

def cells(path, cw):
    a = np.array(Image.open(path).convert('RGBA'))
    return a, a.shape[1] // cw

def cell(a, i, cw):
    return a[:, i * cw:(i + 1) * cw].copy()

def rows_of(f):
    r = np.where((f[..., 3] > 0).any(1))[0]
    return r[0], r[-1]

def lean_back(f, px, frac=0.62, drop=0):
    """Tronco e cabeça para trás (personagem olha para a direita): recuo de quem levou o golpe."""
    top, bot = rows_of(f)
    waist = top + int((bot - top) * frac)
    out = f.copy()
    up = f[top:waist].copy()
    out[top:waist] = 0
    shifted = np.zeros_like(up)
    shifted[:, :up.shape[1] - px] = up[:, px:]
    out[top + drop:waist + drop] = np.where(shifted[..., 3:4] > 0, shifted, out[top + drop:waist + drop])
    return out

def lying(f, cw, ch):
    """Deitado de costas: o quadro em pé girado 90° (cabeça para trás)."""
    a = f[..., 3] > 0
    r = np.where(a.any(1))[0]; c = np.where(a.any(0))[0]
    body = f[r[0]:r[-1] + 1, c[0]:c[-1] + 1]
    rot = np.rot90(body, k=1)
    out = np.zeros((ch, cw, 4), np.uint8)
    h, w = rot.shape[:2]
    x0 = max(0, cw // 2 - w // 2); y0 = ch - h
    out[y0:y0 + h, x0:x0 + w] = rot[:, :min(w, cw - x0)]
    return out

def squash(f, n=4, band=(0.6, 0.95)):
    """Agachado: tira n linhas das pernas (as mais parecidas com a vizinha) e apoia no chão."""
    top, bot = rows_of(f)
    lo = top + int((bot - top) * band[0]); hi = top + int((bot - top) * band[1])
    out = f.copy()
    for _ in range(n):
        top, bot = rows_of(out)
        best, kb = None, None
        for k in range(lo, min(hi, bot - 1)):
            d = (np.abs(out[k].astype(int) - out[k + 1].astype(int)).sum(-1) > 30).sum()
            if best is None or d < best:
                best, kb = d, k
        out[1:kb + 1] = out[0:kb].copy()
        out[0] = 0
        hi -= 1
    return out

def save(a, frames, path):
    out = np.concatenate([a] + frames, axis=1)
    Image.fromarray(out).save(path)
    return out.shape[1]

if __name__ == '__main__':
    report = {}
    # Garoto: 40x32
    kid, n = cells(G + 'player.png', 40)
    base = cell(kid, 0, 40)
    new = [lean_back(base, 2), lean_back(base, 3, drop=1), lying(base, 40, 32), squash(base, 4)]
    w = save(kid[:, :23 * 40], new, G + 'player.png')
    report['kid'] = dict(before=n, hurt=23, hurtHeavy=24, lie=25, crouch=26, total=w // 40)
    # Encapuzado: 38x36 (agachado vem da própria folha de luta, quadro 10)
    import hood_pipeline as hp
    import importlib
    pal = np.load(hp.D + 'palette.npy')
    hood, n2 = cells(G + 'hood.png', 38)
    stance = cell(hood, 28, 38)
    idle = cell(hood, 0, 38)
    sys.argv = ['x']
    import build_hood_sheet as bh   # reconstroi hood.png com a mesma paleta (índices iguais)
    hood, n2 = cells(G + 'hood.png', 38)
    crouch_src = bh.add_eye(hp.frame('fight', 10, bh.pal))
    cr = np.zeros((36, 38, 4), np.uint8)
    ax = bh.anchor_x(crouch_src, 'feet')
    ox = int(round(19 - ax)); oy = 36 - crouch_src.shape[0]
    ox = max(0, min(38 - crouch_src.shape[1], ox))
    cr[oy:, ox:ox + crouch_src.shape[1]] = crouch_src
    new = [lean_back(stance, 2), lean_back(stance, 3, drop=1), lying(idle, 38, 36), cr]
    w = save(hood[:, :44 * 38], new, G + 'hood.png')
    report['hood'] = dict(before=n2, hurt=44, hurtHeavy=45, lie=46, crouch=47, total=w // 38)
    print(json.dumps(report))
