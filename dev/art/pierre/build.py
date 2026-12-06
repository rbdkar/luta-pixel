"""Pierre Parrish: monta a folha do jogo (assets/sprites/pierre.png), o efeito do Fio Ceifador
(assets/sprites/pierre_fio.png) e a definição do sprite (js/sprites-pierre.js).

  python3 build.py           gera tudo
  python3 build.py prev      só a folha de conferência em /tmp/pierre_sheet.png
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prep  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
COLS = 10
D = prep.DENSITY
GW, GH = round(prep.CW / D, 6), round(prep.CH / D, 6)   # 60×45 do jogo
ANCHOR = {'x': round(prep.AX / D, 6), 'y': GH}

# animação -> lista de (folha, índice); a ordem aqui é a ordem da folha final
PLAN = [
    ('idle', [('idle', 0), ('idle', 1), ('idle', 2), ('idle', 3)]),
    ('walk', [('walk', i) for i in range(8)]),
    ('stance', [('block', 0), ('block', 3)]),
    ('block', [('block', 2)]),
    ('crouch', [('crouch', 0)]),
    ('crouchB', [('crouch', 1)]),
    ('jump', [('jump', 1)]),
    ('fall', [('jump', 3)]),
    ('land', [('land', 0)]),
    ('jab', [('jab', 2), ('jab', 5), ('jab', 6)]),
    ('cross', [('combo', 6), ('combo', 7), ('combo', 5)]),
    ('kick', [('kick', 1), ('kick', 3), ('kick', 4), ('kick', 5), ('kick', 6)]),
    ('airKick', [('airKick', 0), ('airKick', 1)]),
    ('sweep', [('sweep', 1), ('sweep', 2), ('sweep', 3)]),
    ('hurt', [('hurt', 1)]),
    ('hurtHeavy', [('hurt', 2)]),
    ('knockFly', [('fly', 0), ('fly', 1)]),
    ('lie', [('down', 3)]),
    ('getup', [('getup', 1), ('getup', 2), ('getup', 3)]),
    ('dizzy', [('dizzy', 0), ('dizzy', 1)]),
    ('win', [('win', 0), ('win', 1), ('win', 2)]),
    ('webBlade', [('fio', i) for i in range(8)]),
    ('webFists', [('punhos', i) for i in range(6)]),
    ('arachnid', [('aranha', i) for i in range(12)]),
    ('grab', [('jab', 3), ('jab', 4)]),
]
AIR = {'jump', 'fall', 'airKick', 'knockFly'}
# folhas que se alinham pela cabeça (o 1º quadro de cada uma é a guarda)
BY_HEAD = {'walk', 'jab', 'kick', 'combo', 'block', 'fio', 'punhos', 'aranha', 'idle'}


def frames():
    F = prep.all_frames()
    centers = {k: (prep.sheet_centers(v) if k in BY_HEAD else [None] * len(v)) for k, v in F.items()}
    cells, index, seen = [], {}, {}
    for name, refs in PLAN:
        idx = []
        for sheet, i in refs:
            key = (sheet, i)
            if key not in seen:
                img = F[sheet][i]
                ground = name not in AIR
                dy = -8 if name in ('jump', 'fall', 'airKick') else 0
                cell = prep.place(img, ground=True, cx=centers[sheet][i])
                if not ground or dy:
                    cell = np.roll(cell, dy if dy else -4, 0)
                seen[key] = len(cells)
                cells.append(cell)
            idx.append(seen[key])
        index[name] = idx
    return cells, index


def reach(cells, i):
    """Até onde o desenho vai para a frente da âncora, em px do jogo (para as caixas de golpe)."""
    xs = np.nonzero((cells[i][..., 3] > 0).any(0))[0]
    return (xs.max() + 1 - prep.AX) / D


def save_sheet(cells, path):
    rows = (len(cells) + COLS - 1) // COLS
    sheet = np.zeros((rows * prep.CH, COLS * prep.CW, 4), np.uint8)
    for k, c in enumerate(cells):
        r, col = divmod(k, COLS)
        sheet[r * prep.CH:(r + 1) * prep.CH, col * prep.CW:(col + 1) * prep.CW] = c
    Image.fromarray(sheet).save(path, optimize=True)


def build(preview=False):
    cells, I = frames()
    if preview:
        save_sheet(cells, '/tmp/pierre_sheet.png')
        return len(cells)
    save_sheet(cells, os.path.join(ROOT, 'assets', 'sprites', 'pierre.png'))
    fio = Image.open(os.path.join(prep.SRC, 'pierre_parrish_19_efeito_fio.png')).convert('RGBA')
    fio.save(os.path.join(ROOT, 'assets', 'sprites', 'pierre_fio.png'), optimize=True)
    r = lambda name, k: round(reach(cells, I[name][k]))
    A = {
        'idle': {'frames': I['idle'], 'fps': 4},
        'walk': {'frames': I['walk'], 'fps': 12},
        'stance': {'frames': I['stance'], 'fps': 2.2},
        'block': {'frames': I['block'], 'fps': 1},
        'crouch': {'frames': I['crouch'], 'fps': 1},
        'jump': {'frames': I['jump'], 'fps': 1},
        'fall': {'frames': I['fall'], 'fps': 1},
        'land': {'frames': I['land'] + I['stance'][:1], 'durations': [0.08, 0.06], 'loop': False},
        'jab': {'frames': I['jab'], 'durations': [0.05, 0.08, 0.1], 'loop': False,
                'hit': {'frame': 1, 'x': 2, 'y': -26, 'w': max(18, r('jab', 1) - 2), 'h': 14, 'damage': 5, 'knockback': 70}},
        'cross': {'frames': I['cross'], 'durations': [0.05, 0.09, 0.11], 'loop': False, 'lunge': 50,
                  'hit': {'frame': 1, 'x': 2, 'y': -26, 'w': max(20, r('cross', 1) - 2), 'h': 15, 'damage': 7, 'knockback': 120, 'heavy': True}},
        'kick': {'frames': I['kick'], 'durations': [0.04, 0.05, 0.1, 0.08, 0.09], 'loop': False, 'lunge': 95,
                 'hit': {'frame': 2, 'x': 2, 'y': -25, 'w': max(20, r('kick', 2) - 2), 'h': 16, 'damage': 10, 'knockback': 160, 'heavy': True, 'launch': True}},
        'airKick': {'frames': I['airKick'], 'durations': [0.12, 0.22], 'loop': False,
                    'hit': {'frame': 0, 'lastFrame': 1, 'sweep': True, 'x': 0, 'y': -28, 'w': max(19, r('airKick', 1) - 2), 'h': 28, 'damage': 8, 'knockback': 120, 'heavy': True}},
        'sweep': {'frames': [I['crouch'][0]] + I['sweep'][1:2] * 2 + I['sweep'][2:], 'durations': [0.07, 0.07, 0.1, 0.16], 'loop': False,
                  'hit': {'frame': 1, 'x': 0, 'y': -10, 'w': max(20, r('sweep', 1) - 2), 'h': 10, 'damage': 8, 'knockback': 110, 'heavy': True, 'launch': True, 'trip': True, 'low': True}},
        'hurt': {'frames': I['hurt'], 'fps': 1},
        'hurtHeavy': {'frames': I['hurtHeavy'], 'fps': 1},
        'knockFly': {'frames': I['knockFly'], 'fps': 6},
        'lie': {'frames': I['lie'], 'fps': 1},
        'getup': {'frames': I['getup'], 'durations': [0.14, 0.12, 0.1], 'loop': False},
        'dizzy': {'frames': I['dizzy'], 'fps': 3},
        'win': {'frames': I['win'], 'durations': [0.3, 0.3, 0.6]},
        'intro': {'frames': I['win'] + I['stance'][:1], 'durations': [0.2, 0.2, 0.4, 0.3], 'loop': False},
        # Fio Ceifador: o fio sai quando o braço estica (quadro 4)
        'webBlade': {'frames': I['webBlade'], 'durations': [0.05, 0.05, 0.05, 0.06, 0.08, 0.08, 0.08, 0.1], 'loop': False,
                     'release': 4, 'webBlade': True, 'muzzle': {'x': round(r('webBlade', 4) - 2, 1), 'y': -27}},
        # Punhos de Teia Reforçada: a teia endurece em volta dos punhos (vale a partir do quadro 4)
        'webFists': {'frames': I['webFists'], 'durations': [0.06, 0.06, 0.07, 0.07, 0.1, 0.16], 'loop': False,
                     'release': 4, 'webFists': True},
        'arachnid': {'frames': I['arachnid'], 'durations': [0.08] * 4 + [0.07] * 4 + [0.06] * 3 + [0.3], 'loop': False},
        'superPose': {'frames': I['arachnid'][4:6], 'fps': 12},
        'domain': {'frames': I['win'][2:3], 'fps': 1},
        'grab': {'frames': I['grab'], 'durations': [0.08, 0.3], 'loop': False},
    }
    d = {'image': 'pierre', 'frameWidth': GW, 'frameHeight': GH, 'density': D, 'anchor': ANCHOR, 'animations': A}
    hx = prep.AX / D
    body = (
        "/*\n * Pierre Parrish (sprites do pacote do usuário, convertidos por dev/art/pierre/build.py).\n"
        " * GERADO — não edite à mão: mude o PLAN/caixas em build.py e rode o script.\n */\n"
        "window.Game = window.Game || {};\nGame.sprites = Game.sprites || {};\n"
        "Game.sprites.pierre = %s;\n" % json.dumps(d, ensure_ascii=False))
    open(os.path.join(ROOT, 'js', 'sprites-pierre.js'), 'w').write(body)
    return len(cells), {k: len(v) for k, v in I.items()}


if __name__ == '__main__':
    print(build(preview=len(sys.argv) > 1 and sys.argv[1] == 'prev'))
