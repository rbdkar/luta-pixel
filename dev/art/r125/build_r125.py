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
GEN = ('gelida', 'trovao', 'ampulheta', 'orbita', 'marionete', 'pavio')
# arte convertida, ampliada com cuidado (amplia125): sprite -> acolchoamento (esq, cima, dir, baixo) em px do jogo
AMP = {'npc': (1, 1, 1, 0), 'welder': (1, 1, 1, 0), 'corvo': (0, 0, 0, 0)}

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


def old_portraits(sprite):
    js = ("global.window = global; global.Game = {}; require(%r); require(%r); "
          "const o = {}; for (const [k, c] of Object.entries(Game.characters)) if (c.sprite === %r) o[k] = c.portrait; "
          "process.stdout.write(JSON.stringify(o))") % (os.path.join(ROOT, 'js', 'sprites.js'), os.path.join(ROOT, 'js', 'characters.js'), sprite)
    return json.loads(subprocess.check_output(['node', '-e', js]))


def add_asset(key, png):
    """Põe a folha nova no assets.js, na mesma linha da antiga."""
    path = os.path.join(ROOT, 'js', 'assets.js')
    s = open(path).read()
    rk = key + 'R'
    if re.search(r"\b%s: '" % rk, s):
        return
    m = re.search(r"(\n    %s: '[^']+',)" % key, s)
    if not m:
        raise SystemExit('não achei %s no assets.js' % key)
    s = s.replace(m.group(1), m.group(1) + " %s: 'assets/sprites/%s'," % (rk, png), 1)
    open(path, 'w').write(s)


def build_gen(key, preview=False):
    """Lutadores do rig genérico (gen125): mesmas poses e numeração, quadro de 40×36, desenho 1 px à direita."""
    import gen125 as G
    od = old_def(key)
    cells, index, _old = G.render_all(key)
    bad = [n for n, a in od['animations'].items() if n in index and index[n] != a['frames']
           and not set(a['frames']) <= set(range(len(cells)))]
    used = max(f for a in od['animations'].values() for f in a['frames']) + 1
    if len(cells) != used or bad:
        raise SystemExit('%s: %d quadros (o jogo usa %d), problemas em %s' % (key, len(cells), used, bad))
    png = key + '_r125.png'
    if preview:
        save_sheet(cells, '/tmp/%s_r125_sheet.png' % key)
        return len(cells)
    save_sheet(cells, os.path.join(ROOT, 'assets', 'sprites', png))
    add_asset(key, png)
    fields = {'image': key + 'R', 'density': G.DENSITY, 'frameWidth': G.GW,
              'anchor': {'x': od['anchor']['x'] + G.OX, 'y': od['anchor']['y']}}
    ports = old_portraits(key)
    portrait = None
    if ports:
        p0 = list(ports.values())[0]
        portrait = dict(p0, x=p0['x'] + int(G.OX))
    write_js(key, fields, portrait)
    return len(cells), png


def build_amp(key, preview=False):
    """Óculos (npc), Soldador (welder) e Corvo: cada quadro da folha original ampliado 1,25×."""
    import amplia125 as A
    od = old_def(key)
    fw, fh = od['frameWidth'], od['frameHeight']
    l, t, r, b = AMP[key]
    src = np.array(Image.open(os.path.join(ROOT, 'assets', 'sprites', os.path.basename(asset_path(od['image'])))).convert('RGBA'))
    cols, rows = src.shape[1] // fw, src.shape[0] // fh
    used = max(f for a in od['animations'].values() for f in a['frames']) + 1
    cells = []
    for i in range(used):
        cell = src[(i // cols) * fh:(i // cols + 1) * fh, (i % cols) * fw:(i % cols + 1) * fw]
        cells.append(A.amplia(cell, pad=(l, t, r, b)) if cell[..., 3].any() else
                     np.zeros((round((fh + t + b) * 1.25), round((fw + l + r) * 1.25), 4), np.uint8))
    png = key + '_r125.png'
    if preview:
        save_sheet(cells, '/tmp/%s_r125_sheet.png' % key)
        return len(cells)
    save_sheet(cells, os.path.join(ROOT, 'assets', 'sprites', png))
    add_asset(od['image'], png)
    fields = {'image': od['image'] + 'R', 'density': 1.25}
    if l or t or r or b:
        fields.update(frameWidth=fw + l + r, frameHeight=fh + t + b,
                      anchor={'x': od['anchor']['x'] + l, 'y': od['anchor']['y'] + t})
    ports = old_portraits(key)
    portrait = None
    if ports and (l or t):
        p0 = list(ports.values())[0]
        portrait = dict(p0, x=p0['x'] + l, y=p0['y'] + t)
    write_js(key, fields, portrait)
    return len(cells), png


def asset_path(img_key):
    s = open(os.path.join(ROOT, 'js', 'assets.js')).read()
    return re.search(r"\b%s: '([^']+)'" % img_key, s).group(1)


def recolor_brasa():
    """A Brasa é o Encapuzado recolorido (make_brasa.py): o mesmo recolorir sobre a folha nova dele."""
    import colorsys
    cache = {}

    def rc(r, g, b):
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if s < 0.33 and l > 0.25:
            nh, ns, nl = 18 / 360, min(0.42, s + 0.12), l
        elif l >= 0.45 and s >= 0.5:
            t = min(1, (l - 0.45) / 0.35)
            nh, ns, nl = (12 + 36 * t) / 360, 1.0, min(0.86, l + 0.04)
        elif l < 0.13:
            nh, ns, nl = 358 / 360, s * 0.8, l
        else:
            nh, ns, nl = 356 / 360, min(0.85, s + 0.08), l * 1.04
        rr, gg, bb = colorsys.hls_to_rgb(nh, nl, ns)
        return int(round(rr * 255)), int(round(gg * 255)), int(round(bb * 255))
    im = np.array(Image.open(os.path.join(ROOT, 'assets', 'sprites', 'hood_r125.png')).convert('RGBA'))
    out = im.copy()
    op = im[..., 3] > 0
    for y, x in zip(*np.nonzero(op)):
        k = tuple(int(v) for v in im[y, x, :3])
        if k not in cache:
            cache[k] = rc(*k)
        out[y, x, :3] = cache[k]
    Image.fromarray(out).save(os.path.join(ROOT, 'assets', 'sprites', 'brasa_r125.png'), optimize=True)
    add_asset('brasa', 'brasa_r125.png')
    hood = re.search(r"Game\.REPAGINADOS\.hood = (\{.*?\});", open(os.path.join(ROOT, 'js', 'sprites-r125.js')).read()).group(1)
    fields = json.loads(hood)
    fields['image'] = 'brasaR'
    port = re.search(r"if \(ch\.sprite === 'hood'\) ch\.portrait = (\{.*?\});", open(os.path.join(ROOT, 'js', 'sprites-r125.js')).read()).group(1)
    write_js('brasa', fields, json.loads(port))
    return len(cache), 'brasa_r125.png'


def build_redraw(key, preview=False):
    """Óculos (npc) e Soldador (welder) redesenhados do zero: uma pose por quadro da folha original."""
    modname = {'npc': 'oculos125', 'welder': 'soldador125'}[key]
    mod = importlib.import_module(modname)
    od = old_def(key)
    poses = mod.frame_poses()
    used = max(f for a in od['animations'].values() for f in a['frames']) + 1
    if len(poses) != used:
        raise SystemExit('%s: %d poses, a folha do jogo usa %d quadros' % (key, len(poses), used))
    rendered = [mod.render(p) for p in poses]
    cells = [r[0] for r in rendered]
    png = key + '_r125.png'
    if preview:
        save_sheet(cells, '/tmp/%s_r125_sheet.png' % key)
        return len(cells)
    save_sheet(cells, os.path.join(ROOT, 'assets', 'sprites', png))
    add_asset(key, png)
    fields = {'image': key + 'R', 'density': mod.DENSITY, 'frameWidth': mod.GW, 'frameHeight': mod.GH,
              'anchor': {'x': od['anchor']['x'] + 1, 'y': od['anchor']['y'] + 1}}
    hx, hy = rendered[0][1]['headC']
    size = 20
    portrait = {'frame': 0, 'x': int(max(0, min(mod.GW - size, round(hx - size / 2)))),
                'y': int(max(0, min(mod.GH - size, round(hy - size / 2 - 1.5)))), 'size': size}
    write_js(key, fields, portrait)
    return len(cells), png


def build(key, preview=False):
    if key in ('npc', 'welder'):
        return build_redraw(key, preview)
    if key in GEN:
        return build_gen(key, preview)
    if key in AMP:
        return build_amp(key, preview)
    if key == 'brasa':
        return recolor_brasa()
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
    keys = GEN if sys.argv[1] == 'gen' else tuple(AMP) if sys.argv[1] == 'amp' else sys.argv[1].split(',')
    for k in keys:
        print(k, build(k, preview=len(sys.argv) > 2 and sys.argv[2] == 'prev'))
