"""Peças da interface (ChatGPT, pacote do usuário em dev/art/ui/src) → assets/ui/*.png na resolução
real dos pixels (as imagens vieram em grade de 4×4). Onde a peça fica grande demais para o lugar dela,
sai também uma versão com metade do tamanho (reduce2: cada bloco 2×2 vira o pixel mais comum).

  python3 dev/art/ui/build_ui.py        (imprime as medidas usadas no css/screens.css e no hud.css)
"""
import json
import os
from collections import Counter

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
OUT = os.path.join(HERE, '..', '..', '..', 'assets', 'ui')
GEO = {}


def art(name):
    im = Image.open(os.path.join(SRC, name + '.png')).convert('RGBA')
    a = np.array(im.resize((im.width // 4, im.height // 4), Image.NEAREST))
    a[a[..., 3] < 128] = 0
    a[a[..., 3] > 0, 3] = 255
    return a


def bbox(a):
    ys, xs = np.nonzero(a[..., 3])
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def crop(a):
    x0, y0, x1, y1 = bbox(a)
    return a[y0:y1, x0:x1].copy()


def reduce2(a):
    """Metade do tamanho: cada 2×2 vira um pixel (o mais comum; empate → o mais escuro, guarda o contorno)."""
    h, w = a.shape[0] // 2, a.shape[1] // 2
    out = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            blk = a[y * 2:y * 2 + 2, x * 2:x * 2 + 2].reshape(4, 4)
            op = blk[blk[:, 3] > 0]
            if len(op) < 2:
                continue
            cnt = Counter(tuple(p) for p in op)
            top = max(cnt.values())
            best = min((c for c, n in cnt.items() if n == top), key=lambda c: int(c[0]) + int(c[1]) + int(c[2]))
            out[y, x] = best
    return out


def save(a, name):
    Image.fromarray(a).save(os.path.join(OUT, name + '.png'), optimize=True)
    return a


def hole(a):
    """Miolo transparente: o maior retângulo vazio no meio (varre do centro para fora)."""
    h, w = a.shape[:2]
    cy, cx = h // 2, w // 2
    op = a[..., 3] > 0
    x0 = cx
    while x0 > 0 and not op[cy, x0 - 1]:
        x0 -= 1
    x1 = cx
    while x1 < w and not op[cy, x1]:
        x1 += 1
    y0 = cy
    while y0 > 0 and not op[y0 - 1, cx]:
        y0 -= 1
    y1 = cy
    while y1 < h and not op[y1, cx]:
        y1 += 1
    return [int(x0), int(y0), int(x1), int(y1)]


os.makedirs(OUT, exist_ok=True)

# fundo da seleção (cheio)
save(art('fundo_menu'), 'fundo')

# moldura ornamentada: 240×240, cantos de 48, barra de 24
m = crop(art('moldura_painel'))
save(m, 'moldura')
GEO['moldura'] = {'size': m.shape[1], 'corner': 48, 'bar': 24}

# moldura fina: só os frisos da barra (sem a faixa do meio), cantos com a gema tirada do ornamento
bar_rows = [0, 1, 2, 3, 4, 5, 17, 18, 19, 22, 23]
T = len(bar_rows)
C = 16
N = 48
prof = m[bar_rows, 120]           # perfil da barra de cima, de fora para dentro
thin = np.zeros((N, N, 4), np.uint8)
for y in range(N):
    for x in range(N):
        d = min(x, y, N - 1 - x, N - 1 - y)
        if d < T:
            thin[y, x] = prof[d]
# gema do ornamento: o losango magenta com o contorno, centrado no cruzamento das barras em cada canto
mag = np.all(m[:48, :48, :3] == [224, 64, 154], axis=-1)
gy, gx = [int(round(v.mean())) for v in np.nonzero(mag)]
R = 5
for cy, cx in [(T // 2, T // 2), (T // 2, N - 1 - T // 2), (N - 1 - T // 2, T // 2), (N - 1 - T // 2, N - 1 - T // 2)]:
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            if abs(dx) + abs(dy) > R:
                continue
            px = m[gy + dy, gx + dx]
            if abs(dx) + abs(dy) == R:
                px = np.array([5, 3, 8, 255], np.uint8)      # contorno do losango
            elif px[3] == 0:
                continue
            thin[cy + dy, cx + dx] = px
C = T
save(thin, 'moldura_fina')
GEO['moldura_fina'] = {'size': N, 'corner': C, 'bar': T}

# placa de título pela metade, sem o brasão de cima (o brasão vai separado, centrado)
p = crop(art('placa_titulo'))
p2 = reduce2(p)
# o brasão: linhas de cima até o topo da placa (onde as colunas do meio deixam de ser só o brasão)
op = p2[..., 3] > 0
w = p2.shape[1]
left_col = op[:, 2]
# topo reto da placa: a linha de cima mais comum entre as colunas do meio que não são do brasão
tops = [int(np.nonzero(op[:, x])[0].min()) for x in range(w // 4, 3 * w // 4) if op[:, x].any()]
plate_top = Counter(tops).most_common(1)[0][0]
plate = p2[plate_top:].copy()
ref = plate[:, 40].copy()
mid = [x for x in range(20, w - 20) if not np.array_equal(plate[:, x], ref)]
gx0, gx1 = min(mid), max(mid) + 1
# o brasão leva junto as 3 linhas da borda de cima embaixo dele (encaixa por cima da placa)
gem = p2[:plate_top + 3, gx0:gx1].copy()
for x in mid:
    plate[:, x] = ref                # meio da placa liso: estica sem emenda
GEO['placa_corte'] = {'top': int(plate_top), 'gem_x': [int(gx0), int(gx1)]}
save(plate, 'placa')
save(gem, 'placa_gema')
GEO['placa'] = {'w': plate.shape[1], 'h': plate.shape[0], 'gem': [gem.shape[1], gem.shape[0]]}

# botão LUTAR!
b = crop(art('botao_lutar'))
save(b, 'botao')
GEO['botao'] = {'w': b.shape[1], 'h': b.shape[0]}

# setas pela metade
s = art('setas')
L = crop(s[:, :s.shape[1] // 2])
R = crop(s[:, s.shape[1] // 2:])
save(reduce2(L), 'seta_e')
save(reduce2(R), 'seta_d')
GEO['seta'] = list(reduce2(L).shape[1::-1])

# ícones pela metade, numa fileira de 15 células de 32×32
ic = art('icones')
strip = np.zeros((32, 32 * 15, 4), np.uint8)
for i in range(15):
    cx, cy = 64 * (i % 5 + 1), 64 * (i // 5 + 1)
    cell = reduce2(crop(ic[cy - 32:cy + 32, cx - 32:cx + 32]))
    h, w = cell.shape[:2]
    oy, ox = (32 - h) // 2, (32 - w) // 2
    strip[oy:oy + h, i * 32 + ox:i * 32 + ox + w] = cell
save(strip, 'icones')

# palco, brasão do logo, moldura de retrato (inteira e pela metade)
pl = crop(art('plataforma'))
save(pl, 'plataforma')
GEO['plataforma'] = {'w': pl.shape[1], 'h': pl.shape[0]}
br = crop(art('brasao_logo'))
save(br, 'brasao')
GEO['brasao'] = {'w': br.shape[1], 'h': br.shape[0]}
rt = crop(art('moldura_retrato'))
save(rt, 'retrato')
rt2 = reduce2(rt)
save(rt2, 'retrato_meio')
GEO['retrato'] = {'w': rt.shape[1], 'h': rt.shape[0], 'hole': hole(rt)}
GEO['retrato_meio'] = {'w': rt2.shape[1], 'h': rt2.shape[0], 'hole': hole(rt2)}

# HUD: rosto, barra de vida e barra do super (inteiros), espelhados para o jogador 2; relógio pela metade
hb = crop(art('hud_barra'))
op = hb[..., 3] > 0
cols = op.any(0)
# o rosto é o primeiro bloco de colunas (até a primeira coluna vazia)
fx1 = int(np.nonzero(~cols)[0].min())
face = crop(hb[:, :fx1])
rest = hb[:, fx1:]
rows = op[:, fx1:].any(1)
ys = np.nonzero(rows)[0]
# barra de vida = primeiro bloco de linhas do resto; super = segundo
gaps = [y for y in range(ys.min(), ys.max()) if not rows[y]]
split = gaps[0] if gaps else ys.max()
life = crop(rest[:split])
sup = crop(rest[split:])
for nm, im in [('hud_rosto', face), ('hud_vida', life), ('hud_super', sup)]:
    save(im, nm)
    save(im[:, ::-1].copy(), nm + '_r')
GEO['hud_rosto'] = {'w': face.shape[1], 'h': face.shape[0], 'hole': hole(face)}
GEO['hud_vida'] = {'w': life.shape[1], 'h': life.shape[0], 'hole': hole(life)}
GEO['hud_super'] = {'w': sup.shape[1], 'h': sup.shape[0], 'hole': hole(sup)}
tm = reduce2(crop(art('hud_tempo')))
save(tm, 'hud_tempo')
GEO['hud_tempo'] = {'w': tm.shape[1], 'h': tm.shape[0], 'hole': hole(tm)}

print(json.dumps(GEO, indent=1, default=int))
