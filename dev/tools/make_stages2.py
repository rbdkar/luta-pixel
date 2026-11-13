"""Cenários de luta novos (pixel art), no mesmo formato da Cidade e do Dojo.

Saídas em /home/claude/game/assets:
  backgrounds/bamboo_far.png  noite azulada, lua cheia, bambuzal ao longe e névoa
  backgrounds/bamboo_mid.png  bambus perto, lanternas de pedra acesas e um portal de madeira
  backgrounds/desert_far.png  pôr do sol, dunas e ruínas no horizonte
  backgrounds/desert_mid.png  colunas quebradas, muro de arenito e um obelisco
  backgrounds/observ_far.png  céu estrelado com a Via Láctea, lua e picos nevados
  backgrounds/observ_mid.png  cúpula do observatório com o telescópio, antena e grade
  tiles/stone_a/b, stone_fill_a/b   caminho de pedra (Bambuzal)
  tiles/sand_a/b, sand_fill_a/b     areia e arenito (Deserto)
  tiles/deck_a/b, deck_fill_a/b     piso de metal e concreto (Observatório)
"""
import math
import random

import numpy as np
from PIL import Image

from make_stages import canvas, rect, px, vgradient, disc, save, hexc, BAYER


def line(img, x0, y0, x1, y1, color):
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
    for i in range(n + 1):
        t = i / n
        px(img, int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t)), color)


def poly(img, pts, color):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(img.shape[0], int(max(ys)) + 1)):
        xs = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            if (y0 <= y + 0.5 < y1) or (y1 <= y + 0.5 < y0):
                xs.append(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            rect(img, int(round(a)), y, int(round(b)) - int(round(a)), 1, color)


def blend(img, x, y, color, a):
    H, W = img.shape[:2]
    if 0 <= x < W and 0 <= y < H:
        c = np.array(hexc(color)[:3], float)
        img[y, x, :3] = (img[y, x, :3] * (1 - a) + c * a).astype(np.uint8)
        if img[y, x, 3] == 0:
            img[y, x, 3] = int(255 * a)


def dither_band(img, y0, y1, color, density, seed):
    rnd = random.Random(seed)
    for y in range(y0, y1):
        for x in range(img.shape[1]):
            k = 1 - abs((y - (y0 + y1) / 2) / ((y1 - y0) / 2))
            if BAYER[y % 4, x % 4] < k * density and rnd.random() < 0.9:
                blend(img, x, y, color, 0.45)


# ============================================================ BAMBUZAL AO LUAR
def bamboo_stalk(img, x, top, bottom, w, body, light, dark, node):
    rect(img, x, top, w, bottom - top, body)
    rect(img, x, top, 1, bottom - top, light)
    rect(img, x + w - 1, top, 1, bottom - top, dark)
    for y in range(bottom - 6, top, -14):
        rect(img, x - 1, y, w + 2, 1, node)
        rect(img, x, y + 1, w, 1, dark)


def bamboo_far():
    rnd = random.Random(11)
    W, H = 600, 200
    img = canvas(W, H)
    vgradient(img, 0, H, ['#050a14', '#0a1626', '#10223a', '#183248', '#24445a', '#2e5462'])
    for _ in range(80):
        x, y = rnd.randrange(W), rnd.randrange(0, 90)
        px(img, x, y, rnd.choice(['#ffffff', '#cfe6ff', '#9fc2e8']))
    # lua cheia com halo
    mx, my = 330, 40
    for y in range(my - 30, my + 31):
        for x in range(mx - 30, mx + 31):
            d = math.hypot(x - mx, y - my)
            if 17 < d <= 29 and BAYER[y % 4, x % 4] < (29 - d) / 18:
                px(img, x, y, '#3a5a78')
    disc(img, mx, my, 16.5, '#f4f0dc')
    for (cx, cy, r) in ((mx + 5, my - 3, 3.4), (mx - 6, my + 5, 2.6), (mx + 3, my + 7, 1.8)):
        disc(img, cx, cy, r, '#dcd6bc')
    # silhueta de bambus ao longe (duas fileiras) e faixas de névoa
    for row, (col, light, n, y0) in enumerate((('#122a32', '#1a3a42', 70, 96), ('#0c1e26', '#14303a', 50, 116))):
        for _ in range(n):
            x = rnd.randrange(-10, W + 10)
            bamboo_stalk(img, x, rnd.randrange(y0 - 30, y0 + 20), H, 3 if row == 0 else 4, col, light, col, light)
            # folhas
            for _ in range(3):
                ly = rnd.randrange(y0, y0 + 60)
                for k in range(6):
                    px(img, x + 3 + k, ly - k // 2, light)
    dither_band(img, 120, 160, '#9fc2c8', 0.55, 12)
    dither_band(img, 165, 196, '#b8d8d8', 0.45, 13)
    save(img, 'backgrounds/bamboo_far.png')


def bamboo_mid():
    rnd = random.Random(21)
    W, H = 720, 200
    img = canvas(W, H)
    # bambus perto em touceiras
    for cluster in range(0, W, 90):
        for k in range(rnd.randrange(3, 6)):
            x = cluster + rnd.randrange(0, 40)
            w = rnd.choice((5, 6, 6, 7))
            top = rnd.randrange(-20, 40)
            bamboo_stalk(img, x, top, H, w, '#2f6a4a', '#5aa070', '#1c4632', '#a8d890')
            for _ in range(4):
                ly = rnd.randrange(max(0, top), 140)
                d = rnd.choice((-1, 1))
                for j in range(10):
                    px(img, x + w // 2 + d * j, ly + j // 3, '#3a8a52' if j < 7 else '#5aa070')
                    px(img, x + w // 2 + d * j, ly + j // 3 + 1, '#1c4632')
    # portal de madeira (torii pequeno) no meio
    gx = 330
    rect(img, gx, 80, 7, 120, '#7a1e1e')
    rect(img, gx + 62, 80, 7, 120, '#7a1e1e')
    rect(img, gx - 10, 70, 89, 7, '#8e2424')
    rect(img, gx - 14, 64, 97, 6, '#2a1210')
    rect(img, gx, 92, 69, 5, '#7a1e1e')
    rect(img, gx, 80, 1, 120, '#b0403a')
    # lanternas de pedra acesas
    for x in (160, 520):
        rect(img, x - 3, H - 40, 7, 40, '#4a4e58')
        rect(img, x - 9, H - 54, 19, 14, '#5a5e68')
        rect(img, x - 5, H - 50, 11, 7, '#ffc86a')
        rect(img, x - 3, H - 49, 7, 4, '#fff1b8')
        poly(img, [(x - 13, H - 54), (x + 14, H - 54), (x + 7, H - 62), (x - 6, H - 62)], '#3a3e48')
        for r in range(14, 4, -3):
            for y in range(H - 47 - r, H - 47 + r):
                for xx in range(x - r, x + r):
                    if (xx - x) ** 2 + (y - (H - 47)) ** 2 <= r * r and BAYER[y % 4, xx % 4] < 0.12:
                        blend(img, xx, y, '#ffc86a', 0.35)
    save(img, 'backgrounds/bamboo_mid.png')


def stone_tiles():
    for name, seed in (('stone_a', 1), ('stone_b', 2)):
        rnd = random.Random(seed)
        t = canvas(16, 16, '#2a2e2a')
        # pedras arredondadas do caminho, musgo nas juntas
        for (x, y, w, h) in ((0, 1, 7, 6), (7, 0, 9, 7), (1, 8, 9, 7), (10, 8, 6, 7)):
            c = rnd.choice(['#6a6e72', '#727678', '#62666c'])
            rect(t, x + 1, y + 1, w - 1, h - 1, c)
            rect(t, x + 1, y + 1, w - 1, 1, '#8e9296')
            rect(t, x + 1, y + h - 1, w - 1, 1, '#4a4e52')
        for _ in range(4):
            px(t, rnd.randrange(16), rnd.randrange(16), '#3e6a3a')
        rect(t, 0, 0, 16, 1, '#a8acae')
        save(t, 'tiles/' + name + '.png')
    for name, seed in (('stone_fill_a', 3), ('stone_fill_b', 4)):
        rnd = random.Random(seed)
        t = canvas(16, 16, '#1e1a16')
        for _ in range(26):
            px(t, rnd.randrange(16), rnd.randrange(16), rnd.choice(['#2a241e', '#16120e', '#34302a']))
        for _ in range(2):
            x, y = rnd.randrange(2, 14), rnd.randrange(2, 14)
            rect(t, x, y, 3, 2, '#3a3a38')
        save(t, 'tiles/' + name + '.png')


# ============================================================ RUÍNAS DO DESERTO
def desert_far():
    rnd = random.Random(31)
    W, H = 600, 200
    img = canvas(W, H)
    vgradient(img, 0, H, ['#3a2058', '#6a3068', '#b24a62', '#e2725a', '#f4a058', '#ffd27a'])
    # sol grande perto do horizonte
    sx, sy = 420, 130
    disc(img, sx, sy, 30, '#ffb85a')
    disc(img, sx, sy, 27, '#ffd88a')
    disc(img, sx, sy, 22, '#fff0c0')
    for k in range(0, 30, 4):
        rect(img, sx - 34, sy + 8 + k // 2, 68, 1, '#f4a058')
    # pássaros
    for _ in range(6):
        x, y = rnd.randrange(80, 520), rnd.randrange(30, 90)
        px(img, x - 1, y, '#3a2040')
        px(img, x + 1, y, '#3a2040')
        px(img, x, y + 1, '#3a2040')
    # dunas em camadas e ruínas no horizonte
    def dunes(base, amp, col, top, seed):
        r = random.Random(seed)
        ph = r.random() * 6
        for x in range(W):
            y = int(base - amp * (0.5 + 0.5 * math.sin(x * 0.012 + ph) * math.cos(x * 0.004 + ph * 2)))
            rect(img, x, y, 1, H - y, col)
            px(img, x, y, top)
    dunes(168, 26, '#c26a48', '#e08a5a', 32)
    for (x, w, h) in ((90, 8, 50), (104, 8, 34), (200, 30, 16), (510, 10, 42)):
        rect(img, x, 168 - h, w, h, '#9a4e3e')
        rect(img, x, 168 - h, 2, h, '#b8644c')
    poly(img, [(250, 168), (300, 168), (275, 132)], '#a8583e')
    poly(img, [(275, 132), (300, 168), (280, 168)], '#8e4632')
    dunes(186, 18, '#d8844e', '#f0a466', 33)
    dunes(200, 10, '#e89c5c', '#ffbe78', 34)
    save(img, 'backgrounds/desert_far.png')


def desert_mid():
    rnd = random.Random(41)
    W, H = 720, 170
    img = canvas(W, H)
    stone, lite, dark = '#d6a66a', '#f2cc90', '#9a6a40'
    # muro de arenito com relevos
    for (x0, x1, top) in ((210, 330, 56), (392, 500, 44)):
        rect(img, x0, H - top, x1 - x0, top, stone)
        rect(img, x0, H - top, x1 - x0, 2, lite)
        for y in range(H - top + 8, H, 10):
            off = 0 if (y // 10) % 2 else 10
            for x in range(x0 + off, x1, 20):
                rect(img, x, y, 1, 10, dark)
            rect(img, x0, y, x1 - x0, 1, dark)
        # ponta quebrada em degraus
        for k in range(4):
            rect(img, x1 - 4 - k * 6, H - top - (4 - k) * 3, 6 + k * 6, (4 - k) * 3, (0, 0, 0, 0))
    for k, x in enumerate((226, 262, 298, 410, 446)):
        # relevos: sol, olho, ampulheta, ondas
        cy = H - 30
        if k % 3 == 0:
            disc(img, x + 8, cy, 5, dark)
            disc(img, x + 8, cy, 3, stone)
        elif k % 3 == 1:
            rect(img, x + 2, cy - 1, 13, 3, dark)
            disc(img, x + 8, cy, 2, dark)
        else:
            poly(img, [(x + 3, cy - 6), (x + 13, cy - 6), (x + 8, cy)], dark)
            poly(img, [(x + 3, cy + 6), (x + 13, cy + 6), (x + 8, cy)], dark)
    # pedras soltas no chão
    for x in range(200, 520, 23):
        if rnd.random() < 0.5:
            rect(img, x, H - 5, 9, 5, stone)
            rect(img, x, H - 5, 9, 1, lite)
    # colunas
    for (x, h, broken) in ((60, 130, False), (130, 96, True), (560, 120, False), (640, 80, True)):
        rect(img, x - 9, H - h, 18, h, stone)
        rect(img, x - 9, H - h, 4, h, lite)
        rect(img, x + 5, H - h, 4, h, dark)
        for gx in range(x - 5, x + 5, 3):
            rect(img, gx, H - h + 6, 1, h - 12, dark)
        rect(img, x - 12, H - 8, 24, 8, stone)
        if broken:
            poly(img, [(x - 9, H - h), (x + 9, H - h), (x + 9, H - h + 6), (x + 2, H - h + 2), (x - 4, H - h + 8)], hexc('#00000000'))
            img[max(0, H - h - 2):H - h + 6, x - 10:x + 10] = 0
            poly(img, [(x - 9, H - h + 6), (x - 2, H - h + 2), (x + 4, H - h + 7), (x + 9, H - h + 3), (x + 9, H - h + 8), (x - 9, H - h + 8)], stone)
        else:
            rect(img, x - 13, H - h - 6, 26, 6, stone)
            rect(img, x - 13, H - h - 6, 26, 1, lite)
    # obelisco
    ox = 360
    poly(img, [(ox - 9, H), (ox + 9, H), (ox + 5, H - 150), (ox - 5, H - 150)], '#c8945a')
    poly(img, [(ox + 2, H), (ox + 9, H), (ox + 5, H - 150), (ox + 2, H - 150)], '#a87a48')
    poly(img, [(ox - 5, H - 150), (ox + 5, H - 150), (ox, H - 160)], '#e8b878')
    for y in range(H - 140, H - 20, 9):
        rect(img, ox - 2, y, 4, 2, dark)
    save(img, 'backgrounds/desert_mid.png')


def sand_tiles():
    for name, seed in (('sand_a', 5), ('sand_b', 6)):
        rnd = random.Random(seed)
        t = canvas(16, 16, '#e2ae66')
        for y in range(16):
            for x in range(16):
                v = math.sin(x * 0.7 + y * 1.3 + seed)
                if v > 0.9:
                    px(t, x, y, '#c8904c')
                elif rnd.random() < 0.06:
                    px(t, x, y, '#f2c888')
        rect(t, 0, 0, 16, 1, '#fff0c0')
        rect(t, 0, 1, 16, 1, '#f2c888')
        if seed == 6:
            rect(t, 9, 6, 3, 2, '#9a6a3a')
            px(t, 9, 6, '#c8904c')
        save(t, 'tiles/' + name + '.png')
    for name, seed in (('sand_fill_a', 7), ('sand_fill_b', 8)):
        rnd = random.Random(seed)
        t = canvas(16, 16, '#b8824a')
        for row in range(4):
            off = 0 if row % 2 == 0 else 4
            for col in range(-1, 3):
                bx = col * 8 + off
                rect(t, bx, row * 4, 7, 3, rnd.choice(['#c8945a', '#bf8a50', '#d09c62']))
                rect(t, bx, row * 4, 7, 1, '#dcae74')
        save(t, 'tiles/' + name + '.png')


# ============================================================ OBSERVATÓRIO
def observ_far():
    rnd = random.Random(51)
    W, H = 600, 200
    img = canvas(W, H)
    vgradient(img, 0, H, ['#02030c', '#060a1e', '#0c1430', '#162044', '#203058', '#2c3e68'])
    # Via Láctea: faixa diagonal pontilhada
    for _ in range(2600):
        t = rnd.random()
        x = int(t * W)
        y = int(30 + t * 70 + rnd.gauss(0, 12))
        if 0 <= y < H:
            blend(img, x, y, rnd.choice(['#b9c2ff', '#ffd6f4', '#ffffff', '#7a6ab8']), 0.35)
    for _ in range(260):
        x, y = rnd.randrange(W), rnd.randrange(0, 150)
        px(img, x, y, rnd.choice(['#ffffff', '#ffffff', '#cfe0ff', '#ffe9c4', '#ffb3ee']))
    # lua crescente
    disc(img, 470, 40, 12, '#f4f0dc')
    disc(img, 475, 37, 11, '#0a1024')
    # picos nevados
    def peaks(base, amp, col, snow, seed):
        r = random.Random(seed)
        x = -20
        while x < W + 20:
            w = r.randrange(50, 110)
            h = r.randrange(amp // 2, amp)
            poly(img, [(x, base), (x + w, base), (x + w * 0.5, base - h)], col)
            poly(img, [(x + w * 0.5, base - h), (x + w * 0.62, base - h + h * 0.28), (x + w * 0.5, base - h + h * 0.2), (x + w * 0.38, base - h + h * 0.3)], snow)
            x += int(w * 0.65)
    peaks(200, 90, '#26304e', '#c8d4f0', 52)
    peaks(200, 56, '#1a2240', '#a8b8e0', 53)
    save(img, 'backgrounds/observ_far.png')


def observ_mid():
    rnd = random.Random(61)
    W, H = 720, 180
    img = canvas(W, H)
    wall, lite, dark = '#c8ccd8', '#eef0f6', '#8a90a4'
    # prédio e cúpula do observatório
    bx, bw = 250, 150
    rect(img, bx, H - 70, bw, 70, wall)
    rect(img, bx, H - 70, bw, 2, lite)
    rect(img, bx + bw - 4, H - 70, 4, 70, dark)
    for x in range(bx + 14, bx + bw - 10, 26):
        rect(img, x, H - 52, 8, 12, '#2a3048')
        rect(img, x, H - 52, 8, 1, '#ffd88a')
        rect(img, x + 1, H - 50, 6, 9, '#ffcf6a' if rnd.random() < 0.6 else '#3a4060')
    cx, cy, R = bx + bw // 2, H - 70, 58
    for y in range(cy - R, cy + 1):
        for x in range(cx - R, cx + R + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= R * R:
                c = lite if x < cx - R * 0.45 else wall if x < cx + R * 0.35 else dark
                px(img, x, y, c)
    for k in range(-R, R, 12):
        for y in range(cy - int(math.sqrt(max(0, R * R - k * k))), cy):
            px(img, cx + k, y, dark)
    # fenda aberta e o telescópio saindo dela
    rect(img, cx - 7, cy - R, 14, R - 4, '#0a1024')
    for i in range(70):
        x = cx - 4 + i * 0.8
        y = cy - 40 - i * 0.7
        rect(img, int(x), int(y), 7, 7, '#4a5068')
        rect(img, int(x), int(y), 7, 1, '#8a90a4')
    rect(img, cx + 50, cy - 94, 8, 8, '#2a3048')
    # antena parabólica e grade
    ax = 560
    rect(img, ax - 2, H - 60, 4, 60, '#6a7088')
    for i in range(-22, 23):
        y = H - 84 + int((i / 22) ** 2 * 14)
        rect(img, ax + i, y, 1, 3, wall)
    line(img, ax, H - 74, ax, H - 92, dark)
    for x in range(0, W, 12):
        rect(img, x, H - 18, 2, 18, '#5a6078')
    rect(img, 0, H - 18, W, 2, '#8a90a4')
    rect(img, 0, H - 10, W, 1, '#5a6078')
    # pinheiros nevados nas pontas
    for x in (40, 90, 660, 700):
        for k in range(5):
            w = 6 + k * 4
            poly(img, [(x - w, H - 30 - k * 14 + 22), (x + w, H - 30 - k * 14 + 22), (x, H - 30 - k * 14)], '#1e3a3a')
            rect(img, x - w + 3, H - 30 - k * 14 + 20, w, 1, '#d8e4f0')
        rect(img, x - 2, H - 12, 4, 12, '#3a2a1a')
    save(img, 'backgrounds/observ_mid.png')


def deck_tiles():
    for name, seed in (('deck_a', 9), ('deck_b', 10)):
        rnd = random.Random(seed)
        t = canvas(16, 16, '#4a5068')
        for y in range(2, 16, 3):
            rect(t, 0, y, 16, 1, '#3a4058')
        for x in range(0, 16, 4):
            rect(t, x, 2, 1, 14, '#5a6078')
        rect(t, 0, 0, 16, 1, '#c8d0e8')
        rect(t, 0, 1, 16, 1, '#8a90a8')
        px(t, 2, 4, '#9aa0b8')
        px(t, 13, 4, '#9aa0b8')
        if seed == 10:
            rect(t, 6, 8, 4, 1, '#ffd88a')
        save(t, 'tiles/' + name + '.png')
    for name, seed in (('deck_fill_a', 11), ('deck_fill_b', 12)):
        rnd = random.Random(seed)
        t = canvas(16, 16, '#5a5e6a')
        for _ in range(30):
            px(t, rnd.randrange(16), rnd.randrange(16), rnd.choice(['#4e525e', '#666a76', '#52565f']))
        rect(t, 0, 7, 16, 1, '#44484f')
        save(t, 'tiles/' + name + '.png')


if __name__ == '__main__':
    bamboo_far()
    bamboo_mid()
    stone_tiles()
    desert_far()
    desert_mid()
    sand_tiles()
    observ_far()
    observ_mid()
    deck_tiles()
    print('ok')
