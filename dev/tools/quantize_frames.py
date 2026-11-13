from PIL import Image
import numpy as np
PAL = np.array([
    (4, 3, 3),        # contorno
    (23, 21, 22),     # quase preto
    (40, 37, 41),     # cinza escuro (cabelo/moletom)
    (57, 55, 58),     # cinza médio
    (77, 73, 76),     # cinza claro
    (248, 203, 184),  # pele
    (143, 126, 121),  # sombra da pele
    (226, 223, 225),  # branco
    (194, 191, 191),  # cinza da sola
], dtype=float)
def quant(f):
    out = f.copy()
    op = f[..., 3] > 0
    rgb = f[..., :3].astype(float)
    d = ((rgb[:, :, None, :] - PAL[None, None]) ** 2).sum(-1)
    idx = d.argmin(-1)
    out[..., :3] = PAL[idx].astype(np.uint8)
    out[~op] = 0
    return out
if __name__ == '__main__':
    for k in range(16):
        f = np.array(Image.open(f'raw_frame_{k:02d}.png'))
        Image.fromarray(quant(f)).save(f'q_frame_{k:02d}.png')
    # tira grande de todos os quadros alinhados pelo pé, com número
    from PIL import ImageDraw
    W, H, S = 24, 32, 8
    strip = Image.new('RGBA', (W * 8, H * 2), (120, 180, 230, 255))
    for k in range(16):
        f = Image.open(f'q_frame_{k:02d}.png')
        ox = (k % 8) * W + (W - f.width) // 2
        oy = (k // 8) * H + (H - f.height)
        strip.alpha_composite(f, (ox, oy))
    big = strip.resize((strip.width * S, strip.height * S), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for k in range(16):
        d.text(((k % 8) * W * S + 4, (k // 8) * H * S + 2), str(k), fill=(255, 255, 0, 255))
    big.save('strip_q.png')
