"""Gera o mapa ASCII da fase 1 e uma prévia renderizada com os tiles."""
import numpy as np
from PIL import Image
W, H = 100, 17
g = [['.'] * W for _ in range(H)]
def fill(c0, c1, r0, r1='bottom'):
    r1 = H - 1 if r1 == 'bottom' else r1
    for c in range(c0, c1 + 1):
        for r in range(r0, r1 + 1):
            g[r][c] = '#'
def plat(r, c0, c1):
    for c in range(c0, c1 + 1):
        g[r][c] = '#'
# chão base (3 linhas)
fill(0, W - 1, 14)
# tela 1
fill(8, 10, 13)            # degrau de 1 tile
fill(20, 25, 12)           # platô de 2 tiles
plat(9, 22, 24)            # plataforma sobre o platô
# tela 2
plat(11, 31, 33)
plat(9, 36, 38)
plat(7, 40, 41)
for c in range(43, 48):    # depressão de 1 tile
    g[14][c] = '.'
fill(51, 52, 11)           # pilar de 3 tiles
fill(53, 58, 12)           # platô de 2 tiles
plat(9, 55, 57)
# tela 3
plat(11, 63, 65)
plat(9, 67, 69)
plat(7, 71, 74)
plat(9, 77, 78)
fill(81, 86, 12)
plat(9, 83, 85)
plat(11, 90, 92)
fill(95, 99, 13)
# barrancos nas pontas (altos demais para pular): limite visível da fase
fill(0, 1, 6)
fill(98, 99, 6)
# caixas quebráveis (C)
def crate(r, c):
    g[r][c] = 'C'
crate(13, 6)                                   # perto do início
crate(13, 28); crate(12, 28)                   # pilha de 2
crate(8, 38)                                   # em cima de uma plataforma
for r, c in [(13, 60), (13, 61), (13, 62), (12, 61)]:
    crate(r, c)                                # pirâmide
crate(11, 84)                                  # no morro
for r in (11, 12, 13):
    crate(r, 93); crate(r, 94)                 # muro 2x3 antes do fim
# personagens que apanham (N)
g[13][17] = 'N'
g[13][72] = 'N'
# ponto de início
g[13][3] = 'P'
rows = [''.join(r) for r in g]
open('level1.txt', 'w').write('\n'.join(rows))
print('\n'.join(rows))
# prévia
import sys
sys.path.insert(0, '/home/claude/tools')
tiles = {k: np.array(Image.open(f'out_tiles/{k}.png').convert('RGB')) for k in ['grass_a', 'grass_b', 'dirt_a', 'dirt_b']}
def h2(x, y):
    h = (x * 374761393 + y * 668265263) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return (h ^ (h >> 16)) & 0xffffffff
img = np.zeros((H * 16, W * 16, 3), np.uint8); img[:] = (110, 180, 235)
for r in range(H):
    for c in range(W):
        if rows[r][c] != '#':
            continue
        surface = r == 0 or rows[r - 1][c] != '#'
        v = h2(c, r)
        t = tiles['grass_a' if v % 2 == 0 else 'grass_b'] if surface else tiles['dirt_a' if v % 2 == 0 else 'dirt_b']
        if not surface and (v >> 3) & 1:
            t = t[:, ::-1]
        img[r * 16:(r + 1) * 16, c * 16:(c + 1) * 16] = t
Image.fromarray(img).save('level_preview.png')
