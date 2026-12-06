"""Pierre Parrish: transforma o pacote de sprites (src/) em quadros do jogo.

- Tiras pequenas (pierre_parrish_*.png): já são pixel art de verdade (células de 96 px);
  só recorta cada célula.
- Folhas grandes (a_*.png): vieram ampliadas e suaves; cada uma é reduzida pela própria escala
  (a altura em pé de cada folha vira os 56 px da guarda das tiras), com pré-multiplicação do alfa,
  e as cores caem na paleta das tiras (k-means), para tudo ficar com o mesmo acabamento.
- Cada pose vai para uma célula de 84×63 de arte (60×45 do jogo, densidade 1,4) com os pés na última
  linha e o centro do tronco na mesma coluna, para a animação não pular.
"""
import glob
import os

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.cluster.vq import kmeans2

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
DENSITY = 1.4
CW, CH = 112, 77           # célula em pixels de arte (80×55 do jogo): folga para pulo, rasteira e queda
AX, FLOOR = 56, 76         # coluna do tronco e linha dos pés
STAND = 56                 # altura em pé (guarda) em pixels de arte

BIG = {   # folha grande -> (nome, altura em pé dessa folha)
    'walk': 'a_clean_sprite_sheet_png_on_a_transparent_checkerb.png',
    'jab': 'a_clean_sprite_sheet_on_a_transparent_background_s.png',
    'kick': 'a_clean_sprite_sheet_style_image_on_a_transparent.png',
    'combo': 'a_wide_horizontal_sprite_sheet_style_png_on_a_bla.png',
    'hurt': 'a_wide_16_9_ish_horizontal_sprite_sheet_on_a_soli.png',
    'down': 'a_clean_game_sprite_style_pixel_art_sprite_sheet.png',
    'getup': 'a_clear_high_detail_pixel_art_sprite_sheet_on_a_s.png',
    'jump': 'a_clean_high_detail_2d_pixel_retro_sprite_sheet_o.png',
    'block': 'a_clean_transparent_black_background_or_solid_bla.png',
    'sweep': 'a_clean_transparent_png_sprite_sheet_on_a_checkerb.png',
}
SMALL = {
    'idle': 'pierre_parrish_01_parado.png', 'land': 'pierre_parrish_11_aterrissagem.png',
    'crouch': 'pierre_parrish_12_agachado.png', 'airKick': 'pierre_parrish_14_chute_aereo.png',
    'fly': 'pierre_parrish_16_arremessado.png', 'dizzy': 'pierre_parrish_17_tonto.png',
    'win': 'pierre_parrish_18_vitoria.png', 'fio': 'pierre_parrish_19_fio_ceifador.png',
    'punhos': 'pierre_parrish_20_punhos_de_teia_reforcada.png', 'aranha': 'pierre_parrish_21_transformacao_aracnidea.png',
}


def load(name):
    a = np.array(Image.open(os.path.join(SRC, name)).convert('RGBA'))
    return a


def components(a, min_h=20, gap=3):
    op = a[..., 3] > 100
    lab, n = ndimage.label(ndimage.binary_dilation(op, iterations=gap))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl[0].stop - sl[0].start < min_h:
            continue
        sub = a[sl].copy()
        sub[lab[sl] != i + 1] = 0
        out.append((sl[1].start, sub))
    out.sort(key=lambda t: t[0])
    return [s for _, s in out]


def split_eight(a, want=8):
    """Separa os 8 quadros de uma folha larga pelas colunas vazias; se dois quadros se encostam
    (pé esticado tocando o vizinho), corta o bloco largo na coluna com menos pixels do meio dele."""
    op = a[..., 3] > 100
    col = op.sum(0)
    blocks, x = [], 0
    W = op.shape[1]
    while x < W:
        if col[x] == 0:
            x += 1; continue
        x0 = x
        while x < W and col[x] > 0: x += 1
        if x - x0 > 25:
            blocks.append([x0, x])
    while len(blocks) < want:
        i = max(range(len(blocks)), key=lambda k: blocks[k][1] - blocks[k][0])
        x0, x1 = blocks[i]
        lo, hi = x0 + int((x1 - x0) * 0.3), x0 + int((x1 - x0) * 0.7)
        cut = lo + int(np.argmin(col[lo:hi]))
        blocks[i:i + 1] = [[x0, cut], [cut, x1]]
    out = []
    for x0, x1 in blocks:
        sub = a[:, x0:x1].copy()
        sub[sub[..., 3] <= 100] = 0
        ys = np.nonzero((sub[..., 3] > 0).any(1))[0]
        out.append(sub[ys.min():ys.max() + 1])
    return out


def small_frames(name):
    a = load(name)
    cells = []
    for x in range(0, a.shape[1], 96):
        c = a[:, x:x + 96].copy()
        if (c[..., 3] > 100).any():
            cells.append(c)
    return cells


def downscale(img, f):
    a = img.astype(float)
    a[..., :3] *= a[..., 3:4] / 255.0
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    w, h = max(1, round(im.width * f)), max(1, round(im.height * f))
    s = np.array(im.resize((w, h), Image.LANCZOS)).astype(float)
    al = s[..., 3:4]
    rgb = np.where(al > 0, s[..., :3] * 255.0 / np.maximum(al, 1), 0)
    return np.concatenate([np.clip(rgb, 0, 255), al], -1)


def palette(k=40):
    px = []
    for n in SMALL.values():
        a = load(n)
        px.append(a[a[..., 3] > 200][:, :3])
    px = np.concatenate(px).astype(float)
    cent, _ = kmeans2(px, k, minit='++', seed=7)
    return cent


def quantize(img, pal):
    out = np.zeros(img.shape[:2] + (4,), np.uint8)
    m = img[..., 3] >= 120
    px = img[m][:, :3]
    d = ((px[:, None, :] - pal[None]) ** 2).sum(-1)
    out[m, :3] = pal[d.argmin(1)].astype(np.uint8)
    out[m, 3] = 255
    return out


def tidy(img):
    """Tira ilhas pequenas (1-3 px) e pixels isolados de cor parecida com os vizinhos."""
    op = img[..., 3] > 0
    lab, n = ndimage.label(op)
    if n > 1:
        sizes = ndimage.sum(op, lab, range(1, n + 1))
        keep = sizes.max()
        for i, s in enumerate(sizes):
            if s <= 3 and s < keep:
                img[lab == i + 1] = 0
    return img


def torso_x(img):
    """Coluna do tronco: faixa do peito (de 15% a 45% da altura, a partir do alto da figura), afinada
    para tirar braços esticados; pernas esticadas (chute, rasteira) ficam fora da faixa."""
    op = img[..., 3] > 0
    ys, xs = np.nonzero(op)
    top, h = ys.min(), ys.max() - ys.min() + 1
    band = np.zeros_like(op)
    band[top + int(h * 0.18):top + int(h * 0.48)] = True
    core = ndimage.binary_erosion(op, iterations=3) & band
    if core.sum() < 8:
        core = op & band
    lab, n = ndimage.label(core)
    if n > 1:
        sizes = ndimage.sum(core, lab, range(1, n + 1))
        core = lab == (np.argmax(sizes) + 1)
    return np.nonzero(core)[1].mean()


def head_x(img):
    """Coluna da cabeça: alto da figura (15% de cima), sem o cabelo solto das pontas."""
    op = img[..., 3] > 0
    ys, xs = np.nonzero(op)
    top, h = ys.min(), ys.max() - ys.min() + 1
    m = op.copy(); m[:top] = False; m[top + max(4, int(h * 0.16)):] = False
    m = ndimage.binary_erosion(m, iterations=1) | (m & ~ndimage.binary_erosion(m, iterations=1) & False)
    if m.sum() < 4:
        m = op.copy(); m[top + max(4, int(h * 0.16)):] = False
    return np.nonzero(m)[1].mean()


def sheet_centers(frames):
    """Para uma animação inteira: cada quadro vai pela cabeça, com o deslocamento cabeça→tronco medido
    no primeiro quadro (a guarda). Assim chutes e socos não empurram o corpo para os lados."""
    off = torso_x(frames[0]) - head_x(frames[0])
    return [head_x(f) + off for f in frames]


def drop_bits(img, frac=0.06):
    """Tira pedaços soltos (sobras do quadro vizinho, sombra no chão) menores que frac do corpo."""
    op = img[..., 3] > 0
    lab, n = ndimage.label(op, structure=np.ones((3, 3)))
    if n > 1:
        sizes = ndimage.sum(op, lab, range(1, n + 1))
        for i, sz in enumerate(sizes):
            if sz < frac * sizes.max():
                img[lab == i + 1] = 0
    return img


def place(img, ground=True, dx=0, dy=0, cx=None):
    img = drop_bits(img.copy())
    op = img[..., 3] > 0
    ys, xs = np.nonzero(op)
    out = np.zeros((CH, CW, 4), np.uint8)
    cx = torso_x(img) if cx is None else cx
    ox = int(round(AX - cx)) + dx
    oy = (FLOOR - ys.max()) + dy if ground else dy
    for y, x in zip(ys, xs):
        Y, X = y + oy, x + ox
        if 0 <= Y < CH and 0 <= X < CW:
            out[Y, X] = img[y, x]
    return out


def big_frames(key, pal):
    a = load(BIG[key])
    comps = components(a, min_h=60, gap=4)
    stand = max(np.nonzero(c[..., 3] > 100)[0].ptp() + 1 if hasattr(np, 'ptp') else 0 for c in comps[:1]) if False else None
    hs = sorted(int((c[..., 3] > 100).any(1).sum()) for c in comps)
    stand_h = hs[-1] if key in ('walk', 'jab', 'kick', 'combo', 'hurt', 'block') else None
    return comps, hs


def all_frames():
    """Devolve {animação: [quadros na célula do jogo]} e a lista das poses cruas (para conferir)."""
    pal = palette()
    out = {}
    # escala de cada folha grande: a pose em pé mais alta dela vira STAND px
    for key, name in BIG.items():
        a = load(name)
        comps = components(a, min_h=60, gap=4)
        if key in ('walk', 'jab', 'kick', 'combo'):
            comps = split_eight(a)
        hs = [int((c[..., 3] > 100).any(1).sum()) for c in comps]
        ref = {'down': hs[0], 'getup': hs[-1], 'jump': max(hs), 'sweep': hs[0]}.get(key, int(np.median(hs)))
        f = STAND / ref
        frames = []
        for c in comps:
            q = tidy(quantize(downscale(c, f), pal))
            frames.append(q)
        out[key] = frames
    for key, name in SMALL.items():
        frames = []
        for c in small_frames(name):
            ys, xs = np.nonzero(c[..., 3] > 0)
            c = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            c = c.copy(); c[c[..., 3] < 128] = 0; c[c[..., 3] > 0, 3] = 255
            frames.append(c)
        out[key] = frames
    return out
