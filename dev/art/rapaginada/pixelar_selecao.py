"""Seleção de personagem em pixel art de verdade, no mesmo estilo dos menus KUROZ (pixelar_menus.py).

Cada peça do atlas (js/kuroz-selecao.js: mesmos nomes, posições e tamanhos, então o layout não muda) é
desenhada pixel a pixel numa grade de 3 unidades do palco por pixel, ampliada 3× sem suavizar e centrada
no retângulo da peça. Cores do tema; cursores com a cor de quem escolhe (P1 = cor do tema, P2 amarelo,
CPU azul, confirmado branco); textos fixos (título, STAGE, DIFICULDADE, FÁCIL/NORMAL/DIFÍCIL, P1/P2/CPU)
em bitmap da Jersey 10. O painel da grade (9 fatias de 9 unidades) vai solto em painel_grade.png.

Rodar depois de dev/art/kuroz_selecao/build_selecao.py (que copia os originais e gera o JS):
  python3 dev/art/rapaginada/pixelar_selecao.py
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixel  # noqa: E402
from pixelar_menus import arrow_shape, octagon, put, rings  # noqa: E402

ROOT = pixel.ROOT
OUT = os.path.join(ROOT, 'assets', 'kuroz', 'selecao')
U = 3  # unidades do palco por pixel


def blank(W, H):
    return np.zeros((H, W, 4), np.uint8)


def rows(H):
    return np.arange(H)[:, None]


def panel(theme, W, H, k=5):
    """Painel: contorno, borda do tema com luz no alto, sulco escuro, filete interno e miolo em duas
    faixas; rebites 2×2 nos quatro cantos (acabamento de peça montada, não de caixa de texto)."""
    R = pixel.ramp(theme)
    m = octagon(W, H, k)
    (r0, r1, r2, r3), inner = rings(m, 4)
    a = blank(W, H)
    deep = pixel.hexrgb(pixel.THEMES[theme]['deep'])
    base = pixel.mix([12, 8, 14], deep, 0.26)
    low = pixel.mix([12, 8, 14], deep, 0.16)
    put(a, inner, base)
    put(a, inner & (rows(H) > H * 0.55), low)
    put(a, r3, pixel.mix(base, R['border'], 0.35))
    put(a, r3 & (rows(H) > H / 2), pixel.mix(low, R['border'], 0.2))
    put(a, r2, R['outline'])
    put(a, r1, R['border'])
    put(a, r1 & (rows(H) <= 1), pixel.mix(R['border'], R['shine'], 0.55))
    put(a, r1 & (rows(H) >= H - 2), pixel.mix(R['border'], R['outline'], 0.35))
    put(a, r0, R['outline'])
    for (x, y) in ((k + 3, 4), (W - k - 5, 4), (k + 3, H - 6), (W - k - 5, H - 6)):
        a[y:y + 2, x:x + 2, :3] = R['border_sel']
        a[y, x, :3] = R['shine']
        a[y + 2, x:x + 2, :3] = R['outline']
        a[y:y + 3, x:x + 2, 3] = 255
    return a


def plate(theme, W, H, k, label=None, lit=False, scale=1, color=None, tracking=1):
    """Placa: contorno, borda do tema (acesa ou não), miolo escuro com faixa mais clara no alto."""
    R = pixel.ramp(theme)
    m = octagon(W, H, k)
    (r0, r1), inner = rings(m, 2)
    a = blank(W, H)
    fill, hi = (R['fill_sel'], R['fill_sel_hi']) if lit else (R['fill'], R['fill_hi'])
    put(a, inner, fill)
    put(a, inner & (rows(H) < H * 0.45), hi)
    put(a, r1, R['border_sel'] if lit else R['border'])
    put(a, r1 & (rows(H) <= 1), R['shine'] if lit else pixel.mix(R['border'], R['shine'], 0.3))
    put(a, r0, R['outline'])
    if label:
        a = pixel.stamp_text(a, label, color if color is not None else R['text_sel'], shadow=R['shadow'], scale=scale, tracking=tracking)
    return a


def tab(theme, W, H, label):
    """Etiqueta pequena (STAGE, DIFICULDADE): miolo na cor do tema e texto claro, contorno de 1 px."""
    R = pixel.ramp(theme)
    m = octagon(W, H, 4)
    (r0,), inner = rings(m, 1)
    a = blank(W, H)
    put(a, inner, R['fill_sel'])
    put(a, inner & (rows(H) < H / 2), R['fill_sel_hi'])
    put(a, inner & (rows(H) == 1), R['shine'])
    put(a, inner & (rows(H) == H - 2), pixel.mix(R['fill_sel'], R['outline'], 0.45))
    put(a, r0, R['outline'])
    return pixel.stamp_text(a, label, R['text_sel'], shadow=R['shadow'])


def frame_rect(theme, W, H, dark_border=False):
    """Moldura aberta (prévia do stage, célula da grade, painel da grade): miolo transparente."""
    R = pixel.ramp(theme)
    m = octagon(W, H, 1)
    (r0, r1, r2), _ = rings(m, 3)
    a = blank(W, H)
    put(a, r0, R['outline'])
    put(a, r1, pixel.mix(R['outline'], R['border'], 0.45) if dark_border else R['border'])
    put(a, r1 & (rows(H) <= 1), pixel.mix(R['border'], R['shine'], 0.25) if dark_border else pixel.mix(R['border'], R['shine'], 0.45))
    put(a, r2, R['outline'])
    return a


def clean_panel(theme, W, H):
    """Painel liso (como a referência): contorno escuro, borda de 1 pixel na cor do tema com o alto
    mais claro, miolo de uma cor só. Sem rebites, filetes ou faixas: o conteúdo é que aparece."""
    R = pixel.ramp(theme)
    m = octagon(W, H, 1)
    (r0, r1), inner = rings(m, 2)
    a = blank(W, H)
    deep = pixel.hexrgb(pixel.THEMES[theme]['deep'])
    put(a, inner, pixel.mix([13, 9, 16], deep, 0.3))
    put(a, r1, R['border'])
    put(a, r1 & (rows(H) == 1), pixel.mix(R['border'], R['shine'], 0.5))
    put(a, r0, R['outline'])
    return a


def grid_panel(theme, W, H):
    """Moldura da grade (9 fatias de 5 px): contorno, borda do tema com luz no alto, sulco, filete e o
    miolo nas duas faixas dos outros painéis (esticado sem suavizar, as faixas continuam retas)."""
    R = pixel.ramp(theme)
    m = octagon(W, H, 3)
    (r0, r1, r2, r3), inner = rings(m, 4)
    a = blank(W, H)
    deep = pixel.hexrgb(pixel.THEMES[theme]['deep'])
    base = pixel.mix([12, 8, 14], deep, 0.26)
    low = pixel.mix([12, 8, 14], deep, 0.16)
    put(a, inner, base)
    put(a, inner & (rows(H) > H * 0.55), low)
    put(a, r3, pixel.mix(base, R['border'], 0.35))
    put(a, r3 & (rows(H) > H / 2), pixel.mix(low, R['border'], 0.2))
    put(a, r2, R['outline'])
    put(a, r1, R['border'])
    put(a, r1 & (rows(H) <= 1), pixel.mix(R['border'], R['shine'], 0.55))
    put(a, r1 & (rows(H) >= H - 2), pixel.mix(R['border'], R['outline'], 0.35))
    put(a, r0, R['outline'])
    return a


def preview_frame(theme, W, H):
    """Moldura da prévia do cenário: contorno escuro e borda de 1 pixel do tema (o mapa aparece inteiro)."""
    R = pixel.ramp(theme)
    m = octagon(W, H, 1)
    (r0, r1), _ = rings(m, 2)
    a = blank(W, H)
    put(a, r0, R['outline'])
    put(a, r1, R['border'])
    put(a, r1 & (rows(H) == 1), pixel.mix(R['border'], R['shine'], 0.5))
    return a


def cell(theme, W, H):
    """Célula da grade: um nicho — contorno, borda escura do tema, miolo em duas faixas (o rosto fica
    na frente) com sombra no alto e luz embaixo, como um buraco na placa."""
    R = pixel.ramp(theme)
    m = octagon(W, H, 1)
    (r0, r1, r2), inner = rings(m, 3)
    a = blank(W, H)
    deep = pixel.hexrgb(pixel.THEMES[theme]['deep'])
    top = pixel.mix([16, 11, 20], deep, 0.38)
    bot = pixel.mix([16, 11, 20], deep, 0.22)
    put(a, inner | r2, top)
    put(a, (inner | r2) & (rows(H) > H * 0.6), bot)
    put(a, r2 & (rows(H) < 3), pixel.mix(top, [0, 0, 0], 0.45))           # sombra no alto (fundo do nicho)
    put(a, r2 & (rows(H) >= H - 3), pixel.mix(bot, R['border'], 0.4))      # luz embaixo
    put(a, r1, pixel.mix(R['outline'], R['border'], 0.5))
    put(a, r1 & (rows(H) >= H - 2), pixel.mix(R['outline'], R['border'], 0.75))
    put(a, r0, R['outline'])
    return a


def corners(W, H, color, ink, L=9, T=2):
    """Cantos em L (cursor): espessura T, braços de L pixels, contorno escuro de 1 px por fora."""
    m = np.zeros((H, W), bool)
    o = 1
    for (y0, x0, sy, sx) in ((o, o, 1, 1), (o, W - 1 - o, 1, -1), (H - 1 - o, o, -1, 1), (H - 1 - o, W - 1 - o, -1, -1)):
        for i in range(L):
            for t in range(T):
                m[y0 + sy * t, x0 + sx * i] = True
                m[y0 + sy * i, x0 + sx * t] = True
    from scipy import ndimage as ndi
    ring = ndi.binary_dilation(m, structure=np.ones((3, 3), bool)) & ~m
    a = blank(W, H)
    put(a, ring, ink)
    put(a, m, color)
    # brilho: o primeiro pixel de cada braço mais claro
    return a


def arrow(theme, W, H, right=True):
    R = pixel.ramp(theme)
    m = np.zeros((H, W), bool)
    c = (H - 1) / 2
    for y in range(H):
        d = int(round((c - abs(y - c)) * (W - 2) / c))
        if right:
            m[y, 1:1 + max(1, d)] = True
        else:
            m[y, W - 1 - max(1, d):W - 1] = True
    (r0,), inner = rings(m, 1)
    a = blank(W, H)
    put(a, inner, R['border_sel'])
    put(a, inner & (rows(H) < c), R['shine'])
    put(a, r0, R['outline'])
    return a


def bar(theme, W, H):
    R = pixel.ramp(theme)
    m = arrow_shape(W, H)
    (r0, r1), inner = rings(m, 2)
    a = blank(W, H)
    put(a, inner, R['fill'])
    put(a, inner & (rows(H) < 3), R['fill_hi'])
    put(a, r1, R['border'])
    put(a, r0, R['outline'])
    return a


def key(theme, W, H):
    R = pixel.ramp(theme)
    m = octagon(W, H, 2)
    (r0, r1), inner = rings(m, 2)
    a = blank(W, H)
    put(a, inner, R['outline'])
    put(a, r1, R['border'])
    put(a, r1 & (rows(H) >= H - 2), pixel.mix(R['border'], R['outline'], 0.5))
    put(a, r0, pixel.mix(R['outline'], [0, 0, 0], 0.5))
    return a


def diff_button(theme, W, H, label, lit):
    R = pixel.ramp(theme)
    m = octagon(W, H, 4)
    (r0, r1, r2), inner = rings(m, 3)
    a = blank(W, H)
    fill, hi = (R['fill_sel'], R['fill_sel_hi']) if lit else (R['fill'], R['fill_hi'])
    put(a, inner | r2, fill)
    put(a, (inner | r2) & (rows(H) < H / 2), hi)
    put(a, r1, R['border_sel'] if lit else R['border'])
    put(a, r1 & (rows(H) <= 1), R['shine'] if lit else pixel.mix(R['border'], R['shine'], 0.3))
    put(a, r0, R['outline'])
    tr = 1 if pixel.text_mask(label, 1)[0].shape[1] <= W - 6 else 0   # texto largo: letras coladas
    return pixel.stamp_text(a, label, R['text_sel'] if lit else R['text'], shadow=R['shadow'], tracking=tr)


def build_piece(theme, name, W, H):
    R = pixel.ramp(theme)
    A = pixel.hexrgb(pixel.THEMES[theme]['accent']).round().astype(int)
    ink = R['outline']
    if name == 'painel_stage' or name == 'painel_dificuldade':
        return panel(theme, W, H, 6)
    if name == 'moldura_previa_stage':
        return preview_frame(theme, W, H)
    if name == 'celula_personagem':
        return cell(theme, W, H)
    if name.startswith('cursor_'):
        col = {'cursor_p1': A, 'cursor_p2': np.array([248, 200, 72]), 'cursor_cpu': np.array([120, 196, 255]),
               'cursor_confirmado': np.array([244, 238, 240])}[name]
        return corners(W, H, col, ink)
    if name.startswith('placa_nome_p'):
        return plate(theme, W, H, 7)
    if name.startswith('badge_'):
        txt = {'badge_p1': 'P1', 'badge_p2': 'P2', 'badge_cpu': 'CPU'}[name]
        col = {'badge_p1': np.array([250, 246, 246]), 'badge_p2': np.array([248, 200, 72]), 'badge_cpu': np.array([150, 210, 255])}[name]
        return plate(theme, W, H, 4, txt, lit=False, scale=2, color=col)
    if name == 'titulo_selecao_personagem':
        return plate(theme, W, H, 6, 'SELEÇÃO DE PERSONAGEM', lit=True)
    if name == 'barra_comandos_sem_texto':
        return bar(theme, W, H)
    if name.startswith('botao_'):
        label = {'dificil': 'DIFÍCIL', 'facil': 'FÁCIL', 'normal': 'NORMAL'}[name.split('_')[1]]
        return diff_button(theme, W, H, label, name.endswith('selecionado'))
    if name in ('seta_direita', 'seta_esquerda'):
        return arrow(theme, W, H, name == 'seta_direita')
    if name == 'placa_dificuldade':
        return tab(theme, W, H, 'DIFICULDADE')
    if name == 'placa_stage':
        return tab(theme, W, H, 'STAGE')
    if name.startswith('tecla_'):
        return key(theme, W, H)
    if name == 'placa_nome_stage':
        return plate(theme, W, H, 3, lit=True)
    raise KeyError(name)


# peças pequenas com texto que não cabe na grade de 3 (NORMAL tem 48 pixels de largura): grade de 2
FINE = ('botao_',)


def grid_of(name):
    return 2 if name.startswith(FINE) else U


def up(a, w, h, u=U):
    """Amplia u× (vizinho mais próximo) e centra no retângulo da peça (w×h unidades)."""
    big = np.kron(a, np.ones((u, u, 1), np.uint8))
    out = np.zeros((h, w, 4), np.uint8)
    ox, oy = (w - big.shape[1]) // 2, (h - big.shape[0]) // 2
    out[oy:oy + big.shape[0], ox:ox + big.shape[1]] = big
    return out


def main():
    js = open(os.path.join(ROOT, 'js', 'kuroz-selecao.js'), encoding='utf-8').read()
    data = json.loads(re.search(r'Game\.KZ_SELECAO = (\{.*?\});\n', js, re.S).group(1))
    rects, (AW, AH) = data['atlas'], data['atlasSize']
    for theme in data['temas']:
        atlas = np.zeros((AH, AW, 4), np.uint8)
        for name, (x, y, w, h) in rects.items():
            u = grid_of(name)
            art = build_piece(theme, name, w // u, h // u)
            atlas[y:y + h, x:x + w] = up(art, w, h, u)
        pixel.save(atlas, os.path.join(OUT, theme + '.png'))
        print('ok', theme)
    # painel da grade: o mesmo acabamento dos painéis de STAGE e DIFICULDADE, em 9 fatias de 5 pixels
    # (15 unidades) com o miolo preenchido (border-image ... fill): um arquivo por tema
    for theme in data['temas']:
        g = grid_panel(theme, 540 // U, 372 // U)
        pixel.save(up(g, 540, 372), os.path.join(OUT, 'painel_grade_' + theme + '.png'))
        # painel liso dos três do meio (grade, cenário, dificuldade): 9 fatias de 3 pixels
        pixel.save(up(clean_panel(theme, 12, 12), 36, 36), os.path.join(OUT, 'painel_central_' + theme + '.png'))
    print('painéis ok')


if __name__ == '__main__':
    main()
