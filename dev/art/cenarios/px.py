"""Ferramentas de pixel art usadas pelos scripts de cenário (um por arena) desta pasta.

Tudo é desenhado no tamanho final, sem suavização nem redimensionamento: cada pixel sai do jeito
que vai aparecer no jogo. Gradientes usam pontilhado ordenado (Bayer) entre poucas cores.

Medidas comuns das arenas (ver Game.stageArt em js/levels/arena.js):
  W, H      camadas de 512 x 192 (a arena tem 512 px; a câmera mostra de 256 a 320 de largura)
  LIP       12 linhas de chão acima da linha dos pés (a base das camadas fica nessa linha)
  HORIZON   40 px da linha dos pés ao ponto de fuga
  chão      FLOOR_W x FLOOR_H; a linha i anda na velocidade s = (HORIZON - LIP + i + 0.5) / HORIZON
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'backgrounds')
W, H = 512, 192
LIP, HORIZON = 12, 40
FLOOR_W, FLOOR_H = 960, 48

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 + 1 / 32.0


def col(c, a=255):
    if isinstance(c, tuple):
        return c if len(c) == 4 else (c[0], c[1], c[2], a)
    c = c.lstrip('#')
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


def new(w=W, h=H, fill=None):
    return Image.new('RGBA', (w, h), col(fill) if fill else (0, 0, 0, 0))


def draw(img):
    d = ImageDraw.Draw(img)
    d.fontmode = '1'
    return d


def mix(a, b, t):
    a, b = col(a), col(b)
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (255,)


def ramp(colors, n):
    """n cores espalhadas por uma lista de cores-chave."""
    out = []
    for i in range(n):
        u = i / max(1, n - 1) * (len(colors) - 1)
        k = min(len(colors) - 2, int(u))
        out.append(mix(colors[k], colors[k + 1], u - k))
    return out


def vgrad(img, y0, y1, colors, x0=0, x1=None, power=1.0):
    """Degradê vertical com pontilhado entre as cores da lista (de cima para baixo)."""
    x1 = img.width if x1 is None else x1
    a = np.array(img)
    cols = np.array([col(c) for c in colors], np.uint8)
    n = len(cols)
    ys = np.arange(y0, y1)
    u = ((ys - y0) / max(1, y1 - y0 - 1)) ** power * (n - 1)
    xs = np.arange(x0, x1)
    th = BAYER[ys[:, None] % 4, xs[None, :] % 4]
    base = np.floor(u)[:, None]
    idx = np.clip(base + ((u[:, None] - base) > th), 0, n - 1).astype(int)
    a[y0:y1, x0:x1] = cols[idx]
    return Image.fromarray(a, 'RGBA')


def dither_fill(img, box, c1, c2, amount):
    """Mistura c2 sobre c1 num retângulo com pontilhado (amount 0..1)."""
    x0, y0, x1, y1 = box
    a = np.array(img)
    ys, xs = np.mgrid[y0:y1, x0:x1]
    on = BAYER[ys % 4, xs % 4] < amount
    a[y0:y1, x0:x1] = np.where(on[..., None], np.array(col(c2), np.uint8), np.array(col(c1), np.uint8))
    return Image.fromarray(a, 'RGBA')


def speckle(img, box, colors, density, seed=1, only=None):
    """Pintinhas soltas (textura). only: cor (r,g,b,a) em que as pintas podem cair."""
    x0, y0, x1, y1 = box
    rng = np.random.RandomState(seed)
    a = np.array(img)
    reg = a[y0:y1, x0:x1]
    r = rng.rand(y1 - y0, x1 - x0)
    pick = rng.randint(0, len(colors), (y1 - y0, x1 - x0))
    on = r < density
    on &= reg[..., 3] > 0
    if only is not None:
        on &= (reg == np.array(col(only), np.uint8)).all(axis=-1)
    cols = np.array([col(c) for c in colors], np.uint8)
    reg[on] = cols[pick[on]]
    return Image.fromarray(a, 'RGBA')


def fog(img, color, amount, y0=0, y1=None):
    """Perspectiva aérea: puxa as cores para a cor do ar (mesma quantia em tudo: não borra)."""
    a = np.array(img).astype(float)
    y1 = img.height if y1 is None else y1
    c = np.array(col(color)[:3], float)
    a[y0:y1, :, :3] = a[y0:y1, :, :3] * (1 - amount) + c * amount
    return Image.fromarray(a.round().astype(np.uint8), 'RGBA')


def desat(img, amount):
    a = np.array(img).astype(float)
    g = a[..., :3].mean(axis=-1, keepdims=True)
    a[..., :3] = a[..., :3] * (1 - amount) + g * amount
    return Image.fromarray(a.round().astype(np.uint8), 'RGBA')


def tone(img, mul=(1, 1, 1), add=(0, 0, 0)):
    a = np.array(img).astype(float)
    a[..., :3] = np.clip(a[..., :3] * np.array(mul) + np.array(add), 0, 255)
    return Image.fromarray(a.round().astype(np.uint8), 'RGBA')


def paste(dst, src, x, y):
    dst.alpha_composite(src, (int(x), int(y))) if 0 <= x and 0 <= y else dst.alpha_composite(
        src.crop((max(0, -int(x)), max(0, -int(y)), src.width, src.height)), (max(0, int(x)), max(0, int(y))))
    return dst


def outline(img, color):
    """Contorno de 1 px por fora do desenho."""
    a = np.array(img)
    solid = a[..., 3] > 0
    grow = solid.copy()
    grow[1:] |= solid[:-1]; grow[:-1] |= solid[1:]; grow[:, 1:] |= solid[:, :-1]; grow[:, :-1] |= solid[:, 1:]
    edge = grow & ~solid
    a[edge] = col(color)
    return Image.fromarray(a, 'RGBA')


def hard_alpha(img):
    a = np.array(img)
    a[..., 3] = np.where(a[..., 3] >= 128, 255, 0)
    a[a[..., 3] == 0] = 0
    return Image.fromarray(a, 'RGBA')


def strip(frames):
    w, h = frames[0].size
    s = new(w * len(frames), h)
    for i, f in enumerate(frames):
        s.paste(f, (i * w, 0))
    return s


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    img = hard_alpha(img) if img.mode == 'RGBA' else img
    img.save(os.path.join(OUT, name + '.png'))
    return img


def hash2(x, y):
    h = (x * 374761393 + y * 668265263) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return h ^ (h >> 16)


def floor(tex, w=FLOOR_W, h=FLOOR_H, lip=LIP, horizon=HORIZON):
    """Chão em perspectiva. tex(u, v, i) -> cor, com u = posição lateral no mundo (px, 0 = meio da
    arena, medida na linha dos pés), v = distância para o fundo (0 na linha dos pés, cresce para longe,
    negativa para perto) e i = linha da imagem. Recebe e devolve vetores (uma linha por vez)."""
    a = np.zeros((h, w, 4), np.uint8)
    xs = np.arange(w) - w / 2 + 0.5
    for i in range(h):
        s = (horizon - lip + i + 0.5) / horizon
        u = xs / s
        v = np.full(w, horizon * (1 / s - 1) * 2.2)   # profundidade em px do mundo (o chão é visto bem de lado)
        a[i] = tex(u, v, i)
    return Image.fromarray(a, 'RGBA')


def pick(cols, idx):
    """Vetor de índices -> vetor de cores."""
    return np.array([col(c) for c in cols], np.uint8)[idx]


def review(layers, floor_img, out, view_w=288, cam=0.5, lip=LIP, scale=3, back='#000000', fighters=True):
    """Monta uma prévia de como a arena aparece no jogo (camadas + chão) para revisar sem abrir o jogo."""
    vh = 162
    fy = int(vh * 0.86)
    im = new(view_w, vh, back)
    shift = (cam - 0.5) * (512 - view_w)
    for layer, factor, base in layers:
        x = round((512 - layer.width) / 2 + shift * (1 - factor)) - round((512 - view_w) / 2 + shift)
        paste_any(im, layer, x, fy - base - layer.height)
    if floor_img is not None:
        for i in range(min(floor_img.height, vh - fy + lip)):
            s = (HORIZON - lip + i + 0.5) / HORIZON
            x = round((512 - floor_img.width) / 2 + shift * (1 - s)) - round((512 - view_w) / 2 + shift)
            row = floor_img.crop((0, i, floor_img.width, i + 1))
            paste_any(im, row, x, fy - lip + i)
    im.resize((view_w * scale, vh * scale), Image.NEAREST).save(out)


def paste_any(dst, src, x, y):
    x, y = int(x), int(y)
    sx, sy = max(0, -x), max(0, -y)
    if sx >= src.width or sy >= src.height:
        return
    dst.alpha_composite(src.crop((sx, sy, src.width, src.height)), (max(0, x), max(0, y)))
