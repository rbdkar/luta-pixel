import os
"""Soldador: o próprio Óculos (mesma arte, mesmas cores) com o equipamento de solda.

Mudanças em cima de cada quadro do npc.png:
  - máscara de solda de ferro levantada em cima da cabeça (gira junto com a cabeça)
  - luvas de couro nas mãos (só a ponta de cada braço)
  - cachinhos atrás da cabeça e garrafinha de tampa vermelha na mochila (da foto)
Quadros novos no fim: 49 guarda com a máscara abaixada, 50 maçarico esticado, 51 recolhendo.
"""
import math
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, '/home/claude/tools')
from welder_seg import classify, components, FW, FH, SRC

OUT = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/welder.png'


def hx(c, a=255):
    c = c.lstrip('#')
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


PAL = {
    'O': hx('0b0d10'), 'D': hx('262b31'), 'M': hx('3d454e'), 'L': hx('5b6772'), 'H': hx('83909c'),
    'V': hx('12291b'), 'W': hx('2d6a45'), 'G': hx('a6f0c2'),
    'S': hx('5d6268'), 's': hx('3a3e43'), 'K': hx('a7aeb5'),
    'h': hx('251f1f'), 'k': hx('1d1817'), 'o': hx('100c0e'),          # cabelo (cores do original)
    'r': hx('d33a2c'), 'R': hx('ff6b52'), 'b': hx('bfe3f0'),           # garrafinha
    'y': hx('b8862f'), 'Y': hx('ecc760'), 'c': hx('a55a2e'),           # latão e cobre
    'g': hx('4a4f55'),
}

# Máscara de solda de ferro levantada, sobre a cabeça do quadro 0 (coordenadas absolutas)
HELMET_UP = (18, 2, [
    "........OOOOOO.......",
    "......OOLHHHLMOO.....",
    ".....OLHHLLLMMMMO....",
    "....OLHLMMMMMMMOOOO..",
    "...OLHLMMMMMMMOWWGOO.",
    "..OLLMMMMMMMMMOVVWWO.",
    "..OLMMMMMMMMMMOVVVVO.",
    ".OLMMMMMMMMMMDOVVVO..",
    ".OMMMMKMMMMDDDOOOO...",
    ".ODsSSKSSSSSSSSSO....",
])

# Cachinhos atrás da cabeça (como na foto), também no quadro 0
CURLS = (17, 16, [
    "oh..",
    "ok..",
    "oh..",
    ".ohk",
    ".ok.",
    "..o.",
])

# Máscara abaixada sobre o rosto, desenhada no quadro 47 (o 46 tem a mesma cabeça; o 45 está 3 px à direita)
MASK_DOWN = (19, 14, [
    "......OOOOOOOO....",
    "....ssOHLLLLLMO...",
    "...sS.OLMMMMMMMO..",
    "..sS.OLMMMMMMMMMO.",
    ".SKS.OLMOOOOOOOMO.",
    ".SK..OLMOVVVVWGOMO",
    "......OLMOVVVVVWOMO",
    "......OMMOOOOOOOOMDO",
    "......OMMMMMMMMMMDDO",
    ".......ODMMMMMMMDDO.",
    "........ODDDDDDDDO..",
    ".........OOOOOOOO...",
])

# Maçarico na mão do soco curto (quadro 46)
TORCH_46 = (31, 28, [
    "OOOO..",
    "gyYyOO",
    "OyycccO",
    ".OOOOO.",
])

# Maçarico na mão esticada do quadro 47
TORCH_47 = (40, 28, [
    "OOOO..",
    "gyYyOO",
    "OyycccO",
    ".OOOOO.",
])


def stamp_layer(spec):
    x0, y0, rows = spec
    layer = np.zeros((FH, FW, 4), np.uint8)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.':
                x, y = x0 + i, y0 + j
                if 0 <= x < FW and 0 <= y < FH:
                    layer[y, x] = PAL[ch]
    return layer


def head_ref(seg):
    hy, hxs = np.where(seg['hair'])
    fy, fx = np.where(seg['face'])
    hc = np.array([hxs.mean(), hy.mean()])
    fc = np.array([fx.mean(), fy.mean()]) if len(fy) else hc + np.array([3, 8])
    v = hc - fc
    return hc, math.atan2(v[1], v[0])


def transform(layer, src_c, src_a, dst_c, dst_a):
    """Gira (em volta do centro da cabeça) e move uma camada do quadro 0 para outro quadro."""
    d = dst_a - src_a
    cos, sin = math.cos(-d), math.sin(-d)
    out = np.zeros_like(layer)
    for y in range(FH):
        for x in range(FW):
            rx, ry = x - dst_c[0], y - dst_c[1]
            sx = src_c[0] + rx * cos - ry * sin
            sy = src_c[1] + rx * sin + ry * cos
            ix, iy = int(round(sx)), int(round(sy))
            if 0 <= ix < FW and 0 <= iy < FH and layer[iy, ix, 3]:
                out[y, x] = layer[iy, ix]
    return out


def over(fr, layer):
    m = layer[:, :, 3] > 0
    fr[m] = layer[m]


GLOVE = {  # pele -> couro de raspa (do mais escuro ao mais claro)
    (0x2b, 0x11, 0x09): hx('3b2a1a'), (0x40, 0x1f, 0x15): hx('59401f'), (0x57, 0x2d, 0x20): hx('77572e'),
    (0x6d, 0x3b, 0x2a): hx('8f6c3d'), (0x7e, 0x46, 0x33): hx('a37d48'), (0x8f, 0x50, 0x3a): hx('b88f55'),
    (0xa1, 0x5d, 0x44): hx('caa166'), (0xc3, 0x8c, 0x75): hx('e0bd86'),
}


def gloves(fr, seg):
    hc = seg['hc']
    for comp in components(seg['arms']):
        if len(comp) < 3:
            continue
        ds = [math.hypot(y - hc[0], x - hc[1]) for y, x in comp]
        far = max(ds)
        for (y, x), dd in zip(comp, ds):
            if dd >= far - 3.2:
                key = tuple(int(v) for v in fr[y, x, :3])
                if key in GLOVE:
                    fr[y, x] = GLOVE[key]


def bag_details(fr, seg, upright):
    """Xadrez discreto na mochila (como a da foto) e a garrafinha de tampa vermelha."""
    # só o maior pedaço da mochila (pedacinhos soltos de cabelo escuro não contam)
    comps = components(seg['bag'])
    if not comps:
        return
    big = max(comps, key=len)
    bag = np.zeros_like(seg['bag'])
    for y, x in big:
        bag[y, x] = True
    ys, xs = np.where(bag)
    if len(ys) < 8:
        return
    a, bcol = (0x2d, 0x2b, 0x2d), (0x38, 0x35, 0x38)
    for y, x in zip(ys, xs):
        key = tuple(int(v) for v in fr[y, x, :3])
        if key in (a, bcol):
            fr[y, x, :3] = bcol if ((x // 2) + (y // 2)) % 2 else a
    if not upright:
        return
    top = ys.min()
    xs_top = xs[ys == top]
    x = int(xs_top.min())
    # garrafinha saindo do bolso de cima da mochila
    for (dx, dy, ch) in ((0, -1, 'b'), (0, -2, 'r'), (-1, -1, 'o'), (1, -1, 'o'), (-1, -2, 'o'), (1, -2, 'o'), (0, -3, 'o')):
        px_, py_ = x + dx, top + dy
        if 0 <= px_ < FW and 0 <= py_ < FH and (fr[py_, px_, 3] == 0 or ch in 'rb'):
            fr[py_, px_] = PAL[ch]


def main():
    src = np.array(Image.open(SRC).convert('RGBA'))
    total = src.shape[1] // FW
    n = min(total, 49)  # 0–48: os quadros originais do Óculos; 49+: chutes (vão para o fim)
    helmet = stamp_layer(HELMET_UP)
    curls = stamp_layer(CURLS)
    seg0 = classify(src[:, 0:FW])
    c0, a0 = head_ref(seg0)
    frames = []
    refs = []
    for f in range(n):
        fr = src[:, f * FW:(f + 1) * FW].copy()
        seg = classify(fr)
        c, a = head_ref(seg)
        da = math.degrees(a - a0)
        da = (da + 180) % 360 - 180
        upright = abs(da) < 30
        refs.append((f, round(da), [round(v, 1) for v in c]))
        gloves(fr, seg)
        bag_details(fr, seg, upright)
        cur = transform(curls, c0, a0, c, a)
        # cachos só onde não há nada (atrás da cabeça)
        m = (cur[:, :, 3] > 0) & (fr[:, :, 3] == 0)
        fr[m] = cur[m]
        m2 = (cur[:, :, 3] > 0) & seg['hair']
        fr[m2] = cur[m2]
        over(fr, transform(helmet, c0, a0, c, a))
        frames.append(fr)
    # quadros novos: máscara abaixada (+ maçarico)
    mask = stamp_layer(MASK_DOWN)
    torches = {47: stamp_layer(TORCH_47), 46: stamp_layer(TORCH_46)}
    for base, dx, with_torch in ((45, 3, False), (47, 0, True), (46, 0, True)):
        fr = src[:, base * FW:(base + 1) * FW].copy()
        seg = classify(fr)
        gloves(fr, seg)
        bag_details(fr, seg, True)
        c, a = head_ref(seg)
        cur = transform(curls, c0, a0, c, a)
        m = (cur[:, :, 3] > 0) & ((fr[:, :, 3] == 0) | seg['hair'])
        fr[m] = cur[m]
        lay = np.roll(mask, dx, axis=1)
        over(fr, lay)
        if with_torch:
            over(fr, torches[base])
        frames.append(fr)
    # chutes do Óculos (npc 49–52) com o equipamento: viram os quadros 52–55 do Soldador
    for f in range(49, total):
        fr = src[:, f * FW:(f + 1) * FW].copy()
        seg = classify(fr)
        c, a = head_ref(seg)
        da = (math.degrees(a - a0) + 180) % 360 - 180
        gloves(fr, seg)
        bag_details(fr, seg, abs(da) < 30)
        cur = transform(curls, c0, a0, c, a)
        m = (cur[:, :, 3] > 0) & ((fr[:, :, 3] == 0) | seg['hair'])
        fr[m] = cur[m]
        over(fr, transform(helmet, c0, a0, c, a))
        frames.append(fr)
    sheet = np.concatenate(frames, axis=1)
    Image.fromarray(sheet).save(OUT)
    for r in refs:
        print(r)
    print('ok', len(frames), 'quadros ->', OUT)


if __name__ == '__main__':
    main()
