import os
"""Gera assets/sprites/brasa.png recolorindo a folha do Encapuzado (roxo -> fogo)."""
from PIL import Image
import numpy as np, colorsys, sys
src = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/hood.png'
dst = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/brasa.png'
im = np.array(Image.open(src).convert('RGBA'))
out = im.copy()
cache = {}
def recolor(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    H = h * 360
    if s < 0.33 and l > 0.25:
        # pele (sombreada de roxo) -> pele quente
        nh, ns, nl = 18 / 360, min(0.42, s + 0.12), l
    elif l >= 0.45 and s >= 0.5:
        # energia -> fogo: quanto mais claro, mais amarelo
        t = min(1, (l - 0.45) / 0.35)
        nh, ns, nl = (12 + 36 * t) / 360, 1.0, min(0.86, l + 0.04)
    elif l < 0.13:
        # contorno/escuros quase pretos -> preto avermelhado
        nh, ns, nl = 358 / 360, s * 0.8, l
    else:
        # roupa roxa -> vermelho escuro / carmim
        nh, ns, nl = 356 / 360, min(0.85, s + 0.08), l * 1.04
    rr, gg, bb = colorsys.hls_to_rgb(nh, nl, ns)
    return int(round(rr * 255)), int(round(gg * 255)), int(round(bb * 255))
H, W = im.shape[:2]
for y in range(H):
    for x in range(W):
        r, g, b, a = im[y, x]
        if a == 0:
            continue
        key = (r, g, b)
        if key not in cache:
            cache[key] = recolor(r, g, b)
        out[y, x, :3] = cache[key]
Image.fromarray(out).save(dst)
print('cores', len(cache))
for k, v in sorted(cache.items(), key=lambda kv: -sum(kv[0])):
    print('#%02x%02x%02x -> #%02x%02x%02x' % (k + v))
