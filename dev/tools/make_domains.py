import os
"""Gera os cenários das Expansões de Domínio (pixel art, 3 camadas cada).

Saídas em /home/claude/game/assets/domains/<nome>_far|mid|floor.png
  far    384x168  fundo opaco (paralaxe 0.2), base alinhada ao chão da arena
  mid    448x150  elementos no meio (transparente, paralaxe 0.55)
  floor  528x64   chão (preso ao mundo), a linha 0 é a superfície onde os pés pisam
"""
import math
import random
import numpy as np
from PIL import Image

OUT = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/domains/'
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
FAR = (384, 168)
MID = (448, 150)
FLOOR = (528, 64)


def hexc(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def canvas(w, h, color=None):
    img = np.zeros((h, w, 4), np.uint8)
    if color:
        img[:, :] = hexc(color)
    return img


def C(c):
    return hexc(c) if isinstance(c, str) else c


def rect(img, x, y, w, h, color):
    H, W = img.shape[:2]
    x, y, w, h = int(round(x)), int(round(y)), int(round(w)), int(round(h))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0:
        img[y0:y1, x0:x1] = C(color)


def px(img, x, y, color):
    H, W = img.shape[:2]
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        img[y, x] = C(color)


def blend(img, x, y, color, a):
    """Mistura uma cor com transparência sobre o pixel (para brilhos)."""
    H, W = img.shape[:2]
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        c = np.array(C(color)[:3], float)
        base = img[y, x, :3].astype(float)
        img[y, x, :3] = (base * (1 - a) + c * a).astype(np.uint8)
        if img[y, x, 3] == 0:
            img[y, x, 3] = int(255 * a)


def vgradient(img, y0, y1, stops, x0=0, x1=None):
    x1 = img.shape[1] if x1 is None else x1
    cols = [C(c) for c in stops]
    n = len(cols) - 1
    for y in range(max(0, y0), min(img.shape[0], y1)):
        t = (y - y0) / max(1, (y1 - y0 - 1)) * n
        i = min(n - 1, int(t))
        f = t - i
        for x in range(max(0, x0), min(img.shape[1], x1)):
            img[y, x] = cols[i + 1] if f > BAYER[y % 4, x % 4] else cols[i]


def disc(img, cx, cy, r, color):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                px(img, x, y, color)


def ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / max(0.1, rx)) ** 2 + ((y - cy) / max(0.1, ry)) ** 2 <= 1:
                px(img, x, y, color)


def line(img, x0, y0, x1, y1, color, w=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        if w == 1:
            px(img, x, y, color)
        else:
            rect(img, x - w // 2, y - w // 2, w, w, color)


def poly(img, pts, color):
    """Polígono preenchido (regra par-ímpar)."""
    ys = [p[1] for p in pts]
    H = img.shape[0]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            if (y0 <= y + 0.5 < y1) or (y1 <= y + 0.5 < y0):
                xs.append(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            rect(img, int(round(a)), y, int(round(b)) - int(round(a)), 1, color)


def outline(img, color, inner=False):
    """Contorno de 1 px em volta das partes opacas (camadas transparentes)."""
    a = img[:, :, 3] > 0
    grown = a.copy()
    grown[1:, :] |= a[:-1, :]
    grown[:-1, :] |= a[1:, :]
    grown[:, 1:] |= a[:, :-1]
    grown[:, :-1] |= a[:, 1:]
    edge = grown & ~a
    img[edge] = C(color)


def save(img, name):
    Image.fromarray(img).save(OUT + name)
    print('ok', name, img.shape[1], 'x', img.shape[0])


def stars(img, n, y1, colors, seed):
    rnd = random.Random(seed)
    W = img.shape[1]
    for _ in range(n):
        x, y = rnd.randrange(W), rnd.randrange(0, y1)
        c = rnd.choice(colors)
        px(img, x, y, c)
        if rnd.random() < 0.07:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                blend(img, x + dx, y + dy, c, 0.5)


def ridge(img, base, amp, rough, color, seed, x0=0, x1=None, top_color=None):
    """Silhueta de montanhas/colinas: preenche de baixo até uma linha irregular."""
    rnd = random.Random(seed)
    W = img.shape[1]
    x1 = W if x1 is None else x1
    h = base
    vel = 0
    pts = []
    for x in range(x0, x1):
        vel += rnd.uniform(-rough, rough)
        vel *= 0.9
        h += vel
        h = max(base - amp, min(base + amp * 0.3, h))
        pts.append(h)
    H = img.shape[0]
    for i, x in enumerate(range(x0, x1)):
        top = int(pts[i])
        rect(img, x, top, 1, H - top, color)
        if top_color:
            px(img, x, top, top_color)
    return pts


# =================================================================== ABISMO VIOLETA
def abyss():
    rnd = random.Random(1)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#030008', '#07021a', '#120530', '#22094a', '#351060', '#4a1878'])
    stars(img, 70, H - 40, ['#ffffff', '#e2c4ff', '#b47cff', '#7a52c8'], 3)
    cx = W // 2
    # espiral de anéis pontilhados em volta da fenda
    for r in range(18, 110, 9):
        for k in range(int(r * 6)):
            a = k / (r * 6) * math.pi * 2
            x = cx + math.cos(a) * r * 1.25
            y = 92 + math.sin(a) * r * 0.55
            if (k + r) % 3 == 0:
                blend(img, x, y, '#8b45f0', 0.35 + 0.25 * (1 - r / 110))
    # a fenda: rasgo vertical brilhante no céu
    for y in range(12, 150):
        t = (y - 12) / 138
        half = 9 * math.sin(t * math.pi) + 1 + 2 * math.sin(y * 0.37)
        for x in range(int(cx - half - 4), int(cx + half + 5)):
            d = abs(x - cx) / max(0.5, half)
            if d <= 1:
                c = '#ffffff' if d < 0.25 else '#e2c4ff' if d < 0.5 else '#b47cff' if d < 0.8 else '#7a3fd8'
                px(img, x, y, c)
            elif d < 1 + 4 / max(1, half):
                blend(img, x, y, '#6a2fc0', 0.45)
    # pedras flutuando ao longe
    for _ in range(9):
        x = rnd.randrange(10, W - 10)
        if abs(x - cx) < 36:
            continue
        y = rnd.randrange(30, 120)
        w = rnd.randrange(8, 22)
        h = rnd.randrange(4, 8)
        poly(img, [(x, y), (x + w, y), (x + w * 0.75, y + h * 1.8), (x + w * 0.3, y + h * 2.2)], '#120428')
        rect(img, x, y, w, 1, '#8b45f0')
    # horizonte: rochas escuras
    ridge(img, H - 22, 18, 0.9, '#0d0320', 11, top_color='#5a24a8')
    ridge(img, H - 8, 8, 0.7, '#07010f', 12, top_color='#3a1470')
    save(img, 'hood_far.png')

    W, H = MID
    img = canvas(W, H)
    # cristais e obeliscos saindo do chão
    for i, x in enumerate(range(18, W, 58)):
        x += rnd.randrange(-10, 10)
        h = rnd.randrange(40, 100)
        w = rnd.randrange(8, 14)
        poly(img, [(x - w, H), (x - w * 0.5, H - h * 0.7), (x, H - h), (x + w * 0.45, H - h * 0.6), (x + w, H)], '#1b0838')
        poly(img, [(x - w * 0.5, H - h * 0.7), (x, H - h), (x - w * 0.15, H)], '#3a1478')
        line(img, x, H - h, x - w * 0.15, H - 1, '#8b45f0')
        px(img, x, H - h, '#e2c4ff')
        if i % 2 == 0:
            # pedra flutuante com brilho embaixo
            fy = H - h - rnd.randrange(14, 30)
            fx = x + rnd.randrange(-20, 20)
            poly(img, [(fx - 7, fy), (fx + 8, fy), (fx + 4, fy + 6), (fx - 3, fy + 7)], '#1b0838')
            rect(img, fx - 7, fy, 15, 1, '#a46cff')
            for k in range(3):
                px(img, fx + rnd.randrange(-3, 4), fy + 9 + k * 3, '#d6a8ff')
    outline(img, '#07010f')
    save(img, 'hood_mid.png')

    W, H = FLOOR
    img = canvas(W, H, '#0d0320')
    vgradient(img, 0, H, ['#2a0f52', '#170632', '#0d0320', '#07010f'])
    rect(img, 0, 0, W, 1, '#e2c4ff')
    rect(img, 0, 1, W, 1, '#8b45f0')
    rect(img, 0, 2, W, 1, '#4a1b8c')
    # chão de vidro escuro: reflexo da fenda e linhas de energia
    cx = W // 2
    for y in range(3, H):
        half = 10 - y * 0.12
        if half > 0:
            for x in range(int(cx - half), int(cx + half) + 1):
                if BAYER[y % 4, x % 4] < 0.5 - y / 80:
                    px(img, x, y, '#b47cff')
    for k in range(-8, 9):
        x0 = cx + k * 34
        for y in range(4, H, 1):
            x = x0 + k * y * 1.6
            if BAYER[y % 4, int(x) % 4] < 0.35:
                px(img, x, y, '#3a1470')
    for _ in range(26):
        x = rnd.randrange(W)
        y = rnd.randrange(4, H)
        line(img, x, y, x + rnd.randrange(-12, 12), y + rnd.randrange(2, 6), '#5a24a8')
    save(img, 'hood_floor.png')


# =================================================================== RINGUE SEM FIM
def ring():
    rnd = random.Random(2)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#040205', '#0a0509', '#150a10', '#22101a'])
    # treliça de luzes no teto
    for y in (14, 22):
        rect(img, 0, y, W, 2, '#2a2a33')
    for x in range(0, W, 8):
        line(img, x, 14, x + 8, 23, '#2a2a33')
    for x in range(20, W, 46):
        rect(img, x, 24, 6, 5, '#3a3a46')
        rect(img, x + 1, 28, 4, 2, '#fff3c4')
        for k in range(1, 18):
            for d in range(-k // 3, k // 3 + 1):
                if BAYER[(28 + k) % 4, (x + d) % 4] < 0.22:
                    blend(img, x + 3 + d, 29 + k, '#fff3c4', 0.25)
    # telão no meio
    sx, sy, sw, sh = W // 2 - 36, 36, 72, 34
    rect(img, sx - 2, sy - 2, sw + 4, sh + 4, '#2a2a33')
    rect(img, sx, sy, sw, sh, '#0b1a2e')
    for y in range(sy, sy + sh, 2):
        rect(img, sx, y, sw, 1, '#10243e')
    # luvas cruzadas no telão
    for (gx, gy, c) in ((sx + 22, sy + 10, '#d9473a'), (sx + 40, sy + 10, '#3f8fd1')):
        rect(img, gx, gy, 12, 10, c)
        rect(img, gx + 1, gy + 1, 9, 2, '#ffffff')
        rect(img, gx + 2, gy + 10, 8, 4, '#f3efe4')
    rect(img, sx + 6, sy + sh - 7, sw - 12, 2, '#ffd23f')
    # plateia em arquibancadas
    tiers = [(H - 70, '#2a1420', '#3a1c2c'), (H - 52, '#331824', '#46222f'), (H - 34, '#3c1c28', '#55283a')]
    for (ty, body, light) in tiers:
        rect(img, 0, ty + 8, W, H - ty, body)
        x = 0
        while x < W:
            hw = rnd.randrange(3, 5)
            hh = rnd.randrange(4, 7)
            hx = x + rnd.randrange(0, 2)
            ellipse(img, hx + hw / 2, ty + 8 - hh / 2 + rnd.randrange(-1, 2), hw / 2, hh / 2, body)
            px(img, hx + 1, ty + 8 - hh + 1, light)
            if rnd.random() < 0.05:
                rect(img, hx, ty, 1, 4, light)  # braço levantado
            x += hw + rnd.randrange(0, 2)
        rect(img, 0, ty + 8, W, 1, light)
    # faixas
    for x in range(30, W, 120):
        rect(img, x, H - 78, 30, 8, '#8e2a20')
        rect(img, x + 2, H - 76, 26, 1, '#ffd23f')
        rect(img, x + 2, H - 73, 26, 1, '#ffd23f')
    save(img, 'kid_far.png')

    W, H = MID
    img = canvas(W, H)
    # cordas do ringue (infinitas) e postes a cada tanto
    ropes = [(H - 34, '#d9473a', '#ff8a7a'), (H - 24, '#f3efe4', '#ffffff'), (H - 14, '#3f8fd1', '#9fe0ff')]
    for (y, c, hl) in ropes:
        rect(img, 0, y, W, 3, c)
        rect(img, 0, y, W, 1, hl)
        rect(img, 0, y + 2, W, 1, '#1b0f0b')
    for x in range(40, W, 150):
        rect(img, x, H - 46, 8, 46, '#8b8f9e')
        rect(img, x + 1, H - 46, 2, 46, '#c9cdd6')
        rect(img, x + 6, H - 46, 2, 46, '#5c606e')
        for (y, c, hl) in ropes:
            rect(img, x - 3, y - 3, 14, 8, '#d9473a' if y == H - 34 else '#f3efe4' if y == H - 24 else '#3f8fd1')
            rect(img, x - 3, y - 3, 14, 1, '#ffffff')
        rect(img, x - 2, H - 50, 12, 4, '#5c606e')
    outline(img, '#0a0507')
    save(img, 'kid_mid.png')

    W, H = FLOOR
    img = canvas(W, H, '#9aa2b4')
    vgradient(img, 0, 40, ['#b3bac9', '#a2aabb', '#9098ab', '#7f879b'])
    rect(img, 0, 0, W, 1, '#e3e7ef')
    rect(img, 0, 1, W, 1, '#c6ccd8')
    # emendas da lona em perspectiva
    cx = W // 2
    for k in range(-10, 11):
        for y in range(2, 40):
            x = cx + k * 40 + k * y * 0.9
            px(img, x, y, '#8a92a5')
    for y in (9, 22):
        rect(img, 0, y, W, 1, '#8a92a5')
    # estrela no centro da lona (achatada pela perspectiva)
    pts = []
    for i in range(10):
        a = i / 10 * math.pi * 2 - math.pi / 2
        r = 16 if i % 2 == 0 else 7
        pts.append((cx + math.cos(a) * r * 1.7, 11 + math.sin(a) * r * 0.5))
    poly(img, pts, '#d9473a')
    poly(img, [(p[0], p[1] - 1) for p in pts], '#e85a4a')
    # avental do ringue
    rect(img, 0, 40, W, H - 40, '#5a1a14')
    rect(img, 0, 40, W, 2, '#8e2a20')
    rect(img, 0, 46, W, 1, '#ffd23f')
    for x in range(0, W, 24):
        rect(img, x, 50, 12, 4, '#7a2218')
    save(img, 'kid_floor.png')


# =================================================================== BIBLIOTECA INFINITA
BOOK_COLORS = ['#8e2a20', '#c0392b', '#2b4a7a', '#3f6fb0', '#2e6b3a', '#4a8a4f', '#7a5a1a', '#b88a2a', '#5a2a6a', '#3a2418']


def shelf(img, x, y, w, h, rnd, wood='#4a2c19', dark='#2a1a10', light='#6b4529'):
    rect(img, x, y, w, h, dark)
    rect(img, x, y, 2, h, wood)
    rect(img, x + w - 2, y, 2, h, wood)
    rect(img, x, y, w, 2, light)
    row_h = 13
    for ry in range(y + 3, y + h - 4, row_h):
        rect(img, x, ry + row_h - 2, w, 2, wood)
        rect(img, x, ry + row_h - 2, w, 1, light)
        bx = x + 2
        while bx < x + w - 3:
            bw = rnd.randrange(2, 4)
            bh = rnd.randrange(row_h - 6, row_h - 2)
            c = rnd.choice(BOOK_COLORS)
            if rnd.random() < 0.08:
                # livro inclinado
                for k in range(bh):
                    rect(img, bx + k // 4, ry + row_h - 3 - k, bw, 1, c)
                bx += bw + 3
                continue
            rect(img, bx, ry + row_h - 2 - bh, bw, bh, c)
            px(img, bx, ry + row_h - 2 - bh + 2, '#e8c15a')
            bx += bw + (1 if rnd.random() < 0.2 else 0)


def library():
    rnd = random.Random(3)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#0b0604', '#140b06', '#1e1108', '#2a180c'])
    # arcos do teto
    for x in range(-20, W + 40, 64):
        for k in range(0, 33):
            a = k / 32 * math.pi
            px(img, x + 32 - math.cos(a) * 32, 30 - math.sin(a) * 20, '#3a2416')
            px(img, x + 32 - math.cos(a) * 32, 31 - math.sin(a) * 20, '#2a1a10')
        rect(img, x - 2, 30, 4, H, '#2a1a10')
    # estantes ao fundo, em duas profundidades
    for x in range(0, W, 64):
        shelf(img, x + 4, 40, 56, 82, rnd, '#3a2416', '#1b100a', '#4e3220')
    rect(img, 0, 122, W, 3, '#4e3220')
    # janela redonda com luar no centro
    cx = W // 2
    disc(img, cx, 24, 14, '#2a1a10')
    disc(img, cx, 24, 12, '#1d2f4e')
    for y in range(12, 37):
        for x in range(cx - 12, cx + 13):
            if (x - cx) ** 2 + (y - 24) ** 2 <= 144 and BAYER[y % 4, x % 4] < 0.3 + (y - 12) / 60:
                px(img, x, y, '#3a5a8a')
    rect(img, cx - 12, 24, 25, 1, '#2a1a10')
    rect(img, cx, 12, 1, 25, '#2a1a10')
    # estantes mais próximas em baixo
    for x in range(-30, W, 72):
        shelf(img, x + 6, 126, 60, 42, rnd)
    # escadas apoiadas
    for x in (70, 250):
        line(img, x, 60, x + 14, 168, '#6b4529', 2)
        line(img, x + 10, 60, x + 24, 168, '#6b4529', 2)
        for k in range(8):
            y = 70 + k * 12
            t = (y - 60) / 108
            line(img, x + 14 * t, y, x + 10 + 14 * t, y, '#8a5a32')
    save(img, 'glasses_far.png')

    W, H = MID
    img = canvas(W, H)
    # pilhas de livros e um livro gigante aberto em pé
    for x in range(10, W, 70):
        x += rnd.randrange(-8, 8)
        y = H
        for k in range(rnd.randrange(4, 9)):
            bw = rnd.randrange(16, 26)
            bh = rnd.randrange(3, 6)
            off = rnd.randrange(-3, 4)
            c = rnd.choice(BOOK_COLORS)
            rect(img, x + off, y - bh, bw, bh, c)
            rect(img, x + off + bw - 3, y - bh + 1, 2, bh - 2, '#f3efe4')
            rect(img, x + off, y - bh, bw, 1, '#e8c15a' if k % 2 else c)
            y -= bh
        # castiçal em cima de algumas pilhas
        if rnd.random() < 0.6:
            rect(img, x + 6, y - 10, 2, 10, '#e8dcc0')
            rect(img, x + 4, y - 1, 6, 1, '#b88a2a')
            px(img, x + 6, y - 12, '#ffd166')
            px(img, x + 7, y - 12, '#fff3c4')
            px(img, x + 6, y - 11, '#ff9a3c')
    # livros voando (parados na imagem; páginas animadas vêm do jogo)
    for _ in range(7):
        x = rnd.randrange(10, W - 20)
        y = rnd.randrange(10, 70)
        c = rnd.choice(BOOK_COLORS)
        poly(img, [(x, y + 4), (x + 8, y), (x + 9, y + 1), (x + 1, y + 6)], '#f3efe4')
        poly(img, [(x + 9, y + 1), (x + 17, y + 4), (x + 16, y + 6), (x + 9, y + 3)], '#f3efe4')
        rect(img, x + 8, y, 2, 4, c)
    outline(img, '#120a05')
    save(img, 'glasses_mid.png')

    W, H = FLOOR
    img = canvas(W, H, '#3a2416')
    # assoalho de tábuas
    for y in range(0, H, 6):
        rect(img, 0, y, W, 5, '#4e3220' if (y // 6) % 2 else '#462c1b')
        rect(img, 0, y + 5, W, 1, '#2a1a10')
        off = (y // 6) * 23
        for x in range(off % 40, W, 40):
            rect(img, x, y, 1, 5, '#2a1a10')
    rect(img, 0, 0, W, 1, '#8a5a32')
    # tapete vermelho com borda dourada
    rect(img, 0, 6, W, 22, '#7d1f16')
    rect(img, 0, 6, W, 1, '#e8c15a')
    rect(img, 0, 27, W, 1, '#e8c15a')
    rect(img, 0, 8, W, 1, '#b88a2a')
    rect(img, 0, 25, W, 1, '#b88a2a')
    for x in range(0, W, 16):
        poly(img, [(x + 8, 11), (x + 13, 17), (x + 8, 23), (x + 3, 17)], '#9a2a1e')
        px(img, x + 8, 17, '#e8c15a')
    save(img, 'glasses_floor.png')


# =================================================================== FORNALHA ETERNA
def furnace():
    rnd = random.Random(4)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#0d0201', '#1e0402', '#3a0a04', '#651506', '#9a2a08', '#d9550f'])
    # nuvens de cinza
    for _ in range(30):
        x = rnd.randrange(-20, W)
        y = rnd.randrange(5, 60)
        for k in range(5):
            ellipse(img, x + k * 6, y + rnd.randrange(-2, 3), rnd.randrange(5, 9), rnd.randrange(2, 4), '#2a0806' if y < 35 else '#3d0d07')
    # vulcões
    for (vx, vh, vw) in ((70, 92, 80), (300, 110, 96), (190, 60, 60)):
        top = H - vh
        poly(img, [(vx - vw, H), (vx - 8, top), (vx + 8, top), (vx + vw, H)], '#1a0503')
        poly(img, [(vx - vw, H), (vx - 8, top), (vx - 2, top), (vx - vw * 0.55, H)], '#2a0805')
        # lava escorrendo
        x = vx
        for y in range(top, H):
            x += rnd.choice((-1, 0, 0, 1))
            px(img, x, y, '#ffd166' if y < top + 6 else '#ff7a2f')
            px(img, x + 1, y, '#ff5a1f')
        ellipse(img, vx, top - 2, 9, 3, '#ffd166')
        ellipse(img, vx, top - 2, 5, 2, '#fff1b8')
        for k in range(12):
            blend(img, vx + rnd.randrange(-6, 7), top - 4 - k * 2, '#ff9a3c', 0.4)
    # mar de lava no horizonte
    rect(img, 0, H - 14, W, 14, '#c8261b')
    for y in range(H - 14, H):
        for x in range(W):
            if BAYER[y % 4, x % 4] < 0.25 + 0.15 * math.sin(x * 0.2 + y):
                px(img, x, y, '#ff7a2f')
    rect(img, 0, H - 14, W, 1, '#ffd166')
    save(img, 'brasa_far.png')

    W, H = MID
    img = canvas(W, H)
    # colunas de basalto com rachaduras de lava e braseiros
    for x in range(14, W, 64):
        x += rnd.randrange(-8, 8)
        h = rnd.randrange(50, 110)
        w = rnd.randrange(10, 16)
        rect(img, x, H - h, w, h, '#241009')
        rect(img, x, H - h, 2, h, '#3a1a0e')
        rect(img, x + w - 3, H - h, 3, h, '#160805')
        for k in range(0, h, 9):
            rect(img, x, H - h + k, w, 1, '#160805')
        cy = H - h + 6
        cx = x + w // 2
        for k in range(h - 8):
            cx += rnd.choice((-1, 0, 1))
            cx = max(x + 2, min(x + w - 3, cx))
            if k % 3:
                px(img, cx, cy + k, '#ff7a2f')
        # braseiro no topo
        rect(img, x - 3, H - h - 3, w + 6, 3, '#3a1a0e')
        for k in range(6):
            fx = x + rnd.randrange(0, w)
            rect(img, fx, H - h - 6 - rnd.randrange(0, 5), 2, 3, rnd.choice(['#ffd166', '#ff9a3c', '#ff5a1f']))
    # correntes penduradas
    for x in range(44, W, 128):
        for y in range(0, 60, 3):
            px(img, x, y, '#4a2a1a')
            px(img, x + (1 if (y // 3) % 2 else -1), y + 1, '#2a160e')
    outline(img, '#0a0201')
    save(img, 'brasa_mid.png')

    W, H = FLOOR
    img = canvas(W, H, '#1a0805')
    vgradient(img, 0, H, ['#2a0e07', '#1e0905', '#140603', '#0a0201'])
    rect(img, 0, 0, W, 1, '#ff9a3c')
    rect(img, 0, 1, W, 1, '#7a2a10')
    # placas de basalto e veios de lava
    for _ in range(46):
        x = rnd.randrange(W)
        y = rnd.randrange(3, H - 4)
        n = rnd.randrange(6, 18)
        dx, dy = rnd.choice(((1, 0), (1, 1), (1, -1), (0, 1)))
        for k in range(n):
            x += dx if rnd.random() < 0.8 else rnd.choice((-1, 1))
            y += dy if rnd.random() < 0.5 else 0
            c = '#ffd166' if k % 5 == 0 else '#ff7a2f'
            px(img, x, y, c)
            if rnd.random() < 0.3:
                blend(img, x, y - 1, '#ff5a1f', 0.5)
    save(img, 'brasa_floor.png')


# =================================================================== INVERNO ABSOLUTO
def winter():
    rnd = random.Random(5)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#01040c', '#050f22', '#0a1d3a', '#163056', '#24456f', '#3a6694'])
    stars(img, 110, H - 50, ['#ffffff', '#cfefff', '#9fdcff', '#ffffff'], 7)
    # lua enorme e pálida
    mx, my = 290, 40
    for y in range(my - 30, my + 31):
        for x in range(mx - 30, mx + 31):
            d = math.hypot(x - mx, y - my)
            if 20 < d <= 29 and BAYER[y % 4, x % 4] < (29 - d) / 16:
                blend(img, x, y, '#5a86b8', 0.6)
    disc(img, mx, my, 19.5, '#e8f4ff')
    for (cx, cy, r) in ((mx - 6, my - 5, 4), (mx + 7, my + 3, 3), (mx - 2, my + 9, 2.5)):
        disc(img, cx, cy, r, '#c9dcef')
    # montanhas de gelo
    for (base, amp, rough, body, light, seed) in ((H - 40, 50, 1.6, '#2c4f7c', '#9fc4e8', 21), (H - 18, 34, 1.3, '#1d3a60', '#7aa6d6', 22)):
        pts = ridge(img, base, amp, rough, body, seed)
        for x, top in enumerate(pts):
            top = int(top)
            # neve no topo e lado iluminado
            rect(img, x, top, 1, 3, light)
            if x > 0 and pts[x - 1] > top:
                rect(img, x, top, 1, 8, light)
    rect(img, 0, H - 4, W, 4, '#bfe6ff')
    save(img, 'gelida_far.png')

    W, H = MID
    img = canvas(W, H)
    # agulhas de gelo e pinheiros nevados
    for x in range(8, W, 46):
        x += rnd.randrange(-6, 6)
        if rnd.random() < 0.55:
            h = rnd.randrange(40, 110)
            w = rnd.randrange(6, 11)
            poly(img, [(x - w, H), (x, H - h), (x + w, H)], '#5a9ad8')
            poly(img, [(x - w, H), (x, H - h), (x - 1, H)], '#cfefff')
            line(img, x, H - h, x + w - 1, H - 1, '#2c5f9a')
            px(img, x, H - h, '#ffffff')
            # ponta pequena ao lado
            h2 = h // 2
            poly(img, [(x + w - 2, H), (x + w + 3, H - h2), (x + w + 7, H)], '#7cb6e8')
            line(img, x + w + 3, H - h2, x + w, H - 1, '#e8f8ff')
        else:
            h = rnd.randrange(34, 60)
            for k in range(4):
                ty = H - h + k * h // 5
                tw = 5 + k * 4
                poly(img, [(x - tw, ty + h // 4), (x, ty), (x + tw, ty + h // 4)], '#1d4a3a')
                poly(img, [(x - tw, ty + h // 4), (x, ty), (x - tw + 3, ty + h // 4 - 1)], '#e8f8ff')
                rect(img, x - tw + 1, ty + h // 4 - 1, tw * 2 - 2, 1, '#e8f8ff')
            rect(img, x - 1, H - 6, 3, 6, '#3a2a20')
    outline(img, '#06101f')
    save(img, 'gelida_mid.png')

    W, H = FLOOR
    img = canvas(W, H, '#9fd0f0')
    vgradient(img, 0, H, ['#e8f8ff', '#bfe6ff', '#8ec4ea', '#5a96c8', '#2c5f9a'])
    rect(img, 0, 0, W, 1, '#ffffff')
    # rachaduras no gelo e reflexos
    for _ in range(30):
        x = rnd.randrange(W)
        y = rnd.randrange(3, H - 6)
        for k in range(rnd.randrange(6, 16)):
            x += rnd.choice((-1, 1, 1))
            y += rnd.choice((0, 0, 1))
            px(img, x, y, '#ffffff' if k % 3 == 0 else '#6aa6d8')
    for x in range(0, W, 9):
        if rnd.random() < 0.5:
            rect(img, x, rnd.randrange(4, 30), rnd.randrange(3, 8), 1, '#ffffff')
    # montinhos de neve na borda
    for x in range(0, W, 30):
        ellipse(img, x + rnd.randrange(0, 20), 1, rnd.randrange(5, 10), 2, '#ffffff')
    save(img, 'gelida_floor.png')


# =================================================================== CÉU DA TEMPESTADE
def cloud(img, x, y, w, body, light, rnd):
    for k in range(int(w / 8)):
        cx = x + k * 8 + rnd.randrange(-2, 3)
        r = rnd.randrange(6, 11)
        ellipse(img, cx, y - r * 0.4, r, r * 0.6, body)
        ellipse(img, cx - 1, y - r * 0.7, r * 0.7, r * 0.3, light)


def storm():
    rnd = random.Random(6)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#030409', '#080b18', '#10152b', '#1a2140', '#262f55', '#323c68'])
    # camadas de nuvem carregada
    for (y, body, light, n) in ((26, '#141a30', '#1f2846', 6), (56, '#1b2240', '#2c375e', 7), (92, '#222b4e', '#38446e', 8), (128, '#2a3459', '#46527e', 9)):
        for _ in range(n):
            cloud(img, rnd.randrange(-30, W), y + rnd.randrange(-6, 7), rnd.randrange(40, 90), body, light, rnd)
    # ilhas de pedra flutuando ao longe com runas
    for (x, y, w) in ((60, 110, 40), (310, 96, 34), (200, 128, 26)):
        poly(img, [(x - w / 2, y), (x + w / 2, y), (x + w * 0.3, y + 8), (x, y + 16), (x - w * 0.3, y + 8)], '#1a1d2e')
        rect(img, x - w / 2, y, w, 2, '#5a6080')
        px(img, x - 3, y + 4, '#ffd23f')
        px(img, x + 4, y + 5, '#ffd23f')
    # mar de nuvens embaixo
    for _ in range(14):
        cloud(img, rnd.randrange(-20, W), H - 6 + rnd.randrange(-3, 3), rnd.randrange(50, 90), '#3a4572', '#56628f', rnd)
    rect(img, 0, H - 6, W, 6, '#3a4572')
    save(img, 'trovao_far.png')

    W, H = MID
    img = canvas(W, H)
    # pilares de pedra quebrados com runas acesas
    for x in range(20, W, 84):
        x += rnd.randrange(-10, 10)
        h = rnd.randrange(46, 118)
        w = 14
        top = H - h
        rect(img, x, top, w, h, '#4a5070')
        rect(img, x, top, 3, h, '#6a7196')
        rect(img, x + w - 3, top, 3, h, '#30344c')
        for k in range(top + 6, H, 10):
            rect(img, x, k, w, 1, '#30344c')
        # topo quebrado
        poly(img, [(x - 1, top), (x + 4, top - 6), (x + 8, top - 2), (x + 11, top - 9), (x + w + 1, top)], '#4a5070')
        # runas
        for k in range(3):
            ry = top + 12 + k * 18
            if ry < H - 6:
                rect(img, x + 5, ry, 4, 1, '#ffd23f')
                rect(img, x + 6, ry + 1, 1, 3, '#ffd23f')
                px(img, x + 8, ry + 3, '#fff3b0')
    # nuvens baixas passando entre os pilares
    for _ in range(10):
        cloud(img, rnd.randrange(-20, W), H - rnd.randrange(0, 12), rnd.randrange(30, 60), '#56628f', '#7a86b0', rnd)
    outline(img, '#05060f')
    save(img, 'trovao_mid.png')

    W, H = FLOOR
    img = canvas(W, H, '#3a3f58')
    # plataforma de pedra com runas
    for y in range(0, H, 10):
        rect(img, 0, y, W, 9, '#40465f' if (y // 10) % 2 else '#3a3f58')
        rect(img, 0, y + 9, W, 1, '#262a3c')
        off = (y // 10) * 17
        for x in range(off % 34, W, 34):
            rect(img, x, y, 1, 9, '#262a3c')
    rect(img, 0, 0, W, 1, '#8a92b8')
    rect(img, 0, 1, W, 1, '#5a6080')
    # linha de runas brilhando ao longo da plataforma
    for x in range(4, W, 12):
        rect(img, x, 5, 3, 1, '#ffd23f')
        px(img, x + 1, 6, '#ffd23f')
        px(img, x + 1, 4, '#fff3b0')
    # poças refletindo
    for _ in range(9):
        x = rnd.randrange(W)
        y = rnd.randrange(12, 40)
        ellipse(img, x, y, rnd.randrange(6, 14), 1.5, '#56628f')
        rect(img, x - 3, y, 3, 1, '#8a92b8')
    save(img, 'trovao_floor.png')

# =================================================================== SERRALHERIA INFINITA
def gate_leaf(img, x, top, w, h, iron, light, dark, tips=True, scroll=True):
    """Folha de portão de ferro trabalhado (barras com lança, travessas, arabescos)."""
    rect(img, x, top + 3, 2, h - 3, iron)
    rect(img, x + w - 2, top + 3, 2, h - 3, iron)
    rect(img, x, top + 4, w, 2, iron)
    rect(img, x, top + int(h * 0.55), w, 2, iron)
    rect(img, x, top + h - 3, w, 2, iron)
    rect(img, x, top + 3, 1, h - 3, light)
    rect(img, x, top + 4, w, 1, light)
    for bx in range(x + 3, x + w - 2, 3):
        rect(img, bx, top + 3, 1, h - 4, dark)
        if tips:
            px(img, bx, top + 1, light)
            px(img, bx, top + 2, light)
            rect(img, bx - 1, top + 3, 3, 1, iron)
    if scroll and w >= 10:
        cy = top + int(h * 0.3)
        for (cx, r) in ((x + w * 0.3, 2.5), (x + w * 0.7, 2.5)):
            for k in range(14):
                a = k / 14 * math.pi * 2
                px(img, cx + math.cos(a) * r, cy + math.sin(a) * r, light)


def forge():
    rnd = random.Random(7)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#050403', '#0b0806', '#130e0a', '#1d150f', '#271b12'])
    # parede de chapas rebitadas
    for x in range(0, W, 24):
        rect(img, x, 20, 1, H - 20, '#0a0806')
        rect(img, x + 1, 20, 1, H - 20, '#241b14')
        for y in range(26, H - 10, 14):
            px(img, x + 4, y, '#3a2c20')
            px(img, x + 19, y, '#3a2c20')
    # brilho do forno atrás do portão gigante
    cx = W // 2
    gw, gh = 156, 124
    gx, gy = cx - gw // 2, H - gh
    for y in range(gy - 20, H):
        for x in range(gx - 10, gx + gw + 10):
            d = math.hypot((x - cx) / (gw * 0.62), (y - (H - 30)) / (gh * 0.9))
            if d < 1:
                k = 1 - d
                c = '#fff1b8' if k > 0.8 else '#ffd166' if k > 0.6 else '#ff9a3c' if k > 0.4 else '#c8501b' if k > 0.22 else '#5a1f0c'
                if k > 0.12 or BAYER[y % 4, x % 4] < k * 6:
                    px(img, x, y, c)
    # o portão gigante (duas folhas com arco em cima), recortado contra o fogo
    iron, light, dark = '#0d0b0a', '#3a3430', '#050403'
    for leaf in (0, 1):
        lx = gx + leaf * (gw // 2)
        lw = gw // 2
        rect(img, lx, gy + 10, 3, gh - 10, iron)
        rect(img, lx + lw - 3, gy + 10, 3, gh - 10, iron)
        for bx in range(lx + 6, lx + lw - 4, 6):
            # altura da barra segue o arco
            t = (bx - gx) / gw
            arc = int(18 * math.sin(t * math.pi))
            top = gy + 18 - arc
            rect(img, bx, top, 2, H - top, iron)
            poly(img, [(bx - 2, top + 1), (bx + 1, top - 5), (bx + 4, top + 1)], iron)
            px(img, bx + 1, top - 4, light)
        for y in (gy + 40, gy + 78, H - 8):
            rect(img, lx, y, lw, 3, iron)
            rect(img, lx, y, lw, 1, light)
        # arabescos grandes
        for (sx, sy) in ((lx + lw * 0.3, gy + 58), (lx + lw * 0.7, gy + 58), (lx + lw * 0.5, gy + 96)):
            for k in range(40):
                a = k / 40 * math.pi * 2
                r = 6 + 2 * math.sin(a * 2)
                rect(img, sx + math.cos(a) * r, sy + math.sin(a) * r, 2, 2, iron)
    # arco de cima
    for k in range(0, 200):
        t = k / 199
        x = gx + t * gw
        y = gy + 14 - 20 * math.sin(t * math.pi)
        rect(img, x, y, 2, 4, iron)
        px(img, x, y, light)
    # trilho no teto com portões pendurados em correntes
    rect(img, 0, 14, W, 4, '#1c1612')
    rect(img, 0, 14, W, 1, '#3d3128')
    for hx in (22, 70, 300, 350):
        for y in range(18, 40, 3):
            px(img, hx + 6, y, '#4a3c30')
            px(img, hx + 7, y + 1, '#2a2018')
        gate_leaf(img, hx, 40, 14, 46, '#14110f', '#3a322b', '#0a0807')
    # lâmpadas penduradas
    for lx in (120, 264):
        rect(img, lx, 18, 1, 16, '#2a2018')
        rect(img, lx - 3, 34, 7, 3, '#3d3128')
        rect(img, lx - 1, 37, 3, 1, '#fff1b8')
        for k in range(1, 22):
            for d in range(-k // 3, k // 3 + 1):
                if BAYER[(37 + k) % 4, (lx + d) % 4] < 0.18:
                    blend(img, lx + d, 37 + k, '#ffd9a0', 0.22)
    save(img, 'welder_far.png')

    W, H = MID
    img = canvas(W, H)
    iron, light, dark = '#2a2e35', '#66707c', '#14171b'
    # seções de grade/portão em pé ao longo da oficina, com pontos de solda acesos
    x = 6
    while x < W - 40:
        w = rnd.randrange(26, 40)
        h = rnd.randrange(40, 62)
        rect(img, x - 3, H - h - 4, 5, h + 4, '#1d2026')     # pilar
        rect(img, x - 3, H - h - 6, 5, 2, '#4a525c')
        gate_leaf(img, x + 2, H - h, w, h, iron, light, dark)
        for _ in range(3):
            wx = x + 2 + rnd.randrange(0, w)
            wy = H - h + rnd.randrange(4, h - 4)
            px(img, wx, wy, '#ffb347')
            px(img, wx + 1, wy, '#ff7a2f')
        x += w + rnd.randrange(30, 70)
    # cilindros de gás (vermelho = acetileno, preto/verde = oxigênio) num carrinho
    for (cx_, col, top_col) in ((120, '#a8281e', '#d84a3a'), (128, '#1f3d2a', '#3f7a52'), (330, '#a8281e', '#d84a3a'), (338, '#1f3d2a', '#3f7a52')):
        rect(img, cx_, H - 34, 7, 30, col)
        rect(img, cx_ + 1, H - 34, 2, 30, top_col)
        rect(img, cx_ + 1, H - 37, 5, 3, '#8a8f96')
        rect(img, cx_ + 2, H - 39, 3, 2, '#c9a046')
    for cx_ in (116, 326):
        rect(img, cx_, H - 4, 22, 3, '#3a3e43')
        disc(img, cx_ + 3, H - 2, 2, '#1d2026')
        disc(img, cx_ + 18, H - 2, 2, '#1d2026')
        # mangueiras
        for k in range(18):
            px(img, cx_ + 8 + k, H - 30 + int(6 * math.sin(k / 3)), '#2a2a2a' if k % 2 else '#4a2020')
    # bigorna
    ax = 230
    poly(img, [(ax - 12, H - 22), (ax + 14, H - 22), (ax + 20, H - 19), (ax + 8, H - 17), (ax - 8, H - 17)], '#2a2e35')
    rect(img, ax - 12, H - 22, 26, 1, '#7a8490')
    rect(img, ax - 4, H - 17, 9, 9, '#22262c')
    rect(img, ax - 9, H - 8, 19, 8, '#2a2e35')
    rect(img, ax - 9, H - 8, 19, 1, '#4a525c')
    # bancada com morsa e barras de ferro encostadas
    bx = 390
    rect(img, bx, H - 26, 44, 4, '#5a3a22')
    rect(img, bx, H - 26, 44, 1, '#8a5a32')
    rect(img, bx + 2, H - 22, 3, 22, '#3a2416')
    rect(img, bx + 38, H - 22, 3, 22, '#3a2416')
    rect(img, bx + 8, H - 32, 10, 6, '#3a4048')
    rect(img, bx + 8, H - 32, 10, 1, '#7a8490')
    for k in range(5):
        line(img, bx - 6 + k * 2, H - 1, bx + 2 + k * 2, H - 44, '#4a525c')
    outline(img, '#07080a')
    save(img, 'welder_mid.png')

    W, H = FLOOR
    img = canvas(W, H, '#26282c')
    vgradient(img, 0, H, ['#3a3d43', '#2a2c31', '#1e2024', '#141518'])
    rect(img, 0, 0, W, 1, '#8a929c')
    rect(img, 0, 1, W, 1, '#4a4f56')
    # chapas de aço rebitadas
    for y in range(2, H, 14):
        rect(img, 0, y, W, 1, '#121316')
        off = ((y // 14) % 2) * 16
        for x in range(off, W, 32):
            rect(img, x, y, 1, 14, '#121316')
            px(img, x + 3, y + 3, '#6a717a')
            px(img, x + 28, y + 3, '#6a717a')
            px(img, x + 3, y + 11, '#6a717a')
            px(img, x + 28, y + 11, '#6a717a')
    # cordões de solda brilhando em algumas emendas
    for _ in range(18):
        x = rnd.randrange(W - 30)
        y = 2 + 14 * rnd.randrange(0, 4)
        for k in range(rnd.randrange(10, 26)):
            px(img, x + k, y, '#ff9a3c' if k % 2 else '#ffd166')
            if k % 4 == 0:
                px(img, x + k, y - 1, '#c8501b')
    # marcas de queimado
    for _ in range(20):
        x = rnd.randrange(W)
        y = rnd.randrange(4, H - 4)
        ellipse(img, x, y, rnd.randrange(3, 7), 1.2, '#191a1d')
    save(img, 'welder_floor.png')


if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    abyss()
    ring()
    library()
    furnace()
    winter()
    storm()
    forge()
