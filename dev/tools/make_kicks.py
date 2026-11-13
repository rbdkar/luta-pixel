import os
"""Chutes para quem só socava (Garoto e Óculos/Soldador) e rasteira do Encapuzado/Brasa.

Mantém o tronco e a cabeça da arte original de cada quadro e redesenha só as pernas,
nas cores da calça e do tênis de cada um (contorno de 1 px, luz de cima).

  player.png  +28 chute (preparação) +29 chute esticado +30 rasteira +31 chute aéreo
  npc.png     +49 chute (preparação) +50 chute esticado +51 rasteira +52 chute aéreo
  hood.png    +48 rasteira (o brasa.png sai do hood.png pelo make_brasa.py)

  python3 make_kicks.py            grava as folhas
  python3 make_kicks.py review     só a prévia
"""
import sys
import numpy as np
from PIL import Image

import rig

G = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/'
REVIEW = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'


def load(name, fw):
    im = np.array(Image.open(G + name + '.png').convert('RGBA'))
    return im, [im[:, i * fw:(i + 1) * fw].copy() for i in range(im.shape[1] // fw)]


def upper(frame, cut, dx=0, dy=0, keep=None):
    """Parte de cima do quadro (linhas <= cut), deslocada. keep(y, x) decide pixels abaixo do corte."""
    h, w = frame.shape[:2]
    out = np.zeros_like(frame)
    for y in range(h):
        for x in range(w):
            if not frame[y, x, 3]:
                continue
            if y > cut and not (keep and keep(y, x, frame[y, x])):
                continue
            ty, tx = y + dy, x + dx
            if 0 <= ty < h and 0 <= tx < w:
                out[ty, tx] = frame[y, x]
    return out


def legs(fw, fh, outline, pants, shoe, segs, shoes):
    """segs: [(p0, p1, raio, de_tras)] pernas; shoes: [(p0, p1, raio)] tênis."""
    rig.set_size(fw, fh)
    c = rig.Canvas(outline)
    back = [s for s in segs if s[3]]
    front = [s for s in segs if not s[3]]
    dim = tuple(pants[i] for i in (1, 2, 2))
    for (p0, p1, r, _) in back:
        c.part(rig.capsule(p0, p1, r), dim)
    for (p0, p1, r) in shoes[:1]:
        c.part(rig.capsule(p0, p1, r), shoe, light_rim=False)
    for (p0, p1, r, _) in front:
        c.part(rig.capsule(p0, p1, r), pants, inner=outline)
    for (p0, p1, r) in shoes[1:]:
        c.part(rig.capsule(p0, p1, r), shoe, inner=outline, light_rim=False)
    return c.finish()


def compose(base_legs, top):
    out = base_legs.copy()
    m = top[:, :, 3] > 0
    out[m] = top[m]
    return out


# ------------------------------------------------------------------ Garoto (40×32, pés em y = 31)
KID = dict(outline='#040303', pants=('#4d494c', '#39373a', '#282529'), shoe=('#e2dfe1', '#c2bfbf', '#8f7e79'))


def kid_frames(fr):
    guard, crouch = fr[27], fr[26]
    L = lambda segs, shoes: legs(40, 32, KID['outline'], KID['pants'], KID['shoe'], segs, shoes)
    out = {}
    # preparação: joelho da frente erguido
    lg = L([((18.5, 26.8), (18.2, 30.2), 1.6, True), ((21.5, 26.6), (25.2, 25.4), 1.5, False), ((25.2, 25.4), (24.2, 28.6), 1.4, False)],
           [((17.0, 30.6), (20.0, 30.6), 1.0), ((23.4, 28.8), (25.6, 28.8), 0.9)])
    out['chamber'] = compose(lg, upper(guard, 26))
    # chute esticado na altura do quadril (o corpo inclina 1 px para trás)
    lg = L([((17.5, 26.8), (17.2, 30.2), 1.6, True), ((20.5, 26.4), (30.5, 25.6), 1.5, False)],
           [((16.0, 30.6), (19.0, 30.6), 1.0), ((30.0, 25.6), (33.4, 25.6), 1.1)])
    out['out'] = compose(lg, upper(guard, 26, dx=-1))
    # rasteira: agachado, perna da frente varrendo o chão
    lg = L([((17.2, 27.6), (14.0, 30.0), 1.5, True), ((20.5, 28.2), (31.5, 30.2), 1.4, False)],
           [((12.5, 30.6), (15.5, 30.6), 1.0), ((31.0, 30.4), (34.6, 30.4), 1.0)])
    out['sweep'] = compose(lg, upper(crouch, 26, dy=1))
    # chute aéreo: perna de trás dobrada, a da frente na diagonal para baixo
    lg = L([((17.5, 26.6), (14.5, 28.4), 1.5, True), ((14.5, 28.4), (17.5, 30.0), 1.3, True), ((20.5, 26.6), (29.0, 29.6), 1.5, False)],
           [((16.5, 30.2), (19.0, 30.2), 0.9), ((28.5, 29.8), (31.8, 30.6), 1.0)])
    out['air'] = compose(lg, upper(guard, 26))
    return out


# ------------------------------------------------------------------ Óculos (50×43, pés em y = 42)
NPC = dict(outline='#100c0e', pants=('#4b4747', '#383538', '#2d2b2d'), shoe=('#f3f0f0', '#e5e1df', '#b9b1ae'))


def npc_frames(fr):
    guard, crouch = fr[45], fr[41]
    L = lambda segs, shoes: legs(50, 43, NPC['outline'], NPC['pants'], NPC['shoe'], segs, shoes)
    out = {}
    lg = L([((21.5, 33.5), (21.0, 40.8), 2.1, True), ((25.5, 33.4), (31.5, 30.8), 2.0, False), ((31.5, 30.8), (29.6, 36.6), 1.8, False)],
           [((19.4, 41.2), (24.0, 41.2), 1.3), ((28.4, 37.2), (32.2, 37.2), 1.2)])
    out['chamber'] = compose(lg, upper(guard, 32))
    lg = L([((20.5, 33.5), (20.0, 40.8), 2.1, True), ((24.5, 33.2), (40.0, 31.6), 2.0, False)],
           [((18.4, 41.2), (23.0, 41.2), 1.3), ((39.4, 31.6), (44.2, 31.6), 1.3)])
    out['out'] = compose(lg, upper(guard, 32, dx=-1))
    # rasteira: o quadro agachado (mão no chão) com a perna varrendo para a frente
    WHITE_GREY = {(0x2d, 0x2b, 0x2d), (0x38, 0x35, 0x38), (0x4b, 0x47, 0x47), (0xec, 0xe8, 0xe8), (0xe5, 0xe1, 0xdf),
                  (0xf3, 0xf0, 0xf0), (0xda, 0xd4, 0xd2), (0xb9, 0xb1, 0xae), (0xcc, 0xc4, 0xc2), (0xa1, 0x9b, 0x99),
                  (0x82, 0x7c, 0x7a), (0x66, 0x61, 0x5f), (0x10, 0x0c, 0x0e)}
    # mantém a mão no chão (colunas 23+), apaga as pernas originais (cinza/branco à esquerda)
    keep = lambda y, x, p: x >= 23 or tuple(int(v) for v in p[:3]) not in WHITE_GREY
    lg = L([((17.5, 36.5), (12.5, 40.0), 2.0, True), ((20.5, 37.2), (42.5, 40.4), 1.9, False)],
           [((10.5, 41.0), (15.0, 41.0), 1.2), ((42.0, 40.6), (46.6, 40.6), 1.2)])
    out['sweep'] = compose(lg, upper(crouch, 32, keep=keep))
    lg = L([((21.5, 33.5), (17.5, 36.4), 2.0, True), ((17.5, 36.4), (21.0, 39.0), 1.8, True), ((25.0, 33.6), (36.5, 38.6), 2.0, False)],
           [((20.0, 39.6), (23.6, 39.6), 1.1), ((36.0, 39.0), (40.4, 40.2), 1.2)])
    out['air'] = compose(lg, upper(guard, 32))
    return out


# ------------------------------------------------------------------ Encapuzado (38×36, pés em y = 35)
HOOD = dict(outline='#0b0311', pants=('#361557', '#261039', '#180926'), shoe=('#a88099', '#774780', '#5b3c63'))


def hood_frames(fr):
    crouch = fr[47]
    L = lambda segs, shoes: legs(38, 36, HOOD['outline'], HOOD['pants'], HOOD['shoe'], segs, shoes)
    lg = L([((16.0, 28.6), (12.0, 31.5), 1.7, True), ((12.0, 31.5), (15.0, 34.2), 1.5, True), ((19.5, 29.6), (32.5, 33.4), 1.7, False)],
           [((13.0, 34.6), (16.4, 34.6), 1.1), ((32.0, 33.6), (36.4, 33.6), 1.1)])
    return {'sweep': compose(lg, upper(crouch, 24, dy=3))}


def preview(frames, name, scale=8):
    fh, fw = frames[0].shape[:2]
    o = Image.new('RGBA', (len(frames) * (fw + 3) * scale, fh * scale), (70, 92, 128, 255))
    for i, f in enumerate(frames):
        o.alpha_composite(Image.fromarray(f).resize((fw * scale, fh * scale), Image.NEAREST), (i * (fw + 3) * scale, 0))
    o.save(REVIEW + name)


if __name__ == '__main__':
    review = len(sys.argv) > 1 and sys.argv[1] == 'review'
    jobs = [('player', 40, 28, kid_frames, ['chamber', 'out', 'sweep', 'air']),
            ('npc', 50, 49, npc_frames, ['chamber', 'out', 'sweep', 'air']),
            ('hood', 38, 48, hood_frames, ['sweep'])]
    for name, fw, first, fn, order in jobs:
        im, fr = load(name, fw)
        base = fr[:first]  # recomeça do original (rodar de novo não duplica)
        new = fn(base)
        extra = [new[k] for k in order]
        preview([base[27 if name == 'player' else 45 if name == 'npc' else 28]] + extra, 'kicks_' + name + '.png')
        if not review:
            Image.fromarray(np.concatenate(base + extra, axis=1)).save(G + name + '.png')
        print(name, len(base), '+', len(extra))
