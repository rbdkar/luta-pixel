import os
"""Separa as partes do Óculos em cada quadro (cabelo, rosto, braços, camiseta, tênis,
mochila, calça) para vestir o Soldador por cima da arte original."""
import numpy as np
from PIL import Image
from collections import deque

SRC = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/npc.png'
FW, FH = 50, 43

def h(c):
    c = c.lstrip('#')
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))

HAIR = {h(c) for c in ('161110', '1d1817', '251f1f')}
OUTL = {h(c) for c in ('080403', '100c0e')}
SKIN = {h(c) for c in ('2b1109', '401f15', '572d20', '6d3b2a', '7e4633', '8f503a', 'a15d44', 'c38c75')}
WHITE = {h(c) for c in ('ece8e8', 'e5e1df', 'f3f0f0', 'dad4d2', 'b9b1ae', 'ccc4c2', 'a19b99', '827c7a', '66615f')}
GREY = {h(c) for c in ('2d2b2d', '383538', '4b4747')}


def components(mask):
    H, W = mask.shape
    lab = np.zeros((H, W), int)
    n = 0
    comps = []
    for y in range(H):
        for x in range(W):
            if mask[y, x] and not lab[y, x]:
                n += 1
                q = deque([(y, x)])
                lab[y, x] = n
                pts = []
                while q:
                    cy, cx = q.popleft()
                    pts.append((cy, cx))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = n
                            q.append((ny, nx))
                comps.append(pts)
    return comps


def classify(fr):
    """fr: array HxWx4. Retorna dict nome -> máscara booleana."""
    H, W = fr.shape[:2]
    rgb = [[tuple(fr[y, x, :3]) if fr[y, x, 3] else None for x in range(W)] for y in range(H)]
    def m(cset):
        return np.array([[rgb[y][x] in cset for x in range(W)] for y in range(H)])
    hair_any = m(HAIR)
    skin = m(SKIN)
    white = m(WHITE)
    grey = m(GREY)
    opaque = fr[:, :, 3] > 0
    comps = components(hair_any)
    hair = np.zeros((H, W), bool)
    if comps:
        big = max(comps, key=len)
        for y, x in big:
            hair[y, x] = True
    hy, hx = np.where(hair)
    hc = (hy.mean(), hx.mean()) if len(hy) else (10, 25)
    # distância de cada pixel até o cabelo mais próximo
    if len(hy):
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.full((H, W), 99.0)
        for y, x in zip(hy, hx):
            d = np.minimum(d, np.hypot(yy - y, xx - x))
    else:
        d = np.full((H, W), 99.0)
    oy, ox = np.where(opaque)
    L = np.max(np.hypot(oy - hc[0], ox - hc[1]))
    dist_c = np.hypot(np.mgrid[0:H, 0:W][0] - hc[0], np.mgrid[0:H, 0:W][1] - hc[1])
    face = skin & (d <= 7.5)
    arms = skin & ~face
    # brancos: brilho dos óculos (colado no rosto), tênis (longe da cabeça), camiseta (resto)
    glint = np.zeros((H, W), bool)
    shoes = np.zeros((H, W), bool)
    shirt = np.zeros((H, W), bool)
    for comp in components(white):
        ys = np.array([p[0] for p in comp]); xs = np.array([p[1] for p in comp])
        cd = np.hypot(ys.mean() - hc[0], xs.mean() - hc[1])
        near_face = np.mean([d[y, x] for y, x in comp]) <= 5 and len(comp) <= 4
        target = glint if near_face else shoes if cd > 0.66 * L else shirt
        for y, x in comp:
            target[y, x] = True
    # mochila x calça: componentes cinza (com os escuros que não são cabelo)
    dark = (grey | hair_any) & ~hair
    bag = np.zeros((H, W), bool)
    pants = np.zeros((H, W), bool)
    # tênis "engordado" 2 px: a calça encosta neles, a mochila não
    near_shoe = shoes.copy()
    for _ in range(2):
        g = near_shoe.copy()
        g[1:, :] |= near_shoe[:-1, :]; g[:-1, :] |= near_shoe[1:, :]
        g[:, 1:] |= near_shoe[:, :-1]; g[:, :-1] |= near_shoe[:, 1:]
        near_shoe = g
    for comp in components(dark):
        ys = np.array([p[0] for p in comp]); xs = np.array([p[1] for p in comp])
        cd = np.hypot(ys.mean() - hc[0], xs.mean() - hc[1])
        touches = any(near_shoe[y, x] for y, x in comp)
        target = pants if touches or cd > 0.62 * L else bag
        for y, x in comp:
            target[y, x] = True
    return dict(hair=hair, face=face, arms=arms, glint=glint, shoes=shoes, shirt=shirt, bag=bag, pants=pants,
                hc=hc, L=L, opaque=opaque)


if __name__ == '__main__':
    im = np.array(Image.open(SRC).convert('RGBA'))
    n = im.shape[1] // FW
    S = 5
    cols = 10
    rows = (n + cols - 1) // cols
    out = Image.new('RGBA', (cols * FW * S, rows * FH * S), (40, 46, 60, 255))
    colors = dict(hair=(60, 220, 90), face=(170, 100, 70), arms=(250, 220, 40), glint=(0, 255, 255),
                  shoes=(255, 0, 255), shirt=(255, 255, 255), bag=(230, 40, 40), pants=(60, 90, 230))
    for f in range(n):
        fr = im[:, f * FW:(f + 1) * FW]
        seg = classify(fr)
        vis = np.zeros((FH, FW, 4), np.uint8)
        vis[seg['opaque']] = (20, 20, 20, 255)
        for k, c in colors.items():
            vis[seg[k]] = c + (255,)
        tile = Image.fromarray(vis).resize((FW * S, FH * S), Image.NEAREST)
        out.alpha_composite(tile, ((f % cols) * FW * S, (f // cols) * FH * S))
    out.save(os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/welder_seg.png')
    print('ok', n)
