import os
"""Gera a arte dos mapas novos (Telhado da Cidade e Dojo) em pixel art.

Saídas (em /home/claude/game/assets):
  backgrounds/city_far.png  céu noturno, lua e prédios distantes (paralaxe lenta)
  backgrounds/city_mid.png  prédios próximos com janelas e letreiro neon (paralaxe média)
  backgrounds/dojo_far.png  parede do dojo: painéis de papel, viga, pergaminho
  backgrounds/dojo_mid.png  pilares de madeira e lanternas (paralaxe média)
  tiles/roof_a/b.png, roof_fill_a/b.png, ac.png
  tiles/wood_a/b.png, wood_fill_a/b.png, cushion.png
"""
import random
import numpy as np
from PIL import Image

OUT = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/'
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def hexc(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def canvas(w, h, color=None):
    img = np.zeros((h, w, 4), np.uint8)
    if color:
        img[:, :] = hexc(color)
    return img


def rect(img, x, y, w, h, color):
    H, W = img.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0:
        img[y0:y1, x0:x1] = hexc(color) if isinstance(color, str) else color


def px(img, x, y, color):
    H, W = img.shape[:2]
    if 0 <= x < W and 0 <= y < H:
        img[y, x] = hexc(color) if isinstance(color, str) else color


def vgradient(img, y0, y1, stops, x0=0, x1=None):
    """Gradiente vertical em faixas de cores com pontilhado (Bayer 4x4)."""
    x1 = img.shape[1] if x1 is None else x1
    cols = [hexc(c) for c in stops]
    n = len(cols) - 1
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0 - 1)) * n
        i = min(n - 1, int(t))
        f = t - i
        for x in range(x0, x1):
            img[y, x] = cols[i + 1] if f > BAYER[y % 4, x % 4] else cols[i]


def disc(img, cx, cy, r, color):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                px(img, x, y, color)


def save(img, name):
    Image.fromarray(img).save(OUT + name)
    print('ok', name, img.shape[1], 'x', img.shape[0])


# Fonte 5x7 para o letreiro neon
FONT = {
    'L': ['10000', '10000', '10000', '10000', '10000', '10000', '11111'],
    'U': ['10001', '10001', '10001', '10001', '10001', '10001', '01110'],
    'T': ['11111', '00100', '00100', '00100', '00100', '00100', '00100'],
    'A': ['01110', '10001', '10001', '11111', '10001', '10001', '10001'],
    'P': ['11110', '10001', '10001', '11110', '10000', '10000', '10000'],
    'I': ['11111', '00100', '00100', '00100', '00100', '00100', '11111'],
    'X': ['10001', '10001', '01010', '00100', '01010', '10001', '10001'],
    'E': ['11111', '10000', '10000', '11110', '10000', '10000', '11111'],
    'H': ['10001', '10001', '10001', '11111', '10001', '10001', '10001'],
    '2': ['01110', '10001', '00001', '00010', '00100', '01000', '11111'],
    '4': ['00010', '00110', '01010', '10010', '11111', '00010', '00010'],
    ' ': ['00000'] * 7,
}


def text(img, x, y, s, color, glow=None):
    cx = x
    for ch in s:
        g = FONT[ch]
        for gy, row in enumerate(g):
            for gx, bit in enumerate(row):
                if bit == '1':
                    if glow:
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            if img[y + gy + dy, cx + gx + dx, 3] == 0 or tuple(img[y + gy + dy, cx + gx + dx]) != hexc(color):
                                px(img, cx + gx + dx, y + gy + dy, glow)
        cx += 6
    cx = x
    for ch in s:
        g = FONT[ch]
        for gy, row in enumerate(g):
            for gx, bit in enumerate(row):
                if bit == '1':
                    px(img, cx + gx, y + gy, color)
        cx += 6


# ============================================================ CIDADE
def city_far():
    random.seed(7)
    W, H = 600, 200
    img = canvas(W, H)
    vgradient(img, 0, H, ['#070a1c', '#0d1230', '#1a1c48', '#2c2766', '#4b3477', '#7a4580', '#9a5a86'])
    # estrelas
    for _ in range(90):
        x, y = random.randrange(W), random.randrange(0, 105)
        c = random.choice(['#ffffff', '#c9d2ff', '#9fb0ff', '#fff3c4'])
        px(img, x, y, c)
        if random.random() < 0.08:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                px(img, x + dx, y + dy, '#6d78c8')
    # lua com halo pontilhado
    mx, my = 470, 40
    for y in range(my - 26, my + 27):
        for x in range(mx - 26, mx + 27):
            d = ((x - mx) ** 2 + (y - my) ** 2) ** 0.5
            if 15 < d <= 25 and BAYER[y % 4, x % 4] < (25 - d) / 22:
                px(img, x, y, '#3a3f86')
    disc(img, mx, my, 14.5, '#efe8cc')
    for (cx, cy, r) in ((mx + 4, my - 4, 3.2), (mx - 5, my + 5, 2.4), (mx + 6, my + 6, 1.8), (mx - 3, my - 7, 1.5)):
        disc(img, cx, cy, r, '#d6cdaa')
    for y in range(my - 15, my + 16):  # sombra lateral
        for x in range(mx + 6, mx + 16):
            if (x - mx) ** 2 + (y - my) ** 2 <= 14.5 ** 2 and (x - (mx - 6)) ** 2 + (y - my) ** 2 > 18 ** 2:
                px(img, x, y, '#cfc4a0')
    # torre de TV ao longe
    tx = 140
    rect(img, tx, 70, 2, 130, '#2a2456')
    rect(img, tx - 4, 92, 10, 6, '#2a2456')
    rect(img, tx - 2, 88, 6, 4, '#2a2456')
    px(img, tx, 68, '#ff5d5d')
    px(img, tx + 1, 68, '#ff5d5d')
    # prédios distantes (duas fileiras)
    for row, (base_y, cmin, cmax, color, win) in enumerate((
            (200, 40, 85, '#2a2352', 0.05), (200, 25, 60, '#201b44', 0.09))):
        x = -10 if row == 0 else -25
        while x < W + 10:
            bw = random.randint(16, 44)
            bh = random.randint(cmin, cmax)
            top = base_y - bh
            rect(img, x, top, bw, bh, color)
            # detalhes de topo
            r = random.random()
            if r < 0.25:
                rect(img, x + bw // 2 - 1, top - 8, 2, 8, color)
                px(img, x + bw // 2, top - 9, '#ff5d5d')
            elif r < 0.45:
                rect(img, x + 3, top - 3, bw - 6, 3, color)
            # janelas
            for wy in range(top + 3, base_y - 2, 4):
                for wx in range(x + 2, x + bw - 2, 3):
                    if random.random() < win:
                        px(img, wx, wy, random.choice(['#f5c86b', '#ffe9a8', '#f0a65a', '#8fd3ff']))
            x += bw + random.randint(0, 3)
    save(img, 'backgrounds/city_far.png')


def city_mid():
    random.seed(21)
    W, H = 720, 150
    img = canvas(W, H)
    x = -6
    sign_done = False
    while x < W:
        bw = random.randint(46, 92)
        bh = random.randint(70, 140)
        top = H - bh
        body = random.choice(['#151431', '#18173a', '#121128'])
        edge = '#262457'
        rect(img, x, top, bw, bh, body)
        rect(img, x, top, bw, 2, edge)            # borda do telhado
        rect(img, x, top, 1, bh, '#1f1e47')        # luz da lua na quina
        # janelas 2x3 em grade
        for wy in range(top + 6, H - 4, 7):
            for wx in range(x + 4, x + bw - 4, 6):
                r = random.random()
                if r < 0.3:
                    c = random.choice(['#ffd36e', '#ffe7a0', '#f2a95c'])
                    rect(img, wx, wy, 3, 4, c)
                    px(img, wx, wy + 3, '#c98d3e')
                else:
                    rect(img, wx, wy, 3, 4, '#24234d')
        # caixa d'água em alguns
        if random.random() < 0.35 and bw > 50:
            tx = x + random.randint(8, bw - 26)
            rect(img, tx + 2, top - 6, 2, 6, '#262457')
            rect(img, tx + 14, top - 6, 2, 6, '#262457')
            rect(img, tx, top - 20, 18, 14, '#2c2a5e')
            rect(img, tx, top - 20, 18, 2, '#3a3878')
            rect(img, tx + 2, top - 23, 14, 3, '#2c2a5e')
        # letreiro neon no primeiro prédio largo
        if not sign_done and bw > 70 and x > 220:
            sx, sy = x + 6, top + 10
            rect(img, sx - 3, sy - 3, 30, 13, '#0b0a1c')
            text(img, sx, sy, 'LUTA', '#ff5fb0', glow='#7a2a62')
            rect(img, sx - 3, sy + 12, 30, 1, '#0b0a1c')
            text(img, sx + 3, sy + 17, '24H', '#5fe8ff', glow='#1f5a7a')
            sign_done = True
        x += bw + random.randint(2, 10)
    save(img, 'backgrounds/city_mid.png')


def roof_tiles():
    random.seed(3)
    palette_body = ['#4b4f66', '#474b61', '#53576f', '#43465b']
    for name, seed in (('roof_a', 1), ('roof_b', 2)):
        random.seed(seed)
        t = canvas(16, 16, '#4b4f66')
        for y in range(4, 16):
            for x in range(16):
                t[y, x] = hexc(random.choice(palette_body))
        rect(t, 0, 0, 16, 1, '#a3a8c2')   # borda do parapeito
        rect(t, 0, 1, 16, 2, '#7d829e')
        rect(t, 0, 3, 16, 1, '#2e3042')   # sombra
        for _ in range(3):
            px(t, random.randrange(16), random.randrange(5, 16), '#5e637d')
        if seed == 2:
            # rachadura
            cx, cy = 5, 7
            for i in range(6):
                px(t, cx + i, cy + (i // 2), '#33364a')
        save(t, 'tiles/' + name + '.png')
    for name, seed in (('roof_fill_a', 4), ('roof_fill_b', 5)):
        random.seed(seed)
        t = canvas(16, 16, '#2b2130')
        # tijolos 8x4 com rejunte
        for row in range(4):
            off = 0 if row % 2 == 0 else 4
            for col in range(-1, 3):
                bx = col * 8 + off
                c = random.choice(['#5a3438', '#523035', '#61393c', '#4a2b31'])
                rect(t, bx, row * 4, 7, 3, c)
                rect(t, bx, row * 4, 7, 1, '#6e4246')
        save(t, 'tiles/' + name + '.png')
    # ar-condicionado (decoração)
    t = canvas(16, 16)
    rect(t, 1, 4, 14, 12, '#1c1d2b')
    rect(t, 2, 5, 12, 10, '#6a6f87')
    rect(t, 2, 5, 12, 1, '#8b90a8')
    for gy in range(7, 14, 2):
        rect(t, 3, gy, 6, 1, '#4b4f66')
    disc(t, 11.5, 10, 2.6, '#3a3d52')
    px(t, 11, 10, '#8b90a8')
    px(t, 12, 9, '#8b90a8')
    rect(t, 3, 15, 2, 1, '#1c1d2b')
    rect(t, 11, 15, 2, 1, '#1c1d2b')
    save(t, 'tiles/ac.png')


# ============================================================ DOJO
def dojo_far():
    random.seed(11)
    W, H = 600, 200
    img = canvas(W, H)
    # teto escuro com caibros
    vgradient(img, 0, 30, ['#1a0f08', '#2a1a10'])
    for x in range(0, W, 30):
        rect(img, x, 0, 6, 30, '#3a2416')
        rect(img, x, 0, 1, 30, '#4e3220')
    # painel de madeira alto
    rect(img, 0, 30, W, 30, '#5e3b22')
    for x in range(0, W, 8):
        rect(img, x, 30, 1, 30, '#4a2d19')
        rect(img, x + 1, 30, 1, 30, '#6b4529')
    # viga
    rect(img, 0, 58, W, 10, '#4a2c19')
    rect(img, 0, 58, W, 2, '#7a5032')
    rect(img, 0, 67, W, 1, '#2a1a10')
    # parede de painéis de papel (shoji), iluminada no centro
    rect(img, 0, 68, W, 122, '#3e2615')
    pw = 44
    for i, x in enumerate(range(-10, W + pw, pw)):
        cx = x + pw / 2
        light = max(0.0, 1 - abs(cx - W / 2) / (W * 0.62))
        inner_x, inner_y, inner_w, inner_h = x + 4, 72, pw - 8, 112
        for y in range(inner_y, inner_y + inner_h):
            for xx in range(inner_x, inner_x + inner_w):
                if not (0 <= xx < W):
                    continue
                v = light * 0.85 + (1 - (y - inner_y) / inner_h) * 0.15
                c = '#f4ead0' if v > 0.62 + BAYER[y % 4, xx % 4] * 0.12 else '#e2d2ad' if v > 0.3 + BAYER[y % 4, xx % 4] * 0.12 else '#c9b38a'
                img[y, xx] = hexc(c)
        # treliça
        for gy in range(inner_y + 14, inner_y + inner_h, 14):
            rect(img, inner_x, gy, inner_w, 1, '#a8895e')
        for gx in range(inner_x + 9, inner_x + inner_w, 9):
            rect(img, gx, inner_y, 1, inner_h, '#a8895e')
        rect(img, x, 68, 4, 122, '#4a2c19')
        rect(img, x + 1, 68, 1, 122, '#6b4529')
    # rodapé
    rect(img, 0, 184, W, 16, '#2e1c10')
    rect(img, 0, 184, W, 2, '#5e3b22')
    # pergaminho com círculo de tinta (ensō) e carimbo vermelho
    sx, sy, sw, sh = 282, 76, 36, 96
    rect(img, sx - 3, sy - 4, sw + 6, 4, '#2a1a10')
    rect(img, sx - 3, sy + sh, sw + 6, 4, '#2a1a10')
    rect(img, sx, sy, sw, sh, '#f6efda')
    rect(img, sx, sy, 2, sh, '#d9cba4')
    rect(img, sx + sw - 2, sy, 2, sh, '#d9cba4')
    rect(img, sx + sw // 2, sy - 12, 1, 8, '#2a1a10')
    cx, cy, r = sx + sw / 2, sy + 38, 11
    import math
    for k in range(260):
        a = math.radians(-60 + k * 1.25)
        thick = 3.2 if k < 180 else max(0.8, 3.2 - (k - 180) / 30)
        x0 = cx + math.cos(a) * r
        y0 = cy + math.sin(a) * r
        disc(img, x0, y0, thick / 2, '#1b1410')
    rect(img, sx + sw - 9, sy + sh - 14, 4, 4, '#c0392b')
    px(img, sx + sw - 8, sy + sh - 13, '#e05a48')
    save(img, 'backgrounds/dojo_far.png')


def dojo_mid():
    random.seed(13)
    W, H = 720, 200
    img = canvas(W, H)
    for x in range(98, W - 20, 170):
        # pilar
        rect(img, x, 0, 14, H, '#6e4224')
        rect(img, x, 0, 3, H, '#94603a')
        rect(img, x + 11, 0, 3, H, '#4a2b16')
        for y in range(0, H, 9):
            px(img, x + 6 + (y // 9) % 3, y + 3, '#5c361d')
        rect(img, x - 3, H - 10, 20, 10, '#3a2214')   # base
        rect(img, x - 3, H - 10, 20, 2, '#5c3a22')
        # lanterna entre pilares
        lx = x + 85
        rect(img, lx + 6, 0, 1, 34, '#2a1a10')
        for y in range(34, 62):
            for xx in range(lx - 2, lx + 16):
                d = (((xx - (lx + 6.5)) / 9) ** 2 + ((y - 48) / 14) ** 2)
                if d <= 1:
                    c = '#d4473a' if d < 0.55 else '#a8322a'
                    px(img, xx, y, c)
        for ry in range(38, 60, 4):
            rect(img, lx, ry, 14, 1, '#8e2a20')
        rect(img, lx + 1, 32, 12, 3, '#2a1a10')
        rect(img, lx + 1, 61, 12, 3, '#2a1a10')
        rect(img, lx + 4, 44, 6, 8, '#f7b25c')   # brilho interno
        rect(img, lx + 5, 45, 4, 6, '#ffd98a')
    save(img, 'backgrounds/dojo_mid.png')


def wood_tiles():
    for name, seed in (('wood_a', 31), ('wood_b', 32)):
        random.seed(seed)
        t = canvas(16, 16, '#a86d3a')
        rect(t, 0, 0, 16, 1, '#f0c084')
        rect(t, 0, 1, 16, 2, '#d39a5c')
        rect(t, 0, 3, 16, 1, '#6b4122')
        for x in range(0, 16, 4):
            c = random.choice(['#a86d3a', '#9a6234', '#b17642'])
            rect(t, x, 4, 4, 12, c)
            rect(t, x + 3, 4, 1, 12, '#6b4122')
            for _ in range(2):
                gy = random.randrange(5, 15)
                px(t, x + random.randrange(0, 3), gy, '#8a5530')
        if seed == 32:
            rect(t, 6, 1, 3, 1, '#f6cf98')   # reflexo
        save(t, 'tiles/' + name + '.png')
    for name, seed in (('wood_fill_a', 33), ('wood_fill_b', 34)):
        random.seed(seed)
        t = canvas(16, 16, '#3e2615')
        for row in range(0, 16, 8):
            rect(t, 0, row, 16, 7, random.choice(['#4e3220', '#462c1b', '#55372a']))
            rect(t, 0, row, 16, 1, '#6b4529')
            for _ in range(3):
                px(t, random.randrange(16), row + random.randrange(2, 7), '#3a2416')
        save(t, 'tiles/' + name + '.png')
    # almofada (decoração)
    t = canvas(16, 16)
    rect(t, 1, 11, 14, 5, '#1b0f0b')
    rect(t, 2, 11, 12, 4, '#8e2a20')
    rect(t, 2, 11, 12, 1, '#c0392b')
    rect(t, 7, 12, 2, 2, '#e8c15a')
    save(t, 'tiles/cushion.png')


if __name__ == '__main__':
    city_far()
    city_mid()
    roof_tiles()
    dojo_far()
    dojo_mid()
    wood_tiles()
