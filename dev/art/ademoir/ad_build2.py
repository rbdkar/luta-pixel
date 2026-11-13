"""Gera as folhas novas do Ademoir a partir do rig (ad_forms + ad_poses):

  assets/sprites/ademoir.png          forma base (com o cajado) + a transformação em armadura
  assets/sprites/ademoir_armor3/2/1.png  forma de armadura (inteira, rachada, quase quebrando)
  ad_anims.json                        quadros, durações e caixas dos golpes das duas formas

  python3 ad_build2.py            gera tudo
  python3 ad_build2.py morph      só a prévia da transformação
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ademoir'))
from ad_rig2 import W, H, capsule, ellipse, add, d, lerp, hexc, pose
from ad_forms import render, grounded, CA
from ad_poses import base_anims, armor_anims

OUT = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/sprites/'
COLS = 10
ORDER = ['idle', 'stance', 'walk', 'jump', 'fall', 'block', 'crouch', 'hurt', 'hurtHeavy', 'knockFly', 'lie', 'getup',
         'dizzy', 'win', 'jab', 'cross', 'kick', 'airKick', 'grab', 'sweep', 'rootCast', 'armorCast', 'superPose',
         'oakDash', 'oakHit1', 'oakHit2', 'oakHit3', 'oakPlant', 'domain', 'intro']


# ---------------------------------------------------------------- transformação (folha base)
def _vines(img, y_cut, seed, strength=1.0):
    """Cipós verdes enrolando na faixa da transformação (na borda entre a forma velha e a nova)."""
    a = img[..., 3] > 0
    rng = np.random.default_rng(seed)
    cols = [hexc(c) for c in ('#bfe676', '#7ab943', '#40802d')]
    for y in range(max(0, int(y_cut) - 2), min(H, int(y_cut) + 2)):
        xs = np.nonzero(a[y])[0]
        if not len(xs):
            continue
        for x in range(xs.min() - 1, xs.max() + 2):
            if 0 <= x < W and ((x + y * 2 + seed) % 3 != 0) and rng.random() < 0.85 * strength:
                img[y, x] = cols[(x + y) % 3]
    # folhinhas soltas subindo
    for _ in range(int(6 * strength)):
        y = int(y_cut) - int(rng.integers(2, 10))
        x = int(rng.integers(36, 62))
        if 0 <= y < H and 0 <= x < W and img[y, x, 3] == 0:
            img[y, x] = cols[int(rng.integers(0, 3))]


def morph_frames():
    """Oito quadros: crava o cajado, ele brilha e vira raízes que sobem pelo corpo e viram a
    armadura, de baixo para cima; o elmo fecha e a coroa brota."""
    out = []
    pb = pose(lean=6, legF=(20, -16), legB=(-18, 10), armF=(54, 60), armB=(40, 80), staff=dict(angle=178, t=0.62, hand='F'), flutter=0.2)
    pa = pose(hip=(48.0, 48.0), lean=6, legF=(20, -16), legB=(-18, 10), armF=(54, 60), armB=(40, 80), flutter=0.3)
    steps = [
        ('base', None, 0, 'glow'),
        ('base', None, 0, 'glow2'),
        ('mix', 56, 1, 'glow2'),
        ('mix', 48, 2, None),
        ('mix', 40, 3, None),
        ('mix', 32, 4, None),
        ('armor', None, 5, 'body'),
        ('armor', None, 6, None),
    ]
    for kind, cut, k, glow in steps:
        b = dict(pb)
        if k >= 2:
            # o cajado se desfaz: encurta de cima para baixo
            st = dict(b['staff'])
            st['len'] = max(6, 36 - (k - 1) * 9)
            st['t'] = min(0.95, 22.0 / st['len']) if st['len'] > 22 else 0.9
            b['staff'] = st
        if glow:
            b['glow'] = 'staff2' if glow == 'glow2' else 'staff'
        imgB, _ = render(b, 'base')
        a = dict(pa)
        if glow == 'body':
            a['glow'] = 'body'
            a['flutter'] = 0.9
        imgA, _ = render(a, 'armor')
        if kind == 'base':
            img = imgB
        elif kind == 'armor':
            img = imgA
        else:
            img = imgB.copy()
            img[cut:] = 0
            img[cut:] = imgA[cut:]
            # a parte de cima da armadura que já passou da linha aparece por trás da base
            _vines(img, cut, k, 1.0)
        out.append((img, 0.04 if k < 6 else 0.08))
    return out


# ---------------------------------------------------------------- caixa do golpe medida no desenho
def strike_box(form, p):
    q = grounded(p, form)
    img, s = render(q, form)
    if p.get('strike') == 'staff':
        m = s['staffMask'].copy()
        # só o pedaço do cajado à frente do corpo
        m[:, :int(48 + 3)] = False
    else:
        hf = s['hf']
        r = 3.4
        m = ellipse(hf, r, r)
    ys, xs = np.nonzero(m)
    if not len(ys):
        return None
    return (int(xs.min()) - 48, int(ys.min()) - 64, int(xs.max()) - 48 + 1, int(ys.max()) - 64 + 1)


def union(boxes):
    boxes = [b for b in boxes if b]
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


# ---------------------------------------------------------------- folha
def build(form, anims, extra=None):
    cells, index, table = [], {}, {}
    keyof = lambda p: json.dumps(p, sort_keys=True, default=str)
    for name in ORDER:
        if name == 'armorCast' and form == 'base':
            frames, durs = [], []
            for img, dur in morph_frames():
                index_k = len(cells)
                cells.append({3: img})
                frames.append(index_k)
                durs.append(dur)
            table[name] = {'frames': frames, 'durations': durs}
            continue
        seq = anims.get(name)
        if not seq:
            continue
        frames, durs = [], []
        for p, dur in seq:
            k = keyof(p)
            if k not in index:
                index[k] = len(cells)
                levels = (3, 2, 1) if form == 'armor' else (3,)
                cells.append({lv: render(p, form, lv)[0] for lv in levels})
            frames.append(index[k])
            durs.append(round(dur, 3))
        entry = {'frames': frames, 'durations': durs}
        hits = anims.get(name + '_hit')
        if hits:
            boxes = [strike_box(form, seq[i][0]) for i in range(hits[0], hits[1] + 1)]
            bx = union(boxes)
            x0 = min(bx[0] - 1, 4)  # o golpe pega também quem está colado
            y0, y1 = bx[1] - 1, bx[3] + 1
            # alcance vertical como antes: o golpe no ar pega até os pés, o de lado e a pancada
            # pegam quem está agachado (13 px), a rasteira vai até o chão
            low_to = {'airKick': 0, 'cross': -9, 'kick': -4, 'sweep': 0, 'jab': -14}.get(name)
            if low_to is not None:
                y1 = max(y1, low_to)
            if name == 'airKick':
                y0 = min(y0, -30)
            entry['hitbox'] = {'frame': hits[0], 'lastFrame': hits[1], 'x': x0, 'y': y0,
                               'w': bx[2] + 1 - x0, 'h': y1 - y0}
        rel = anims.get(name + '_release')
        if rel is not None:
            entry['release'] = rel
        table[name] = entry
    return cells, table


def save(cells, level, path):
    rows = (len(cells) + COLS - 1) // COLS
    sheet = np.zeros((rows * H, COLS * W, 4), np.uint8)
    for i, c in enumerate(cells):
        img = c.get(level, c.get(3))
        y, x = (i // COLS) * H, (i % COLS) * W
        sheet[y:y + H, x:x + W] = img
    Image.fromarray(sheet, 'RGBA').save(path)
    return sheet.shape


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'morph':
        from ad_preview import sheet
        imgs = [m[0] for m in morph_frames()]
        sheet(imgs, z=4, crop=(16, 0, 80, 64)).save('/home/claude/work/ademoir/morph.png')
        sys.exit(0)
    cb, tb = build('base', base_anims())
    ca, ta = build('armor', armor_anims())
    print('base: %d quadros' % len(cb), save(cb, 3, OUT + 'ademoir.png'))
    for lv in (3, 2, 1):
        print('armadura %d: %d quadros' % (lv, len(ca)), save(ca, lv, OUT + 'ademoir_armor%d.png' % lv))
    json.dump({'base': tb, 'armor': ta, 'cols': COLS}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ad_anims.json'), 'w'), indent=1)
    for form, t in (('base', tb), ('armor', ta)):
        for n in ('jab', 'cross', 'kick', 'airKick', 'sweep'):
            print(form, n, t[n].get('hitbox'))
