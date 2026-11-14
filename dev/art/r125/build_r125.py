"""Monta as folhas da repaginada (25% a mais de resolução) e liga no jogo.

  python3 build_r125.py dama          gera assets/sprites/dama_r125.png e atualiza js/sprites-r125.js
  python3 build_r125.py dama prev     só a folha de contato em /tmp/dama_r125_sheet.png

A folha nova tem os MESMOS índices de quadro da folha original (o quadro i é a mesma pose, só que
desenhada na resolução nova). Por isso a definição do jogo (animações, tempos, caixas de golpe,
retrato) continua valendo: o js/sprites-r125.js só troca a imagem e diz a densidade.
"""
import importlib
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.environ.get('LUTA_ROOT', os.path.abspath(os.path.join(HERE, '..', '..', '..')))
COLS = 10

CHARS = {
    # sprite: módulo do desenho novo, construtor original (ordem dos quadros), chave da imagem
    'dama': dict(module='dama125', builder='dm_build', image='damaR', png='dama_r125.png'),
}


def old_def(key):
    js = ("global.window = global; global.Game = {}; require(%r); "
          "process.stdout.write(JSON.stringify(Game.sprites[%r]))") % (os.path.join(ROOT, 'js', 'sprites.js'), key)
    return json.loads(subprocess.check_output(['node', '-e', js]))


def frame_poses(key, A):
    """Refaz a numeração de quadros do construtor original e devolve a pose de cada quadro."""
    cfg = CHARS[key]
    b = importlib.import_module(cfg['builder'])
    keyof = lambda p: json.dumps(p, sort_keys=True, default=lambda o: getattr(o, '__qualname__', str(o)) + str(id(o)))
    poses, index, frames_of = [], {}, {}
    for name in b.ORDER:
        idx = []
        for p, _dur in A[name]:
            k = keyof(p)
            if k not in index:
                index[k] = len(poses)
                poses.append(p)
            idx.append(index[k])
        frames_of[name] = idx
    return poses, frames_of


def build(key, preview=False):
    cfg = CHARS[key]
    mod = importlib.import_module(cfg['module'])
    A = mod.anims()
    poses, frames_of = frame_poses(key, A)
    od = old_def(key)
    bad = [n for n, a in od['animations'].items() if frames_of.get(n) != a['frames']]
    if bad:
        raise SystemExit('a numeração dos quadros não bate com a do jogo em: ' + ', '.join(bad))
    cells = [mod.render(p)[0] for p in poses]
    h, w = cells[0].shape[:2]
    sc = mod.DENSITY
    assert (w, h) == (round(od['frameWidth'] * sc), round(od['frameHeight'] * sc)), (w, h)
    rows = (len(cells) + COLS - 1) // COLS
    sheet = np.zeros((rows * h, COLS * w, 4), np.uint8)
    for i, c in enumerate(cells):
        r, col = divmod(i, COLS)
        sheet[r * h:(r + 1) * h, col * w:(col + 1) * w] = c
    if preview:
        z = 2
        im = Image.fromarray(sheet, 'RGBA')
        bg = Image.new('RGBA', im.size, (92, 108, 132, 255))
        bg.alpha_composite(im)
        bg.convert('RGB').resize((im.width * z, im.height * z), Image.NEAREST).save('/tmp/%s_r125_sheet.png' % key)
        return len(cells)
    out = os.path.join(ROOT, 'assets', 'sprites', cfg['png'])
    Image.fromarray(sheet, 'RGBA').save(out, optimize=True)
    write_js(key, {'image': cfg['image'], 'density': sc})
    return len(cells), out


def write_js(key, fields):
    path = os.path.join(ROOT, 'js', 'sprites-r125.js')
    head = ("/*\n"
            " * Lutadores repaginados: o mesmo desenho e as mesmas poses, com 25% a mais de resolução\n"
            " * (densidade 1,25: cada pixel do jogo tem 1,25 pixel de arte).\n"
            " * GERADO por dev/art/r125/build_r125.py — não edite à mão.\n"
            " *\n"
            " * A folha nova usa os mesmos índices de quadro da original, então animações, tempos, caixas\n"
            " * de golpe e retratos de sprites.js/characters.js continuam valendo; aqui só se troca a imagem.\n"
            " * Para voltar ao desenho antigo de um lutador, apague o bloco dele.\n"
            " */\n"
            "window.Game = window.Game || {};\n"
            "Game.REPAGINADOS = Game.REPAGINADOS || {};\n")
    body = open(path).read() if os.path.exists(path) else head
    block = ('// --- %s ---\nGame.REPAGINADOS.%s = %s;\nObject.assign(Game.sprites.%s, Game.REPAGINADOS.%s);\n'
             '// --- fim %s ---\n') % (key, key, json.dumps(fields), key, key, key)
    pat = re.compile(r'// --- %s ---\n.*?// --- fim %s ---\n' % (key, key), re.S)
    body = pat.sub(lambda m: block, body) if pat.search(body) else body + block
    open(path, 'w').write(body)


if __name__ == '__main__':
    k = sys.argv[1]
    print(build(k, preview=len(sys.argv) > 2 and sys.argv[2] == 'prev'))
