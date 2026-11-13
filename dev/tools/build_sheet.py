"""Monta o sprite sheet final do jogador: 17 quadros 24x32 numa linha, alinhados pelo pé e pelo centro da cabeça."""
from PIL import Image
import numpy as np
CW, CH = 24, 32
frames = [np.array(Image.open(f'q_frame_{k:02d}.png')) for k in range(16)]
# quadro extra: respiração (frame 0 com cabeça+tronco 1px abaixo, removendo a linha 22 da cintura)
f0 = frames[0]
k = 22
br = np.zeros_like(f0)
br[1:k + 1] = f0[0:k]
br[k + 1:] = f0[k + 1:]
frames.append(br)
sheet = np.zeros((CH, CW * len(frames), 4), np.uint8)
for i, f in enumerate(frames):
    a = f[..., 3] > 0
    rows = np.where(a.any(1))[0]
    f = f[rows[0]:rows[-1] + 1]
    a = f[..., 3] > 0
    head_cx = np.where(a[:10])[1].mean() + 0.5   # centro em coordenadas de borda
    ox = int(round(CW / 2 - head_cx))
    oy = CH - f.shape[0]
    assert 0 <= ox and ox + f.shape[1] <= CW, (i, ox, f.shape)
    sheet[oy:oy + f.shape[0], i * CW + ox:i * CW + ox + f.shape[1]] = f
    print(i, 'ox', ox, 'oy', oy, 'w', f.shape[1], 'h', f.shape[0])
Image.fromarray(sheet).save('player.png')
big = Image.new('RGBA', (sheet.shape[1], CH), (110, 180, 235, 255))
big.alpha_composite(Image.fromarray(sheet))
big.resize((big.width * 4, big.height * 4), Image.NEAREST).save('player_preview.png')
print('sheet', sheet.shape)
