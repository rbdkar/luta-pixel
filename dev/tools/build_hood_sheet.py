"""Monta o sprite sheet do encapuzado (andar + luta numa escala, paleta e contorno únicos)."""
import sys, json
sys.path.insert(0, '/home/claude/tools')
from hood_pipeline import *
pal = build_palette()
SKIN = [np.array(c) for c in [(188, 152, 171), (167, 122, 159), (99, 77, 105), (125, 95, 131)]]
EYE = np.array([206, 140, 255])

import colorsys
def is_skin(px):
    """Pele rosada/lilás clara: matiz rosa, pouca saturação, clara (independe da paleta)."""
    if px[3] == 0:
        return False
    h, s, v = colorsys.rgb_to_hsv(*(px[:3] / 255.))
    return (h > 0.8 or h < 0.05) and s < 0.4 and v > 0.36

def add_eye(f):
    f = f.copy()
    h, w = f.shape[:2]
    a = f[..., 3] > 0
    rows = np.where(a.any(1))[0]
    top = rows[0]; limit = top + int((rows[-1] - top) * 0.45)
    skin = np.zeros((h, w), bool)
    for y in range(top, limit):
        for x in range(w):
            skin[y, x] = is_skin(f[y, x])
    lab, n = ndi.label(skin, structure=np.ones((3, 3)))
    if n == 0:
        return f
    hood_cx = np.where(a[top:top + 6])[1].mean()
    best = min(range(1, n + 1), key=lambda i: abs(np.where(lab == i)[1].mean() - hood_cx))
    ys, xs = np.where(lab == best)
    y = ys.min(); x = xs[ys == y].min()
    f[y, x, :3] = EYE
    return f

def breath(f):
    h = f.shape[0]
    best, kb = None, None
    for k in range(int(h * 0.45), int(h * 0.7)):
        d = (np.abs(f[k].astype(int) - f[k + 1].astype(int)).sum(-1) > 30).sum()
        if best is None or d < best:
            best, kb = d, k
    out = np.zeros_like(f)
    out[1:kb + 1] = f[0:kb]; out[kb + 1:] = f[kb + 1:]
    return out

def body_mask(f):
    a = f[..., 3] > 0
    eff = np.zeros(a.shape, bool)
    for y, x in zip(*np.where(a)):
        eff[y, x] = is_effect(f[y, x, :3].astype(float))
    return a & ~eff

def anchor_x(f, mode):
    a = body_mask(f)
    rows = np.where(a.any(1))[0]
    if mode == 'head':
        return np.where(a[rows[0]:rows[0] + 12])[1].mean() + 0.5
    if mode == 'feet':
        return np.where(a[rows[-1] - 3:rows[-1] + 1])[1].mean() + 0.5
    return np.where(a)[1].mean() + 0.5

W_ = lambda k: ('walk', k)
F_ = lambda k: ('fight', k)
ANIMS = [
    ('idle', 'head', [W_(15), 'breath']),
    ('walk', 'head', [W_(k) for k in range(24)]),
    ('jump', 'head', [W_(7)]),
    ('fall', 'head', [W_(16)]),
    ('stance', 'feet', [F_(0), 'breath']),
    ('jab', 'feet', [F_(1), F_(2), F_(4)]),
    ('cross', 'feet', [F_(6), F_(9), F_(7)]),
    ('kick', 'com', [F_(11), F_(12), F_(13), F_(15)]),
    ('charge', 'feet', [F_(16), F_(17)]),
    ('fire', 'feet', [F_(18)]),
    ('aura', 'feet', [F_(23)]),
]
frames, anims = [], {}
for name, mode, srcs in ANIMS:
    idx = []
    for s in srcs:
        f = breath(frames[idx[0]][0]) if s == 'breath' else add_eye(frame(*s, pal))
        frames.append((f, mode)); idx.append(len(frames) - 1)
    anims[name] = idx
# célula larga o bastante para nenhum quadro ser empurrado (âncora sempre no centro)
ext = 0
for f, mode in frames:
    ax = anchor_x(f, mode)
    ext = max(ext, int(np.ceil(ax)), int(np.ceil(f.shape[1] - ax)))
CW = 2 * ext + 2
CH = max(f.shape[0] for f, _ in frames) + 1
sheet = np.zeros((CH, CW * len(frames), 4), np.uint8)
offsets = []
for i, (f, mode) in enumerate(frames):
    ox = int(round(CW / 2 - anchor_x(f, mode)))
    ox = max(0, min(CW - f.shape[1], ox))
    oy = CH - f.shape[0]
    sheet[oy:oy + f.shape[0], i * CW + ox:i * CW + ox + f.shape[1]] = f
    offsets.append((ox, oy, f.shape[1], f.shape[0]))
Image.fromarray(sheet).save(D + 'hood.png')
json.dump(dict(cw=CW, ch=CH, anims=anims, offsets=offsets), open(D + 'hood_sheet.json', 'w'))
print('célula', CW, 'x', CH, '| quadros', len(frames)); print(anims)
# revisão
S = 4
cols = 12
n = len(frames)
out = Image.new('RGBA', (cols * CW * S, ((n + cols - 1) // cols) * (CH + 4) * S), (110, 180, 235, 255))
d = ImageDraw.Draw(out)
names = {i: f'{a}{j}' for a, idx in anims.items() for j, i in enumerate(idx)}
for i in range(n):
    fr = Image.fromarray(sheet[:, i * CW:(i + 1) * CW]).resize((CW * S, CH * S), Image.NEAREST)
    x = (i % cols) * CW * S; y = (i // cols) * (CH + 4) * S
    out.alpha_composite(fr, (x, y + 4 * S)); d.text((x + 2, y + 1), names[i], fill=(0, 0, 0, 255))
    d.line([(x + CW * S // 2, y + 4 * S), (x + CW * S // 2, y + (CH + 4) * S)], fill=(255, 255, 255, 90))
out.save(D + 'hood_review.png'); print(out.size)
