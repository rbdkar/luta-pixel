import os
"""Gera a folha da Dama a partir do rig (dm_forms + dm_poses):

  assets/sprites/dama.png    quadros 96×64 (10 colunas)
  dm_anims.json              quadros, durações e caixas dos golpes (medidas no desenho)

  python3 dm_build.py            gera tudo
  python3 dm_build.py preview    folha de contato ampliada em /tmp/dama_sheet.png
"""
import json
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ademoir'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ad_rig2 import W, H, ellipse
from dm_forms import render, grounded
from dm_poses import anims

OUT = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/'
COLS = 10
ORDER = ['idle', 'stance', 'walk', 'jump', 'fall', 'block', 'crouch', 'hurt', 'hurtHeavy', 'knockFly', 'lie', 'getup',
         'dizzy', 'win', 'jab', 'cross', 'kick', 'airKick', 'grab', 'sweep', 'pawnCast', 'knightJump', 'knightDrop',
         'knightLand', 'superPose', 'mateCall', 'domain', 'intro']


def strike_box(p):
    q = grounded(p)
    img, s = render(q)
    key = {'fist': 'hf', 'fistB': 'hb', 'foot': 'ff', 'footB': 'fb'}[p['strike']]
    m = ellipse(s[key], 3.4, 3.4)
    ys, xs = np.nonzero(m)
    return (int(xs.min()) - 48, int(ys.min()) - 64, int(xs.max()) - 48 + 1, int(ys.max()) - 64 + 1)


def union(boxes):
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def build(A):
    cells, index, table = [], {}, {}
    keyof = lambda p: json.dumps(p, sort_keys=True, default=lambda o: getattr(o, '__qualname__', str(o)) + str(id(o)))
    for name in ORDER:
        seq = A[name]
        frames, durs = [], []
        for p, dur in seq:
            k = keyof(p)
            if k not in index:
                index[k] = len(cells)
                cells.append(render(p)[0])
            frames.append(index[k])
            durs.append(round(dur, 3))
        entry = {'frames': frames, 'durations': durs}
        hits = A.get(name + '_hit')
        if hits:
            bx = union([strike_box(seq[i][0]) for i in range(hits[0], hits[1] + 1)])
            x0 = min(bx[0] - 1, 4)  # o golpe pega também quem está colado
            y0, y1 = bx[1] - 1, bx[3] + 1
            # alcance vertical: o soco reto pega agachado (13 px), a rasteira vai ao chão, a voadora aos pés
            low_to = {'airKick': 0, 'cross': -9, 'kick': -6, 'sweep': 0, 'jab': -12}.get(name)
            if low_to is not None:
                y1 = max(y1, low_to)
            if name == 'airKick':
                y0 = min(y0, -30)
            entry['hitbox'] = {'frame': hits[0], 'lastFrame': hits[1], 'x': x0, 'y': y0, 'w': bx[2] + 1 - x0, 'h': y1 - y0}
        rel = A.get(name + '_release')
        if rel is not None:
            entry['release'] = rel
        table[name] = entry
    return cells, table


def save(cells, path):
    rows = (len(cells) + COLS - 1) // COLS
    sheet = np.zeros((rows * H, COLS * W, 4), np.uint8)
    for i, img in enumerate(cells):
        y, x = (i // COLS) * H, (i % COLS) * W
        sheet[y:y + H, x:x + W] = img
    Image.fromarray(sheet, 'RGBA').save(path)
    return sheet


def contact(cells, z=3, crop=(14, 4, 82, 64)):
    x0, y0, x1, y1 = crop
    tiles = [c[y0:y1, x0:x1] for c in cells]
    cols = 10
    rows = (len(tiles) + cols - 1) // cols
    th, tw = y1 - y0, x1 - x0
    out = np.zeros((rows * (th + 2), cols * (tw + 2), 3), np.uint8)
    out[...] = (70, 84, 104)
    for i, t in enumerate(tiles):
        r, c = divmod(i, cols)
        Y, X = r * (th + 2), c * (tw + 2)
        bg = np.array((90, 110, 130) if (r + c) % 2 else (100, 118, 138), np.float32)
        a = t[..., 3:4] / 255.0
        out[Y:Y + th, X:X + tw] = (t[..., :3] * a + bg * (1 - a)).astype(np.uint8)
    im = Image.fromarray(out)
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


if __name__ == '__main__':
    A = anims()
    cells, table = build(A)
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        contact(cells).save('/tmp/dama_sheet.png')
        print(len(cells), 'quadros')
        sys.exit(0)
    save(cells, OUT + 'dama.png')
    json.dump({'anims': table, 'cols': COLS}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dm_anims.json'), 'w'), indent=1)
    print('dama: %d quadros' % len(cells))
    for n in ('jab', 'cross', 'kick', 'airKick', 'sweep'):
        print(n, table[n].get('hitbox'))
