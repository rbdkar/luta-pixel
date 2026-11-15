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
    # o Encapuzado não tinha rig: o módulo novo dá a pose de cada quadro da folha original
    # Ademoir: forma base (com a transformação) e a armadura em 3 estados, numeração do ad_build2
    'ademoir': dict(module='ademoir125', builder='ad_build2', image='ademoirR', png='ademoir_r125.png',
                    armor=[('ademoirArmor1R', 'ademoir_armor1_r125.png', 1), ('ademoirArmor2R', 'ademoir_armor2_r125.png', 2),
                           ('ademoirArmor3R', 'ademoir_armor3_r125.png', 3)]),
    'hood': dict(module='hood125', builder=None, image='hoodR', png='hood_r125.png',
                 extra={'frameWidth': 40, 'anchor': {'x': 20, 'y': 36}}, portrait=True),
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


def save_sheet(cells, path):
    h, w = cells[0].shape[:2]
    rows = (len(cells) + COLS - 1) // COLS
    sheet = np.zeros((rows * h, COLS * w, 4), np.uint8)
    for i, c in enumerate(cells):
        r, col = divmod(i, COLS)
        sheet[r * h:(r + 1) * h, col * w:(col + 1) * w] = c
    Image.fromarray(sheet, 'RGBA').save(path, optimize=True)


def build_ademoir(cfg, mod):
    """As duas formas do Ademoir com a numeração do ad_build2 (a transformação entra no lugar do
    armorCast da forma base; a armadura sai nos 3 estados com os mesmos índices)."""
    b = importlib.import_module(cfg['builder'])
    od = old_def('ademoir')
    keyof = lambda p: json.dumps(p, sort_keys=True, default=str)
    tables = {}
    for form in ('base', 'armor'):
        A = mod.anims(form)
        cells, index, frames_of = [], {}, {}
        for name in b.ORDER:
            if name == 'armorCast' and form == 'base':
                frames_of[name] = []
                for img, _dur in mod.morph_frames():
                    frames_of[name].append(len(cells))
                    cells.append(('img', img))
                continue
            seq = A.get(name)
            if not seq:
                continue
            idx = []
            for p, _dur in seq:
                k = keyof(p)
                if k not in index:
                    index[k] = len(cells)
                    cells.append(('pose', p))
                idx.append(index[k])
            frames_of[name] = idx
        ref = od['animations'] if form == 'base' else od['armorAnimations']
        bad = [n for n, a in ref.items() if frames_of.get(n) != a['frames']]
        if bad:
            raise SystemExit('%s: a numeração dos quadros não bate com a do jogo em: %s' % (form, ', '.join(bad)))
        tables[form] = cells
    base = [c[1] if c[0] == 'img' else mod.render(c[1], 'base')[0] for c in tables['base']]
    save_sheet(base, os.path.join(ROOT, 'assets', 'sprites', cfg['png']))
    for _key, png, lv in cfg['armor']:
        cells = [mod.render(c[1], 'armor', lv)[0] for c in tables['armor']]
        save_sheet(cells, os.path.join(ROOT, 'assets', 'sprites', png))
    write_js('ademoir', {'image': cfg['image'], 'armorImages': [a[0] for a in cfg['armor']], 'density': mod.DENSITY})
    return len(base), len(tables['armor'])


def build(key, preview=False):
    cfg = CHARS[key]
    if key == 'ademoir':
        return build_ademoir(cfg, importlib.import_module(cfg['module']))
    mod = importlib.import_module(cfg['module'])
    od = old_def(key)
    if cfg['builder']:
        poses, frames_of = frame_poses(key, mod.anims())
        bad = [n for n, a in od['animations'].items() if frames_of.get(n) != a['frames']]
        if bad:
            raise SystemExit('a numeração dos quadros não bate com a do jogo em: ' + ', '.join(bad))
    else:
        poses = mod.frame_poses()
        used = max(f for a in od['animations'].values() for f in a['frames']) + 1
        if len(poses) != used:
            raise SystemExit('%d poses, a folha do jogo usa %d quadros' % (len(poses), used))
    rendered = [mod.render(p) for p in poses]
    cells = [r[0] for r in rendered]
    h, w = cells[0].shape[:2]
    sc = mod.DENSITY
    fw = cfg.get('extra', {}).get('frameWidth', od['frameWidth'])
    fh = cfg.get('extra', {}).get('frameHeight', od['frameHeight'])
    assert (w, h) == (round(fw * sc), round(fh * sc)), (w, h)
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
    fields = {'image': cfg['image'], 'density': sc}
    fields.update(cfg.get('extra', {}))
    portrait = None
    if cfg.get('portrait'):
        # retrato de 20 px do jogo (25 de arte) centrado na cabeça do quadro 0
        hx, hy = rendered[0][1]['headC']
        size = 20
        portrait = {'frame': 0, 'x': int(max(0, min(fw - size, round(hx - size / 2)))),
                    'y': int(max(0, min(fh - size, round(hy - size / 2 + 1.5)))), 'size': size}
    write_js(key, fields, portrait)
    return len(cells), out


def write_js(key, fields, portrait=None):
    path = os.path.join(ROOT, 'js', 'sprites-r125.js')
    head = ("/*\n"
            " * Lutadores repaginados: o mesmo desenho e as mesmas poses, com 25% a mais de resolução\n"
            " * (densidade 1,25: cada pixel do jogo tem 1,25 pixel de arte).\n"
            " * GERADO por dev/art/r125/build_r125.py — não edite à mão.\n"
            " *\n"
            " * A folha nova usa os mesmos índices de quadro da original, então animações, tempos, caixas\n"
            " * de golpe e retratos de sprites.js/characters.js continuam valendo; aqui só se troca a imagem\n"
            " * (e, se o quadro mudou de tamanho, o quadro, a âncora e o retrato). Carregado depois de characters.js.\n"
            " * Para voltar ao desenho antigo de um lutador, apague o bloco dele.\n"
            " */\n"
            "window.Game = window.Game || {};\n"
            "Game.REPAGINADOS = Game.REPAGINADOS || {};\n")
    body = open(path).read() if os.path.exists(path) else head
    block = '// --- %s ---\nGame.REPAGINADOS.%s = %s;\nObject.assign(Game.sprites.%s, Game.REPAGINADOS.%s);\n' % (
        key, key, json.dumps(fields), key, key)
    if portrait:
        block += ('for (const ch of Object.values(Game.characters)) if (ch.sprite === %r) ch.portrait = %s;\n'
                  % (key, json.dumps(portrait)))
    block += '// --- fim %s ---\n' % key
    pat = re.compile(r'// --- %s ---\n.*?// --- fim %s ---\n' % (key, key), re.S)
    body = pat.sub(lambda m: block, body) if pat.search(body) else body + block
    open(path, 'w').write(body)


if __name__ == '__main__':
    k = sys.argv[1]
    print(build(k, preview=len(sys.argv) > 2 and sys.argv[2] == 'prev'))
