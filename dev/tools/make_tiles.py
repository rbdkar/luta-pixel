"""Gera os tiles 16x16: A (referência convertida), B (variação), C/D (terra)."""
import numpy as np
from PIL import Image
PAL = np.load('ground_pal.npy')
CH = '012345abcdefg'
ref = np.load('idx24.npy')

def down(src24, dy=0, dx=0):
    s = np.roll(np.roll(src24, dy, axis=0), dx, axis=1)
    out = np.zeros((16, 16), int)
    for r in range(16):
        for c in range(16):
            y0, y1, x0, x1 = 1.5 * r, 1.5 * r + 1.5, 1.5 * c, 1.5 * c + 1.5
            w = {}
            for j in range(int(y0), int(np.ceil(y1))):
                for i in range(int(x0), int(np.ceil(x1))):
                    ov = (min(y1, j + 1) - max(y0, j)) * (min(x1, i + 1) - max(x0, i))
                    if ov > 0:
                        k = s[j % 24, i % 24]
                        w[k] = w.get(k, 0) + ov
            out[r, c] = max(w, key=lambda k: (w[k], -abs(k - 9)))
    return out

dirt24 = np.vstack([ref[8:24], np.roll(ref[8:16], 12, axis=1)])

def show(m):
    return '\n'.join(''.join(CH[v] for v in row) for row in m)

def from_str(s):
    return np.array([[CH.index(ch) for ch in line.strip()] for line in s.strip().splitlines()])

def render(m):
    return PAL[m].astype(np.uint8)

if __name__ == '__main__':
    import sys
    A = down(ref)
    cands = {f'B_dx{dx}': down(ref, 0, dx) for dx in (5, 8, 12, 16)}
    C = down(dirt24)
    D = down(dirt24, 9, 13)
    np.save('tA.npy', A); np.save('tC.npy', C); np.save('tD.npy', D)
    for k, v in cands.items():
        np.save(f'{k}.npy', v)
    print('A'); print(show(A)); print('C'); print(show(C)); print('D'); print(show(D))
    for k, v in cands.items():
        print(k); print(show(v[:6]))
