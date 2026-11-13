"""Edição de pixel art em grade de caracteres (paleta do personagem)."""
import numpy as np
from PIL import Image, ImageDraw
PAL = {'o': (4, 3, 3), 'k': (23, 21, 22), 'g': (40, 37, 41), 'm': (57, 55, 58), 'l': (77, 73, 76),
       's': (248, 203, 184), 'z': (143, 126, 121), 'w': (226, 223, 225), 'r': (194, 191, 191)}
KEYS = list(PAL)

def load(path):
    f = np.array(Image.open(path))
    g = []
    for r in range(f.shape[0]):
        row = []
        for c in range(f.shape[1]):
            px = f[r, c]
            if px[3] == 0:
                row.append('.')
            else:
                row.append(min(KEYS, key=lambda k: sum((int(px[j]) - PAL[k][j]) ** 2 for j in range(3))))
        g.append(row)
    return g

def widen(g, left=0, right=0):
    return [['.'] * left + row + ['.'] * right for row in g]

def shift_rows(g, r0, r1, dx):
    out = [row[:] for row in g]
    W = len(g[0])
    for r in range(r0, r1 + 1):
        new = ['.'] * W
        for c in range(W):
            if g[r][c] != '.' and 0 <= c + dx < W:
                new[c + dx] = g[r][c]
        out[r] = new
    return out

def overlay(g, row, col, lines):
    out = [r[:] for r in g]
    for i, line in enumerate(lines):
        for j, ch in enumerate(line):
            if ch != ' ':
                out[row + i][col + j] = ch
    return out

def to_rgba(g):
    a = np.zeros((len(g), len(g[0]), 4), np.uint8)
    for r, row in enumerate(g):
        for c, ch in enumerate(row):
            if ch != '.':
                a[r, c, :3] = PAL[ch]; a[r, c, 3] = 255
    return a

def dump(g, r0=0, r1=None):
    r1 = len(g) - 1 if r1 is None else r1
    print('    ' + ''.join(str(i % 10) for i in range(len(g[0]))))
    for r in range(r0, r1 + 1):
        print(f'{r:3d} ' + ''.join(g[r]))

def preview(items, path, s=10, bg=(110, 180, 235)):
    W = max(len(g[0]) for g, _ in items); H = max(len(g) for g, _ in items)
    img = Image.new('RGBA', ((W + 2) * len(items) * s, (H + 4) * s), bg + (255,))
    d = ImageDraw.Draw(img)
    for i, (g, lab) in enumerate(items):
        ox = i * (W + 2) * s + s; oy = 3 * s + (H - len(g)) * s
        im = Image.fromarray(to_rgba(g)).resize((len(g[0]) * s, len(g) * s), Image.NEAREST)
        img.alpha_composite(im, (ox, oy))
        d.text((ox, 4), lab, fill=(0, 0, 0, 255))
    img.save(path)
