"""Controles de toque do KUROZ em pixel art de verdade → assets/kuroz/toque/*.png

Botões: gema octogonal numa moldura de ferro (contorno escuro de 1 px, luz de cima à esquerda), com o
losango vermelho do KUROZ no alto, ícone desenhado pixel a pixel e o nome em Jersey 10 (bitmap exato).
Cada botão tem o desenho normal e o apertado (gema afunda 1 px, mais escura, com aro aceso); SUPER e
DOMÍNIO têm também o "pronto" (aro dourado/roxo) para piscar.
Direcional: base redonda de ferro com quatro losangos e a bolinha (gema vermelha), normal e ativa.

  python3 dev/art/kuroz_toque/build_toque.py         gera os PNGs
  python3 dev/art/kuroz_toque/build_toque.py prev    só a folha de conferência em /tmp/toque_prev.png
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'rapaginada'))
import pixel as P  # noqa: E402

OUT = os.path.join(P.ROOT, 'assets', 'kuroz', 'toque')
INK = (14, 9, 16)
IRON = [(30, 26, 36), (48, 43, 56), (72, 66, 80), (104, 98, 112), (146, 140, 152)]   # escuro → claro
RED = [(110, 14, 22), (186, 32, 38), (255, 74, 70), (255, 170, 150)]
LABEL = (250, 244, 236)
MID = (196, 184, 186)          # tom médio dos ícones claros (separação dos dedos)

GEMS = {
    'soco': [(58, 10, 16), (112, 20, 26), (168, 36, 36), (214, 66, 52), (246, 122, 96), (255, 204, 184)],
    'pulo': [(12, 30, 58), (22, 58, 104), (36, 94, 156), (66, 136, 206), (122, 184, 240), (206, 234, 255)],
    'esp': [(10, 46, 24), (20, 84, 40), (34, 126, 58), (64, 174, 84), (126, 220, 130), (210, 255, 200)],
    'super': [(66, 42, 6), (120, 80, 12), (176, 122, 20), (226, 170, 40), (250, 214, 96), (255, 244, 196)],
    'dominio': [(36, 14, 60), (66, 28, 112), (104, 52, 170), (146, 92, 224), (196, 150, 250), (236, 216, 255)],
}

# ícones: '#' = cor clara, 'o' = contorno escuro, outras letras = cores próprias (cuia)
ICONS = {
    # punho visto de frente: dedos separados por um tom médio (m), polegar atravessado embaixo
    'soco': [
        '..oooooooooooo..',
        '.o##m###m###m##o',
        'o###m###m###m##o',
        'o###m###m###m##o',
        'o###m###m###m##o',
        'om#############o',
        'o#mmmmmmm######o',
        'o#######m######o',
        'o#######m#####o.',
        '.o###########o..',
        '..o#########o...',
        '...ooooooooo....',
    ],
    'pulo': [
        '......oo......',
        '.....o##o.....',
        '....o####o....',
        '...o##oo##o...',
        '..o##o..o##o..',
        '.o##o....o##o.',
        '..oo..oo..oo..',
        '.....o##o.....',
        '....o####o....',
        '...o##oo##o...',
        '..o##o..o##o..',
        '.o##o....o##o.',
        '..oo......oo..',
    ],
    # cuia de chimarrão: bomba prateada (s), erva verde (g), cuia marrom (b/B) com brilho (h), boca clara (r)
    'cuia': [
        '...........oo...',
        '..........oso...',
        '.........oso....',
        '........oso.....',
        '...oooooosoo....',
        '..orrrrrosrro...',
        '.ogggggsggggo...',
        'oBhhbbbbbbbbbo..',
        'oBhbbbbbbbbbbbo.',
        'oBhbbbbbbbbbbbo.',
        'oBBbbbbbbbbbBBo.',
        '.oBBbbbbbbbBBo..',
        '..oBBBBBBBBBo...',
        '...ooooooooo....',
    ],
    'estrela': [
        '......oo......',
        '......##......',
        '.....o##o.....',
        '..oo.o##o.oo..',
        '...o######o...',
        'oo##########oo',
        '...o######o...',
        '..oo.o##o.oo..',
        '.....o##o.....',
        '......##......',
        '......oo......',
    ],
    'raio': [
        '.......oooo.',
        '......o###o.',
        '.....o###o..',
        '....o###o...',
        '...o######oo',
        '...oo#####o.',
        '.....o###o..',
        '....o###o...',
        '...o##oo....',
        '..o#o.......',
        '..oo........',
    ],
    'olho': [
        '....oooooo....',
        '..oo######oo..',
        '.o###oooo###o.',
        'o###o####o###o',
        'o###o#oo#o###o',
        '.o###oooo###o.',
        '..oo######oo..',
        '....oooooo....',
    ],
}
ICON_COLORS = {'s': (214, 220, 230), 'g': (92, 190, 70), 'r': (232, 214, 170), 'b': (150, 78, 40), 'B': (96, 44, 22),
               'h': (196, 116, 64)}

# fonte de 5 linhas para os nomes (a Jersey 10 é grande demais dentro do botão)
FONT5 = dict(P.TINY)
FONT5.update({
    'G': ['.##', '#..', '#.#', '#.#', '.##'],
    'D': ['##.', '#.#', '#.#', '#.#', '##.'],
    'M': ['#...#', '##.##', '#.#.#', '#...#', '#...#'],
    'N': ['#..#', '##.#', '#.##', '#..#', '#..#'],
})


def font5(s):
    cols = []
    for ch in s:
        g = FONT5[ch]
        cols.append(np.array([[c == '#' for c in row] for row in g]))
        cols.append(np.zeros((5, 1), bool))
    return np.concatenate(cols[:-1], 1)


BUTTONS = {
    # nome: (tamanho, gema, ícone, rótulo)
    'soco': (48, 'soco', 'soco', 'SOCO'),
    'pulo': (40, 'pulo', 'pulo', 'PULO'),
    'esp': (40, 'esp', 'estrela', 'ESP'),
    'esp_cuia': (40, 'esp', 'cuia', 'GOLE'),
    'super': (34, 'super', 'raio', 'SUPER'),
    'dominio': (34, 'dominio', 'olho', 'DOM'),
}


def octagon(S, inset=0):
    """Máscara do octógono S×S (cantos cortados em 45°), encolhida de 'inset' pixels."""
    c = S // 4
    y, x = np.mgrid[0:S, 0:S]
    lo, hi = inset, S - 1 - inset
    m = (x >= lo) & (x <= hi) & (y >= lo) & (y <= hi)
    cc = c + inset - int(round(inset * 0.42))
    m &= (x + y >= lo * 2 + c - (inset > 0) * 0 + inset - inset) | False
    m = (x >= lo) & (x <= hi) & (y >= lo) & (y <= hi)
    k = c
    m &= (x - lo) + (y - lo) >= k
    m &= (hi - x) + (y - lo) >= k
    m &= (x - lo) + (hi - y) >= k
    m &= (hi - x) + (hi - y) >= k
    return m


def put(img, mask, col):
    img[mask, :3] = col
    img[mask, 3] = 255


def icon_layer(name, light, dark):
    rows = ICONS[name]
    h, w = len(rows), max(len(r) for r in rows)
    out = np.zeros((h, w, 4), np.uint8)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            col = light if ch == '#' else dark if ch == 'o' else MID if ch == 'm' else ICON_COLORS[ch]
            out[y, x, :3] = col
            out[y, x, 3] = 255
    return out


def paste(img, layer, x0, y0):
    h, w = layer.shape[:2]
    m = layer[..., 3] > 0
    sub = img[y0:y0 + h, x0:x0 + w]
    sub[m] = layer[m]


def button(name, state='normal'):
    S, gem, icon, label = BUTTONS[name]
    G = GEMS[gem]
    img = np.zeros((S + 2, S, 4), np.uint8)          # +2 linhas: sombra embaixo
    y, x = np.mgrid[0:S, 0:S]
    outer = octagon(S)
    bez = octagon(S, 1)
    inner_line = octagon(S, 4)
    face = octagon(S, 5)
    pressed = state == 'down'
    # sombra no chão (2 px, escura) — some quando apertado (o botão "desce")
    if not pressed:
        sh = np.zeros_like(outer)
        sh[2:] = outer[:-2]
        put(img[:S], sh & ~outer, INK)
        img[S:S + 2][outer[S - 2:S]] = (*INK, 255)
    dy = 1 if pressed else 0
    view = img[dy:dy + S]
    put(view, outer, INK)
    # moldura de ferro: luz de cima à esquerda (diagonal), 3 tons
    d = (x + y) / (2 * (S - 1))
    for t, col in ((0.0, IRON[3]), (0.38, IRON[2]), (0.66, IRON[1])):
        put(view, bez & (d >= t), col)
    put(view, bez & (d < 0.2) & ~octagon(S, 2), IRON[4])          # quina de luz
    if state == 'ready':
        ring = bez & ~octagon(S, 2)
        put(view, ring, G[5] if gem != 'dominio' else G[4])
    put(view, inner_line, INK)
    # gema: faixas de cima (clara) para baixo (escura); apertada, um degrau mais escura
    off = 1 if pressed else 0
    fy = y / (S - 1)
    bands = [(0.0, G[4 - off]), (0.3, G[3 - off]), (0.55, G[2 - off]), (0.78, G[1 - off])]
    for t, col in bands:
        put(view, face & (fy >= t), col)
    # aro interno escuro embaixo e brilho em cima
    put(view, face & ~np.roll(face, -1, 0), G[0])
    edge_top = face & ~np.roll(face, 1, 0)
    put(view, edge_top, G[5 - off])
    # brilho especular (canto de cima à esquerda)
    c = S // 4
    sx, sy = 5 + c // 2 + 1, 7
    for (ax, ay) in ((0, 0), (1, 0), (2, 0), (0, 1)):
        if face[sy + ay, sx + ax]:
            put(view, np.zeros_like(face) | ((y == sy + ay) & (x == sx + ax)), G[5] if not pressed else G[4])
    if pressed:
        glow = face & ~octagon(S, 6)
        put(view, glow, G[5])
    # rebites nas quatro quinas da moldura
    c = S // 4
    for (rx, ry) in ((c // 2 + 1, c // 2 + 1), (S - 3 - c // 2, c // 2 + 1), (c // 2 + 1, S - 3 - c // 2), (S - 3 - c // 2, S - 3 - c // 2)):
        view[ry, rx, :3] = IRON[4]; view[ry, rx, 3] = 255
        view[ry + 1, rx, :3] = IRON[0]; view[ry + 1, rx, 3] = 255
        view[ry, rx + 1, :3] = IRON[3]; view[ry, rx + 1, 3] = 255
    # losango vermelho do KUROZ no alto, por cima da moldura (7 px)
    cx = S // 2
    dia = [(0, 3), (1, 2), (1, 3), (1, 4), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (3, 2), (3, 3), (3, 4), (4, 3)]
    for (yy, xx) in dia:
        px, py = cx - 4 + xx, yy
        view[py, px, :3] = RED[1]; view[py, px, 3] = 255
    for (yy, xx) in ((1, 3), (2, 2), (2, 3)):
        view[yy, cx - 4 + xx, :3] = RED[2]
    view[1, cx - 1, :3] = RED[3]
    for (yy, xx) in ((-1, 3), (0, 2), (0, 4), (1, 1), (1, 5), (2, 0), (2, 6), (3, 1), (3, 5), (4, 2), (4, 4), (5, 3)):
        px, py = cx - 4 + xx, yy
        if py >= 0 and not (view[py, px, 3] and tuple(view[py, px, :3]) in (RED[1], RED[2], RED[3])):
            view[py, px, :3] = INK; view[py, px, 3] = 255
    # ícone e rótulo
    ic = icon_layer(icon, LABEL, G[0])
    ih, iw = ic.shape[:2]
    lm = font5(label)
    total = ih + 3 + 5
    top = 5 + (S - 10 - total) // 2 + 1
    paste(view, ic, (S - iw) // 2, top)
    ly = top + ih + 3
    lx = (S - lm.shape[1]) // 2
    ys, xs = np.nonzero(lm)
    view[ys + ly + 1, xs + lx, :3] = G[0]; view[ys + ly + 1, xs + lx, 3] = 255
    view[ys + ly, xs + lx, :3] = LABEL; view[ys + ly, xs + lx, 3] = 255
    return img


def stick_base():
    S = 64
    img = np.zeros((S, S, 4), np.uint8)
    y, x = np.mgrid[0:S, 0:S]
    c = (S - 1) / 2
    r = np.hypot(x - c, y - c)
    put(img, r <= c + 0.2, INK)
    ring = (r <= c - 0.8) & (r > c - 6)
    d = ((x - c) + (y - c)) / (2 * c)
    put(img, ring, IRON[2])
    put(img, ring & (d < -0.25), IRON[3])
    put(img, ring & (d < -0.6), IRON[4])
    put(img, ring & (d > 0.35), IRON[1])
    put(img, (r <= c - 6) & (r > c - 7), INK)
    # rebites entre os losangos (diagonais)
    for ang in (45, 135, 225, 315):
        rx = int(round(c + np.cos(np.radians(ang)) * (c - 3.4)))
        ry = int(round(c + np.sin(np.radians(ang)) * (c - 3.4)))
        img[ry, rx, :3] = IRON[4]; img[ry + 1, rx, :3] = IRON[0]; img[ry, rx + 1, :3] = IRON[3]
    plate = r <= c - 7
    img[plate, :3] = (22, 18, 30)
    img[plate, 3] = 190
    inner = plate & (r > c - 16) & (r <= c - 15)            # anel fino por dentro
    img[inner, :3] = (40, 34, 52)
    img[inner, 3] = 210
    # setas claras apontando para os quatro lados (dentro da placa)
    for (ax, ay) in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        for k in range(3):
            for w in range(-k, k + 1):
                px = int(c + ax * (c - 10 - k) + (w if ay else 0))
                py = int(c + ay * (c - 10 - k) + (w if ax else 0))
                img[py, px, :3] = (120, 112, 132) if k < 2 else (78, 72, 92)
                img[py, px, 3] = 235
    # quatro losangos vermelhos sobre o aro (cima, baixo, esquerda, direita)
    for (mx, my) in ((c, 3), (c, S - 4), (3, c), (S - 4, c)):
        dd = np.abs(x - mx) + np.abs(y - my)
        put(img, dd <= 3.6, INK)
        put(img, dd <= 2.6, RED[1])
        put(img, (dd <= 2.6) & (x <= mx) & (y <= my), RED[2])
        put(img, (dd <= 0.6), RED[3])
    return img


def stick_knob(active=False):
    S = 26
    img = np.zeros((S + 2, S, 4), np.uint8)
    y, x = np.mgrid[0:S, 0:S]
    c = (S - 1) / 2
    r = np.hypot(x - c, y - c)
    sh = np.zeros((S + 2, S), bool)
    sh[2:] = r <= c + 0.2
    put(img, sh, INK)
    v = img[:S]
    put(v, r <= c + 0.2, INK)
    put(v, (r <= c - 0.8), IRON[2])
    put(v, (r <= c - 0.8) & (((x - c) + (y - c)) < -c * 0.5), IRON[3])
    put(v, r <= c - 3, INK)
    g = RED if not active else [RED[1], RED[2], (255, 120, 104), (255, 220, 205)]
    core = r <= c - 4
    put(v, core, g[0])
    put(v, core & (y < c + 2), g[1])
    put(v, core & (y < c - 2), g[2])
    put(v, core & (np.hypot(x - (c - 3), y - (c - 3)) < 2.2), g[3])
    if active:
        put(v, (r <= c - 0.8) & (r > c - 2), (255, 140, 120))
    return img


def build(preview=False):
    sprites = {}
    for name in BUTTONS:
        sprites['btn_%s.png' % name] = button(name)
        sprites['btn_%s_down.png' % name] = button(name, 'down')
        if name in ('super', 'dominio'):
            sprites['btn_%s_pronto.png' % name] = button(name, 'ready')
    sprites['stick_base.png'] = stick_base()
    sprites['stick_knob.png'] = stick_knob()
    sprites['stick_knob_ativo.png'] = stick_knob(True)
    if preview:
        z = 5
        items = list(sprites.items())
        W = sum(s.shape[1] + 4 for _, s in items)
        H = max(s.shape[0] for _, s in items)
        sheet = Image.new('RGBA', (W, H), (70, 74, 92, 255))
        xx = 0
        for _, s in items:
            sheet.alpha_composite(Image.fromarray(s), (xx, 0))
            xx += s.shape[1] + 4
        sheet.resize((W * z, H * z), Image.NEAREST).save('/tmp/toque_prev.png')
        return
    for fn, s in sprites.items():
        P.save(s, os.path.join(OUT, fn))
    print('ok', len(sprites), 'arquivos em', OUT)


if __name__ == '__main__':
    build(preview=len(sys.argv) > 1 and sys.argv[1] == 'prev')
