import os
"""Sprite sheet do jogador v2: 23 quadros 40x32 (âncora x=20, pés na base).
0-15 folha original | 16 respiração | 17-19 jab | 20-22 direto (cross)."""
from PIL import Image
import numpy as np
CW, CH = 40, 32
W = '/home/claude/work/'
def load(p):
    return np.array(Image.open(p).convert('RGBA'))
def crop_rows(f):
    a = f[..., 3] > 0
    rows = np.where(a.any(1))[0]
    return f[rows[0]:rows[-1] + 1]
def head_ox(f):
    a = f[..., 3] > 0
    return int(round(CW / 2 - (np.where(a[:10])[1].mean() + 0.5)))
orig = [crop_rows(load(f'{W}q_frame_{k:02d}.png')) for k in range(16)]
f0 = load(f'{W}q_frame_00.png')
br = np.zeros_like(f0); k = 22
br[1:k + 1] = f0[0:k]; br[k + 1:] = f0[k + 1:]
frames = [(f, head_ox(f)) for f in orig] + [(crop_rows(br), head_ox(orig[0]))]
for name, base in [('jab_windup', 0), ('jab_extend', 0), ('jab_recover', 0),
                   ('cross_windup', 5), ('cross_extend', 5), ('cross_recover', 5)]:
    f = load(f'{W}punch/{name}.png')
    # remove colunas vazias à direita, mantendo a origem (coluna 0) igual à do quadro base
    a = f[..., 3] > 0
    f = f[:, :np.where(a.any(0))[0].max() + 1]
    frames.append((crop_rows(f), head_ox(orig[base])))
sheet = np.zeros((CH, CW * len(frames), 4), np.uint8)
for i, (f, ox) in enumerate(frames):
    oy = CH - f.shape[0]
    assert ox >= 0 and ox + f.shape[1] <= CW, (i, ox, f.shape)
    sheet[oy:oy + f.shape[0], i * CW + ox:i * CW + ox + f.shape[1]] = f
Image.fromarray(sheet).save(os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/player.png')
big = Image.new('RGBA', (sheet.shape[1], CH), (110, 180, 235, 255))
big.alpha_composite(Image.fromarray(sheet))
big.resize((big.width * 3, big.height * 3), Image.NEAREST).save(f'{W}punch/sheet_v2_preview.png')
print('quadros', len(frames), 'folha', sheet.shape[1], 'x', sheet.shape[0])
