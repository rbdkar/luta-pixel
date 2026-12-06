"""Forma Aracnídea jogável: cada quadro da forma base do Pierre ganha o visual do fim da transformação
(quadro 11 da folha do usuário): patas de aranha saindo das costas, máscara escura com o olho magenta,
mãos envoltas em teia e a capa coberta de fios. A folha sai com o mesmo layout da base, para usar os
mesmos índices de quadro e as mesmas caixas de golpe.
"""
import math

import numpy as np
from scipy import ndimage

import prep

MASK = [(22, 10, 28, 255), (34, 16, 42, 255), (48, 24, 58, 255)]
EYE = {'core': (255, 214, 244, 255), 'glow': (255, 63, 200, 255), 'rim': (138, 26, 90, 255)}
WEB = {'ray': (242, 232, 246, 255), 'ring': (214, 192, 226, 255)}
# patas no quadro final da transformação: tudo que fica à esquerda do corpo (x < 54), da linha 20 à 56,
# com a junta no ombro de trás em (55, 34)
LEG_BOX = (20, 57, 0, 54)
LEG_JOINT = (55, 34)


def leg_layer(cell):
    y0, y1, x0, x1 = LEG_BOX
    out = np.zeros_like(cell)
    out[y0:y1, x0:x1] = cell[y0:y1, x0:x1]
    return out


def face_of(c, skin_mask):
    lab, n = ndimage.label(skin_mask(c), structure=np.ones((3, 3)))
    best = None
    for k in range(1, n + 1):
        yy, xx = np.nonzero(lab == k)
        if len(yy) < 8:
            continue
        if best is None or yy.min() < best['y0']:
            best = {'y0': yy.min(), 'y1': yy.max(), 'x0': xx.min(), 'x1': xx.max(), 'mask': lab == k}
    return best


def head_anchor(c):
    op = c[..., 3] > 0
    ys = np.nonzero(op.any(1))[0]
    return prep.head_x(c), ys.min()


def cover_shift(base, layer, dx, dy, limit=12):
    """Empurra as patas para dentro do corpo até a ponta cortada (onde elas nascem) ficar escondida atrás dele."""
    op = base[..., 3] > 0
    ys, xs = np.nonzero(layer[..., 3] > 0)
    root = xs >= LEG_BOX[3] - 3
    ry, rx = ys[root], xs[root]
    h, w = op.shape
    best, best_k = -1, 0
    for k in range(limit + 1):
        Y, X = ry + dy, rx + dx + k
        ok = (Y >= 0) & (Y < h) & (X >= 0) & (X < w)
        cov = op[Y[ok], X[ok]].mean() if ok.sum() else 0
        if cov >= 0.9:
            return dx + k
        if cov > best:
            best, best_k = cov, k
    # nenhum encaixe perfeito (golpe recebido, corpo inclinado): fica no melhor, para as patas não sumirem
    return dx + best_k


def paste_behind(base, layer, dx, dy):
    """Põe a camada (deslocada) atrás do desenho da base."""
    h, w = base.shape[:2]
    out = np.zeros_like(base)
    ys, xs = np.nonzero(layer[..., 3] > 0)
    for y, x in zip(ys, xs):
        Y, X = y + dy, x + dx
        if 0 <= Y < h and 0 <= X < w:
            out[Y, X] = layer[y, x]
    keep = base[..., 3] > 0
    out[keep] = base[keep]
    return out


def mask_face(c, face):
    out = c.copy()
    ys, xs = np.nonzero(face['mask'])
    lum = c[ys, xs, :3].astype(int).sum(1)
    cuts = np.percentile(lum, [35, 75]) if len(lum) > 3 else [0, 0]
    for y, x, l in zip(ys, xs, lum):
        out[y, x] = MASK[0] if l < cuts[0] else MASK[1] if l < cuts[1] else MASK[2]
    # olho magenta na frente do rosto, no terço de cima
    ex = face['x1'] - 2
    ey = face['y0'] + max(2, (face['y1'] - face['y0']) // 3)
    for y, x, col in [(ey, ex - 1, 'glow'), (ey, ex, 'core'), (ey, ex + 1, 'glow'), (ey + 1, ex - 1, 'glow'),
                      (ey + 1, ex, 'glow'), (ey + 1, ex + 1, 'glow'), (ey, ex - 2, 'rim'), (ey + 1, ex - 2, 'rim'),
                      (ey - 1, ex, 'rim')]:
        if 0 <= y < out.shape[0] and 0 <= x < out.shape[1] and out[y, x, 3] > 0:
            out[y, x] = EYE[col]
    return out


def web_cape(c, joint, top, line_x, skin):
    """Fios de teia sobre a metade de trás do corpo (a capa): raios saindo do ombro e anéis."""
    out = c.copy()
    op = c[..., 3] > 0
    jx, jy = joint
    rays = [math.radians(a) for a in (95, 118, 141, 164, 187, 210, 236)]
    rings = (7, 13, 20, 28)
    for y in range(top, prep.FLOOR - 13):
        for x in range(0, int(line_x)):
            if not op[y, x] or skin[y, x]:
                continue
            dx, dy = x - jx, y - jy
            r = math.hypot(dx, dy)
            if r < 3:
                continue
            a = math.atan2(dy, dx)
            on_ray = any(abs(math.sin(a - t)) * r < 0.55 and math.cos(a - t) > 0 for t in rays)
            R, G, B = (int(v) for v in c[y, x, :3])
            lum, sat = (R + G + B) / 3, max(R, G, B) - min(R, G, B)
            mauve = 70 < lum < 180 and sat < 70
            # fio em arco só entre dois raios, como numa teia de verdade (nada de cruz)
            on_ring = any(abs(r - k) < 0.5 for k in rings) and (x + y) % 2 == 0
            if on_ray:
                out[y, x] = WEB['ray']
            elif mauve:
                out[y, x] = WEB['ring'] if (x + 2 * y) % 5 else WEB['ray']
            elif on_ring:
                out[y, x] = WEB['ring']
    return out


def form_cell(c, legs, skin_mask, silk_cell, idx=0):
    op = c[..., 3] > 0
    if not op.any():
        return c.copy()
    ys, xs = np.nonzero(op)
    h, w = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
    upright = h >= 0.75 * w
    face = face_of(c, skin_mask)
    out = c.copy()
    if face is not None and upright:
        hx, top = head_anchor(c)
        lhx, ltop = legs['head']
        s = 1.12  # a folha da transformação é um pouco menor que as folhas grandes
        jx = int(round(hx + (LEG_JOINT[0] - lhx) * s))
        jy = int(round(top + (LEG_JOINT[1] - ltop) * s))
        layer = legs['layers'][(idx // 2) % len(legs['layers'])]
        dx = cover_shift(out, layer, jx - LEG_JOINT[0], jy - LEG_JOINT[1])
        if dx is not None:
            jx += dx - (jx - LEG_JOINT[0])
            out = paste_behind(out, layer, dx, jy - LEG_JOINT[1])
        out = web_cape(out, (jx, jy), face['y1'] + 3, (face['x0'] + face['x1']) / 2 - 3, skin_mask(c))
    if face is not None:
        out = mask_face(out, face)
    silk = silk_cell(c)
    keep = silk[..., 3] > 0
    out[keep] = silk[keep]
    return out


def build_form(cells, I, skin_mask, silk_cell):
    finals = [cells[i] for i in I['arachnid'][-2:]]
    body = finals[-1].copy()
    y0, y1, x0, x1 = LEG_BOX
    body[y0:y1, x0:x1] = 0  # a cabeça medida sem as patas
    legs = {'layers': [leg_layer(f) for f in finals], 'head': head_anchor(body)}
    skip = set(I['arachnid'])
    return [c.copy() if k in skip else form_cell(c, legs, skin_mask, silk_cell, k) for k, c in enumerate(cells)]
