"""Chicote Escaldante: água fervente com vapor, quadro a quadro em pixel art, sobre as poses do Madara.

O chicote tem SEMPRE o mesmo comprimento (L), menos nos dois quadros em que a água ainda está saindo da bomba.
Cada quadro é descrito pelo ângulo da água ao longo do comprimento (theta(s)): andando de 2 em 2 px a partir
da ponta da bomba, o comprimento não muda, só a forma. O movimento segue um chicote de verdade:
  1. a água sai da bomba (cresce até L) e vai para trás com a cabeça;
  2. sobe por trás da cabeça (preparação);
  3. a cabeça vem para a frente e forma a laçada perto da bomba;
  4. a laçada rola até a ponta (o pedaço da frente aumenta, o de trás diminui);
  5. quando a laçada chega na ponta, o chicote fica esticado (o mesmo L) e estala;
  6. repique (uma onda volta pelo chicote), a água se solta e vira gotas e vapor.
Vapor e gotas são partículas que continuam de um quadro para o outro (sobem, caem, somem), para o movimento
ter continuidade. Sem transparência, sem desfoque, sem rastro de cor.

  python3 dev/art/chicote/efeito.py           → /tmp/v2/chicote_efeito.png e .gif (conferência)
  python3 dev/art/chicote/efeito.py exportar  → assets/fx/chicote.png, assets/fx/chicote_sombra.png e
                                                js/fx-chicote.js (quadros recortados + posição na célula)
As poses vêm de /tmp/v2/chicote_poses.pkl (gerado pela build do Madara em modo prev).
"""
import json
import math
import os
import pickle
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

# chimarrão: água quente verde-amarelada
OUT = (30, 66, 46)
DARK = (66, 132, 80)
MID = (124, 188, 108)
LIGHT = (194, 232, 166)
FOAM = (246, 255, 238)
SPARK = (255, 255, 248)
STEAM = {'w': (238, 242, 242), 'g': (198, 206, 212), 's': (146, 156, 174)}
# Sombra: a mesma água em roxo (como a aura do Gole Revigorante dele); o vapor continua cinza
SOMBRA = {OUT: (34, 16, 64), DARK: (74, 34, 144), MID: (150, 92, 246), LIGHT: (204, 170, 255),
          FOAM: (240, 228, 255), SPARK: (252, 246, 255)}

L = 118                     # comprimento do chicote (px da arte), o mesmo do começo ao fim
STEP = 2.0                  # passo ao longo do chicote
THICK = 1.35
TH = [(0, 2.4), (0.05, 4.0), (0.3, 3.5), (0.6, 2.8), (0.85, 1.9), (1, 1.1)]   # raio pela fração de L
TIPS = {2: (64, 39), 3: (70, 36), 4: (138, 50), 5: (141, 52)}               # ponta da bomba em cada pose
CRACK_REACH = L + 11        # px da ponta da bomba até o fim do estouro no estalo (alcance do golpe)
CRACK_FX = 9                # quadro do efeito em que estala (o golpe acerta aqui e no seguinte)

# (pose, quadro do efeito ou None, duração em s)
TIMELINE = [
    (0, None, 0.05), (1, None, 0.07),
    (2, 0, 0.04), (2, 1, 0.04),                     # a água sai da bomba
    (3, 2, 0.05), (3, 3, 0.06),                     # vai para trás e sobe (preparação)
    (4, 4, 0.03), (4, 5, 0.03),                     # a cabeça vem: laçada perto da bomba
    (5, 6, 0.03), (5, 7, 0.03), (5, 8, 0.03),       # a laçada rola até a ponta
    (5, 9, 0.10), (5, 10, 0.06),                    # estala esticado; repique
    (6, 11, 0.07), (6, 12, 0.08),                   # solta: gotas e vapor
    (6, None, 0.04), (7, None, 0.08),
]
N_FX = 13

DROPS = {
    'd1': ['o', 'a', 'o'],
    'd2': ['.o.', 'oao', 'omo', '.o.'],
    'd3': ['.o.', 'oao', 'oamo', '.omo', '..o.'],
}
DROP_COL = {'a': FOAM, 'm': MID, 'o': OUT}
K8 = np.ones((3, 3), int)
K8[1, 1] = 0


# ------------------------------------------------------------------ geometria
def S(x):
    """Degrau suave de 0 (x ≤ -0,5) a 1 (x ≥ 0,5)."""
    t = min(1.0, max(0.0, x + 0.5))
    return t * t * (3 - 2 * t)


def path_from(anchor, theta, length=L):
    """Pontos do chicote andando STEP px por vez a partir da ponta da bomba; theta(s) em graus
    (y para baixo: 0 = frente, 90 = baixo, -90 = cima, ±180 = trás)."""
    n = max(3, int(round(length / STEP)))
    ds = length / n
    pts = [np.array(anchor, float)]
    for i in range(n):
        a = math.radians(theta((i + 0.5) * ds))
        pts.append(pts[-1] + ds * np.array([math.cos(a), math.sin(a)]))
    return np.array(pts)


def front(s, phase=0.0, ripple=4.0):
    """Pedaço da frente: sai na inclinação da bomba (~32° para baixo) e endireita; ondinhas que andam."""
    return 6 + 26 * math.exp(-s / 9) + ripple * math.sin(2 * math.pi * s / 34 - phase)


def rolling(c, w, back=-166, phase=0.0, tip_lag=0.0):
    """Laçada que rola: até c o chicote aponta para a frente; depois de c, para trás (por cima)."""
    def th(s):
        tf = front(s, phase)
        tb = back + tip_lag * S((s - 0.85 * L) / (0.3 * L))
        return tf + (tb - tf) * S((s - c) / w)
    return th


KEYS = {
    0: dict(len=0.32 * L, th=lambda s: 153 - 55 * (s / (0.32 * L))),
    1: dict(len=0.72 * L, th=lambda s: 160 - 42 * (s / (0.72 * L)) ** 1.3 + 5 * math.sin(s / 9)),
    2: dict(th=lambda s: 168 + 30 * (s / L) ** 1.4 + 4 * math.sin(s / 11)),
    3: dict(th=lambda s: 196 + 140 * S((s - 0.5 * L) / (0.8 * L)) + 3 * math.sin(s / 10)),
    4: dict(th=rolling(0.08 * L, 0.34 * L, back=-160, phase=0.0, tip_lag=-14)),
    5: dict(th=rolling(0.30 * L, 0.31 * L, back=-164, phase=1.2, tip_lag=-10)),
    6: dict(th=rolling(0.50 * L, 0.28 * L, back=-168, phase=2.4, tip_lag=-6)),
    7: dict(th=rolling(0.70 * L, 0.24 * L, back=-172, phase=3.6)),
    8: dict(th=rolling(0.88 * L, 0.17 * L, back=-176, phase=4.8)),
    9: dict(th=lambda s: front(s, 6.0, ripple=2.0)),
    10: dict(th=lambda s: front(s, 7.4, ripple=0) + 13 * math.sin(2 * math.pi * s / 40 - 1.2) * (s / L) + 9 * (s / L)),
}


# ------------------------------------------------------------------ desenho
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
            X, Y = int(round(x)) + dx, int(round(y)) + dy
            if 0 <= Y < img.shape[0] and 0 <= X < img.shape[1]:
                img[Y, X, :3] = colors[ch]
                img[Y, X, 3] = 255


def water(img, path, radii, rng, light=(-0.6, -0.8), foam=True):
    """Corpo de água: discos pelo caminho (raio de cada ponto), contorno escuro, sombra embaixo, brilho em
    cima, faixa de espuma quebrada na borda de cima e bolhinhas de fervura."""
    H, W = img.shape[:2]
    lx, ly = light
    body = np.zeros((H, W), bool)
    lit = np.zeros((H, W), bool)
    shade = np.zeros((H, W), bool)
    core = np.zeros((H, W), bool)
    x0 = int(max(0, path[:, 0].min() - 8))
    x1 = int(min(W, path[:, 0].max() + 9))
    y0 = int(max(0, path[:, 1].min() - 8))
    y1 = int(min(H, path[:, 1].max() + 9))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    for (x, y), r in zip(path, radii):
        if r <= 0:
            continue
        d2 = (xx - x) ** 2 + (yy - y) ** 2
        disc = d2 <= r * r
        sub = (slice(y0, y1), slice(x0, x1))
        body[sub] |= disc
        dot = ((xx - x) * lx + (yy - y) * ly) / max(r, 0.5)
        lit[sub] |= disc & (dot > 0.42)
        shade[sub] |= disc & (dot < -0.18)
        if r >= 2.6:
            core[sub] |= ((xx - x - lx * r * 0.42) ** 2 + (yy - y - ly * r * 0.42) ** 2) <= (r * 0.22) ** 2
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
    if len(xs):
        for k in rng.choice(len(xs), size=max(1, len(xs) // 45), replace=False):
            img[ys[k], xs[k], :3] = FOAM
            if ys[k] + 1 < H and inner[ys[k] + 1, xs[k]]:
                img[ys[k] + 1, xs[k], :3] = DARK
    if foam:
        edge = body & ~ndimage.binary_erosion(body) & lit
        lab, n = ndimage.label(edge)
        for k in range(1, n + 1):
            for j, (yq, xq) in enumerate(np.argwhere(lab == k)):
                if (j // 2) % 3 != 2:
                    img[yq, xq, :3] = FOAM
    return body


def whip_radii(path, length, flow, formation=False):
    """Raio de cada ponto: mesmo perfil em todos os quadros; bojos que andam da bomba para a ponta (flow)."""
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]
    out = []
    for s in seg:
        u = s / length if formation else s / L
        r = THICK * radius_at(TH, min(1.0, u)) * (1 + 0.12 * math.sin(0.5 * (s - flow)))
        if formation:      # saindo da bomba: a frente da água é arredondada
            r *= min(1.0, 0.45 + (length - s) / 14)
        out.append(r)
    return np.array(out)


def billow(img, blobs):
    """Vapor em rolos: união de círculos, 3 tons (claro em cima à esquerda, sombra embaixo à direita), sem contorno."""
    if not blobs:
        return
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    m = np.zeros((H, W), bool)
    lit = np.zeros((H, W), bool)
    for (x, y, r) in blobs:
        if r < 0.8:
            continue
        m |= (xx - x) ** 2 + (yy - y) ** 2 <= r * r
        lit |= (xx - x + r * 0.3) ** 2 + (yy - y + r * 0.35) ** 2 <= (r * 0.62) ** 2
    sh = m & ~(np.roll(np.roll(m, -1, 0), -1, 1) & np.roll(m, -2, 0))
    img[m, :3] = STEAM['g']
    img[m & lit & ~sh, :3] = STEAM['w']
    img[sh, :3] = STEAM['s']
    img[m, 3] = 255


def puff(x, y, r, side=1):
    """Nuvenzinha: 3 círculos."""
    return [(x, y, r), (x + side * r * 0.9, y + r * 0.35, r * 0.7), (x - side * r * 0.6, y - r * 0.5, r * 0.55)]


def hug_steam(path, length):
    """Vapor colado em cima da água (atrás dela), em pontos fixos do comprimento: o mesmo vapor de um
    quadro para o outro, acompanhando o chicote."""
    rng = np.random.RandomState(1)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]
    blobs = []
    for k in range(60):
        s = 5 + 5 * k + rng.uniform(-1, 1)
        r = rng.uniform(3.4, 5.2) * (1 - 0.4 * min(1, s / L))
        if s > length * 0.95:
            break
        i = int(np.searchsorted(seg, s))
        x, y = path[min(i, len(path) - 1)]
        blobs.append((x + rng.uniform(-1, 1), y - r * 1.0 - rng.uniform(0, 1.5), r))   # crista de vapor encostada
    return blobs


# ------------------------------------------------------------------ sequência (partículas contínuas)
def sequence(shape, offset):
    """Desenha os N_FX quadros em ordem. offset = (x, y) do canto da célula no canvas. Devolve as camadas
    RGBA (uma por quadro do efeito)."""
    ox, oy = offset
    H, W = shape
    poses = {}
    for pose, ef, _ in TIMELINE:
        if ef is not None:
            poses.setdefault(ef, pose)
    rng = np.random.RandomState(7)
    steam = []      # [x, y, r, idade, lado]
    drops = []      # [x, y, vx, vy, tipo]
    layers, prev_path = [], None
    for f in range(N_FX):
        back = np.zeros((H, W, 4), np.uint8)
        mid = np.zeros((H, W, 4), np.uint8)
        frontl = np.zeros((H, W, 4), np.uint8)
        pose = poses[f]
        # partículas que já existiam: vapor sobe e cresce um pouco antes de sumir; gotas caem
        for p in steam:
            p[3] += 1
            p[1] -= 3 + 2 * p[3]
            p[0] += p[4] * 1.5
            p[2] = p[2] * (1.15 if p[3] <= 1 else 0.8)
        steam = [p for p in steam if p[3] <= 2 and p[2] >= 1.8]
        for d in drops:
            d[0] += d[2]
            d[1] += d[3]
            d[3] += 2.6
            d[2] *= 0.85
        drops = [d for d in drops if d[1] < oy + 140]
        path = None
        if f in KEYS:
            k = KEYS[f]
            tip = TIPS[pose]
            anchor = (tip[0] + ox, tip[1] + oy)
            length = k.get('len', L)
            formation = 'len' in k
            path = path_from(anchor, k['th'], length)
            radii = whip_radii(path, length, flow=6 * f, formation=formation)
            if f == CRACK_FX:          # a pontinha se quebra em contas no estalo
                n = len(radii)
                for i in range(int(n * 0.93), n):
                    if i % 3:
                        radii[i] = 0
            billow(back, hug_steam(path, length))
            water(mid, path, radii, np.random.RandomState(100 + f))
            # vapor que solta do chicote (fica no ar onde saiu)
            for s_frac in (0.4, 0.8):
                i = int(min(len(path) - 1, s_frac * len(path) + rng.randint(-3, 4)))
                if rng.rand() < 0.6:
                    steam.append([path[i][0] + rng.uniform(-2, 2), path[i][1] - 7, rng.uniform(2.6, 3.6), 0, rng.choice([-1, 1])])
            # movimento rápido: um fio de vapor fica onde o chicote estava no quadro anterior
            if prev_path is not None and 5 <= f <= 9:
                for i in range(len(prev_path) // 4, len(prev_path), len(prev_path) // 4):
                    steam.append([prev_path[i][0], prev_path[i][1] - 3, rng.uniform(2.2, 3.0), 1, rng.choice([-1, 1])])
            # a ponta solta gotas quando acelera
            if 6 <= f <= 10:
                tx, ty = path[-1]
                for _ in range(2 if f < CRACK_FX else 3):
                    drops.append([tx + rng.uniform(-3, 3), ty + rng.uniform(-3, 3), rng.uniform(1, 4), rng.uniform(-5, 1),
                                  rng.choice(['d1', 'd2'])])
            if f == CRACK_FX:          # estalo: coroa de respingos, nuvem de vapor e clarão
                tx, ty = path[-1]
                for a in (75, 45, 18, -10, -38, -65, 105, -100):
                    ar = math.radians(a)
                    drops.append([tx + math.cos(ar) * 6, ty - math.sin(ar) * 6, math.cos(ar) * 6, -math.sin(ar) * 6 - 1,
                                  'd3' if abs(a) < 50 else 'd2'])
                billow(back, puff(tx + 8, ty - 5, 5.5) + puff(tx + 12, ty - 12, 3.8, -1) + puff(tx + 4, ty + 4, 3.2))
                for _ in range(4):
                    steam.append([tx + rng.uniform(-4, 8), ty - rng.uniform(4, 10), rng.uniform(2.6, 3.8), 0, rng.choice([-1, 1])])
                # leque de respingos: filetes curtos de água saindo da ponta (com contorno, como o chicote)
                for a, ln in ((62, 12), (36, 16), (12, 19), (-12, 19), (-36, 16), (-62, 12), (120, 8), (-118, 8)):
                    ar = math.radians(a)
                    pts = [(tx + math.cos(ar) * (4 + q) , ty - math.sin(ar) * (4 + q) + 0.02 * q * q) for q in range(0, ln, 2)]
                    rr = [2.0 - 1.2 * q / ln for q in range(0, ln, 2)]
                    water(frontl, np.array(pts), np.array(rr), np.random.RandomState(a + 300), foam=False)
                stamp(frontl, ['.s.......s.', '..s..w..s..', '...s.w.s...', '....wWw....', '.wwwWWWwww.', 'swwWWWWWwws',
                               '.wwwWWWwww.', '....wWw....', '...s.w.s...', '..s..w..s..', '.s.......s.'],
                      tx - 4, ty - 5, {'w': FOAM, 'W': SPARK, 's': LIGHT})
        elif prev_path is not None:
            # a água se soltou da bomba: o chicote do quadro anterior cai em gotas e evapora
            # contas de água (mesmo perfil de grossura do chicote, menores) caindo
            fall = 5 if f == 11 else 15
            step = 4 if f == 11 else 6
            shrink = 0.72 if f == 11 else 0.5
            pts, rr = [], []
            for i in range(2, len(prev_path), step):
                x, y = prev_path[i]
                u = i / len(prev_path)
                pts.append((x + rng.uniform(-1, 1), y + fall * (0.5 + u * 0.8) + rng.uniform(-1.5, 1.5)))
                rr.append(THICK * radius_at(TH, u) * shrink)
            for (x, y), r in zip(pts, rr):
                water(frontl, np.array([(x, y), (x, y + 0.6 + (1.2 if f == 12 else 0))]), np.array([r, r * 0.8]),
                      np.random.RandomState(int(x * 7 + y)), foam=False)
            blobs = []
            for i in range(4, len(prev_path), 9):
                x, y = prev_path[i]
                r = rng.uniform(3.6, 5.8) * (1.2 if f == 12 else 1)
                blobs += puff(x + rng.uniform(-2, 2), y - (6 if f == 11 else 14) - rng.uniform(0, 4), r, rng.choice([-1, 1]))
            billow(back, blobs)
            path = prev_path       # o próximo quadro de soltar continua do mesmo lugar
        # partículas por cima (vapor atrás, gotas na frente)
        blobs = []
        for p in steam:
            blobs += puff(p[0], p[1], p[2], p[4])
        tmp = np.zeros_like(back)
        billow(tmp, blobs)
        m = (tmp[..., 3] > 0) & (back[..., 3] == 0)
        back[m] = tmp[m]
        for d in drops:
            stamp(frontl, DROPS[d[4]], d[0] - 1, d[1] - 1, DROP_COL)
        out = back
        for layer in (mid, frontl):
            m = layer[..., 3] > 0
            out[m] = layer[m]
        layers.append(out)
        if path is not None and f in KEYS:
            prev_path = path
    return layers


# ------------------------------------------------------------------ conferência e exportação
def main():
    fr, CW, CH, AX, d = pickle.load(open('/tmp/v2/chicote_poses.pkl', 'rb'))
    PADL, PADT, PADR, PADB = 90, 95, 150, 10
    H, W = CH + PADT + PADB, CW + PADL + PADR
    layers = sequence((H, W), (PADL, PADT))
    tiles, gif = [], []
    for pose, ef, dur in TIMELINE:
        canvas = np.zeros((H, W, 4), np.uint8)
        canvas[PADT:PADT + CH, PADL:PADL + CW] = fr[pose]
        img = Image.new('RGBA', (W, H), (40, 44, 60, 255))
        img.alpha_composite(Image.fromarray(canvas))
        if ef is not None:
            img.alpha_composite(Image.fromarray(layers[ef]))
        crop = img.crop((0, 20, W, H))
        tiles.append(crop)
        big = crop.resize((crop.width * 3, crop.height * 3), Image.NEAREST).convert('RGB')
        gif.append((big.convert('P', palette=Image.ADAPTIVE, colors=255, dither=Image.NONE), int(round(dur * 1000))))
    cols = 6
    tw, th = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * tw, rows * th), (40, 44, 60, 255))
    for i, t in enumerate(tiles):
        sheet.alpha_composite(t, ((i % cols) * tw, (i // cols) * th))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save('/tmp/v2/chicote_efeito.png')
    gif[0][0].save('/tmp/v2/chicote_efeito.gif', save_all=True, append_images=[g for g, _ in gif[1:]],
                   duration=[t for _, t in gif], loop=0)
    # comprimento de cada quadro (conferência: tem que ser L em todos, menos nos dois primeiros)
    print('comprimentos:', [round(KEYS[f].get('len', L)) for f in sorted(KEYS)])


def export(CW=209, CH=133, d=1.9):
    PADL, PADT, PADR, PADB = 100, 110, 170, 30
    H, W = CH + PADT + PADB, CW + PADL + PADR
    layers = sequence((H, W), (PADL, PADT))
    crops = []
    for f, layer in enumerate(layers):
        a = layer[..., 3] > 0
        ys, xs = np.nonzero(a)
        assert xs.min() > 0 and ys.min() > 0 and xs.max() < W - 1 and ys.max() < H - 1, 'efeito saiu da margem (quadro %d)' % f
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        crops.append((layer[y0:y1, x0:x1], int(x0 - PADL), int(y0 - PADT)))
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
