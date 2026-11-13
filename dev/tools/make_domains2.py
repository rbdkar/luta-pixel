"""Cenários das Expansões de Domínio dos lutadores novos (mesmo formato de make_domains.py).

  corvo_*      LUA RUBRA: lua vermelha gigante que é um olho, árvores mortas cheias de
               corvos e um campo de lírios vermelhos
  ampulheta_*  DESERTO DO TEMPO: pôr do sol parado, ampulhetas e relógios flutuando,
               pilares e engrenagens meio enterrados na areia
  orbita_*     HORIZONTE DE EVENTOS: espaço com um buraco negro gigante, planetas,
               asteroides flutuando e o chão de um asteroide
"""
import math
import random

import numpy as np

from make_domains import (FAR, MID, FLOOR, canvas, rect, px, blend, vgradient, disc, ellipse, line, poly,
                          outline, save, stars, ridge, hexc)


# =================================================================== LUA RUBRA (Corvo)
def crow_sil(img, x, y, s, color='#0a0306', eye=None):
    """Silhueta de corvo voando (V com corpo)."""
    for i in range(s + 1):
        px(img, x - i, y - (i * 0.6), color)
        px(img, x + i, y - (i * 0.6), color)
    rect(img, x - 1, y, 3, 2, color)
    if eye:
        px(img, x + 1, y, eye)


def dead_tree(img, x, base, h, rnd, color='#0b0306', crows=0):
    """Árvore morta torta com galhos; corvos pousados nos galhos."""
    trunk = []
    cx = x
    for y in range(base, base - h, -1):
        cx += rnd.uniform(-0.5, 0.5)
        w = max(1, int(4 * (y - (base - h)) / h) + 1)
        rect(img, int(cx) - w // 2, y, w, 1, color)
        trunk.append((cx, y))
    perches = []
    for k in range(5):
        i = rnd.randrange(int(len(trunk) * 0.35), len(trunk) - 2)
        sx, sy = trunk[i]
        d = rnd.choice((-1, 1))
        ln = rnd.randrange(8, 22)
        ex, ey = sx + d * ln, sy - rnd.randrange(3, 12)
        line(img, sx, sy, ex, ey, color)
        line(img, sx, sy + 1, ex - d, ey + 1, color)
        # galhinhos
        line(img, ex, ey, ex + d * rnd.randrange(3, 7), ey - rnd.randrange(2, 6), color)
        perches.append((ex - d * 3, ey))
    for (cx2, cy2) in perches[:crows]:
        # corvo pousado: corpo, cabeça e olho vermelho
        rect(img, cx2 - 2, cy2 - 4, 5, 3, color)
        rect(img, cx2 + 2, cy2 - 5, 2, 2, color)
        px(img, cx2 + 3, cy2 - 5, '#ff3030')
        px(img, cx2 - 3, cy2 - 3, color)


def spider_lily(img, x, y, rnd, scale=1):
    """Lírio vermelho (higanbana): pétalas finas curvas para cima."""
    stem = '#2a3a1a'
    line(img, x, y, x, y - 5 * scale, stem)
    cy = y - 5 * scale
    for a in range(-80, 81, 32):
        r = math.radians(a - 90)
        ex = x + math.cos(r) * 3 * scale
        ey = cy + math.sin(r) * 2.4 * scale
        line(img, x, cy, ex, ey, '#d8323a')
        px(img, ex, ey - 1, '#ff6a6a')
    px(img, x, cy, '#ffb0b0')


def moon_domain():
    rnd = random.Random(31)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#0b0104', '#1c0308', '#2e050c', '#470912', '#5e0e16', '#3a0810'])
    stars(img, 40, 90, ['#ff9a9a', '#ffd0d0', '#b04050'], 32)
    # lua-olho: disco vermelho com íris (a pupila é desenhada no jogo e segue o adversário)
    mx, my, R = 120, 80, 48
    for y in range(my - R - 8, my + R + 9):
        for x in range(mx - R - 8, mx + R + 9):
            d = math.hypot(x - mx, y - my)
            if R < d <= R + 8 and ((x * 7 + y * 3) % 5) < (R + 8 - d) / 2:
                blend(img, x, y, '#ff3a3a', 0.25)
    disc(img, mx, my, R, '#b81c26')
    disc(img, mx - 3, my - 3, R - 4, '#d02a32')
    for y in range(my - R, my + R + 1):
        for x in range(mx - R, mx + R + 1):
            d = math.hypot(x - mx, y - my)
            if d <= R:
                # anéis da íris e raios finos
                ang = math.atan2(y - my, x - mx)
                if 27 < d < 30 or 15 < d < 17:
                    px(img, x, y, '#7a0e16')
                elif d < 27 and int((ang + math.pi) * 18) % 3 == 0 and d > 17:
                    px(img, x, y, '#e8434a')
                elif d > R - 3:
                    px(img, x, y, '#ff6a6a' if x < mx else '#8e1820')
    # nuvens pretas cortando a lua
    for (cy, x0, x1) in ((my - 18, 50, 160), (my + 22, 100, 230), (my + 40, 20, 130)):
        for x in range(x0, x1):
            t = (x - x0) / (x1 - x0)
            hh = int(2 + 3 * math.sin(t * math.pi))
            rect(img, x, cy - hh // 2 + int(math.sin(x * 0.2) * 1.5), 1, hh, '#14030a')
    # corvos voando em volta da lua
    for _ in range(14):
        crow_sil(img, rnd.randrange(40, W - 40), rnd.randrange(14, 110), rnd.choice((2, 3, 3, 4)))
    # montanhas e um templo no morro
    ridge(img, H - 40, 26, 0.7, '#1c050a', 33)
    ridge(img, H - 16, 14, 0.9, '#0f0206', 34)
    tx, ty = 300, H - 52
    rect(img, tx - 10, ty, 20, 12, '#0f0206')
    poly(img, [(tx - 16, ty), (tx + 16, ty), (tx + 10, ty - 6), (tx - 10, ty - 6)], '#0f0206')
    poly(img, [(tx - 12, ty - 8), (tx + 12, ty - 8), (tx + 7, ty - 13), (tx - 7, ty - 13)], '#0f0206')
    px(img, tx - 4, ty + 4, '#ff5a3a')
    px(img, tx + 3, ty + 4, '#ff5a3a')
    save(img, 'corvo_far.png')

    # meio: árvores mortas com corvos, lanternas de pedra e capim alto
    W, H = MID
    img = canvas(W, H)
    for (x, h, crows) in ((40, 120, 2), (140, 96, 1), (300, 130, 3), (410, 100, 2)):
        dead_tree(img, x, H - 1, h, rnd, crows=crows)
    for x in (88, 236, 360):
        # lanterna de pedra (tōrō) com luz vermelha
        rect(img, x - 2, H - 24, 5, 24, '#120408')
        rect(img, x - 7, H - 34, 15, 10, '#120408')
        rect(img, x - 4, H - 31, 9, 5, '#ff4a3a')
        rect(img, x - 3, H - 30, 7, 3, '#ffb070')
        poly(img, [(x - 10, H - 34), (x + 11, H - 34), (x + 5, H - 41), (x - 4, H - 41)], '#120408')
    for x in range(0, W, 3):
        hh = rnd.randrange(4, 14)
        line(img, x, H - 1, x + rnd.choice((-2, -1, 1, 2)), H - hh, '#140508')
    outline(img, '#24060c')
    save(img, 'corvo_mid.png')

    # chão: terra escura com lírios vermelhos e penas
    W, H = FLOOR
    img = canvas(W, H, '#170609')
    for y in range(H):
        for x in range(W):
            if rnd.random() < 0.08:
                px(img, x, y, rnd.choice(['#22090d', '#120407', '#2a0c10']))
    rect(img, 0, 0, W, 1, '#4a0f16')
    rect(img, 0, 1, W, 1, '#2e0a0f')
    for _ in range(70):
        x = rnd.randrange(4, W - 4)
        y = rnd.randrange(8, H - 2)
        spider_lily(img, x, y, rnd, 1 if y < 30 else 2)
    for _ in range(26):
        x, y = rnd.randrange(W), rnd.randrange(3, H)
        line(img, x, y, x + 3, y - 1, '#05020a')
        px(img, x + 1, y - 1, '#2a2731')
    save(img, 'corvo_floor.png')


# =================================================================== DESERTO DO TEMPO (Ampulheta)
def hourglass(img, x, y, h, frame='#b8862f', light='#fff1b8', glass='#bff8ff', sand='#f2c14e'):
    """Ampulheta: moldura dourada, vidro e areia caindo."""
    w = int(h * 0.55)
    rect(img, x - w // 2 - 1, y, w + 2, 2, frame)
    rect(img, x - w // 2 - 1, y + h - 2, w + 2, 2, frame)
    px(img, x - w // 2 - 1, y, light)
    for k in range(2, h - 2):
        t = abs((k - h / 2) / (h / 2))
        half = max(1, int(w / 2 * t))
        rect(img, x - half, y + k, half * 2 + 1, 1, glass)
        if k > h / 2 + 1 and t > 0.25:
            rect(img, x - half + 1, y + k, max(1, half * 2 - 1), 1, sand)
        if k < h / 2 - 2 and t > 0.55:
            rect(img, x - half + 1, y + k, max(1, half * 2 - 1), 1, sand)
    rect(img, x, y + h // 2 - 1, 1, h // 2 - 2, sand)
    rect(img, x - w // 2 - 2, y + 1, 1, h - 2, frame)
    rect(img, x + w // 2 + 2, y + 1, 1, h - 2, frame)


def clock_face(img, cx, cy, r, rim='#b8862f', face='#fff5dc', mark='#5a3a1a', hands=True):
    disc(img, cx, cy, r + 1, rim)
    disc(img, cx, cy, r - 1, face)
    for hr in range(12):
        a = hr / 12 * 2 * math.pi
        rr = r - 3 if hr % 3 else r - 4
        line(img, cx + math.cos(a) * (r - 2), cy + math.sin(a) * (r - 2), cx + math.cos(a) * rr, cy + math.sin(a) * rr, mark)
    if hands:
        line(img, cx, cy, cx + r * 0.5, cy - r * 0.35, mark)
        line(img, cx, cy, cx - r * 0.1, cy - r * 0.75, mark)
    disc(img, cx, cy, 1.2, rim)


def gear(img, cx, cy, r, color, dark):
    teeth = max(8, int(r * 1.2))
    for i in range(teeth):
        a = i / teeth * 2 * math.pi
        rect(img, cx + math.cos(a) * r - 1, cy + math.sin(a) * r - 1, 3, 3, color)
    disc(img, cx, cy, r, color)
    disc(img, cx, cy, r * 0.45, dark)
    disc(img, cx, cy, r * 0.2, color)


def dunes_domain():
    rnd = random.Random(41)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#24164a', '#4a2a66', '#8a3e6e', '#d2705a', '#f2a65a', '#ffd88a'])
    stars(img, 30, 50, ['#ffffff', '#ffe9c4'], 42)
    # sol parado no céu, com raios fixos
    sx, sy = 192, 92
    for a in range(0, 360, 15):
        r = math.radians(a)
        line(img, sx + math.cos(r) * 30, sy + math.sin(r) * 30, sx + math.cos(r) * (40 + (a % 30) * 0.4), sy + math.sin(r) * (40 + (a % 30) * 0.4), '#fff1b8')
    disc(img, sx, sy, 27, '#ffe9a8')
    disc(img, sx, sy, 24, '#fff6d8')
    # relógio gigante no sol (os ponteiros andam no jogo)
    clock_face(img, sx, sy, 20, rim='#f2c14e', face='#fff6d8', mark='#c8862f', hands=False)
    # ampulhetas e relógios flutuando
    for (x, y, h) in ((50, 30, 34), (330, 22, 28), (110, 70, 18), (280, 66, 20)):
        hourglass(img, x, y, h)
    for (x, y, r) in ((300, 120, 9), (70, 112, 7)):
        clock_face(img, x, y, r)
    # dunas e pirâmides ao longe
    ridge(img, H - 34, 14, 0.5, '#c27a48', 43, top_color='#e8a868')
    for (x, w) in ((70, 34), (320, 26)):
        poly(img, [(x - w, H - 30), (x + w, H - 30), (x, H - 30 - w)], '#b06a40')
        poly(img, [(x, H - 30 - w), (x + w, H - 30), (x + w * 0.2, H - 30)], '#8e5232')
    ridge(img, H - 12, 10, 0.6, '#d8945a', 44, top_color='#f2c080')
    save(img, 'ampulheta_far.png')

    # meio: pilares quebrados, um arco com relógio e engrenagens meio enterradas
    W, H = MID
    img = canvas(W, H)
    stone, dark, lite = '#c8a070', '#8e6a44', '#ecd2a0'
    for (x, h) in ((30, 90), (78, 60), (360, 104), (412, 70)):
        rect(img, x - 7, H - h, 14, h, stone)
        rect(img, x - 7, H - h, 3, h, lite)
        rect(img, x + 4, H - h, 3, h, dark)
        rect(img, x - 9, H - h - 4, 18, 4, stone)
        rect(img, x - 9, H - h - 4, 18, 1, lite)
        for k in range(H - h + 8, H, 12):
            rect(img, x - 7, k, 14, 1, dark)
    # arco com o relógio
    ax = 224
    rect(img, ax - 44, H - 92, 12, 92, stone)
    rect(img, ax + 32, H - 92, 12, 92, stone)
    for i in range(0, 76):
        a = math.pi * i / 75
        x = ax + math.cos(a) * 38
        y = H - 92 - math.sin(a) * 24
        rect(img, x - 5, y - 4, 10, 8, stone)
    clock_face(img, ax, H - 108, 13)
    for (x, r) in ((140, 14), (168, 9), (300, 12)):
        gear(img, x, H - 4, r, '#b8862f', '#6e4a1a')
    hourglass(img, 262, H - 44, 40)
    outline(img, '#4a3018')
    save(img, 'ampulheta_mid.png')

    # chão: areia com ondinhas e pedrinhas
    W, H = FLOOR
    img = canvas(W, H, '#e0ac62')
    for y in range(H):
        for x in range(W):
            v = math.sin(x * 0.11 + y * 0.9 + math.sin(x * 0.03) * 3)
            if v > 0.92:
                px(img, x, y, '#c88e4a')
            elif v < -0.95:
                px(img, x, y, '#f2c888')
            elif rnd.random() < 0.04:
                px(img, x, y, rnd.choice(['#d49c56', '#eebc78']))
    rect(img, 0, 0, W, 1, '#fff0c0')
    rect(img, 0, 1, W, 1, '#f2c888')
    for _ in range(30):
        x, y = rnd.randrange(W), rnd.randrange(4, H)
        ellipse(img, x, y, rnd.randrange(1, 3), 1, '#9a6a3a')
    for _ in range(60):
        px(img, rnd.randrange(W), rnd.randrange(2, H), '#fff6c0')
    save(img, 'ampulheta_floor.png')


# =================================================================== HORIZONTE DE EVENTOS (Órbita)
def space_domain():
    rnd = random.Random(51)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#020108', '#06031a', '#0c0626', '#140a32', '#0e0726'])
    # nebulosas (manchas pontilhadas rosa e roxas)
    for (cx, cy, rx, ry, col) in ((80, 50, 70, 26, '#7a2a8e'), (300, 40, 80, 30, '#3a2a8e'), (230, 120, 90, 22, '#8e2a6e')):
        for y in range(int(cy - ry), int(cy + ry)):
            for x in range(int(cx - rx), int(cx + rx)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d < 1 and rnd.random() < (1 - d) * 0.35:
                    blend(img, x, y, col, 0.5)
    stars(img, 220, H, ['#ffffff', '#ffd6f4', '#b9c2ff', '#fff3c4', '#8890c0'], 52)
    # buraco negro gigante com disco de acreção (o brilho gira no jogo)
    bx, by = 262, 74
    for y in range(by - 20, by + 21):
        for x in range(bx - 64, bx + 65):
            d = ((x - bx) / 62) ** 2 + ((y - by) / 12) ** 2
            if d <= 1:
                t = math.sqrt(d)
                col = '#fff3c4' if t < 0.45 else '#ffb36a' if t < 0.65 else '#ff5fd2' if t < 0.85 else '#7a2a8e'
                px(img, x, y, col)
    disc(img, bx, by, 26, '#ffd6a0')
    disc(img, bx, by, 24, '#000000')
    # a metade de cima do disco passa por cima do buraco (lente gravitacional)
    for x in range(bx - 30, bx + 31):
        t = (x - bx) / 30
        y = by - 27 + int(abs(t) ** 2 * 8)
        rect(img, x, y, 1, 2, '#ffb36a')
        px(img, x, y, '#fff3c4')
    # planeta com anel e uma lua
    disc(img, 54, 118, 18, '#3a6ab8')
    disc(img, 50, 114, 14, '#5a8ae0')
    for y in range(100, 136):
        for x in range(36, 72):
            if (x - 54) ** 2 + (y - 118) ** 2 <= 324 and (x + y) % 7 == 0:
                px(img, x, y, '#2a4a8e')
    for x in range(24, 86):
        t = (x - 54) / 31
        y = 118 + int(t * 5)
        if not (40 < x < 68 and y < 118):
            px(img, x, y, '#e8d8ff')
            px(img, x, y + 1, '#9a88c8')
    disc(img, 140, 40, 10, '#c8c0d8')
    disc(img, 143, 37, 7, '#e8e2f4')
    for (x, y, r) in ((136, 42, 2), (144, 36, 1.5)):
        disc(img, x, y, r, '#a8a0c0')
    save(img, 'orbita_far.png')

    # meio: asteroides flutuando com cristais rosa
    W, H = MID
    img = canvas(W, H)
    for (x, y, r) in ((40, 40, 14), (120, 90, 9), (200, 24, 8), (300, 70, 16), (390, 30, 10), (430, 100, 8), (250, 120, 6)):
        pts = []
        for i in range(12):
            a = i / 12 * 2 * math.pi
            rr = r * (0.75 + rnd.random() * 0.35)
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr * 0.8))
        poly(img, pts, '#4a4258')
        ellipse(img, x - r * 0.25, y - r * 0.25, r * 0.55, r * 0.4, '#6a6080')
        for _ in range(3):
            disc(img, x + rnd.uniform(-r * 0.4, r * 0.4), y + rnd.uniform(-r * 0.3, r * 0.3), rnd.uniform(1, 2.2), '#342e42')
        if r > 9:
            for k in range(3):
                cx = x + rnd.uniform(-r * 0.3, r * 0.3)
                poly(img, [(cx - 2, y - r * 0.6), (cx + 2, y - r * 0.6), (cx, y - r * 0.6 - 6)], '#ff5fd2')
                px(img, cx, y - r * 0.6 - 4, '#ffd6f4')
    outline(img, '#120c1e')
    save(img, 'orbita_mid.png')

    # chão: superfície de asteroide com crateras e rachaduras rosa brilhando
    W, H = FLOOR
    img = canvas(W, H, '#3a3448')
    for y in range(H):
        for x in range(W):
            r = rnd.random()
            if r < 0.07:
                px(img, x, y, '#2e2a3a')
            elif r < 0.1:
                px(img, x, y, '#4a4458')
    rect(img, 0, 0, W, 1, '#8a82a8')
    rect(img, 0, 1, W, 1, '#5e5874')
    for _ in range(16):
        cx, cy, r = rnd.randrange(W), rnd.randrange(8, H - 4), rnd.randrange(3, 8)
        ellipse(img, cx, cy, r, r * 0.45, '#24202e')
        ellipse(img, cx, cy - 1, r - 1, r * 0.3, '#2e2a3a')
        for x in range(cx - r, cx + r):
            px(img, x, cy - int(r * 0.45), '#5e5874')
    for _ in range(10):
        x, y = rnd.randrange(W), rnd.randrange(4, H)
        for k in range(rnd.randrange(6, 16)):
            x += rnd.choice((-1, 0, 1, 1))
            y += rnd.choice((0, 1))
            px(img, x, y, '#ff5fd2' if k % 3 else '#ffb3ee')
    save(img, 'orbita_floor.png')


if __name__ == '__main__':
    moon_domain()
    dunes_domain()
    space_domain()
