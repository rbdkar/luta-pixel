"""Dojo: salão de madeira no fim da tarde, com o jardim aparecendo pelas portas abertas.

Camadas: jardim (longe) · parede do fundo com shoji, tokonoma, alunos e lanternas · assoalho em perspectiva.
Animado: chama das lanternas, alunos ajoelhados respirando, poeira na luz (por código, em arena.js).
Saída: assets/backgrounds/dojo_*.png
"""
import math
import sys
import numpy as np
import px
from px import col, new, draw, save

WOOD_D, WOOD, WOOD_L = '#3d2a20', '#5c4030', '#7a5a40'
PAPER, PAPER_S, LATTICE = '#cdbf9c', '#b9aa88', '#8c7858'


def garden():
    """Jardim visto de dentro: tudo claro e pouco saturado, para ficar longe."""
    im = new()
    im = px.vgrad(im, 0, 150, ['#c9d6d2', '#d6dcc8', '#e6dfc0', '#efe3bd'])
    d = draw(im)
    # serras
    for x in range(px.W):
        h1 = 104 + int(9 * math.sin(x / 37.0) + 5 * math.sin(x / 13.0 + 1))
        d.line([(x, h1), (x, 150)], fill=col('#aebfb2'))
        h2 = 120 + int(7 * math.sin(x / 23.0 + 2) + 3 * math.sin(x / 7.0))
        d.line([(x, h2), (x, 150)], fill=col('#93aa96'))
    # chão do jardim: musgo e cascalho claro
    im = px.vgrad(im, 150, 192, ['#8fa37e', '#9aa884', '#b5b294', '#c4bda0'])
    im = px.speckle(im, (0, 152, px.W, 192), ['#7f956f', '#a9b38e'], 0.08, 3)
    d = draw(im)
    # cerca de bambu ao fundo
    for x in range(0, px.W, 5):
        d.line([(x, 138), (x, 151)], fill=col('#a39a72'))
    d.line([(0, 141), (px.W, 141)], fill=col('#8a8160'))
    d.line([(0, 148), (px.W, 148)], fill=col('#8a8160'))

    def pine(cx, base, s=1.0):
        d.rectangle([cx - 1, base - int(34 * s), cx + 1, base], fill=col('#6a5a48'))
        for k, (dy, w) in enumerate(((34, 9), (27, 13), (19, 17), (11, 12))):
            y = base - int(dy * s)
            ox = (-5, 4, -3, 6)[k]
            d.ellipse([cx + ox - w, y - 5, cx + ox + w, y + 4], fill=col('#62806a'))
            d.ellipse([cx + ox - w + 2, y - 5, cx + ox + w - 4, y], fill=col('#7c9a7e'))

    def maple(cx, base):
        d.rectangle([cx - 1, base - 26, cx, base], fill=col('#6a5548'))
        for (ox, oy, r) in ((-8, -30, 9), (5, -34, 10), (12, -25, 8), (-2, -24, 9)):
            d.ellipse([cx + ox - r, base + oy - r + 2, cx + ox + r, base + oy + r - 2], fill=col('#b98a68'))
        for (ox, oy, r) in ((-9, -33, 5), (5, -37, 6), (11, -28, 4)):
            d.ellipse([cx + ox - r, base + oy - r + 2, cx + ox + r, base + oy + r - 3], fill=col('#cfa57e'))

    def lantern(cx, base):
        g, gl, gd = col('#8e9088'), col('#a8aaa0'), col('#6f7268')
        d.rectangle([cx - 4, base - 2, cx + 4, base], fill=gd)
        d.rectangle([cx - 1, base - 12, cx + 1, base - 3], fill=g)
        d.rectangle([cx - 4, base - 18, cx + 4, base - 13], fill=g)
        d.rectangle([cx - 1, base - 17, cx + 1, base - 14], fill=col('#e8d49a'))
        d.polygon([(cx - 7, base - 18), (cx + 7, base - 18), (cx + 2, base - 23), (cx - 2, base - 23)], fill=gl)
        d.rectangle([cx - 1, base - 25, cx + 1, base - 24], fill=g)

    def rock(cx, base, w, h):
        d.ellipse([cx - w, base - h, cx + w, base + h // 2], fill=col('#84877c'))
        d.ellipse([cx - w + 1, base - h, cx + w - 3, base - 1], fill=col('#9fa296'))

    for cx in (150, 262, 398):
        pine(cx, 156, 1.0 if cx != 262 else 1.15)
    for cx in (196, 330, 96, 440):
        maple(cx, 158)
    for cx in (176, 352, 236, 300):
        lantern(cx, 164)
    for cx, w, h in ((212, 9, 5), (290, 7, 4), (372, 10, 6), (130, 8, 5)):
        rock(cx, 168, w, h)
    # laguinho
    d.ellipse([228, 172, 300, 184], fill=col('#9db8be'))
    d.line([(240, 176), (262, 176)], fill=col('#c3d6d6'))
    d.line([(266, 180), (288, 180)], fill=col('#c3d6d6'))
    # varanda de madeira na frente da porta
    d.rectangle([0, 186, px.W, 191], fill=col('#8a6c50'))
    d.line([(0, 186), (px.W, 186)], fill=col('#a88a66'))
    return im


def shoji(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=col(PAPER))
    # sombra suave no alto do papel (a viga faz sombra)
    for x in range(x0, x1 + 1):
        for y in range(y0, y0 + 6):
            if (x + y) % 2 == 0:
                d.point((x, y), fill=col(PAPER_S))
    for x in range(x0, x1 + 1, 12):
        d.line([(x, y0), (x, y1)], fill=col(LATTICE))
    for y in range(y0, y1 + 1, 16):
        d.line([(x0, y), (x1, y)], fill=col(LATTICE))
    d.rectangle([x0, y0, x1, y1], outline=col(WOOD))


def wall():
    im = new()
    d = draw(im)
    TOP, BEAM, PAN0, PAN1 = 0, 58, 67, 160
    # alto: forro escuro com treliça (ranma)
    d.rectangle([0, TOP, px.W, BEAM], fill=col('#2c1e18'))
    for x in range(0, px.W, 6):
        d.line([(x, 30), (x, BEAM - 2)], fill=col('#4a3426'))
    d.rectangle([0, 26, px.W, 29], fill=col(WOOD_D))
    d.rectangle([0, 0, px.W, 8], fill=col('#1e1410'))
    # viga
    d.rectangle([0, BEAM, px.W, PAN0 - 1], fill=col(WOOD))
    d.line([(0, BEAM), (px.W, BEAM)], fill=col(WOOD_L))
    d.line([(0, PAN0 - 1), (px.W, PAN0 - 1)], fill=col(WOOD_D))
    # painéis: fechado | meio aberto | tokonoma | meio aberto | fechado
    posts = [16, 112, 208, 304, 400, 496]
    shoji(d, -80, PAN0, 16, PAN1)
    shoji(d, 16, PAN0, 112, PAN1)
    shoji(d, 112, PAN0, 160, PAN1)          # metade fechada; 160..208 fica aberto (transparente)
    shoji(d, 352, PAN0, 400, PAN1)
    shoji(d, 400, PAN0, 496, PAN1)
    shoji(d, 496, PAN0, 600, PAN1)
    # trilho das portas abertas
    for x0, x1 in ((160, 208), (304, 352)):
        d.rectangle([x0, PAN1 - 2, x1, PAN1], fill=col(WOOD))
    # tokonoma (nicho): parede de barro, mais escura e calma
    d.rectangle([208, PAN0, 304, PAN1], fill=col('#9a8a68'))
    im2 = px.speckle(im, (209, PAN0, 304, PAN1), ['#a39472', '#8f7f5e'], 0.12, 5)
    im.paste(im2)
    d = draw(im)
    d.rectangle([208, PAN0, 304, PAN0 + 5], fill=col('#7d6e52'))
    # pergaminho com o círculo de pincel e o selo
    sx0, sx1 = 240, 272
    d.rectangle([sx0 - 2, 82, sx1 + 2, 84], fill=col(WOOD_D))
    d.rectangle([sx0, 85, sx1, 140], fill=col('#d8cdaa'))
    d.rectangle([sx0, 85, sx1, 88], fill=col('#8a6a52'))
    d.rectangle([sx0, 135, sx1, 140], fill=col('#8a6a52'))
    d.rectangle([sx0 - 2, 141, sx1 + 2, 143], fill=col(WOOD_D))
    ink = col('#3a3432')
    for a in range(20, 345, 4):
        r = 10
        cx, cy = 256 + r * math.cos(math.radians(a - 80)), 108 + r * math.sin(math.radians(a - 80))
        t = 2 if a < 250 else 1
        d.rectangle([round(cx) - t // 2, round(cy) - t // 2, round(cx) + (t - 1) // 2 + (1 if a < 150 else 0), round(cy) + (t - 1) // 2], fill=ink)
    d.rectangle([263, 126, 266, 129], fill=col('#a8483c'))
    # mesinha com bonsai e incenso
    d.rectangle([228, 150, 284, 152], fill=col(WOOD_D))
    d.rectangle([232, 153, 234, 160], fill=col(WOOD_D))
    d.rectangle([278, 153, 280, 160], fill=col(WOOD_D))
    d.rectangle([238, 146, 250, 149], fill=col('#5a6a78'))
    d.line([(244, 145), (244, 139)], fill=col('#5a4636'))
    d.line([(244, 141), (248, 138)], fill=col('#5a4636'))
    for (ox, oy, r) in ((-3, -9, 4), (4, -11, 4), (0, -13, 3)):
        d.ellipse([244 + ox - r, 148 + oy - r + 1, 244 + ox + r, 148 + oy + r - 1], fill=col('#5f7d5c'))
    d.ellipse([240, 133, 245, 136], fill=col('#7c9a74'))
    d.rectangle([266, 147, 272, 149], fill=col('#8a5a48'))
    d.line([(269, 146), (269, 143)], fill=col('#6a5a50'))
    # rodapé de tábuas: faixa calma atrás do tronco dos lutadores
    d.rectangle([0, PAN1 + 1, px.W, 191], fill=col('#6b4c36'))
    for x in range(-8, px.W, 32):
        d.line([(x, PAN1 + 3), (x, 189)], fill=col('#5a3f2e'))
    d.line([(0, PAN1 + 1), (px.W, PAN1 + 1)], fill=col('#86644a'))
    d.rectangle([0, 188, px.W, 191], fill=col('#4a3326'))
    # as portas abertas voltam a ser buraco (até o rodapé: dá para ver a varanda)
    a = np.array(im)
    for x0, x1 in ((161, 207), (305, 351)):
        a[PAN0:PAN1 - 2, x0:x1 + 1] = 0
    im = px.Image.fromarray(a, 'RGBA')
    d = draw(im)
    # pilares
    for x in posts:
        d.rectangle([x - 4, PAN0, x + 4, 191], fill=col(WOOD))
        d.line([(x - 4, PAN0), (x - 4, 191)], fill=col(WOOD_L))
        d.line([(x + 4, PAN0), (x + 4, 191)], fill=col(WOOD_D))
        d.rectangle([x - 6, 184, x + 6, 191], fill=col(WOOD_D))
    # ganchos das lanternas (as lanternas são animadas: ficam em dojo_lantern.png)
    for x in (112, 208, 304, 400):
        d.rectangle([x - 9, PAN0, x - 8, 84], fill=col('#2c2420'))
    # suporte de espadas de madeira (esquerda) e tambor (direita)
    for k, y in enumerate((96, 106, 116)):
        d.line([(34, y), (92, y - 3)], fill=col('#4a3528'))
        d.line([(34, y + 1), (92, y - 2)], fill=col('#6e5440'))
        d.rectangle([44, y - 2, 46, y + 2], fill=col('#2c2420'))
    d.rectangle([30, 90, 32, 124], fill=col(WOOD_D))
    d.rectangle([94, 86, 96, 122], fill=col(WOOD_D))
    cx, cy = 448, 138
    d.rectangle([cx - 20, 150, cx - 17, 160], fill=col(WOOD_D))
    d.rectangle([cx + 17, 150, cx + 20, 160], fill=col(WOOD_D))
    d.ellipse([cx - 19, cy - 19, cx + 19, cy + 19], fill=col('#7a4a38'))
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=col('#c9b88e'))
    d.ellipse([cx - 15, cy - 15, cx + 11, cy + 11], fill=col('#d6c79e'))
    for a_ in range(0, 360, 30):
        d.point((cx + round(17 * math.cos(math.radians(a_))), cy + round(17 * math.sin(math.radians(a_)))), fill=col('#2c2420'))
    # faixas de pano penduradas na viga (cores apagadas)
    for x, c1, c2 in ((60, '#6f4a4a', '#8a5e58'), (448, '#4a5a6f', '#5e708a')):
        d.rectangle([x - 12, PAN0 - 1, x + 12, PAN0 + 16], fill=col(c1))
        d.rectangle([x - 12, PAN0 + 17, x - 1, PAN0 + 19], fill=col(c1))
        d.rectangle([x + 1, PAN0 + 17, x + 12, PAN0 + 19], fill=col(c1))
        d.rectangle([x - 5, PAN0 + 4, x + 5, PAN0 + 12], outline=col(c2))
        d.line([(x - 2, PAN0 + 8), (x + 2, PAN0 + 8)], fill=col(c2))
    return px.desat(im, 0.08)


def lantern_frames():
    """Lanterna de papel pendurada: a chama treme (4 quadros de 12x22)."""
    frames = []
    glows = [('#e8b860', '#f6dc98'), ('#e2ac52', '#f0d088'), ('#ecc06a', '#fae6a8'), ('#deA44c'.lower(), '#ecc87c')]
    for k, (body, core) in enumerate(glows):
        f = new(12, 22)
        d = draw(f)
        d.line([(5, 0), (5, 4)], fill=col('#2c2420'))
        d.line([(6, 0), (6, 4)], fill=col('#2c2420'))
        d.rectangle([3, 4, 8, 5], fill=col('#2c2420'))
        d.rectangle([2, 6, 9, 17], fill=col(body))
        d.rectangle([1, 8, 10, 15], fill=col(body))
        cy = (10, 11, 10, 12)[k]
        d.rectangle([4, cy - 2, 7, cy + 3], fill=col(core))
        d.rectangle([5, cy - 3, 6, cy + 4], fill=col(core))
        for y in (8, 11, 14):
            d.line([(1, y), (10, y)], fill=col('#b8843e'))
        d.rectangle([3, 18, 8, 19], fill=col('#2c2420'))
        d.line([(5, 20), (5, 21)], fill=col('#8a3c34'))
        d.line([(6, 20), (6, 21)], fill=col('#8a3c34'))
        frames.append(f)
    return px.strip(frames)


def student_frames():
    """Alunos ajoelhados de frente (seiza), em cores apagadas; 3 tipos x 2 quadros (respira/olha)."""
    frames = []
    looks = [('#2e2a2a', '#b89a80', '#a59d8c', '#5a5a66'), ('#4a3a30', '#a8866c', '#9d9686', '#7a5a3c'), ('#262430', '#c0a288', '#aba392', '#6a3c3c')]
    for hair, skin, gi, belt in looks:
        for k in range(2):
            f = new(16, 20)
            d = draw(f)
            y = k  # no segundo quadro o corpo desce 1 px
            gi_s = px.mix(gi, '#000000', 0.22)
            d.polygon([(2, 19), (13, 19), (12, 9 + y), (3, 9 + y)], fill=col(gi))       # tronco
            d.rectangle([1, 15, 14, 19], fill=col(gi))                                   # pernas dobradas
            d.line([(1, 19), (14, 19)], fill=gi_s)
            d.line([(7, 9 + y), (8, 13 + y)], fill=gi_s)                                 # gola
            d.line([(8, 9 + y), (7, 13 + y)], fill=gi_s)
            d.rectangle([3, 14, 12, 14], fill=col(belt))
            d.rectangle([5, 16, 6, 17], fill=col(skin))                                  # mãos nas coxas
            d.rectangle([9, 16, 10, 17], fill=col(skin))
            d.rectangle([5, 3 + y, 10, 8 + y], fill=col(skin))                           # cabeça
            d.rectangle([5, 2 + y, 10, 4 + y], fill=col(hair))
            d.rectangle([4, 3 + y, 4, 6 + y], fill=col(hair))
            d.rectangle([11, 3 + y, 11, 6 + y], fill=col(hair))
            d.point((6, 6 + y), fill=col('#2a2424'))
            d.point((9, 6 + y), fill=col('#2a2424'))
            frames.append(px.outline(f, '#2e211c'))
    return frames


def floor():
    """Assoalho encerado: tábuas correndo para o fundo, mais claras perto das portas (luz do jardim)."""
    base = ['#5a3f2e', '#664834', '#72523b', '#7e5c42', '#8a6649', '#977251']
    seam = col('#4a3325')
    PL = 14

    def vrow(i):
        s = (px.HORIZON - px.LIP + i + 0.5) / px.HORIZON
        return px.HORIZON * (1 / s - 1) * 2.2

    def tex(u, v, i):
        s = (px.HORIZON - px.LIP + i + 0.5) / px.HORIZON
        plank = np.floor((u + 1400) / PL).astype(int)
        # faixas limpas: clareia para o fundo; cada tábua varia um tom
        depth = min(4, max(0, int((v[0] + 44) / 80 * 4.6)))
        var = ((plank * 7919) % 5 == 0).astype(int) - ((plank * 104729) % 7 == 0).astype(int)
        idx = np.clip(depth + var, 0, len(base) - 1)
        out = px.pick(base, idx)
        # luz das portas abertas: dois trapézios mais claros que somem para a frente
        for c in (184, 328):
            du = np.abs(u - (c - 256) / 0.7)
            lit = (du < 33) & (v > 8)
            edge_d = (du >= 28) | (v < 14)
            keep = lit & (~edge_d | ((np.arange(len(u)) + i) % 2 == 0))
            out[keep] = px.pick(base, np.clip(idx + 2, 0, 5))[keep]
        edge = ((u + 1400) % PL) < (1.0 / s)
        out[edge] = seam
        # emendas de topo desencontradas (1 linha de altura)
        off = (plank * 37) % 46
        butt = np.floor((v + 300 + off) / 46) != np.floor((vrow(i + 1) + 300 + off) / 46)
        out[butt & ~edge] = seam
        return out

    im = px.floor(tex)
    d = draw(im)
    d.line([(0, 0), (px.FLOOR_W, 0)], fill=col('#35241b'))   # sombra no pé da parede
    d.line([(0, 1), (px.FLOOR_W, 1)], fill=col('#4a3325'))
    return px.desat(im, 0.06)


def main():
    g, w, f = garden(), wall(), floor()
    save(g, 'dojo_far')
    save(w, 'dojo_mid')
    save(f, 'dojo_floor')
    save(lantern_frames(), 'dojo_lantern')
    st = student_frames()
    for k in range(3):
        save(px.strip(st[k * 2:k * 2 + 2]), 'dojo_student%d' % (k + 1))
    if len(sys.argv) > 1:
        for name, cam in (('centro', 0.5), ('esq', 0.0)):
            px.review([(g, 0.3, px.LIP), (w, 0.7, px.LIP)], f, sys.argv[1] + '/dojo_prev_%s.png' % name, cam=cam, back='#1a0f08')


if __name__ == '__main__':
    main()
