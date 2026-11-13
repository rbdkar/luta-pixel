import os
"""Monta o sprite sheet do NPC a partir dos quadros limpos."""
import sys, json
sys.path.insert(0, '/home/claude/tools')
import npc_frames as nf
from npc_frames import *
nf.CUTS.clear()  # cortes já aplicados na imagem de origem (down_clean.png)
# (nome da animação, alinhamento, [(folha, quadro), ...])
ANIMS = [
    ('idle', 'feet', [('down', 0), 'breath']),
    ('walk', 'head', [('walk', k) for k in range(1, 11)]),
    ('alert', 'feet', [('down', 1)]),
    ('hurtLight', 'feet', [('hurt', 7), ('hurt', 9)]),
    ('hurtHeavy', 'feet', [('hurt', k) for k in (8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19)]),
    ('knock', 'feet', [('down', 2)]),
    ('fly', 'com', [('down', k) for k in range(3, 10)]),
    ('land', 'com', [('down', 10), ('down', 11)]),
    ('lie', 'com', [('down', k) for k in range(12, 16)]),
    ('getup', 'com', [('down', k) for k in range(16, 20)]),
    # modo luta: defesa e socos (quadros da própria folha "apanhar" + braço esticado desenhado)
    ('block', 'feet', [('hurt', 3)]),
    ('guard', 'feet', [('hurt', 4)]),
    ('punch', 'feet', [('hurt', 5)]),
    ('punchLong', 'feet', ['crossExtend']),
]

def breath_of(f):
    """Cópia com cabeça e tronco 1px mais baixos (remove a linha mais parecida com a de baixo na região da cintura)."""
    a = f[..., 3] > 0
    h = f.shape[0]
    best, kbest = None, None
    for k in range(int(h * 0.45), int(h * 0.7)):
        d = (np.abs(f[k].astype(int) - f[k + 1].astype(int)).sum(-1) > 30).sum()
        if best is None or d < best:
            best, kbest = d, k
    out = np.zeros_like(f)
    out[1:kbest + 1] = f[0:kbest]
    out[kbest + 1:] = f[kbest + 1:]
    return out

def anchor_x(f, mode):
    a = f[..., 3] > 0
    # ignora marcas pequenas soltas no cálculo (usa só a maior componente)
    lab, n = ndi.label(a, structure=np.ones((3, 3)))
    if n > 1:
        sizes = ndi.sum(a, lab, range(1, n + 1)); a = lab == (int(np.argmax(sizes)) + 1)
    rows = np.where(a.any(1))[0]
    if mode == 'head':
        top = a[rows[0]:rows[0] + 12]
        return np.where(top)[1].mean() + 0.5
    if mode == 'feet':
        bot = a[rows[-1] - 3:rows[-1] + 1]
        return np.where(bot)[1].mean() + 0.5
    return np.where(a)[1].mean() + 0.5

frames, anims = [], {}
for name, mode, srcs in ANIMS:
    idx = []
    for s in srcs:
        if s == 'breath':
            f = breath_of(frames[idx[0]][0])
        elif s == 'crossExtend':
            f = np.load('/home/claude/work/npc/cross_extend.npy')
        else:
            f = frame(*s)[0]
        frames.append((f, mode)); idx.append(len(frames) - 1)
    anims[name] = idx
CW = max(f.shape[1] for f, _ in frames) + 6
CW += CW % 2
CH = max(f.shape[0] for f, _ in frames) + 2
print('célula', CW, 'x', CH, '| quadros', len(frames))
sheet = np.zeros((CH, CW * len(frames), 4), np.uint8)
for i, (f, mode) in enumerate(frames):
    ox = int(round(CW / 2 - anchor_x(f, mode)))
    ox = max(0, min(CW - f.shape[1], ox))
    oy = CH - f.shape[0]
    sheet[oy:oy + f.shape[0], i * CW + ox:i * CW + ox + f.shape[1]] = f
Image.fromarray(sheet).save('/home/claude/work/npc/npc.png')
json.dump(dict(cw=CW, ch=CH, anims=anims), open('/home/claude/work/npc/npc_sheet.json', 'w'))
print(anims)
# comparação de tamanho com o jogador, sobre a grama
pl = Image.open(os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/player.png')
ga = Image.open(os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/tiles/grass_a.png').convert('RGBA')
cmp = Image.new('RGBA', (16 * 8, CH + 16), (110, 180, 235, 255))
for i in range(8): cmp.alpha_composite(ga, (i * 16, CH))
cmp.alpha_composite(pl.crop((0, 0, 40, 32)), (6, CH - 32))
npc = Image.fromarray(sheet)
for j, k in enumerate([anims['idle'][0], anims['walk'][2], anims['hurtHeavy'][0]]):
    cmp.alpha_composite(npc.crop((k * CW, 0, k * CW + CW, CH)), (34 + j * 30, 0))
cmp.resize((cmp.width * 6, cmp.height * 6), Image.NEAREST).save('/home/claude/work/npc/size_compare.png')
