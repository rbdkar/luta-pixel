import os
"""Cenário do Tabuleiro Infinito (domínio da Dama): três camadas em assets/domains.

  dama_far.png    384×168  céu violeta com estrelas, casas soltas flutuando e o tabuleiro sem fim
                           indo até o horizonte, com um rei e uma dama gigantes na névoa
  dama_mid.png    448×150  peças gigantes (torre, cavalo, bispo, peão) em pé no tabuleiro
  dama_floor.png  528×64   o chão: casas claras e escuras em perspectiva
"""
import math

import numpy as np
from PIL import Image

OUT = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/domains/'


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def mix(a, b, t):
    return a + (b - a) * t


PIECES = {
    'pawn': ['....###....', '...#www#...', '..#wwwpp#..', '..#wwwpp#..', '...#wpp#...', '..#######..', '...#wwp#...',
             '...#wwp#...', '...#wwp#...', '..#wwwpp#..', '.#wwwwppp#.', '.#########.', '#wwwwwwwpp#', '#ddddddddd#',
             '###########'],
    'rook': ['###.#####.###', '#w#.#www#.#p#', '#wwwwwwwwwpp#', '#############', '.#wwwwwwwpp#.', '..#wwwwwpp#..',
             '..#wwwwwpp#..', '..#wwwwwpp#..', '..#wwwwwpp#..', '..#wwwwwpp#..', '.#wwwwwwwpp#.', '.###########.',
             '#wwwwwwwwwpp#', '#ddddddddddd#', '#############'],
    'knight': ['....##......', '...#ww#.....', '..#wwww##...', '.#wwkwwww#..', '#wwwwwwwwp#.', '#www##wwwpp#',
               '.##..#wwwpp#', '....#wwwwpp#', '...#wwwwwpp#', '..#wwwwwwpp#', '..#wwwwwwpp#', '.##########.',
               '#wwwwwwwwpp#', '#dddddddddd#', '############'],
    'bishop': ['.....#.....', '....#w#....', '...#wwp#...', '..#ww#pp#..', '..#w#wpp#..', '..#wwwpp#..', '...#wpp#...',
               '..#######..', '...#wwp#...', '...#wwp#...', '..#wwwpp#..', '.#wwwwppp#.', '.#########.', '#wwwwwwwpp#',
               '#ddddddddd#', '###########'],
    'queen': ['......#......', '.....#g#.....', '..g...#...g..', '.#g#.#g#.#g#.', '.#gg#ggg#gg#.', '..#ggggggg#..', '..#########..', '...#wwwpp#...', '...#wwwpp#...', '....#wwp#....', '....#wwp#....', '...#wwwpp#...', '..#wwwwwpp#..', '.#wwwwwwwpp#.', '.###########.', '#wwwwwwwwwpp#', '#ddddddddddd#', '#############'],
    'king': ['.....#.....', '....#g#....', '...#ggg#...', '....#g#....', '..#######..', '..#wwwpp#..', '..#######..',
             '...#wwp#...', '...#wwp#...', '...#wwp#...', '..#wwwpp#..', '.#wwwwppp#.', '.#########.', '#wwwwwwwpp#',
             '#ddddddddd#', '###########'],
}


def piece_mask(name, s, flip=False):
    rows = PIECES[name]
    h, w = len(rows), len(rows[0])
    m = np.zeros((h * s, w * s), '<U1')
    m[:] = '.'
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            col = (w - 1 - i) if flip else i
            m[j * s:(j + 1) * s, col * s:(col + 1) * s] = ch
    return m


def stamp_piece(img, name, cx, bottom, s, pal, flip=False, rim=None):
    """Peça grande: corpo nas cores de pal (w, p, d, #), com luz de contorno (rim) do lado esquerdo."""
    m = piece_mask(name, s, flip)
    h, w = m.shape
    x0, y0 = int(cx - w // 2), int(bottom - h)
    solid = m != '.'
    for j in range(h):
        for i in range(w):
            if not solid[j, i]:
                continue
            X, Y = x0 + i, y0 + j
            if not (0 <= X < img.shape[1] and 0 <= Y < img.shape[0]):
                continue
            ch = m[j, i]
            col = pal.get(ch, pal['w'])
            # luz rosa na borda esquerda e em cima (o brilho do tabuleiro)
            if rim is not None and ch != '#' and (i == 0 or not solid[j, i - 1] or (i >= s and m[j, i - s] == '#')):
                if (j // 2) % 3 != 2:
                    col = rim
            img[Y, X, :3] = col
            img[Y, X, 3] = 255


def far():
    W, H = 384, 168
    img = np.zeros((H, W, 4), np.float32)
    top, mid, low, haze = hexc('#140a22'), hexc('#2c1440'), hexc('#5a2258'), hexc('#c25480')
    hz = 118
    rng = np.random.default_rng(7)
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
    for y in range(H):
        t = y / hz
        for x in range(W):
            d = bayer[y % 4, x % 4]
            if y <= hz:
                # céu em faixas com pontilhado entre elas
                k = t * 3
                band = min(2, int(k + d * 0.9))
                col = [top, mid, low][band]
                if t > 0.86:
                    col = haze if d < (t - 0.86) / 0.14 else col
                img[y, x, :3] = col
            img[y, x, 3] = 255
    # estrelas
    for _ in range(90):
        x, y = int(rng.integers(0, W)), int(rng.integers(0, hz - 30))
        img[y, x, :3] = hexc('#ffd9e6') if rng.random() < 0.3 else hexc('#a888c8')
    for _ in range(9):
        x, y = int(rng.integers(4, W - 4)), int(rng.integers(4, hz - 50))
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            img[y + dy, x + dx, :3] = hexc('#fff4f8')
    # rei e dama gigantes na névoa, atrás do horizonte
    ghost = {'#': hexc('#6a2c62'), 'w': hexc('#8a3c74'), 'p': hexc('#7a346a'), 'd': hexc('#6a2c62'), 'g': hexc('#e88aae'), 'k': hexc('#6a2c62')}
    stamp_piece(img, 'king', 90, hz + 2, 5, ghost)
    stamp_piece(img, 'queen', 300, hz + 2, 5, ghost)
    # casas soltas flutuando (losangos achatados claros e escuros)
    for i in range(14):
        x, y = int(rng.integers(10, W - 10)), int(rng.integers(12, hz - 24))
        s = int(rng.integers(3, 7))
        col = hexc('#e8c3d4') if i % 2 else hexc('#40244a')
        edge = hexc('#ff8fb3')
        for j in range(-s // 2, s // 2 + 1):
            half = s - abs(j) * 2
            for k in range(-half, half + 1):
                X, Y = x + k, y + j
                if 0 <= X < W and 0 <= Y < H:
                    img[Y, X, :3] = edge if j == -s // 2 or abs(k) == half else col
    # o tabuleiro sem fim até o horizonte (perspectiva)
    light, dark = hexc('#f3dfe6'), hexc('#3a2142')
    for y in range(hz + 1, H):
        dy = y - hz
        z = 260.0 / dy
        fog = max(0.0, min(1.0, (z - 3) / 16))
        for x in range(W):
            wx = (x - W / 2) * z / 36.0
            par = (math.floor(wx / 3.0) + math.floor(z / 3.0)) % 2
            col = light if par else dark
            d = bayer[y % 4, x % 4]
            col = haze if d < fog else col
            img[y, x, :3] = col
    # linha clara do horizonte
    img[hz, :, :3] = hexc('#ffb3cc')
    return np.clip(img, 0, 255).astype(np.uint8)


def mid():
    W, H = 448, 150
    img = np.zeros((H, W, 4), np.float32)
    pal = {'#': hexc('#140a1c'), 'w': hexc('#3c2448'), 'p': hexc('#2a1834'), 'd': hexc('#211329'), 'g': hexc('#ff9ec0'), 'k': hexc('#ff9ec0')}
    rim = hexc('#ff8fb3')
    stamp_piece(img, 'rook', 52, 150, 5, pal, rim=rim)
    stamp_piece(img, 'knight', 196, 150, 6, pal, flip=True, rim=rim)
    stamp_piece(img, 'bishop', 318, 150, 5, pal, rim=rim)
    stamp_piece(img, 'pawn', 410, 150, 4, pal, rim=rim)
    return np.clip(img, 0, 255).astype(np.uint8)


def floor():
    W, H = 528, 64
    img = np.zeros((H, W, 4), np.float32)
    light, light2 = hexc('#f6e4ea'), hexc('#e2bccb')
    dark, dark2 = hexc('#3e2446'), hexc('#2c1834')
    for y in range(H):
        dy = y + 22
        z = 900.0 / dy
        for x in range(W):
            wx = (x - W / 2) * z / 150.0
            fx, fz = wx / 4.0, z / 4.0
            par = (math.floor(fx) + math.floor(fz)) % 2
            # aresta da casa um tom mais escuro (lê como casas de mármore)
            edge = (fx - math.floor(fx)) < 0.05 or (fz - math.floor(fz)) > 0.93
            if par:
                col = light2 if edge else light
            else:
                col = dark2 if edge else dark
            img[y, x, :3] = col
            img[y, x, 3] = 255
    # reflexo rosado no topo e a borda clara onde os lutadores pisam
    img[0, :, :3] = hexc('#ffd0e0')
    img[1, :, :3] = mix(img[1, :, :3], hexc('#ff8fb3'), 0.45)
    # escurece para baixo
    for y in range(H):
        k = y / H
        img[y, :, :3] = img[y, :, :3] * (1 - 0.35 * k)
    return np.clip(img, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    Image.fromarray(far(), 'RGBA').save(OUT + 'dama_far.png')
    Image.fromarray(mid(), 'RGBA').save(OUT + 'dama_mid.png')
    Image.fromarray(floor(), 'RGBA').save(OUT + 'dama_floor.png')
    ims = [Image.open(OUT + 'dama_%s.png' % n) for n in ('far', 'mid', 'floor')]
    Wd = max(i.width for i in ims)
    Hd = sum(i.height for i in ims) + 8
    out = Image.new('RGBA', (Wd, Hd), (40, 40, 40, 255))
    y = 0
    for i in ims:
        out.paste(i, (0, y), i)
        y += i.height + 4
    out.resize((Wd * 2, Hd * 2), Image.NEAREST).save('/tmp/dama_dom.png')
    print('ok')
