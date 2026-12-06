"""Domínio do Pierre Parrish — CATEDRAL DE SEDA: as três camadas do cenário (fundo, meio e chão),
desenhadas pixel a pixel (sem suavização), nos tamanhos dos outros domínios.

  fundo  céu violeta-escuro, a rosácea gótica da catedral com uma teia gigante por cima e a lua magenta
  meio   colunas e arcos em silhueta, fios de teia pendurados e casulos
  chão   lajes de pedra escura com fios de teia atravessando
"""
import math
import os
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'domains')
rng = np.random.RandomState(11)


def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)] + [255], np.uint8)


def line(img, x0, y0, x1, y1, col, every=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(0, n, every):
        t = i / max(1, n - 1)
        x, y = int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))
        if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]:
            img[y, x] = col


def web(img, cx, cy, R, spokes, rings, col, col2, skip=()):
    """Teia de aranha: raios e fios em espiral (polígonos ligando os raios), meio torta como teia de verdade."""
    angs = [2 * math.pi * k / spokes + rng.uniform(-0.08, 0.08) for k in range(spokes)]
    for k, a in enumerate(angs):
        if k in skip:
            continue
        line(img, cx, cy, cx + math.cos(a) * R, cy + math.sin(a) * R, col)
    for j in range(1, rings + 1):
        r = R * j / (rings + 0.6)
        for k in range(spokes):
            if k in skip or (k + 1) % spokes in skip:
                continue
            a0, a1 = angs[k], angs[(k + 1) % spokes]
            r0, r1 = r * rng.uniform(0.93, 1.05), r * rng.uniform(0.93, 1.05)
            # fio levemente caído (curva para dentro)
            mx, my = cx + math.cos((a0 + a1 + (2 * math.pi if a1 < a0 else 0)) / 2) * r * 0.9, cy + math.sin((a0 + a1 + (2 * math.pi if a1 < a0 else 0)) / 2) * r * 0.9
            p0 = (cx + math.cos(a0) * r0, cy + math.sin(a0) * r0)
            p1 = (cx + math.cos(a1) * r1, cy + math.sin(a1) * r1)
            line(img, p0[0], p0[1], mx, my, col2 if j % 2 else col)
            line(img, mx, my, p1[0], p1[1], col2 if j % 2 else col)


def far():
    W, H = 384, 168
    img = np.zeros((H, W, 4), np.uint8)
    top, bot = np.array([10, 4, 18]), np.array([46, 14, 52])
    for y in range(H):
        t = y / (H - 1)
        c = (top * (1 - t) + bot * t).astype(np.uint8)
        img[y, :, :3] = c; img[y, :, 3] = 255
    # pontilhado de faixas (dithering) entre os tons do céu
    for y in range(0, H, 2):
        for x in range((y // 2) % 2, W, 4):
            img[y, x, :3] = np.clip(img[y, x, :3].astype(int) + 6, 0, 255)
    # lua magenta com halo
    mx, my = 300, 34
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - mx, y - my)
            if d < 13:
                img[y, x] = hexc('#ffd6f2') if d < 10 else hexc('#ff8fd8')
            elif d < 26 and (x + y) % 2 == 0:
                img[y, x, :3] = np.clip(img[y, x, :3].astype(int) + 22, 0, 255)
    # silhueta da catedral: torres e corpo
    stone, stone2 = hexc('#1a0a24'), hexc('#24102f')
    def rect(x0, y0, x1, y1, c):
        img[max(0, y0):y1, max(0, x0):x1] = c
    rect(92, 70, 292, H, stone)
    for tx in (92, 260):
        rect(tx, 30, tx + 32, H, stone)
        for y in range(10, 30):           # pináculo
            w = int((y - 10) * 0.8)
            rect(tx + 16 - w, y, tx + 16 + w + 1, y + 1, stone)
    for x in range(124, 260, 8):           # ameias do corpo
        rect(x, 64, x + 4, 70, stone)
    # rosácea gótica no meio (vitral violeta) + teia gigante por cima
    cx, cy, R = 192, 104, 40
    for y in range(cy - R - 4, cy + R + 5):
        for x in range(cx - R - 4, cx + R + 5):
            d = math.hypot(x - cx, y - cy)
            if d <= R + 4:
                img[y, x] = stone2 if d > R else (hexc('#5a1d6e') if (int(math.atan2(y - cy, x - cx) * 8 / math.pi) + int(d / 9)) % 2 else hexc('#7b2a8f'))
    web(img, cx, cy, R + 2, 12, 6, hexc('#d9a6e8'), hexc('#a46cc0'))
    # janelas ogivais acesas nas torres
    for tx in (100, 268):
        for wy in (48, 88, 124):
            rect(tx + 10, wy, tx + 22, wy + 18, hexc('#3a1446'))
            rect(tx + 12, wy + 2, tx + 20, wy + 18, hexc('#c04aa8'))
            img[wy + 1, tx + 15:tx + 17] = hexc('#c04aa8')
    # estrelas
    for _ in range(70):
        x, y = rng.randint(0, W), rng.randint(0, 60)
        if img[y, x, 0] < 60:
            img[y, x] = hexc('#e8c8f0') if rng.rand() < 0.3 else hexc('#8a5aa0')
    return img


def mid():
    W, H = 448, 150
    img = np.zeros((H, W, 4), np.uint8)
    col, col2, edge = hexc('#2a1236'), hexc('#341842'), hexc('#4a2258')
    # colunas e arcos (silhueta em primeiro plano do meio), com fundo transparente
    for cxp in range(28, W, 112):
        img[30:H, cxp - 9:cxp + 9] = col
        img[30:H, cxp - 9] = edge
        img[22:30, cxp - 12:cxp + 12] = col2       # capitel
        img[H - 10:H, cxp - 12:cxp + 12] = col2    # base
    for x0 in range(28, W - 100, 112):            # arcos entre as colunas
        for x in range(x0, x0 + 113):
            t = (x - x0) / 112
            y = int(30 - math.sin(t * math.pi) * 26)
            img[max(0, y - 4):y + 4, min(W - 1, x)] = col2
            if 0 <= y - 4 < H:
                img[y - 4, min(W - 1, x)] = edge
    # teias nos cantos dos arcos e fios pendurados com casulos
    silk, silk2 = hexc('#e7c6f2'), hexc('#a777c2')
    for x0 in range(28, W - 100, 112):
        web(img, x0 + 10, 26, 30, 8, 4, silk2, silk, skip=(4, 5, 6))
        web(img, x0 + 102, 26, 26, 8, 3, silk2, silk, skip=(0, 1, 7))
        for k in range(3):
            hx = x0 + 30 + k * 26 + rng.randint(-4, 5)
            ln = 30 + rng.randint(0, 50)
            line(img, hx, 8, hx, ln, silk2)
            if rng.rand() < 0.7:            # casulo de seda
                for yy in range(ln, ln + 12):
                    w = int(3 * math.sin((yy - ln) / 12 * math.pi)) + 1
                    img[yy, hx - w:hx + w + 1] = silk2
                    img[yy, hx - w + 1:hx] = silk
    return img


def floor():
    W, H = 528, 64
    img = np.zeros((H, W, 4), np.uint8)
    base = [hexc('#2c1838'), hexc('#24132e'), hexc('#1c0e25')]
    for y in range(H):
        img[y, :] = base[min(2, y // 22)]
    # lajes
    for y in (0, 14, 32, 52):
        img[y, :] = hexc('#120818')
    for row, (y0, y1) in enumerate(((0, 14), (14, 32), (32, 52), (52, 64))):
        off = (row * 37) % 66
        for x in range(off, W, 66):
            img[y0:y1, x] = hexc('#120818')
            if y0 + 1 < y1:
                img[y0 + 1, x + 1:x + 30] = hexc('#3a2348')   # brilho da borda da laje
    img[0, :] = hexc('#5a2f6e')
    # fios de teia atravessando o chão
    silk = hexc('#b98ad0')
    for k in range(5):
        x0 = rng.randint(0, W); x1 = x0 + rng.randint(-160, 160)
        line(img, x0, 1, x1, H - 1, silk, every=1)
    web(img, 120, 40, 22, 8, 3, hexc('#8f62aa'), silk, skip=(5, 6))
    web(img, 410, 30, 18, 8, 3, hexc('#8f62aa'), silk, skip=(1, 2))
    return img


if __name__ == '__main__':
    for name, fn in (('far', far), ('mid', mid), ('floor', floor)):
        Image.fromarray(fn()).save(os.path.join(OUT, 'pierre_%s.png' % name), optimize=True)
    print('ok')
