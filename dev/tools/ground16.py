from PIL import Image
import numpy as np
PAL = np.load('ground_pal.npy')  # 0-5 verdes (escuro->claro), 6-12 marrons (escuro->claro)
g = np.array(Image.open('ground24.png')).astype(float)
d = ((g[:, :, None, :] - PAL[None, None].astype(float)) ** 2).sum(-1)
idx24 = d.argmin(-1)
# força categoria: verde só se o pixel for verde
green = g[..., 1] > g[..., 0] + 10
idx24 = np.where(green, d[..., :6].argmin(-1), 6 + d[..., 6:].argmin(-1))
# reamostragem 24->16 por moda ponderada por área
idx16 = np.zeros((16, 16), int)
for r in range(16):
    for c in range(16):
        y0, y1 = 1.5 * r, 1.5 * r + 1.5
        x0, x1 = 1.5 * c, 1.5 * c + 1.5
        w = {}
        for j in range(int(np.floor(y0)), int(np.ceil(y1))):
            for i in range(int(np.floor(x0)), int(np.ceil(x1))):
                ov = (min(y1, j + 1) - max(y0, j)) * (min(x1, i + 1) - max(x0, i))
                if ov > 0:
                    k = idx24[j, i]
                    w[k] = w.get(k, 0) + ov
        idx16[r, c] = max(w, key=lambda k: (w[k], -abs(k - 9)))
np.save('idx24.npy', idx24); np.save('idx16_auto.npy', idx16)
def save(idx, name, s):
    img = PAL[idx].astype(np.uint8)
    Image.fromarray(img).resize((idx.shape[1] * s, idx.shape[0] * s), Image.NEAREST).save(name)
save(idx24, 'g24_q.png', 16)
save(idx16, 'g16_auto.png', 24)
# mostra 16x16 lado a lado 3x (para ver emendas)
t = np.tile(idx16, (2, 3))
save(t, 'g16_auto_tiled.png', 12)
chars = '012345abcdefg'
for r in range(16):
    print(''.join(chars[v] for v in idx16[r]))
