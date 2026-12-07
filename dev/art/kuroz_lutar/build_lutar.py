"""Pacote do submenu LUTAR (dev/art/kuroz_lutar/src, do usuário) → assets/kuroz/menus/<tema>/.

Copia, sem mexer nos pixels, os 7 recursos novos de cada tema (6 botões normal/selecionado e a
placa LUTAR). Os 11 recursos reaproveitados do menu principal já estão no jogo: aqui só confere
que são idênticos. As imagens de referência não entram no jogo.

  python3 dev/art/kuroz_lutar/build_lutar.py
"""
import hashlib
import json
import os
import shutil

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'kuroz', 'menus')

man = json.load(open(os.path.join(SRC, 'manifest.json'), encoding='utf-8'))
NEW = ['placa_lutar.png'] + [f'botao_{k}_{s}.png' for k in man['order'] for s in ('normal', 'selecionado')]
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()

for tema in man['themes']:
    src = os.path.join(SRC, tema)
    files = sorted(f for f in os.listdir(src) if f.endswith('.png') and f != 'referencia_menu.png')
    assert len(files) == man['assets_per_theme'], (tema, len(files))
    for f in files:
        dst = os.path.join(OUT, tema, f)
        if f in NEW:
            w, h = Image.open(os.path.join(src, f)).size
            assert f == 'placa_lutar.png' or (w, h) == tuple(man['button_size']), (tema, f, w, h)
            shutil.copyfile(os.path.join(src, f), dst)
        else:
            # compara com o original do pacote do menu principal (em assets/ ficam as versões em pixel art)
            orig = os.path.join(ROOT, 'dev', 'art', 'kuroz', 'src', 'KUROZ', 'menus', tema, f)
            assert os.path.exists(orig) and md5(orig) == md5(os.path.join(src, f)), 'diferente do menu principal: ' + tema + '/' + f
    print(tema, 'ok', len(NEW), 'novos')
print('agora rode dev/art/rapaginada/pixelar_menus.py (os menus em pixel art saem dos originais copiados)')
