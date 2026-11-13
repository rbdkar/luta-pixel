"""Cenário da Expansão de Domínio do Ademoir (mesmo formato de make_domains.py).

  ademoir_far          NOVA FLORESTA: mata fechada com névoa, fachos de luz entre as copas e o
                       Carvalho Sagrado ao fundo
  ademoir_mid1..3      a floresta crescendo em 3 turnos (cada um contém o anterior):
                       1 brotos, cogumelos e um tronco caído · 2 árvores novas · 3 carvalhos
                       grandes com raízes, cipós e copas fechando o alto
  ademoir_floor        chão de musgo com folhas, raízes e flores
"""
import math
import random

from make_domains import (FAR, MID, FLOOR, canvas, rect, px, blend, vgradient, disc, ellipse, line, poly,
                          outline, save)

BARK = ['#2a1a10', '#4a2e1a', '#6e4426', '#9a6a3a']
LEAF = ['#123020', '#1d4a2a', '#2f6a34', '#4f9a3c', '#8fd05a']


def trunk(img, x, top, bottom, w, rnd, roots=True, cols=BARK):
    """Tronco com casca em veios verticais e raízes abrindo no pé."""
    for y in range(top, bottom):
        # o tronco engrossa perto do chão
        grow = 0
        if roots:
            k = (y - (bottom - 14)) / 14.0
            if k > 0:
                grow = int(k * k * w * 0.9)
        x0, x1 = x - w // 2 - grow, x + (w + 1) // 2 + grow
        for xx in range(x0, x1):
            t = (xx - x0) / max(1, x1 - x0 - 1)
            c = cols[1]
            if t < 0.18:
                c = cols[0]
            elif t > 0.72:
                c = cols[3] if t > 0.86 else cols[2]
            if (xx * 7 + (y // 3) * 3) % 11 == 0:
                c = cols[0]
            px(img, xx, y, c)
    if roots:
        for side in (-1, 1):
            for k in range(2):
                sx = x + side * (w // 2 + 2 + k * 3)
                line(img, sx, bottom - 6 + k * 2, sx + side * (8 + k * 6), bottom - 1, cols[1], 2)
                line(img, sx, bottom - 7 + k * 2, sx + side * (8 + k * 6), bottom - 2, cols[2])


def canopy(img, cx, cy, rx, ry, rnd, cols=LEAF, n=26):
    """Copa: cachos de folhas com luz de cima-esquerda e pontinhos claros."""
    for _ in range(n):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0, 1) ** 0.6
        x = cx + math.cos(a) * rx * r
        y = cy + math.sin(a) * ry * r
        s = rnd.uniform(4, 8)
        ellipse(img, x, y, s, s * 0.8, cols[1])
    for _ in range(n):
        a = rnd.uniform(math.pi * 1.0, math.pi * 1.9)
        r = rnd.uniform(0.2, 0.95)
        x = cx + math.cos(a) * rx * r
        y = cy + math.sin(a) * ry * r
        s = rnd.uniform(3, 6)
        ellipse(img, x, y, s, s * 0.75, cols[2])
    for _ in range(n // 2):
        a = rnd.uniform(math.pi * 1.05, math.pi * 1.6)
        r = rnd.uniform(0.35, 0.9)
        x = cx + math.cos(a) * rx * r
        y = cy + math.sin(a) * ry * r
        ellipse(img, x, y, rnd.uniform(2, 3.5), rnd.uniform(1.5, 2.5), cols[3])
    for _ in range(n):
        x = cx + rnd.uniform(-rx, rx) * 0.8
        y = cy + rnd.uniform(-ry, 0) * 0.8
        if rnd.random() < 0.5:
            px(img, x, y, cols[4])


def sapling(img, x, base, h, rnd):
    """Arvorezinha: caule fino e folhinhas."""
    line(img, x, base, x + rnd.choice((-1, 0, 1)), base - h, BARK[2])
    line(img, x + 1, base, x + 1, base - h + 2, BARK[1])
    for k in range(3 + h // 8):
        yy = base - h + k * 4 + rnd.randrange(-1, 2)
        side = 1 if k % 2 == 0 else -1
        ellipse(img, x + side * 3, yy, 3, 2, LEAF[3])
        px(img, x + side * 2, yy - 1, LEAF[4])
        px(img, x + side * 4, yy + 1, LEAF[2])
    ellipse(img, x, base - h - 2, 4, 3, LEAF[3])
    px(img, x - 1, base - h - 4, LEAF[4])


def mushroom(img, x, base, rnd, big=False):
    s = 2 if not big else 3
    rect(img, x, base - 3 * s, s, 3 * s, '#e8dcc0')
    ellipse(img, x + s / 2, base - 3 * s, 3 * s, 1.6 * s, '#c8402c')
    px(img, x - s, base - 3 * s - 1, '#ffffff')
    px(img, x + 2 * s, base - 3 * s, '#ffffff')


def fern(img, x, base, rnd, h=10):
    for side in (-1, 1):
        for k in range(h):
            yy = base - k
            px(img, x + side * (k // 3), yy, LEAF[2] if k % 3 else LEAF[3])
            if k % 3 == 0:
                px(img, x + side * (k // 3 + 1), yy, LEAF[3])


def rays(img, rnd, n=5, alpha=0.18):
    """Fachos de luz inclinados descendo entre as copas."""
    H, W = img.shape[:2]
    for i in range(n):
        x0 = 40 + i * (W - 80) / max(1, n - 1) + rnd.uniform(-20, 20)
        width = rnd.uniform(10, 22)
        for y in range(0, H):
            cx = x0 + y * 0.45
            for x in range(int(cx - width / 2), int(cx + width / 2)):
                f = 1 - abs(x - cx) / (width / 2)
                if f > 0 and (x + y) % 2 == 0:
                    blend(img, x, y, '#fff2b0', alpha * f * (1 - y / H * 0.6))


def forest_far():
    rnd = random.Random(81)
    W, H = FAR
    img = canvas(W, H)
    vgradient(img, 0, H, ['#f0e8a8', '#c8d898', '#8ab07a', '#5a8a62', '#355e48', '#1e3a2c'])
    cx = W // 2
    # clareira iluminada atrás do Carvalho Sagrado
    for r in range(70, 0, -2):
        for a in range(0, 360, 2):
            x = cx + math.cos(math.radians(a)) * r * 1.4
            y = 80 + math.sin(math.radians(a)) * r
            if (int(x) + int(y)) % 2 == 0:
                blend(img, x, y, '#fff4c0', 0.05)
    # fileiras de árvores (longe, na névoa -> perto, escuras); o meio fica aberto
    rows = [
        (['#86ac94', '#96bca4', '#76a088', '#a8c8b2'], 30, (5, 9), 128, 60),
        (['#557f66', '#669076', '#46705a', '#7aa088'], 40, (8, 12), 140, 80),
        (['#2c4c3a', '#365c46', '#203e2e', '#4a725c'], 54, (12, 18), 156, 100),
    ]
    for cols, step, (wmin, wmax), bottom, gap in rows:
        x = rnd.randrange(-6, 10)
        while x < W + 10:
            if abs(x - cx) > gap:
                trunk(img, x, 0, bottom, rnd.randrange(wmin, wmax), rnd, roots=False, cols=cols)
                # galho saindo do tronco
                if rnd.random() < 0.6:
                    side = rnd.choice((-1, 1))
                    yb = rnd.randrange(30, bottom - 50)
                    line(img, x, yb, x + side * rnd.randrange(10, 22), yb - rnd.randrange(8, 16), cols[1], 2)
            x += step + rnd.randrange(-6, 8)
        for y in range(bottom - 34, bottom):
            for xx in range(W):
                if (xx + y) % 2 == 0:
                    blend(img, xx, y, '#e0f0d0', 0.07)
    # o Carvalho Sagrado: tronco largo e claro, galhos abertos, copa com brilho dourado
    trunk(img, cx, 46, 160, 30, rnd, roots=True, cols=['#3a5236', '#566e44', '#748a52', '#a0b070'])
    for side in (-1, 1):
        line(img, cx + side * 6, 76, cx + side * 56, 34, '#566e44', 5)
        line(img, cx + side * 26, 56, cx + side * 82, 44, '#566e44', 3)
        line(img, cx + side * 40, 46, cx + side * 66, 22, '#566e44', 2)
    canopy(img, cx, 28, 112, 26, rnd, cols=['#2a4a2e', '#3e6a3e', '#5a8a48', '#8ab85a', '#f0f0a0'], n=80)
    # copas escuras das árvores da frente fechando o alto
    for x in range(0, W, 8):
        if abs(x - cx) > 70:
            ellipse(img, x + rnd.uniform(-3, 3), rnd.uniform(-4, 10), rnd.uniform(10, 18), rnd.uniform(7, 12), '#173422')
            if rnd.random() < 0.6:
                ellipse(img, x, rnd.uniform(8, 16), rnd.uniform(4, 7), rnd.uniform(2, 4), '#24482c')
    rays(img, rnd, 6, 0.22)
    rect(img, 0, 158, W, 10, '#1a3424')
    for x in range(0, W):
        if rnd.random() < 0.4:
            px(img, x, 158, '#2f6a34')
    save(img, 'ademoir_far.png')


def forest_mid():
    W, H = MID
    stages = []
    img = canvas(W, H)
    rnd = random.Random(82)
    # ---- turno 1: brotos, samambaias, cogumelos, tronco caído e pedra com musgo
    line(img, 300, 140, 372, 134, BARK[1], 7)
    line(img, 300, 137, 372, 131, BARK[2], 2)
    disc(img, 372, 134, 4, BARK[0]); disc(img, 372, 134, 2, BARK[3])
    for x in range(300, 372, 5):
        px(img, x, 131 - (x - 300) // 12, LEAF[3])
    ellipse(img, 70, 140, 16, 10, '#5a6a62'); ellipse(img, 66, 136, 11, 6, '#7a8a80')
    for x in range(56, 84):
        if (x % 3):
            px(img, x, 131 + abs(x - 70) // 6, LEAF[3])
    for x in (24, 110, 196, 252, 404, 432):
        fern(img, x, 150, rnd, h=rnd.randrange(8, 14))
    for x in (130, 150, 226, 280, 340, 420):
        sapling(img, x, 150, rnd.randrange(8, 14), rnd)
    mushroom(img, 92, 150, rnd, True); mushroom(img, 100, 150, rnd)
    mushroom(img, 386, 150, rnd); mushroom(img, 392, 150, rnd, True)
    st1 = img.copy()
    # ---- turno 2: árvores novas (copas médias)
    for (x, h) in ((44, 72), (176, 64), (268, 70), (412, 76)):
        trunk(img, x, 150 - h, 150, 6, rnd, roots=True)
        canopy(img, x, 150 - h - 6, 20, 14, rnd, n=22)
    for x in (122, 236, 356):
        sapling(img, x, 150, rnd.randrange(22, 30), rnd)
    st2 = img.copy()
    # ---- turno 3: dois carvalhos grandes nas pontas, cipós e a copa fechando o alto
    for x in (10, 438):
        trunk(img, x, 0, 150, 26, rnd, roots=True)
        for k in range(5):
            yy = 20 + k * 22
            px(img, x - 8 + (k % 3) * 6, yy, LEAF[3])
            ellipse(img, x + (6 if x < 200 else -6), yy + 3, 3, 2, LEAF[2])
    for x in range(0, W, 7):
        ellipse(img, x + rnd.uniform(-2, 2), rnd.uniform(-3, 5), rnd.uniform(8, 13), rnd.uniform(6, 9), LEAF[1])
        if rnd.random() < 0.5:
            ellipse(img, x, rnd.uniform(4, 9), rnd.uniform(3, 5), 2, LEAF[2])
    # cipós pendurados
    for x in (60, 98, 150, 214, 300, 352, 398):
        L = rnd.randrange(28, 70)
        for y in range(4, L):
            xx = x + int(2 * math.sin(y / 6.0 + x))
            px(img, xx, y, LEAF[2])
            if y % 5 == 0:
                px(img, xx + 1, y, LEAF[3])
        ellipse(img, x + int(2 * math.sin(L / 6.0 + x)), L, 2, 2, LEAF[3])
    canopy(img, 10, 18, 40, 20, rnd, n=30)
    canopy(img, 438, 18, 40, 20, rnd, n=30)
    st3 = img.copy()
    for k, st in enumerate((st1, st2, st3), 1):
        st = st.copy()
        outline(st, '#0a160e')
        save(st, 'ademoir_mid%d.png' % k)


def forest_floor():
    rnd = random.Random(83)
    W, H = FLOOR
    img = canvas(W, H, '#2e2216')
    for y in range(H):
        for x in range(W):
            r = rnd.random()
            if r < 0.07:
                px(img, x, y, '#1e160e')
            elif r < 0.12:
                px(img, x, y, '#4a3420')
    # musgo por cima (linha 0 é onde os pés pisam)
    for x in range(W):
        d = 3 + int(2 * math.sin(x / 9.0) + rnd.random() * 2)
        for y in range(0, d):
            px(img, x, y, LEAF[3] if y == 0 else LEAF[2] if y < 2 else LEAF[1])
        if rnd.random() < 0.18:
            px(img, x, 0, LEAF[4])
    # raízes atravessando o chão
    for k in range(7):
        x0 = rnd.randrange(W)
        y = rnd.randrange(8, 30)
        for i in range(rnd.randrange(30, 70)):
            y += rnd.choice((-1, 0, 0, 1))
            y = max(6, min(H - 4, y))
            px(img, x0 + i, y, BARK[2]); px(img, x0 + i, y + 1, BARK[1])
            if i % 7 == 0:
                px(img, x0 + i, y - 1, BARK[3])
    # folhas caídas e florzinhas
    for _ in range(140):
        x, y = rnd.randrange(W), rnd.randrange(4, H)
        c = rnd.choice(['#c8642c', '#e09040', '#a8482a', '#d8b050'])
        px(img, x, y, c)
        if rnd.random() < 0.4:
            px(img, x + 1, y, c)
    for _ in range(26):
        x = rnd.randrange(W)
        px(img, x, 1, rnd.choice(['#ffffff', '#ffe08a', '#f4a0c8']))
        px(img, x, 2, LEAF[2])
    save(img, 'ademoir_floor.png')


if __name__ == '__main__':
    forest_far()
    forest_mid()
    forest_floor()
