"""Rapaginada dos menus KUROZ em pixel art de verdade (substitui os sprites lisos/gerados por IA).

Cada pixel do sprite = 3 unidades do palco do menu (1448×1086); o CSS mostra cada imagem com o tamanho
exato (largura×3, altura×3) e image-rendering: pixelated. Para cada um dos 5 temas:

- botões: desenhados pixel a pixel no mesmo formato do original (pontas em seta, borda dupla, chevron
  nas pontas), paleta curta tirada das cores do tema; texto em bitmap da Jersey 10. Não selecionado
  escuro e discreto; selecionado claro com brilho de 1 px no alto.
- o logo KUROZ NÃO é tocado (pedido do usuário): fica o original, com a renderização de sempre.
- placas, barra de comandos (teclas e textos em pixel), moldura externa mínima e o filete.

Os originais continuam em dev/art/kuroz/src, dev/art/kuroz_lutar/src (e na tag backup-antes-rapaginada-menus).

  python3 dev/art/rapaginada/pixelar_menus.py
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixel  # noqa: E402

ROOT = pixel.ROOT
SRC = os.path.join(ROOT, 'dev', 'art', 'kuroz', 'src', 'KUROZ', 'menus')
OUT = os.path.join(ROOT, 'assets', 'kuroz', 'menus')
CROSS = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)

MAIN = [('lutar', 'LUTAR'), ('torneio', 'TORNEIO'), ('sobrevivencia', 'SOBREVIVÊNCIA'), ('caos', 'CAOS'),
        ('desafios', 'DESAFIOS'), ('treino', 'TREINO'), ('configuracoes', 'CONFIGURAÇÕES'), ('sair', 'SAIR')]
SUB = [('arcade', 'ARCADE'), ('versus_cpu', 'VERSUS CPU'), ('versus_2p', 'VERSUS 2P')]
SIZE_MAIN, SIZE_SUB, SIZE_ROW = (189, 26), (219, 31), (251, 19)
PLATE = (120, 21)


def put(a, mask, col):
    a[mask, :3] = col
    a[mask, 3] = 255


def rings(m, n):
    out, cur = [], m
    for _ in range(n):
        e = ndi.binary_erosion(cur, structure=CROSS)
        out.append(cur & ~e)
        cur = e
    return out, cur


def arrow_shape(W, H, cut=None):
    """Retângulo com as pontas em seta (45°), como o botão original."""
    c = (H - 1) / 2
    m = np.zeros((H, W), bool)
    for y in range(H):
        d = int(round(abs(y - c))) if cut is None else max(0, cut - min(y, H - 1 - y))
        m[y, d:W - d] = True
    return m


def octagon(W, H, k):
    """Retângulo com os cantos chanfrados em k pixels."""
    m = np.ones((H, W), bool)
    for y in range(k):
        d = k - y
        m[y, :d] = m[y, W - d:] = False
        m[H - 1 - y, :d] = m[H - 1 - y, W - d:] = False
    return m


def button(theme, size, label, selected, shape=None):
    W, H = size
    R = pixel.ramp(theme)
    m = arrow_shape(W, H) if shape is None else shape(W, H)
    (r0, r1, r2), inner = rings(m, 3)
    a = np.zeros((H, W, 4), np.uint8)
    top = (np.arange(H)[:, None] < H / 2) & np.ones((1, W), bool)
    fill, fill_hi = (R['fill_sel'], R['fill_sel_hi']) if selected else (R['fill'], R['fill_hi'])
    put(a, inner | r2, fill)
    put(a, (inner | r2) & top, fill_hi)
    put(a, r1, R['border_sel'] if selected else R['border'])
    put(a, r1 & (np.arange(H)[:, None] <= 1), R['shine'] if selected else pixel.mix(R['border'], R['shine'], 0.3))
    put(a, r0, R['outline'])
    # chevrons de 1 px dentro das pontas (a marca do botão original)
    c = (H - 1) // 2
    col = R['border_sel'] if selected else R['border']
    if shape is None:
        for k in range(4):
            for x in (7 + k, W - 8 - k):
                for y in (c - k, c + 1 + k):
                    if 0 <= y < H:
                        put(a, (np.arange(H)[:, None] == y) & (np.arange(W)[None, :] == x), col)
    if label:
        a = pixel.stamp_text(a, label, R['text_sel'] if selected else R['text'], shadow=R['shadow'])
    return a


def plate(theme, label):
    W, H = PLATE
    R = pixel.ramp(theme)
    m = octagon(W, H, 5)
    (r0, r1), inner = rings(m, 2)
    a = np.zeros((H, W, 4), np.uint8)
    put(a, inner, R['fill'])
    put(a, inner & (np.arange(H)[:, None] < 3), R['fill_hi'])
    put(a, r1, R['border_sel'])
    put(a, r1 & (np.arange(H)[:, None] <= 1), R['shine'])
    put(a, r0, R['outline'])
    if label:
        a = pixel.stamp_text(a, label, R['text_sel'], shadow=R['shadow'])
    return a


def key(theme, label=None, arrow=None):
    """Tecla de 11 px de altura: contorno escuro, face clara com a linha de baixo mais escura; rótulo na
    fonte mínima de 5 linhas (pixel.TINY) ou seta de 5×5."""
    R = pixel.ramp(theme)
    tm = pixel.tiny_mask(label) if label else None
    W = (tm.shape[1] + 6) if label else 11
    H = 11
    a = np.zeros((H, W, 4), np.uint8)
    body = octagon(W, H, 1)
    (r0,), inner = rings(body, 1)
    face = np.array([226, 218, 224])
    put(a, inner, face)
    put(a, inner & (np.arange(H)[:, None] >= H - 3), pixel.mix(face, R['outline'], 0.4))
    put(a, r0, R['outline'])
    ink = R['outline']
    if label:
        ys, xs = np.nonzero(tm)
        a[ys + 2, xs + 3, :3] = ink
    if arrow:
        pts = [(2, 0), (1, 1), (2, 1), (3, 1), (0, 2), (2, 2), (4, 2), (2, 3), (2, 4)]
        for x, y in pts:
            a[2 + (y if arrow == 'up' else 4 - y), 3 + x, :3] = ink
    return a


def blit(dst, src, x, y):
    h, w = src.shape[:2]
    m = src[..., 3] > 0
    dst[y:y + h, x:x + w][m] = src[m]


def bar(theme, with_keys=True):
    W, H = 305, 22
    R = pixel.ramp(theme)
    m = arrow_shape(W, H)
    (r0, r1), inner = rings(m, 2)
    a = np.zeros((H, W, 4), np.uint8)
    put(a, inner, R['fill'])
    put(a, r1, R['border'])
    put(a, r0, R['outline'])
    if not with_keys:
        return a
    items = [([key(theme, arrow='up'), key(theme, arrow='down')], 'navegar'),
             ([key(theme, 'ENTER')], 'confirmar'),
             ([key(theme, 'ESC')], 'voltar')]
    # largura de cada grupo para espalhar por igual
    groups = []
    for keys, text in items:
        tm, _, _ = pixel.text_mask(text)
        w = sum(k.shape[1] for k in keys) + 2 * (len(keys) - 1) + 6 + tm.shape[1]
        groups.append((keys, text, w))
    total = sum(g[2] for g in groups)
    gap = (W - 30 - total) / (len(groups) - 1)
    x = 15.0
    for keys, text, w in groups:
        xi = int(round(x))
        for k in keys:
            blit(a, k, xi, 5)
            xi += k.shape[1] + 2
        a = pixel.stamp_text(a, text, R['text'], cx=xi + 4 + pixel.text_mask(text)[0].shape[1] / 2, cy=10)
        x += w + gap
    return a


def frame(theme):
    """Moldura externa mínima: linha de 1 px na cor do tema com um contorno escuro, cantos chanfrados.
    Fatiada em 9 pelo CSS (fatia de 24 px)."""
    W, H = 482, 363
    R = pixel.ramp(theme)
    a = np.zeros((H, W, 4), np.uint8)
    inset = 8
    outer = np.zeros((H, W), bool)
    outer[inset:H - inset, inset:W - inset] = octagon(W - 2 * inset, H - 2 * inset, 6)
    ring_line = outer & ~ndi.binary_erosion(outer, structure=CROSS)
    inner = ndi.binary_erosion(outer, structure=CROSS, iterations=1)
    ring_dark = inner & ~ndi.binary_erosion(inner, structure=CROSS)
    put(a, ring_line, R['border'])
    put(a, ring_dark, R['outline'])
    out_dark = ndi.binary_dilation(outer, structure=CROSS) & ~outer
    put(a, out_dark, R['outline'])
    # marcas nos cantos: um quadradinho de 2×2 na cor clara
    for (x, y) in ((inset + 2, inset + 2), (W - inset - 4, inset + 2), (inset + 2, H - inset - 4), (W - inset - 4, H - inset - 4)):
        put(a, np.pad(np.ones((2, 2), bool), ((y, H - y - 2), (x, W - x - 2))), R['border_sel'])
    return a


def cursor(theme):
    """Seta do item selecionado (7×11): ponta para a direita, contorno escuro, brilho no alto."""
    R = pixel.ramp(theme)
    W, H = 9, 13
    m = np.zeros((H, W), bool)
    for y in range(H):
        d = 6 - abs(y - 6)          # 0..6..0
        m[y, 1:2 + d] = True
    (r0,), inner = rings(m, 1)
    a = np.zeros((H, W, 4), np.uint8)
    put(a, inner, R['border_sel'])
    put(a, inner & (np.arange(H)[:, None] < 6), R['shine'])
    put(a, r0, R['outline'])
    return a


def filete(theme):
    W, H = 24, 3
    R = pixel.ramp(theme)
    a = np.zeros((H, W, 4), np.uint8)
    put(a, np.pad(np.ones((1, W - 4), bool), ((1, 1), (0, 4))), R['border'])
    put(a, np.pad(np.ones((3, 3), bool), ((0, 0), (W - 3, 0))) & octagon(W, H, 1), R['border_sel'])
    return a


def main():
    for theme in pixel.THEMES:
        d = os.path.join(OUT, theme)
        S = lambda name, arr: pixel.save(arr, os.path.join(d, name))  # noqa: E731
        for bid, label in MAIN:
            S(f'botao_{bid}_normal.png', button(theme, SIZE_MAIN, label, False))
            S(f'botao_{bid}_selecionado.png', button(theme, SIZE_MAIN, label, True))
        for bid, label in SUB:
            S(f'botao_{bid}_normal.png', button(theme, SIZE_SUB, label, False))
            S(f'botao_{bid}_selecionado.png', button(theme, SIZE_SUB, label, True))
        # linhas das configurações (texto pelo jogo, em pixel também: js/pixeltext.js)
        S('botao_normal_sem_texto.png', button(theme, SIZE_ROW, None, False))
        S('botao_selecionado_sem_texto.png', button(theme, SIZE_ROW, None, True))
        S('placa_menu_principal.png', plate(theme, 'MENU PRINCIPAL'))
        S('placa_lutar.png', plate(theme, 'LUTAR'))
        S('placa_configuracoes.png', plate(theme, 'CONFIGURAÇÕES'))
        S('placa_controles.png', plate(theme, 'CONTROLES'))
        S('placa_titulo_sem_texto.png', plate(theme, None))
        S('barra_comandos.png', bar(theme))
        S('barra_comandos_sem_texto.png', bar(theme, with_keys=False))
        S('moldura_externa.png', frame(theme))
        S('filete_decorativo.png', filete(theme))
        S('cursor_menu.png', cursor(theme))
        S('tecla_cima.png', key(theme, arrow='up'))
        S('tecla_baixo.png', key(theme, arrow='down'))
        S('tecla_enter.png', key(theme, 'ENTER'))
        S('tecla_esc.png', key(theme, 'ESC'))
        print('ok', theme)


if __name__ == '__main__':
    main()
