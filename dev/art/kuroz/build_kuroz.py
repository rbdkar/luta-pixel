"""Pacote KUROZ (dev/art/kuroz/src/KUROZ, do usuário) → assets/kuroz + js/kuroz-cenarios.js.

- Cenários: cada camada é 1920×1080 = ampliação exata 4× (vizinho mais próximo) da grade 480×270.
  Aqui ela volta para 480×270 sem perda (confere bloco a bloco; para se algum não for exato) e o
  manifesto vai embutido em JS (o jogo abre por file://, sem fetch). Só o frame completo 01 de cada
  cenário vem junto, como fundo estático de reserva se uma camada falhar.
- Menus: os 29 PNGs de cada tema copiados como estão (sem a imagem de referência).

  python3 dev/art/kuroz/build_kuroz.py
"""
import json
import os
import shutil

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src', 'KUROZ')
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'kuroz')


def shrink(src, dst):
    im = Image.open(src).convert('RGBA')
    a = np.array(im)
    h, w = a.shape[:2]
    assert (w, h) == (1920, 1080), (src, w, h)
    b = a.reshape(270, 4, 480, 4, 4)
    assert (b == b[:, :1, :, :1, :]).all(), 'não é ampliação exata 4×: ' + src
    small = b[:, 0, :, 0, :]
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    out = Image.fromarray(small)
    if (small[..., 3] == 255).all():
        out = out.convert('RGB')
    out.save(dst, optimize=True)


index = json.load(open(os.path.join(SRC, 'indice_geral.json'), encoding='utf-8'))
sceneries = {}
for t in index['temas']:
    folder = t['cenario'].split('/')[-1]
    man = json.load(open(os.path.join(SRC, t['manifesto_cenario']), encoding='utf-8'))
    base = 'assets/kuroz/cenarios/' + folder + '/'
    layers = []
    for L in man['layers']:
        files = []
        for f in L['files']:
            shrink(os.path.join(SRC, 'cenarios', folder, f), os.path.join(OUT, 'cenarios', folder, f))
            files.append(base + f)
        layer = {k: v for k, v in L.items() if k != 'files'}
        layer['files'] = files
        layers.append(layer)
    full = man.get('compositeFrames') or man.get('fullFrames') or []
    fallback = None
    if not full and os.path.exists(os.path.join(SRC, 'cenarios', folder, 'frames_completos', '01.png')):
        full = ['frames_completos/01.png']
    if full:
        shrink(os.path.join(SRC, 'cenarios', folder, full[0]), os.path.join(OUT, 'cenarios', folder, 'frames_completos', '01.png'))
        fallback = base + 'frames_completos/01.png'
    keep = ('id', 'name', 'theme', 'nativeWidth', 'nativeHeight', 'frameCount', 'fps', 'frameDurationMs', 'loopDurationMs',
            'overscan', 'maxParallaxNativePx', 'revision')
    sceneries[folder] = dict({k: man[k] for k in keep if k in man}, folder=folder, layers=layers, fallback=fallback)
    print(folder, len(layers), 'camadas', sum(len(l['files']) for l in layers), 'arquivos')

# menus: 29 PNGs por tema
mm = json.load(open(os.path.join(SRC, 'menus', 'manifest.json'), encoding='utf-8'))
for tema in mm['temas']:
    d = os.path.join(OUT, 'menus', tema)
    os.makedirs(d, exist_ok=True)
    for name in mm['arquivos']:
        shutil.copyfile(os.path.join(SRC, 'menus', tema, name), os.path.join(d, name))

js = ('/* Gerado por dev/art/kuroz/build_kuroz.py a partir dos manifestos do pacote KUROZ (não edite à mão). */\n'
      'window.Game = window.Game || {};\n'
      'Game.KUROZ_SCENERIES = ' + json.dumps(sceneries, ensure_ascii=False, indent=1) + ';\n'
      'Game.KUROZ_MENU = ' + json.dumps({'temas': mm['temas'], 'ordem': mm['ordem_menu'], 'arquivos': mm['arquivos'],
                                         'padrao': index['tema_padrao'],
                                         'associacoes': {t['tema']: t['cenario'].split('/')[-1] for t in index['temas']}},
                                        ensure_ascii=False) + ';\n')
open(os.path.join(ROOT, 'js', 'kuroz-cenarios.js'), 'w', encoding='utf-8').write(js)
print('ok')
