"""Chicote Escaldante: efeito de água fervente desenhado quadro a quadro (pixel art) sobre as poses do Madara.

Cada quadro do efeito é posicionado à mão: pontos de controle (curva suave que passa por eles), perfil de
grossura com bojos de líquido, pingos em gota, espuma clara na borda de cima e nuvens de vapor desenhadas
pixel a pixel. Sem transparência, sem desfoque.

  python3 dev/art/chicote/efeito.py           → /tmp/v2/chicote_efeito.png e .gif (conferência)
  python3 dev/art/chicote/efeito.py exportar  → assets/fx/chicote.png, assets/fx/chicote_sombra.png e
                                                js/fx-chicote.js (quadros recortados + posição na célula)
As poses vêm de /tmp/v2/chicote_poses.pkl (gerado pela build do Madara em modo prev).
"""
import json
import os
import sys
import math
import pickle
import numpy as np
from PIL import Image
from scipy import ndimage

# chimarrão: água quente verde-amarelada
OUT = (30, 66, 46)
DARK = (66, 132, 80)
MID = (124, 188, 108)
LIGHT = (194, 232, 166)
FOAM = (246, 255, 238)
SPARK = (255, 255, 248)
STEAM = {'w': (238, 242, 242), 'g': (198, 206, 212), 's': (146, 156, 174)}

# vapor: nuvens desenhadas à mão (w = branco, g = cinza claro, s = sombra embaixo)
CLOUDS = {
    'p': ['.ww.', 'wwgw', '.ss.'],
    'm': ['..ww..', '.wwwg.', 'wwwggw', '.sggs.', '..ss..'],
    'g': ['...www...', '.wwwwwg..', 'wwwwwwgg.', 'wwwwggggw', '.sgggggs.', '..sssss..'],
    'r': ['.w..w', 'ww.wg', '.s..s'],          # nuvem se desfazendo
    'H': ['.....www.....', '...wwwwww.ww.', '..wwwwwwwwwww', '.wwwwwwwwwwgg', 'wwwwwwwwwgggg',
          'wwwwwwwggggs.', '.wwgggggggs..', '..ssggggss...', '....ssss.....'],
    'G': ['....wwww....', '..wwwwwwww..', '.wwwwwwwwgg.', 'wwwwwwwwwggg', 'wwwwwwwggggw', '.sggggggggs.', '..ssssssss..'],
    'R': ['..ww...ww..', '.wwwg.wwwg.', 'wwggs..wgs.', '.ss....ss..'],   # nuvem grande se abrindo
}
# fios de vapor subindo (W = branco, g = cinza, s = cinza escuro), de baixo fino para cima se abrindo
WISPS = [
    ['.w..', 'w.w.', 'w...', '.w..', '..g.', '..g.', '.g..', '.s..'],
    ['..ww', '.w..', '.w..', '..w.', '..g.', '.g..', '.g..', '..s.', '..s.'],
    ['w.', '.w', '.w', 'g.', 'g.', '.s'],
    ['.ww.', 'w..w', '...w', '..w.', '.g..', '.g..', '..g.', '..s.'],
]
# pingos em gota (a = água clara, m = média, o = contorno)
DROPS = {
    'd2': ['.o.', 'oao', 'omo', '.o.'],
    'd3': ['.o.', 'oao', 'oamo', '.omo', '..o.'],
    'd1': ['o', 'a', 'o'],
}


def catmull(points, step=0.2):
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = map(np.array, pts[i - 1:i + 3])
        n = max(2, int(np.linalg.norm(p2 - p1) / step))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(np.array(points[-1], float))
    return np.array(out)


def radius_at(profile, u):
    for (u0, r0), (u1, r1) in zip(profile, profile[1:]):
        if u0 <= u <= u1:
            k = (u - u0) / max(1e-6, u1 - u0)
            k = k * k * (3 - 2 * k)
            return r0 + (r1 - r0) * k
    return profile[-1][1]


def stamp(img, pattern, x, y, colors):
    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch == '.':
                continue
            X, Y = int(x) + dx, int(y) + dy
            if 0 <= Y < img.shape[0] and 0 <= X < img.shape[1]:
                img[Y, X, :3] = colors[ch]
                img[Y, X, 3] = 255


def whip(img, ctrl, profile, light_dir=(-0.6, -0.8), seed=1, beads=0.22, splashes=3, wisps=0):
    """Chicote de água: discos irregulares ao longo da curva (borda que ondula), a ponta se quebrando em
    contas (beads = fração final que vira gotas separadas) e respingos saindo do lado de fora da curva."""
    rng = np.random.RandomState(seed)
    H, W = img.shape[:2]
    path = catmull(ctrl)
    seg = np.diff(path, axis=0)
    length = np.r_[0, np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))]
    total = length[-1]
    yy, xx = np.mgrid[0:H, 0:W]
    body = np.zeros((H, W), bool)
    lit = np.zeros((H, W), bool)
    shade = np.zeros((H, W), bool)
    core = np.zeros((H, W), bool)
    lx, ly = light_dir
    wob = rng.uniform(0, 6.28)
    last_bead = -99
    for i in range(0, len(path), 2):
        x, y = path[i]
        u = length[i] / total
        r = THICK * radius_at(profile, u) * (1 + 0.14 * math.sin(length[i] * 0.55 + wob))
        if u > 1 - beads:
            # ponta se quebrando: só uma conta a cada ~5 px, cada vez menores
            if length[i] - last_bead < 4.5 + 3 * (u - (1 - beads)) / max(beads, 1e-6):
                continue
            last_bead = length[i]
            r = max(0.9, r * 0.9)
        d2 = (xx - x) ** 2 + (yy - y) ** 2
        disc = d2 <= r * r
        body |= disc
        dot = ((xx - x) * lx + (yy - y) * ly) / max(r, 0.5)
        lit |= disc & (dot > 0.42)
        shade |= disc & (dot < -0.18)
        if r >= 2.6:
            core |= ((xx - x - lx * r * 0.42) ** 2 + (yy - y - ly * r * 0.42) ** 2) <= (r * 0.22) ** 2
    # respingos: pequenos filetes saindo do lado de fora (perpendicular à curva)
    for k in range(splashes):
        u = rng.uniform(0.25, 0.8)
        i = int(u * (len(path) - 2))
        dx, dy = path[i + 1] - path[i]
        nx, ny = -dy, dx
        nn = math.hypot(nx, ny) or 1
        nx, ny = nx / nn, ny / nn
        if nx * lx + ny * ly < 0:
            nx, ny = -nx, -ny
        x0, y0 = path[i]
        r0 = radius_at(profile, u)
        px, py = x0 - nx * (r0 + 4 + rng.uniform(0, 3)), y0 - ny * (r0 + 4 + rng.uniform(0, 3))
        stamp(img, DROPS['d2' if k % 2 == 0 else 'd1'], px - 1, py - 1, DROP_COL)
    out = ndimage.binary_dilation(body) & ~body
    def put(m, c):
        img[m, :3] = c
        img[m, 3] = 255
    put(out, OUT)
    put(body, MID)
    put(body & shade, DARK)
    put(body & lit & ~shade, LIGHT)
    put(core & body, FOAM)
    inner = ndimage.binary_erosion(body, iterations=2)
    ys, xs = np.nonzero(inner)
    for k in rng.choice(len(xs), size=min(len(xs), max(1, len(xs) // 40)), replace=False) if len(xs) else []:
        y0, x0 = ys[k], xs[k]
        img[y0, x0, :3] = FOAM
        if y0 + 1 < H and inner[y0 + 1, x0]:
            img[y0 + 1, x0, :3] = DARK
    edge = body & ~ndimage.binary_erosion(body) & lit
    lab, n = ndimage.label(edge)
    for k in range(1, n + 1):
        comp = np.argwhere(lab == k)
        for j, (y0, x0) in enumerate(comp):
            if (j // 2) % 3 != 2:
                img[y0, x0, :3] = FOAM
    return path, total


def steam_column(img, x, y, h=3, drift=1):
    """Coluna de vapor subindo de (x, y): começa fina e vai abrindo, levemente torta."""
    w = WISPS[(x + y) % len(WISPS)]
    stamp(img, w, x - 1, y - len(w), STEAM)
    seq = [('m', 9), ('g', 17), ('H', 27), ('R', 40)][:h]
    for n, (c, up) in enumerate(seq):
        cl = CLOUDS[c]
        stamp(img, cl, x - len(cl[0]) // 2 + drift * (n * n + 1), y - up - len(cl), STEAM)


def steam_trail(img, path, cols=2, start=0.25, seed=3, h=3):
    rng = np.random.RandomState(seed)
    n = len(path)
    for k in range(cols):
        u = start + (1 - start - 0.15) * (k + 0.5) / cols + rng.uniform(-0.05, 0.05)
        x, y = path[int(u * (n - 1))]
        steam_column(img, int(x), int(y) - 4, h=h, drift=rng.choice([-1, 1]))


def tip_burst(img, x, y, size=1):
    for (dx, dy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) + (((2, 0), (-2, 0), (0, 2), (0, -2)) if size > 1 else ()):
        X, Y = int(x) + dx, int(y) + dy
        if 0 <= Y < img.shape[0] and 0 <= X < img.shape[1]:
            img[Y, X, :3] = SPARK
            img[Y, X, 3] = 255


def spray(img, x, y, angles, dists):
    for a, r in zip(angles, dists):
        ar = math.radians(a)
        X, Y = x + math.cos(ar) * r, y - math.sin(ar) * r
        X2, Y2 = x + math.cos(ar) * (r + 2), y - math.sin(ar) * (r + 2)
        for (px, py, c) in ((X, Y, FOAM), (X2, Y2, LIGHT)):
            px, py = int(round(px)), int(round(py))
            if 0 <= py < img.shape[0] and 0 <= px < img.shape[1]:
                img[py, px, :3] = c
                img[py, px, 3] = 255


DROP_COL = {'a': FOAM, 'm': MID, 'o': OUT}
THICK = 1.35


def billow(img, blobs):
    """Vapor em rolos: união de círculos, 3 tons (claro em cima à esquerda, sombra embaixo à direita), sem contorno."""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    m = np.zeros((H, W), bool)
    lit = np.zeros((H, W), bool)
    for (x, y, r) in blobs:
        m |= (xx - x) ** 2 + (yy - y) ** 2 <= r * r
        lit |= (xx - x + r * 0.3) ** 2 + (yy - y + r * 0.35) ** 2 <= (r * 0.62) ** 2
    sh = m & ~(np.roll(np.roll(m, -1, 0), -1, 1) & np.roll(m, -2, 0))
    img[m, :3] = STEAM['g']
    img[m & lit & ~sh, :3] = STEAM['w']
    img[sh, :3] = STEAM['s']
    img[m, 3] = 255


def steam_along(path, seed, every=7, r=(2.5, 4.5), start=0.12, stop=0.9, lift=1.25, puffs=2, rise=14):
    """Rolos de vapor colados em cima do chicote (atrás dele) e alguns soltos subindo."""
    rng = np.random.RandomState(seed)
    seg = np.diff(path, axis=0)
    L = np.r_[0, np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))]
    blobs, d = [], L[-1] * start
    while d < L[-1] * stop:
        i = int(np.searchsorted(L, d))
        x, y = path[min(i, len(path) - 1)]
        rr = 1.3 * rng.uniform(*r) * (1.0 - 0.4 * d / L[-1])
        blobs.append((x + rng.uniform(-1.5, 1.5), y - rr * lift - rng.uniform(0, 2), rr))
        d += every + rng.uniform(-2, 2)
    for k in range(puffs):
        x, y, rr = blobs[rng.randint(len(blobs))]
        px, py, pr = x + rng.uniform(-5, 5), y - rise - rng.uniform(0, 6) - k * 7, max(2.0, rr * 0.9 - k * 0.5)
        sd = rng.choice([-1, 1])
        blobs += [(px, py, pr), (px + sd * pr * 0.9, py + pr * 0.35, pr * 0.7), (px - sd * pr * 0.6, py - pr * 0.5, pr * 0.55)]
    return blobs


def frame_layer(f, shape, T):
    """Desenha o quadro f do efeito. T = ponta da bomba nesta pose (x, y). Camadas: vapor atrás, água, gotas na frente."""
    H, W = shape
    back = np.zeros((H, W, 4), np.uint8)
    mid = np.zeros((H, W, 4), np.uint8)
    front = np.zeros((H, W, 4), np.uint8)
    tx, ty = T
    P = lambda pts: [(tx + dx, ty + dy) for dx, dy in pts]
    D = lambda k, x, y: stamp(front, DROPS[k], tx + x, ty + y, DROP_COL)
    if f == 0:      # gota grossa pendurada na ponta da bomba
        whip(mid, P([(0, 0), (-1, 3), (-2, 6), (-2, 8)]), [(0, 1.4), (0.45, 2.4), (0.8, 2.6), (1, 1.6)], beads=0, splashes=0)
        D('d1', -3, 12)
        billow(back, [(tx - 1, ty - 6, 2), (tx + 1, ty - 11, 1.5)])
    elif f == 1:    # estica e começa a subir para trás
        path, _ = whip(mid, P([(0, 0), (-7, 3), (-15, 0), (-21, -8), (-22, -18), (-18, -26)]),
                       [(0, 2.0), (0.15, 3.2), (0.4, 2.6), (0.6, 3.0), (0.85, 2.0), (1, 1.2)], seed=2, beads=0.15, splashes=1)
        billow(back, steam_along(path, 2, every=8, r=(2, 3.2), puffs=1))
        D('d2', -10, 8)
    elif f == 2:    # longo, para trás e por cima da cabeça
        path, _ = whip(mid, P([(0, 0), (-10, 2), (-24, -4), (-34, -20), (-34, -40), (-24, -54), (-8, -60), (6, -58)]),
                       [(0, 2.4), (0.1, 4.0), (0.3, 3.4), (0.45, 4.0), (0.65, 3.0), (0.85, 2.2), (1, 1.2)], seed=3)
        billow(back, steam_along(path, 3, r=(2.5, 4.2), puffs=3))
        D('d3', -30, 4); D('d1', -40, -6)
    elif f == 3:    # curva em S por cima: a ponta ainda atrasada lá atrás
        path, _ = whip(mid, P([(0, 0), (-4, -8), (-12, -24), (-24, -40), (-38, -48), (-52, -46), (-62, -36)]),
                       [(0, 2.4), (0.12, 4.0), (0.35, 3.4), (0.5, 4.0), (0.75, 2.8), (1, 1.2)], seed=4)
        billow(back, steam_along(path, 4, r=(2.5, 4.2), puffs=3))
        D('d2', -66, -26)
    elif f == 4:    # passa por cima vindo para a frente
        path, _ = whip(mid, P([(0, 0), (3, -10), (6, -26), (16, -40), (32, -46), (48, -40), (58, -28)]),
                       [(0, 2.4), (0.12, 4.0), (0.35, 3.6), (0.55, 4.0), (0.8, 2.8), (1, 1.2)], seed=5)
        billow(back, steam_along(path, 5, r=(2.5, 4.2), puffs=3))
        D('d2', -4, -44); D('d1', 62, -18)
    elif f == 5:    # desenrola 1: avança com a laçada ainda dobrada na ponta
        path, _ = whip(mid, P([(0, 0), (14, -6), (28, -13), (42, -16), (53, -12), (57, -3), (51, 4), (43, 1)]),
                       [(0, 2.4), (0.1, 4.0), (0.45, 3.6), (0.75, 3.0), (1, 1.6)], seed=11, beads=0.0, splashes=1)
        billow(back, steam_along(path, 11, every=7, r=(2.5, 4.2), puffs=2))
    elif f == 6:    # desenrola 2: a laçada corre para a ponta
        path, _ = whip(mid, P([(0, 0), (20, -4), (40, -7), (58, -8), (72, -12), (80, -19), (77, -26)]),
                       [(0, 2.4), (0.1, 3.8), (0.45, 3.3), (0.8, 2.6), (1, 1.4)], seed=12, beads=0.0, splashes=1)
        billow(back, steam_along(path, 12, every=7, r=(2.5, 4.2), puffs=2))
    elif f == 7:    # desenrola 3: quase reto, só a pontinha ainda dobrando
        path, _ = whip(mid, P([(0, 0), (24, -3), (48, -4), (72, -3), (92, -4), (103, -10)]),
                       [(0, 2.4), (0.08, 3.6), (0.4, 3.0), (0.8, 2.2), (1, 1.2)], seed=13, beads=0.0, splashes=1)
        billow(back, steam_along(path, 13, every=7, r=(2.5, 4.4), puffs=2))
    elif f == 8:    # ESTALO: esticado ao máximo, estoura na ponta
        path, _ = whip(mid, P([(0, 0), (24, -1), (48, -1), (72, 1), (96, 2), (118, 0)]),
                       [(0, 2.4), (0.06, 3.8), (0.35, 3.0), (0.65, 2.4), (0.9, 1.6), (1, 1.0)], seed=6, beads=0.08, splashes=2)
        billow(back, steam_along(path, 6, every=6, r=(3, 5), puffs=4, rise=12))
        ex, ey = tx + 121, ty
        billow(back, [(ex + 2, ey - 3, 5), (ex + 7, ey - 6, 4), (ex + 4, ey - 12, 3.5), (ex + 9, ey + 2, 3)])
        for a, r, k in ((70, 11, 'd2'), (40, 14, 'd3'), (12, 16, 'd3'), (-14, 15, 'd3'), (-42, 13, 'd2'), (-70, 10, 'd2'), (100, 8, 'd1'), (-100, 8, 'd1')):
            ar = math.radians(a)
            stamp(front, DROPS[k], ex + math.cos(ar) * r - 1, ey - math.sin(ar) * r - 2, DROP_COL)
        stamp(front, ['...s...', '...w...', '..sws..', 'swwWwws', '..sws..', '...w...', '...s...'], ex - 3, ey - 3,
              {'w': FOAM, 'W': SPARK, 's': LIGHT})
    elif f == 9:    # repique: a onda volta pelo chicote, gotas voando
        path, _ = whip(mid, P([(0, 0), (18, 3), (36, -5), (54, 4), (72, 9), (88, 2), (96, -7)]),
                       [(0, 2.4), (0.1, 3.4), (0.35, 2.9), (0.55, 3.2), (0.8, 2.0), (1, 1.0)], seed=7, beads=0.3, splashes=3)
        billow(back, steam_along(path, 7, every=6, r=(3, 5.5), puffs=4, rise=16))
        for (dx, dy, k) in ((104, -14, 'd2'), (112, 2, 'd2'), (84, 16, 'd3'), (52, 14, 'd1')):
            D(k, dx, dy)
    elif f == 10:   # desfaz: a água cai em gotas e o resto vira um rolo de vapor subindo
        tmp = np.zeros_like(mid)
        path, _ = whip(tmp, P([(0, 0), (18, 6), (36, 2), (54, 10), (72, 16), (86, 12), (94, 6)]),
                       [(0, 1.6), (0.3, 2.2), (0.6, 2.0), (1, 1.0)], seed=8, beads=0.0, splashes=0)
        blobs = steam_along(path - [0, 6], 8, every=6, r=(4, 6.5), start=0.15, stop=1.0, puffs=5, rise=14)
        billow(back, blobs)
        for (dx, dy, k) in ((26, 20, 'd3'), (44, 28, 'd3'), (64, 24, 'd3'), (82, 32, 'd2'), (94, 18, 'd2'), (56, 14, 'd2'), (34, 34, 'd1')):
            D(k, dx, dy)
    out = back
    for layer in (mid, front):
        m = layer[..., 3] > 0
        out[m] = layer[m]
    return out


# quadro do efeito → (pose, ponta da bomba nessa pose em coordenadas da célula)
TIPS = {2: (64, 39), 3: (70, 36), 4: (138, 50), 5: (141, 52)}
CRACK_REACH = 129   # px da ponta da bomba até o fim do estouro no quadro do estalo (alcance do golpe)
TIMELINE = [  # (pose, quadro do efeito ou None, duração em s)
    (0, None, 0.08), (1, None, 0.1), (2, 0, 0.06), (2, 1, 0.06), (3, 2, 0.09), (4, 3, 0.05), (4, 4, 0.05),
    (5, 5, 0.04), (5, 6, 0.04), (5, 7, 0.04), (5, 8, 0.13), (5, 9, 0.08), (6, 10, 0.13), (6, None, 0.07), (7, None, 0.11),
]


def main():
    fr, CW, CH, AX, d = pickle.load(open('/tmp/v2/chicote_poses.pkl', 'rb'))
    PADL, PADT, PADR = 70, 80, 110
    H, W = CH + PADT, CW + PADL + PADR
    last_tip = TIPS[5]
    tiles, gif = [], []
    for pose, ef, dur in TIMELINE:
        canvas = np.zeros((H, W, 4), np.uint8)
        canvas[PADT:PADT + CH, PADL:PADL + CW] = fr[pose]
        img = Image.new('RGBA', (W, H), (40, 44, 60, 255))
        img.alpha_composite(Image.fromarray(canvas))
        if ef is not None:
            tip = TIPS.get(pose, last_tip)
            layer = frame_layer(ef, (H, W), (tip[0] + PADL, tip[1] + PADT))
            img.alpha_composite(Image.fromarray(layer))
        crop = img.crop((30, 28, W - 6, H - 4))
        tiles.append(crop)
        big = crop.resize((crop.width * 3, crop.height * 3), Image.NEAREST).convert('RGB')
        gif.append((big.convert('P', palette=Image.ADAPTIVE, colors=255, dither=Image.NONE), int(dur * 1000)))
    cols = 5
    tw, th = tiles[0].size
    sheet = Image.new('RGBA', (cols * tw, 3 * th), (40, 44, 60, 255))
    for i, t in enumerate(tiles):
        sheet.alpha_composite(t, ((i % cols) * tw, (i // cols) * th))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save('/tmp/v2/chicote_efeito.png')
    gif[0][0].save('/tmp/v2/chicote_efeito.gif', save_all=True, append_images=[g for g, _ in gif[1:]],
                   duration=[t for _, t in gif], loop=0)


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
# Sombra: a mesma água em roxo (como a aura do Gole Revigorante dele); o vapor continua cinza
SOMBRA = {OUT: (34, 16, 64), DARK: (74, 34, 144), MID: (150, 92, 246), LIGHT: (204, 170, 255),
          FOAM: (240, 228, 255), SPARK: (252, 246, 255)}
N_FX = 11


def fx_frame_pose():
    """Cada quadro do efeito pertence a uma pose só (a da linha do tempo)."""
    out = {}
    for pose, ef, _ in TIMELINE:
        if ef is not None:
            out.setdefault(ef, pose)
    return out


def export(CW=209, CH=133, d=1.9):
    PADL, PADT, PADR, PADB = 80, 90, 160, 20
    H, W = CH + PADT + PADB, CW + PADL + PADR
    poses = fx_frame_pose()
    crops = []
    for f in range(N_FX):
        tip = TIPS.get(poses[f], TIPS[5])
        layer = frame_layer(f, (H, W), (tip[0] + PADL, tip[1] + PADT))
        a = layer[..., 3] > 0
        ys, xs = np.nonzero(a)
        assert xs.min() > 0 and ys.min() > 0 and xs.max() < W - 1 and ys.max() < H - 1, 'efeito saiu da margem'
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        crops.append((layer[y0:y1, x0:x1], int(x0 - PADL), int(y0 - PADT)))
    # empacota em linhas de até 1024 px
    MAXW, x, y, rowh, place = 1024, 0, 0, 0, []
    for img, ox, oy in crops:
        h, w = img.shape[:2]
        if x + w > MAXW:
            x, y, rowh = 0, y + rowh + 1, 0
        place.append((x, y, w, h, ox, oy))
        x, rowh = x + w + 1, max(rowh, h)
    atlas = np.zeros((y + rowh, MAXW, 4), np.uint8)
    for (img, _, _), (px, py, w, h, _, _) in zip(crops, place):
        atlas[py:py + h, px:px + w] = img
    used = int(max(px + w for px, _, w, _, _, _ in place))
    atlas = atlas[:, :used]
    Image.fromarray(atlas).save(os.path.join(ROOT, 'assets', 'fx', 'chicote.png'), optimize=True)
    sombra = atlas.copy()
    for src, dst in SOMBRA.items():
        m = (atlas[..., 3] > 0) & np.all(atlas[..., :3] == src, axis=-1)
        sombra[m, :3] = dst
    Image.fromarray(sombra).save(os.path.join(ROOT, 'assets', 'fx', 'chicote_sombra.png'), optimize=True)
    d_ = {'density': d, 'images': {'madara': 'chicoteFx', 'sombra': 'chicoteFxSombra'}, 'frames': place}
    js = ('/*\n * Chicote Escaldante (Madara): água fervente com vapor desenhada quadro a quadro.\n'
          ' * GERADO por dev/art/chicote/efeito.py exportar — não edite à mão.\n'
          ' * frames: [x, y, largura, altura, dx, dy] — recorte no atlas e posição (pixels da arte) a partir do canto\n'
          ' * de cima à esquerda da célula do lutador; divida por density para pixels do jogo.\n'
          ' * (Game.SKILL_FX: Game.FX já é a tabela de faíscas de js/effects.js)\n */\n'
          'window.Game = window.Game || {};\nGame.SKILL_FX = Game.SKILL_FX || {};\n'
          'Game.SKILL_FX.chicote = ' + json.dumps(d_) + ';\n')
    open(os.path.join(ROOT, 'js', 'fx-chicote.js'), 'w', encoding='utf-8').write(js)
    print('atlas', atlas.shape[1], 'x', atlas.shape[0], '·', N_FX, 'quadros')


if __name__ == '__main__':
    if 'exportar' in sys.argv[1:]:
        export()
    else:
        main()
