"""Cenários das Expansões de Domínio da Marionete e do Pavio (mesmo formato de make_domains.py).

  marionete_*  TEATRO DAS MARIONETES: cortinas de veludo, pano de fundo pintado com lua,
               arco dourado com as máscaras do teatro, bonecos pendurados nos fios e o
               palco de madeira com a ribalta
  pavio_*      PEDREIRA EXPLOSIVA: paredões em degraus, guindaste, fumaça de detonação ao
               longe, andaimes, carrinho de mina, caixas de TNT e trilhos no chão
"""
import math
import random

from make_domains import (FAR, MID, FLOOR, canvas, rect, px, blend, vgradient, disc, ellipse, line, poly,
                          outline, save, stars)

FONT = {  # letras de 5 de altura
    'T': ['###', '.#.', '.#.', '.#.', '.#.'],
    'N': ['#..#', '##.#', '#.##', '#..#', '#..#'],
    '!': ['#', '#', '#', '.', '#'],
}


def text(img, x, y, s, color):
    for ch in s:
        g = FONT[ch]
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == '#':
                    px(img, x + c, y + r, color)
        x += len(g[0]) + 1


# =================================================================== TEATRO (Marionete)
def curtain(img, x0, x1, top, bottom, rnd, flip=False, tie=None):
    """Cortina de veludo com dobras verticais; tie: altura da amarração dourada."""
    cols = ['#5a0c1a', '#8e1a30', '#c42640', '#e8405a', '#c42640', '#8e1a30']
    w = x1 - x0
    for x in range(x0, x1):
        fold = (math.sin((x - x0) * 0.42 + (1.2 if flip else 0)) + 1) / 2
        # a cortina se afunila na amarração e abre de novo embaixo
        for y in range(top, bottom):
            if tie is not None:
                factor = 1 - max(0, 1 - abs(y - tie) / 46) * 0.5
                if (not flip and x > x0 + w * factor) or (flip and x < x1 - w * factor):
                    continue
            i = int(fold * 5.99)
            c = cols[i]
            if (x + y) % 2 == 0 and fold > 0.82:
                c = '#ff6a80'
            px(img, x, y, c)
    if tie is not None:
        cx = x0 + w * 0.5 if not flip else x1 - w * 0.5
        for k in range(-int(w * 0.6), int(w * 0.6)):
            px(img, cx + k * 0.9, tie + abs(k) * 0.08, '#ffd166')
            px(img, cx + k * 0.9, tie + 1 + abs(k) * 0.08, '#b8862f')
        # pompom da corda
        disc(img, cx, tie + 6, 2.2, '#ffd166')
        for k in range(4):
            px(img, cx - 1 + k * 0.7, tie + 9 + k % 2, '#f2c14e')


def mask_face(img, cx, cy, happy, base, dark):
    """Máscara de teatro (comédia ou tragédia), 11×12."""
    ellipse(img, cx, cy, 5, 6, base)
    for dx in (-2, 2):
        rect(img, cx + dx - 1, cy - 2, 2, 2, dark)
    if happy:
        for k in range(-3, 4):
            px(img, cx + k, cy + 2 + (2 - abs(k) * 0.5), dark)
    else:
        for k in range(-3, 4):
            px(img, cx + k, cy + 4 - (2 - abs(k) * 0.5), dark)
        px(img, cx - 2, cy + 1, '#7fd8ff')


def theater_domain():
    rnd = random.Random(61)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#12030a', '#22050e', '#360814', '#4a0c1a', '#3a0814'])
    # pano de fundo pintado: céu noturno com lua e nuvens de papelão
    bx0, bx1, by0, by1 = 66, 318, 34, 150
    vgradient(img, by0, by1, ['#0e1838', '#18265a', '#22357a', '#2e4590'], bx0, bx1)
    for _ in range(60):
        x, y = rnd.randrange(bx0 + 3, bx1 - 3), rnd.randrange(by0 + 3, by1 - 30)
        c = rnd.choice(['#ffd166', '#fff1b8', '#f2c14e'])
        px(img, x, y, c)
        if rnd.random() < 0.18:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                px(img, x + dx, y + dy, '#b8862f')
    disc(img, 236, 70, 20, '#fff1b8')
    disc(img, 244, 64, 18, '#18265a')  # lua crescente pintada
    for (cx, cy, r) in ((226, 74, 2), (232, 84, 1.6), (222, 62, 1.4)):
        disc(img, cx, cy, r, '#f2d890')
    for (cx, cy) in ((120, 112), (160, 120), (280, 116)):
        for k in range(5):
            disc(img, cx + k * 7 - 14, cy - (4 if k % 2 else 0), 6, '#b9c6e8')
            disc(img, cx + k * 7 - 14, cy + 1 - (4 if k % 2 else 0), 5, '#8e9cc8')
    rect(img, bx0, by1 - 4, bx1 - bx0, 4, '#1a1530')
    for x in (bx0, bx1 - 2):
        rect(img, x, by0, 2, by1 - by0, '#b8862f')
    rect(img, bx0, by0, bx1 - bx0, 2, '#b8862f')
    # cortinas laterais amarradas
    curtain(img, 0, 70, 22, H, rnd, flip=False, tie=104)
    curtain(img, 314, W, 22, H, rnd, flip=True, tie=104)
    # bambinela de cima: ondas com franja dourada
    for x in range(W):
        wave = int(4 + 3 * abs(math.sin(x * 0.065)))
        for y in range(14, 26 + wave):
            c = '#c42640' if (y - 14) < 6 + wave * 0.5 else '#8e1a30'
            if (x + y) % 3 == 0 and y < 20:
                c = '#e8405a'
            px(img, x, y, c)
        for y in range(26 + wave, 29 + wave):
            if (x + y) % 2 == 0:
                px(img, x, y, '#ffd166')
    # arco dourado com as máscaras
    vgradient(img, 0, 15, ['#7a5418', '#c8962f', '#ffd166', '#c8962f'])
    for x in range(4, W, 12):
        disc(img, x, 7, 1.6, '#fff1b8')
        px(img, x, 7, '#ffffff')
    rect(img, 170, 0, 44, 22, '#7a5418')
    rect(img, 172, 1, 40, 20, '#c8962f')
    mask_face(img, 184, 11, True, '#fff6e8', '#2a1610')
    mask_face(img, 200, 11, False, '#2a2030', '#e8e0f0')
    save(img, 'marionete_far.png')

    # meio: bonecos de madeira pendurados nos fios, sacos de areia e um refletor
    W, H = MID
    img = canvas(W, H)
    puppets = [(56, 70, '#d6304a'), (150, 44, '#3a7ad6'), (300, 62, '#f2c14e'), (396, 50, '#3fbf8a')]
    for (x, y, col) in puppets:
        # cruz de controle lá em cima
        rect(img, x - 9, 4, 19, 2, '#7a4a20')
        rect(img, x - 1, 0, 2, 12, '#7a4a20')
        rect(img, x - 8, 4, 17, 1, '#b07a3a')
        for (fx, fy) in ((-8, 5), (8, 5), (0, 11)):
            pass
        head = (x, y)
        # fios até a cabeça e as mãos
        anchors = [((x - 8, 6), (x - 7, y + 12)), ((x + 8, 6), (x + 7, y + 12)), ((x, 12), (x, y - 5))]
        for (a, b) in anchors:
            for k in range(int(a[1]), int(b[1])):
                t = (k - a[1]) / max(1, b[1] - a[1])
                if k % 3 != 2:
                    px(img, a[0] + (b[0] - a[0]) * t, k, '#c8b4c4')
        # corpo de madeira com juntas
        disc(img, x, y, 5, '#e8b884')
        disc(img, x - 1, y - 1, 3.4, '#f6d0a0')
        px(img, x + 2, y, '#2a1610')
        px(img, x - 1, y, '#2a1610')
        px(img, x + 1, y + 3, '#c83040')
        rect(img, x - 4, y + 6, 9, 13, col)
        rect(img, x - 4, y + 6, 2, 13, '#ffffff')
        rect(img, x - 1, y + 9, 3, 1, '#ffd166')
        line(img, x - 5, y + 8, x - 7, y + 12, '#e8b884', 2)
        line(img, x + 5, y + 8, x + 7, y + 12, '#e8b884', 2)
        disc(img, x - 7, y + 13, 1.4, '#f6d0a0')
        disc(img, x + 7, y + 13, 1.4, '#f6d0a0')
        line(img, x - 2, y + 19, x - 3, y + 30, '#5a3a1a', 2)
        line(img, x + 2, y + 19, x + 3, y + 30, '#5a3a1a', 2)
        rect(img, x - 5, y + 30, 4, 2, '#2a1610')
        rect(img, x + 2, y + 30, 4, 2, '#2a1610')
    # sacos de areia pendurados em cordas
    for (x, y) in ((104, 92), (238, 100), (350, 96)):
        line(img, x, 0, x, y - 6, '#8a6a4a')
        ellipse(img, x, y, 5, 7, '#a8865a')
        ellipse(img, x - 1, y - 2, 3, 4, '#c8a878')
        rect(img, x - 3, y - 7, 7, 2, '#5a3a1a')
    # refletor pendurado
    rect(img, 210, 0, 2, 10, '#3a3040')
    rect(img, 202, 10, 18, 9, '#3a3040')
    rect(img, 204, 12, 14, 5, '#5a4e62')
    rect(img, 205, 19, 12, 2, '#fff1b8')
    outline(img, '#14060c')
    save(img, 'marionete_mid.png')

    # chão: tábuas do palco e a ribalta na frente
    W, H = FLOOR
    img = canvas(W, H, '#7a4a24')
    for y in range(H):
        band = (y // 6) % 2
        for x in range(W):
            c = '#8a5630' if band else '#7a4a24'
            if (x * 7 + y * 13) % 29 == 0:
                c = '#6a3e1e'
            px(img, x, y, c)
        if y % 6 == 0:
            rect(img, 0, y, W, 1, '#5a3418')
    off = 0
    for y in range(0, H, 6):
        off = (off + 37) % 64
        for x in range(off, W, 64):
            rect(img, x, y, 1, 6, '#5a3418')
            px(img, x + 1, y + 2, '#a06a3a')
    rect(img, 0, 0, W, 1, '#c8864a')
    rect(img, 0, 1, W, 1, '#a06a3a')
    # ribalta: lâmpadas com cúpula na borda da frente
    for x in range(14, W, 44):
        rect(img, x - 5, 50, 11, 6, '#2a1a12')
        rect(img, x - 4, 49, 9, 2, '#4a3426')
        disc(img, x, 49, 2.6, '#fff1b8')
        px(img, x, 48, '#ffffff')
    rect(img, 0, 56, W, 8, '#1a0e08')
    save(img, 'marionete_floor.png')


# =================================================================== PEDREIRA (Pavio)
def quarry_domain():
    rnd = random.Random(71)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#2e2236', '#5a3440', '#8e4a3c', '#c8683e', '#e8904a', '#f0b060'])
    disc(img, 120, 46, 20, '#ffd08a')
    disc(img, 120, 46, 16, '#ffe8b0')
    # nuvens de poeira na frente do sol
    for _ in range(40):
        x, y = rnd.randrange(W), rnd.randrange(60, 120)
        ellipse(img, x, y, rnd.randrange(6, 16), rnd.randrange(2, 4), rnd.choice(['#d8946a', '#c87a5a']))
    # paredões em degraus (bancadas da pedreira)
    bands = ['#7a4a2a', '#9a5e34', '#b8763e', '#8a5430', '#6a3e24']
    for side in (0, 1):
        for i in range(6):
            top = 70 + i * 16
            if side == 0:
                x0, x1 = 0, 170 - i * 18
            else:
                x0, x1 = 230 + i * 16, W
            rect(img, x0, top, x1 - x0, H - top, bands[i % len(bands)])
            rect(img, x0, top, x1 - x0, 2, '#d8985a')
            for _ in range((x1 - x0) // 3):
                px(img, rnd.randrange(x0, max(x0 + 1, x1)), rnd.randrange(top + 3, min(H, top + 16)),
                   rnd.choice(['#5a341c', '#c8864a', '#6a3e24']))
            # rachaduras verticais
            for _ in range(3):
                cx = rnd.randrange(x0, max(x0 + 1, x1))
                for y in range(top + 2, min(H, top + 15)):
                    cx += rnd.choice((-1, 0, 0, 1))
                    px(img, cx, y, '#4a2a16')
    # fumaça de uma detonação ao longe
    for k in range(12):
        disc(img, 196 + rnd.uniform(-10, 10), 64 - k * 4, 6 + k * 0.6, rnd.choice(['#9a8a8e', '#b0a0a0', '#867478']))
    # guindaste treliçado
    gx = 334
    for y in range(20, 140, 2):
        px(img, gx, y, '#2a1e1a')
        px(img, gx + 6, y, '#2a1e1a')
        if y % 8 == 0:
            line(img, gx, y, gx + 6, y + 6, '#2a1e1a')
    line(img, gx - 70, 22, gx + 20, 22, '#2a1e1a')
    line(img, gx - 70, 26, gx + 20, 26, '#2a1e1a')
    for x in range(gx - 70, gx + 20, 6):
        line(img, x, 22, x + 3, 26, '#2a1e1a')
    line(img, gx - 50, 26, gx - 50, 70, '#3a2a24')
    rect(img, gx - 53, 70, 7, 3, '#3a2a24')
    px(img, gx - 50, 74, '#3a2a24')
    save(img, 'pavio_far.png')

    # meio: andaime, carrinho de mina, caixas de TNT, barris e cordão de lâmpadas
    W, H = MID
    img = canvas(W, H)
    # cordão de lâmpadas
    for x in range(0, W):
        y = 12 + int(10 * math.sin(x / W * math.pi * 3) ** 2)
        px(img, x, y, '#2a1e1a')
        if x % 22 == 0:
            disc(img, x, y + 3, 2, '#ffe08a')
            px(img, x, y + 2, '#ffffff')
    # andaime de madeira
    for x0 in (20, 64):
        rect(img, x0, 40, 3, 110, '#8a5a2a')
    for y in (40, 78, 116):
        rect(img, 16, y, 56, 4, '#b07a3a')
        rect(img, 16, y, 56, 1, '#d8a060')
    for y in (44, 82, 120):
        line(img, 23, y, 63, y + 32, '#7a4a20')
    # carrinho de mina na plataforma, cheio de pedras
    for x in (146, 192):
        rect(img, x, 107, 3, 43, '#7a4a20')
        line(img, x + 1, 112, x + (22 if x < 170 else -22), 140, '#6a3e18')
    rect(img, 140, 104, 60, 3, '#5a5a62')
    for x in range(140, 200, 8):
        rect(img, x, 107, 4, 2, '#5a3a1a')
    poly(img, [(150, 84), (190, 84), (186, 102), (154, 102)], '#6a6e78')
    rect(img, 150, 84, 40, 3, '#9aa0aa')
    for (x, y, r) in ((158, 82, 4), (167, 80, 5), (177, 82, 4), (184, 83, 3)):
        disc(img, x, y, r, '#8a7a6a')
        disc(img, x - 1, y - 1, r * 0.5, '#a8988a')
    for x in (158, 182):
        disc(img, x, 103, 3, '#2a2a2e')
        px(img, x, 103, '#9aa0aa')
    # pilha de caixas de TNT
    for (x, y) in ((250, 118), (276, 118), (262, 96)):
        rect(img, x, y, 24, 22, '#c8302a')
        rect(img, x, y, 24, 2, '#e8584a')
        rect(img, x, y + 20, 24, 2, '#8a1a16')
        rect(img, x + 1, y + 2, 1, 18, '#e8584a')
        text(img, x + 3, y + 8, 'TNT', '#fff1d8')
    # barris
    for x in (316, 336):
        rect(img, x, 116, 16, 24, '#3a3a42')
        rect(img, x, 120, 16, 2, '#c8302a')
        rect(img, x, 132, 16, 2, '#c8302a')
        rect(img, x + 2, 116, 2, 24, '#5a5a66')
    # barreira listrada e placa de perigo
    for x in range(372, 440):
        c = '#ffd23f' if ((x // 6) % 2) else '#1e1a16'
        rect(img, x, 122, 1, 6, c)
    rect(img, 378, 128, 3, 22, '#5a5a62')
    rect(img, 430, 128, 3, 22, '#5a5a62')
    poly(img, [(404, 78), (420, 106), (388, 106)], '#ffd23f')
    poly(img, [(404, 82), (417, 104), (391, 104)], '#1e1a16')
    poly(img, [(404, 85), (414, 102), (394, 102)], '#ffd23f')
    text(img, 404, 90, '!', '#1e1a16')
    rect(img, 403, 106, 2, 20, '#5a5a62')
    outline(img, '#140c08')
    save(img, 'pavio_mid.png')

    # chão: cascalho com trilhos de mina
    W, H = FLOOR
    img = canvas(W, H, '#8a6440')
    for y in range(H):
        for x in range(W):
            r = rnd.random()
            if r < 0.08:
                px(img, x, y, '#6e4e30')
            elif r < 0.13:
                px(img, x, y, '#a07850')
            elif r < 0.145:
                px(img, x, y, '#c89a6a')
    rect(img, 0, 0, W, 1, '#c89a6a')
    rect(img, 0, 1, W, 1, '#a07850')
    # dormentes e trilhos
    for x in range(0, W, 12):
        rect(img, x, 14, 7, 9, '#5a3a1e')
        rect(img, x, 14, 7, 1, '#7a5230')
    for y in (15, 21):
        rect(img, 0, y, W, 2, '#8a8e98')
        rect(img, 0, y, W, 1, '#c8ccd6')
    for _ in range(26):
        x, y, r = rnd.randrange(W), rnd.randrange(28, H - 2), rnd.randrange(2, 5)
        ellipse(img, x, y, r, r * 0.7, '#6a5a4c')
        ellipse(img, x - 1, y - 1, r * 0.6, r * 0.4, '#9a8a7a')
    save(img, 'pavio_floor.png')


if __name__ == '__main__':
    theater_domain()
    quarry_domain()
