"""VERSÃO ANTIGA (sem a cuia): o Madara atual sai do build_v2.py; rodar este volta as folhas antigas.

Madara (personagem de teste): folhas do ChatGPT (src/sprites, 1536×1024, grade 6×4 de 256 px,
fundo magenta) → assets/sprites/madara.png + js/sprites-madara.js; e o retrato grande da seleção
(src/rosto_madara.png) → assets/retratos/madara.png.

Passos
- Chroma key do magenta com alfa estimado pela distância à cor do fundo e "despill" nas bordas
  (a mistura com o magenta sai da cor antes de reduzir).
- Redução 2× por média com alfa pré-multiplicado (as folhas vieram suaves, ~2 px por pixel de arte),
  alfa binário e paleta única de 40 cores para todos os quadros: pixel art nítida e consistente.
- Quadros separados por componentes (um desenho que passa para a célula vizinha continua inteiro).
- Alinhamento: a 1ª pose de cada animação fica pelo meio dos pés; as outras se encaixam nela pela
  parte de cima do corpo (cabeça e tronco), para a animação não "pular". Pés sempre na última linha.
  Queda, caído e levantar ficam centrados pela caixa do desenho.
- Âncora no meio da célula (o espelhamento do jogo vira o desenho em volta dela).

  python3 dev/art/madara/build.py          gera tudo
  python3 dev/art/madara/build.py prev     só as folhas de conferência em /tmp/madara_*.png
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SHEETS = ['01_movimento', '02_defesa_reacao', '03_golpes_basicos', '04_golpes_extras_apresentacao']
MAG = np.array([251.0, 3.0, 250.0])
STAND_UNITS = 62.0        # altura em pé no jogo (bem maior que os antigos, de 34 a 44: é a escala do KUROZ)
OUTLINE = np.array([22.0, 5.0, 10.0])   # cor do contorno escuro do personagem
COLORS = 40
COLS = 10                 # colunas da folha final

# animação -> lista de (folha, linha, coluna), numeração a partir de 1 como no LEIA-ME
PLAN = {
    'idle': [(1, 1, c) for c in range(1, 7)],
    'stance': [(1, 2, c) for c in range(1, 7)],
    'walk': [(1, 3, c) for c in range(1, 7)] + [(1, 4, 1), (1, 4, 2)],
    'jumpAll': [(1, 4, c) for c in range(3, 7)],          # impulso, subindo, topo, caindo
    'crouchAll': [(2, 1, 1), (2, 1, 2)],                  # começando a agachar, agachado
    'block': [(2, 1, 3)],
    'crouchBlock': [(2, 1, 4)],
    'hurtAll': [(2, 2, 1), (2, 2, 2), (2, 2, 3)],
    'down': [(2, 3, c) for c in range(1, 7)],             # arremessado, caindo, caído, levantando ×3
    'dizzy': [(2, 4, c) for c in range(1, 5)],
    'jab': [(3, 1, c) for c in range(2, 6)],              # C4 = braço esticado
    'cross': [(3, 2, c) for c in range(1, 6)],            # C4 = soco esticado
    'kick': [(3, 3, c) for c in range(2, 7)],             # C4 = perna esticada
    'airKick': [(3, 4, c) for c in range(2, 6)],          # C4 = perna esticada
    'sweep': [(4, 1, c) for c in range(1, 7)],            # C4 = perna esticada
    'grab': [(4, 2, c) for c in range(1, 6)],             # C5 = braços esticados
    'win': [(4, 3, c) for c in range(1, 7)],
    'intro': [(4, 4, c) for c in range(1, 7)],
}
BBOX_CENTER = {'down'}    # sem pés no chão: centra pela caixa
# pés plantados: cada quadro alinhado pelo meio dos pés (antes, alinhar pelo tronco fazia os pés
# escorregarem: até 24 px no tonto, 8–10 px no jab e no direto)
FEET_ALIGN = {'idle', 'stance', 'dizzy', 'jab', 'cross', 'hurtAll', 'crouchAll', 'block', 'crouchBlock', 'grab', 'win', 'intro'}
# andar: os pés mudam de lugar a cada quadro; alinha pelo quadril (faixa da cintura), para o corpo não sambar
HIPS_ALIGN = {'walk'}
# deslocamento vertical (px da arte, negativo = para cima): o quadro encolhido do pulo ficava com os pés
# no chão do quadro e o corpo "caía" 27 px no alto do pulo; sobe para o centro do corpo seguir a curva
DY = {(1, 4, 5): -27}


# ------------------------------------------------------------------ folha → arte reduzida
def spill(rgb):
    """Quanto de magenta tem a cor (R e B altos com G muito baixo); o roxo do cabelo fica abaixo do limite."""
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return np.minimum(R, B) - G - 0.35 * np.maximum(R, B)


def key_sheet(path):
    src = Image.open(path)
    if src.mode in ('RGBA', 'LA', 'P') and np.array(src.convert('RGBA'))[..., 3].min() < 255:
        # PNG já sem fundo: usa o alfa da imagem
        rgba = np.array(src.convert('RGBA')).astype(np.float64)
        fg, alpha = rgba[..., :3], rgba[..., 3] / 255.0
    else:
        a = np.array(src.convert('RGB')).astype(np.float64)
        d = np.sqrt(((a - MAG) ** 2).sum(2))
        alpha = np.clip((d - 60.0) / (170.0 - 60.0), 0, 1)
        # tira a cor do fundo das bordas: c = a·fg + (1-a)·M  →  fg = (c - (1-a)·M) / a
        with np.errstate(divide='ignore', invalid='ignore'):
            fg = (a - (1 - alpha[..., None]) * MAG) / np.maximum(alpha[..., None], 1e-6)
        fg = np.clip(np.nan_to_num(fg), 0, 255)
        # contorno misturado com o magenta (escuro e roxo, verde quase zero): volta a ser contorno;
        # quanto mais rosa, mais transparente (a parte rosa era fundo)
        bad = (spill(a) > 5) & (alpha > 0)
        t = np.clip((a[..., 0] - OUTLINE[0]) / (MAG[0] - OUTLINE[0]), 0, 1)
        fg[bad] = OUTLINE
        alpha = np.where(bad, alpha * (1 - t), alpha)
    # redução 2× com pré-multiplicação
    H, W = alpha.shape
    pm = fg * alpha[..., None]
    pm2 = pm.reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3))
    a2 = alpha.reshape(H // 2, 2, W // 2, 2).mean((1, 3))
    with np.errstate(divide='ignore', invalid='ignore'):
        rgb = np.clip(np.nan_to_num(pm2 / np.maximum(a2[..., None], 1e-6)), 0, 255)
    op = a2 >= 0.5
    # o que ainda tiver tom de magenta depois de reduzir vira contorno
    rgb[op & (spill(rgb) > 5)] = OUTLINE
    out = np.zeros((H // 2, W // 2, 4), np.uint8)
    out[..., :3] = rgb.round().astype(np.uint8)
    out[..., 3] = op * 255
    return out


def split_cells(art, cell=128):
    """Quadros da folha: componentes ligados (com folga de 2 px), cada um na célula do seu centro."""
    op = art[..., 3] > 0
    lab, n = ndimage.label(ndimage.binary_dilation(op, iterations=2))
    cells = {}
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        m = (lab[sl] == i) & op[sl]
        if m.sum() < 25:          # sujeira
            continue
        ys, xs = np.nonzero(m)
        cy, cx = sl[0].start + ys.mean(), sl[1].start + xs.mean()
        key = (int(cy // cell) + 1, int(cx // cell) + 1)
        cells.setdefault(key, []).append((sl, m))
    out = {}
    for key, parts in cells.items():
        y0 = min(s[0].start for s, _ in parts); y1 = max(s[0].stop for s, _ in parts)
        x0 = min(s[1].start for s, _ in parts); x1 = max(s[1].stop for s, _ in parts)
        img = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        for s, m in parts:
            sub = art[s].copy()
            sub[~m] = 0
            dst = img[s[0].start - y0:s[0].stop - y0, s[1].start - x0:s[1].stop - x0]
            dst[m] = sub[m]
        out[key] = img
    return out


# ------------------------------------------------------------------ alinhamento
def feet_center(img):
    """Meio dos pés: centro das colunas ocupadas nas últimas linhas do desenho."""
    op = img[..., 3] > 0
    h = op.shape[0]
    band = op[max(0, h - max(4, h // 9)):]
    xs = np.nonzero(band.any(0))[0]
    return (xs.min() + xs.max() + 1) / 2


def hips_center(img, h_stand):
    """Meio do quadril: centro de massa da faixa da cintura (35–55% da altura em pé, a partir do topo)."""
    op = img[..., 3] > 0
    top = np.nonzero(op.any(1))[0].min()
    band = op[top + int(h_stand * 0.35):top + int(h_stand * 0.55)]
    xs = np.nonzero(band)[1]
    return float(xs.mean()) if len(xs) else feet_center(img)


def upper(img, h_stand):
    """Máscara da parte de cima do corpo (cabeça e tronco), alinhada pelo pé (linha de baixo = chão)."""
    op = img[..., 3] > 0
    top = np.nonzero(op.any(1))[0].min()
    return op[top:top + int(h_stand * 0.42)], top


def register(img, ref, ref_ax, h_stand):
    """Desloca img para casar a parte de cima do corpo com a da ref; devolve a âncora x em img."""
    a, ta = upper(img, h_stand)
    b, tb = upper(ref, h_stand)
    best, bx = -1, 0
    H = min(a.shape[0], b.shape[0])
    a, b = a[:H], b[:H]
    for dx in range(-40, 41):
        # img deslocada de dx em relação à ref: coluna x de img ↔ x + dx da ref
        x0 = max(0, -dx); x1 = min(a.shape[1], b.shape[1] - dx)
        if x1 <= x0:
            continue
        inter = (a[:, x0:x1] & b[:, x0 + dx:x1 + dx]).sum()
        union = a.sum() + b.sum() - inter
        s = inter / max(1, union)
        if s > best:
            best, bx = s, dx
    return ref_ax - bx


def place(img, ax, CW, CH, AX, dy=0):
    """Põe o desenho numa célula CW×CH com a âncora em AX e os pés na última linha (dy: sobe/desce)."""
    op = img[..., 3] > 0
    ys = np.nonzero(op.any(1))[0]
    img = img[:ys.max() + 1]
    cell = np.zeros((CH, CW, 4), np.uint8)
    h, w = img.shape[:2]
    ox = int(round(AX - ax))
    oy = CH - h + int(dy)
    sx0, sy0 = max(0, -ox), max(0, -oy)
    dx0, dy0 = max(0, ox), max(0, oy)
    ww, hh = min(w - sx0, CW - dx0), min(h - sy0, CH - dy0)
    if ww > 0 and hh > 0:
        cell[dy0:dy0 + hh, dx0:dx0 + ww] = img[sy0:sy0 + hh, sx0:sx0 + ww]
    return cell


def quantize(cells):
    """Uma paleta para todos os quadros (sem pontilhado)."""
    big = np.concatenate([c.reshape(-1, 4) for c in cells])
    op = big[:, 3] > 0
    px = big[op][:, :3]
    strip = Image.fromarray(px.reshape(-1, 1, 3))
    q = strip.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:COLORS * 3]).reshape(-1, 3)
    out = []
    for c in cells:
        o = c.copy()
        m = o[..., 3] > 0
        if m.any():
            pix = o[m][:, :3].astype(np.int32)
            d = ((pix[:, None, :] - pal[None, :, :]) ** 2).sum(2)
            o[..., :3][m] = pal[d.argmin(1)].astype(np.uint8)
        out.append(o)
    return out


# ------------------------------------------------------------------ montagem
def build(preview=False):
    frames = {}
    for i, name in enumerate(SHEETS, 1):
        art = key_sheet(os.path.join(SRC, 'sprites', name + '.png'))
        for (r, c), img in split_cells(art).items():
            frames[(i, r, c)] = img
    stand = frames[(1, 2, 1)]
    h_stand = int((stand[..., 3] > 0).any(1).sum())
    idle_h = int((frames[(1, 1, 1)][..., 3] > 0).any(1).sum())
    density = round(round(idle_h / STAND_UNITS / 0.05) * 0.05, 2)   # 1.9, não 1.9000000000000001
    # âncora x de cada quadro
    anchors = {}
    for anim, refs in PLAN.items():
        first = frames[refs[0]]
        for k, ref in enumerate(refs):
            img = frames[ref]
            if anim in BBOX_CENTER:
                op = img[..., 3] > 0
                xs = np.nonzero(op.any(0))[0]
                anchors[ref] = (xs.min() + xs.max() + 1) / 2
            elif anim in FEET_ALIGN:
                anchors[ref] = feet_center(img)
            elif anim in HIPS_ALIGN:
                # quadril no mesmo lugar do primeiro quadro (que fica com os pés centrados)
                anchors[ref] = hips_center(img, h_stand) - (hips_center(first, h_stand) - feet_center(first))
            elif k == 0:
                anchors[ref] = feet_center(img)
            else:
                anchors[ref] = register(img, first, anchors[refs[0]], h_stand)
    # célula comum
    left = right = up = 0
    for ref, img in frames.items():
        if ref not in anchors:
            continue
        op = img[..., 3] > 0
        xs = np.nonzero(op.any(0))[0]
        ys = np.nonzero(op.any(1))[0]
        left = max(left, anchors[ref] - xs.min())
        right = max(right, xs.max() + 1 - anchors[ref])
        up = max(up, ys.max() + 1 - ys.min() - DY.get(ref, 0))
    half = int(np.ceil(max(left, right))) + 2
    # tamanho da célula em px do jogo precisa ser exato: arredonda para múltiplo que a densidade divida
    CW, CH = 2 * half, int(np.ceil(up)) + 2
    while abs(CW / density - round(CW / density, 2)) > 1e-9:
        CW += 1
    while abs(CH / density - round(CH / density, 2)) > 1e-9:
        CH += 1
    AX = CW / 2
    order, index, cells = [], {}, []
    for anim, refs in PLAN.items():
        idx = []
        for ref in refs:
            if ref not in index:
                index[ref] = len(cells)
                cells.append(place(frames[ref], anchors[ref], CW, CH, AX, DY.get(ref, 0)))
            idx.append(index[ref])
        order.append((anim, idx))
    cells = quantize(cells)
    # pixels soltos (1–2 px separados do desenho, sobras do recorte da folha) somem
    for c in cells:
        op = c[..., 3] > 0
        lab, n = ndimage.label(op, structure=np.ones((3, 3)))
        if n > 1:
            sz = ndimage.sum(op, lab, range(1, n + 1))
            for i, v in enumerate(sz, 1):
                if v <= 2:
                    c[lab == i] = 0
    rows = (len(cells) + COLS - 1) // COLS
    sheet = np.zeros((rows * CH, COLS * CW, 4), np.uint8)
    for k, c in enumerate(cells):
        r, col = divmod(k, COLS)
        sheet[r * CH:(r + 1) * CH, col * CW:(col + 1) * CW] = c
    I = dict(order)
    info = {'density': density, 'cell': (CW, CH), 'frames': len(cells), 'stand_px': h_stand, 'idle_px': idle_h}
    if preview:
        big = Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST)
        bg = Image.new('RGBA', big.size, (40, 44, 60, 255))
        bg.alpha_composite(big)
        bg.save('/tmp/madara_sheet.png')
        print(info)
        return cells, I, info
    save_indexed(sheet, os.path.join(ROOT, 'assets', 'sprites', 'madara.png'))
    write_def(cells, I, CW, CH, AX, density)
    portrait()
    sombra(sheet, CW, CH)
    print(info)
    return cells, I, info


def save_indexed(rgba, path):
    """PNG com paleta (as 40 cores + transparente): bem menor que RGBA, pixels idênticos."""
    op = rgba[..., 3] > 0
    cols, inv = np.unique(rgba[op][:, :3], axis=0, return_inverse=True)
    assert len(cols) < 256
    idx = np.full(op.shape, len(cols), np.uint8)
    idx[op] = inv.ravel()
    im = Image.fromarray(idx, 'P')
    im.putpalette(list(cols.ravel()) + [0, 0, 0])
    im.save(path, optimize=True, transparency=len(cols))


def reach(cell, AX, density):
    """Até onde o desenho vai para a frente da âncora, em px do jogo."""
    xs = np.nonzero((cell[..., 3] > 0).any(0))[0]
    return (xs.max() + 1 - AX) / density


def height_at(cell, density):
    """Altura (px do jogo, negativa para cima a partir dos pés) do pixel mais à frente: caixa do golpe."""
    op = cell[..., 3] > 0
    xs = np.nonzero(op.any(0))[0]
    col = op[:, xs.max() - 2:xs.max() + 1].any(1)
    ys = np.nonzero(col)[0]
    return ((ys.mean()) - cell.shape[0]) / density


def head_box(cell, density, frame):
    """Recorte do rosto para o HUD: quadrado em volta da cabeça na pose de guarda."""
    op = cell[..., 3] > 0
    ys = np.nonzero(op.any(1))[0]
    top = ys.min()
    hh = int((ys.max() - top) * 0.2)
    xs = np.nonzero(op[top:top + hh].any(0))[0]
    size = max(hh, xs.max() - xs.min()) * 1.0
    cx = (xs.min() + xs.max()) / 2
    return {'frame': frame, 'x': round((cx - size / 2) / density, 1), 'y': round(top / density, 1), 'size': round(size / density, 1)}


def write_def(cells, I, CW, CH, AX, d):
    fw, fh = round(CW / d, 4), round(CH / d, 4)
    r = lambda name, k: round(reach(cells[I[name][k]], AX, d), 1)
    hy = lambda name, k: round(height_at(cells[I[name][k]], d), 1)

    def hit(name, k, w0, h, y=None, down=None, **kw):
        # comprimento pelo desenho; altura em volta do punho/pé desenhado. down: a caixa desce até essa
        # altura (os lutadores antigos são menores: golpe alto do Madara ainda pega neles)
        if y is None:
            y = round(hy(name, k) - h / 2, 1)
        if down is not None:
            h = round(down - y, 1)
        return dict({'frame': k, 'x': 2, 'y': y, 'w': max(w0, round(r(name, k) - 2, 1)), 'h': h}, **kw)

    J, C, K, A, S = I['jump' + 'All'], I['crouchAll'], I['kick'], I['airKick'], I['sweep']
    Id, Wk = I['idle'], I['walk']
    # parado: respiração de ida e volta com os quadros parecidos (o 3º olhava para cima e o 5º para baixo:
    # piscavam a cabeça a cada volta)
    idle = [Id[0], Id[1], Id[3], Id[5], Id[3], Id[1]]
    # andar: passo e perna no ar alternados (a folha vinha passo, ar, passo, passo, ar, ar, passo, passo)
    walk = [Wk[0], Wk[4], Wk[3], Wk[1], Wk[6], Wk[5]]
    anims = {
        'idle': {'frames': idle, 'fps': 5},
        'stance': {'frames': I['stance'], 'fps': 7},
        'walk': {'frames': walk, 'fps': 10},
        'walkBack': {'frames': walk[::-1], 'fps': 11},
        'jump': {'frames': J[1:3], 'durations': [0.14, 1], 'loop': False},
        'fall': {'frames': J[3:4], 'fps': 1},
        'land': {'frames': [J[0], I['stance'][0]], 'durations': [0.08, 0.06], 'loop': False},
        'crouch': {'frames': C[0:2], 'durations': [0.05, 1], 'loop': False},   # desce em 2 quadros
        'block': {'frames': I['block'], 'fps': 1},
        'crouchBlock': {'frames': I['crouchBlock'], 'fps': 1},
        'hurt': {'frames': I['hurtAll'][0:1], 'fps': 1},
        'hurtHeavy': {'frames': I['hurtAll'][1:2], 'fps': 1},
        # arremessado e depois caindo (em laço os dois ficavam piscando entre as poses)
        'knockFly': {'frames': I['down'][0:2], 'durations': [0.18, 1], 'loop': False},
        'lie': {'frames': I['down'][2:3], 'fps': 1},
        'getup': {'frames': I['down'][3:6], 'durations': [0.14, 0.12, 0.1], 'loop': False},
        'dizzy': {'frames': I['dizzy'], 'fps': 5},
        # golpes: o quadro esticado (índice 2 do jab/kick/cross/sweep, 1 do airKick) é o que acerta
        'jab': {'frames': I['jab'], 'durations': [0.04, 0.04, 0.08, 0.08], 'loop': False,
                'hit': hit('jab', 2, 24, 16, down=-12, damage=5, knockback=70)},
        # o 1º quadro da folha vinha de frente para a câmera (pulava do 3/4 da guarda): fica de fora
        'cross': {'frames': I['cross'][1:], 'durations': [0.05, 0.05, 0.09, 0.1], 'loop': False, 'lunge': 50,
                  'hit': dict(hit('cross', 3, 26, 18, down=-12, damage=7, knockback=120, heavy=True), frame=2)},
        'kick': {'frames': K, 'durations': [0.04, 0.05, 0.1, 0.08, 0.09], 'loop': False, 'lunge': 95,
                 'hit': hit('kick', 2, 30, 20, down=-12, damage=10, knockback=160, heavy=True, launch=True)},
        'airKick': {'frames': A[1:4], 'durations': [0.06, 0.2, 0.1], 'loop': False,
                    'hit': dict(hit('airKick', 2, 26, 34, damage=8, knockback=120, heavy=True, lastFrame=2, sweep=True), frame=1)},
        'sweep': {'frames': S[1:6], 'durations': [0.05, 0.06, 0.12, 0.08, 0.1], 'loop': False,
                  'hit': dict(hit('sweep', 3, 30, 12, -12, damage=8, knockback=110, heavy=True, launch=True, trip=True, low=True), frame=2)},
        'grab': {'frames': I['grab'][3:5], 'durations': [0.08, 0.3], 'loop': False},
        'win': {'frames': I['win'][0:4] + I['win'][4:6], 'durations': [0.15, 0.15, 0.2, 0.5, 0.25, 0.6]},
        'intro': {'frames': I['intro'], 'durations': [0.15, 0.12, 0.15, 0.3, 0.3, 0.2], 'loop': False},
        # sem super nem domínio (personagem de teste): poses de reserva caso algo peça
        'superPose': {'frames': I['win'][4:6], 'fps': 6},
        'domain': {'frames': I['win'][5:6], 'fps': 1},
    }
    # (hit mede o alcance no quadro da folha; a animação começa um quadro depois no airKick e na rasteira,
    #  por isso o índice medido é um a mais que o 'frame' da animação)
    d_ = {'image': 'madara', 'frameWidth': fw, 'frameHeight': fh, 'density': d,
          'anchor': {'x': round(fw / 2, 4), 'y': fh}, 'animations': anims}
    js = ('/*\n * Madara (personagem de teste; folhas do ChatGPT convertidas por dev/art/madara/build.py).\n'
          ' * GERADO — não edite à mão: mude o PLAN ou os golpes em build.py e rode o script.\n */\n'
          'window.Game = window.Game || {};\nGame.sprites = Game.sprites || {};\n'
          'Game.sprites.madara = ' + json.dumps(d_, ensure_ascii=False) + ';\n'
          '/* rosto do HUD (recalculado a cada build) */\n'
          'if (Game.characters && Game.characters.madara) Game.characters.madara.portrait = '
          + json.dumps(head_box(cells[I['stance'][0]], d, I['stance'][0])) + ';\n'
          '/* Sombra (personagem de teste): o Madara sombrio — mesma folha recolorida (assets/sprites/sombra.png),\n'
          ' * mesmas animações, golpes e tamanho */\n'
          "Game.sprites.sombra = Object.assign({}, Game.sprites.madara, { image: 'sombra' });\n"
          'if (Game.characters && Game.characters.sombra) Game.characters.sombra.portrait = '
          + json.dumps(head_box(cells[I['stance'][0]], d, I['stance'][0])) + ';\n')
    open(os.path.join(ROOT, 'js', 'sprites-madara.js'), 'w', encoding='utf-8').write(js)


# ------------------------------------------------------------------ Sombra (Madara sombrio)
# rampa escura e roxa (do contorno ao mais claro); a borda que encosta no vazio vira o brilho roxo
SHADOW_RAMP = [(9, 4, 16), (17, 8, 29), (27, 13, 45), (39, 19, 63), (53, 27, 84), (70, 38, 108),
               (92, 54, 138), (120, 78, 174), (154, 110, 210)]
SHADOW_RIM = (176, 120, 255)
SHADOW_EYE = (236, 214, 255)


def shadow_map(rgb, op):
    """Cor → degrau da rampa pela claridade (ordem preservada: o volume do desenho continua)."""
    L = rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114
    vals = np.unique(np.round(L[op]))
    out = np.zeros(rgb.shape, np.uint8)
    n = len(SHADOW_RAMP)
    for v in vals:
        m = op & (np.round(L) == v)
        # curva que escurece: a pele clara fica num roxo médio, o escuro quase preto
        t = (v / 255.0) ** 0.8
        out[m] = SHADOW_RAMP[min(n - 1, int(t * n))]
    return out, L


def sombra(sheet, CW=None, CH=None):
    """Folha e retrato da Sombra, gerados do Madara em pixel art (sem filtro: troca de cor por cor)."""
    op = sheet[..., 3] > 0
    rgb = sheet[..., :3].astype(float)
    out, L = shadow_map(rgb, op)
    # contorno: pixel que encosta no vazio (4 vizinhos) vira o brilho roxo
    empty = ~op
    edge = np.zeros_like(op)
    edge[1:] |= empty[:-1]
    edge[:-1] |= empty[1:]
    edge[:, 1:] |= empty[:, :-1]
    edge[:, :-1] |= empty[:, 1:]
    rim = op & edge & (L < 40)
    out[rim] = SHADOW_RIM
    # (olhos acesos na folha ficaram de fora: achar o olho quadro a quadro falhava em parte dos quadros e
    #  o olho piscava na animação; no retrato grande, o branco do olho brilha)
    res = np.zeros_like(sheet)
    res[..., :3] = out
    res[..., 3] = op * 255
    save_indexed(res, os.path.join(ROOT, 'assets', 'sprites', 'sombra.png'))
    # retrato grande: mesma troca; branco do olho (claro e sem cor) brilha
    p = Image.open(os.path.join(ROOT, 'assets', 'retratos', 'madara.png')).convert('RGBA')
    a = np.array(p)
    pop = a[..., 3] > 0
    prgb = a[..., :3].astype(float)
    pout, PL = shadow_map(prgb, pop)
    sat = prgb.max(-1) - prgb.min(-1)
    pout[pop & (PL > 150) & (sat < 45)] = SHADOW_EYE
    pempty = ~pop
    pedge = np.zeros_like(pop)
    pedge[1:] |= pempty[:-1]
    pedge[:-1] |= pempty[1:]
    pedge[:, 1:] |= pempty[:, :-1]
    pedge[:, :-1] |= pempty[:, 1:]
    pout[pop & pedge & (PL < 40)] = SHADOW_RIM
    pres = np.zeros_like(a)
    pres[..., :3] = pout
    pres[..., 3] = pop * 255
    save_indexed(pres, os.path.join(ROOT, 'assets', 'retratos', 'sombra.png'))


PORTRAIT_GRID = 5.0   # tamanho (px da arte original) de cada pixel "de verdade" do retrato
PORTRAIT_COLORS = 48


def portrait():
    """Retrato grande da seleção, refeito numa grade de pixels limpa.

    A arte original (gerada) não tem grade fixa (blocos de 2 a 9 px) e tem um halo escuro borrado em volta
    do cabelo: cortado no alfa, o contorno virava uma curva lisa com pedaços soltos, e reduzida com
    vizinho-mais-próximo na tela (0,6×) pulava linhas e colunas. Aqui cada célula de 5×5 vira um pixel
    (a cor mais comum dela), o halo fica de fora (alfa >= 160), pontinhos soltos somem e o contorno vira
    1 pixel escuro por fora. O jogo amplia com escala inteira (js/charsel.js), sem borrar.
    """
    from scipy import ndimage as ndi
    im = Image.open(os.path.join(SRC, 'rosto_madara.png')).convert('RGBA')
    a = np.array(im)
    H, W = a.shape[:2]
    n_pal = 64
    q = im.convert('RGB').quantize(colors=n_pal, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:n_pal * 3]).reshape(-1, 3)
    idx = np.array(q)
    solid = a[..., 3] >= 160
    w, h = int(round(W / PORTRAIT_GRID)), int(round(H / PORTRAIT_GRID))
    xs = np.linspace(0, W, w + 1).round().astype(int)
    ys = np.linspace(0, H, h + 1).round().astype(int)
    out = np.zeros((h, w, 4), np.uint8)
    for j in range(h):
        for i in range(w):
            sl = (slice(ys[j], ys[j + 1]), slice(xs[i], xs[i + 1]))
            s = solid[sl]
            if s.mean() < 0.5:
                continue
            out[j, i, :3] = pal[np.bincount(idx[sl][s], minlength=n_pal).argmax()]
            out[j, i, 3] = 255
    op = out[..., 3] > 0
    lab, n = ndi.label(op)
    sz = ndi.sum(op, lab, range(1, n + 1))
    op = np.isin(lab, 1 + np.nonzero(sz >= 3)[0])
    out[~op] = 0
    # pixel isolado (cor que nenhum dos 8 vizinhos tem) vira a cor mais comum em volta
    rgb = out[..., :3].astype(int)
    key = (rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2]
    fixed = out.copy()
    for j in range(1, h - 1):
        for i in range(1, w - 1):
            if not op[j, i]:
                continue
            nb = [(j + dj, i + di) for dj in (-1, 0, 1) for di in (-1, 0, 1) if dj or di]
            nb = [(y, x) for y, x in nb if op[y, x]]
            keys = [key[y, x] for y, x in nb]
            if len(keys) >= 7 and key[j, i] not in keys:
                vals, cnt = np.unique(keys, return_counts=True)
                if cnt.max() >= 4:
                    k = int(vals[cnt.argmax()])
                    fixed[j, i, :3] = ((k >> 16) & 255, (k >> 8) & 255, k & 255)
    out = fixed
    # retoque: os cantos da boca vinham cinza-arroxeados (mesma cor do cabelo); viram um marrom escuro
    if PORTRAIT_GRID == 5.0:
        for (y0, y1), (x0, x1) in (((171, 173), (2, 6)), ((171, 173), (28, 32))):
            blk = out[y0:y1, x0:x1]
            purple = (blk[..., 0] < 130) & (blk[..., 3] > 0)   # (98,59,65): a paleta final jogava no tom do cabelo
            blk[purple, :3] = (112, 48, 40)
    # contorno escuro de 1 pixel por fora do desenho
    ring = ndi.binary_dilation(op, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)) & ~op
    out[ring, :3] = (14, 11, 20)   # o mesmo escuro do contorno do cabelo na arte
    out[ring, 3] = 255
    op = out[..., 3] > 0
    img = Image.fromarray(out)
    qq = img.convert('RGB').quantize(colors=PORTRAIT_COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal2 = qq.getpalette()[:PORTRAIT_COLORS * 3] + [0, 0, 0]
    ii = np.array(qq)
    ii[~op] = PORTRAIT_COLORS
    res = Image.fromarray(ii.astype(np.uint8), 'P')
    res.putpalette(pal2 + [0, 0, 0] * (256 - PORTRAIT_COLORS - 1))
    os.makedirs(os.path.join(ROOT, 'assets', 'retratos'), exist_ok=True)
    res.save(os.path.join(ROOT, 'assets', 'retratos', 'madara.png'), optimize=True, transparency=PORTRAIT_COLORS)
    return res.size


if __name__ == '__main__':
    build(preview=len(sys.argv) > 1 and sys.argv[1] == 'prev')
