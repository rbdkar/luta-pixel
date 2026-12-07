"""Seleção de personagem (pacote dev/art/kuroz_selecao/src, do usuário) → assets/kuroz/selecao + js/kuroz-selecao.js.

- Peças da interface: um atlas por tema (assets/kuroz/selecao/<tema>.png), cada peça copiada pixel a pixel,
  com 2 px de folga transparente em volta (nada vaza ao ampliar). As posições são iguais nos cinco temas.
  O painel da grade é igual nos cinco temas e vai solto (painel_grade.png), porque é esticado em 9 fatias
  para caber o elenco. As imagens de referência e os dois botões de dificuldade sem texto não entram.
- Retratos: o jogo não tem arte de retrato, então o busto vem do quadro de guarda real de cada lutador
  (recorte da folha de sprites, sem redesenhar) e o rosto da grade, do mesmo quadro. Só os retângulos
  vão para o JS; o jogo amplia sem suavizar. Para trocar um retrato por arte própria, basta pôr
  "src" em Game.KZ_RETRATOS[chave] (veja js/charsel.js).

  python3 dev/art/kuroz_selecao/build_selecao.py     (lê os lutadores do próprio jogo, com o Chrome)
"""
import asyncio
import json
import os
import shutil

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'kuroz', 'selecao')
PAD = 2
SKIP = {'referencia_layout_sem_personagens.png', 'botao_dificuldade_sem_texto.png', 'botao_dificuldade_selecionado_sem_texto.png'}

man = json.load(open(os.path.join(SRC, 'manifest.json'), encoding='utf-8'))
os.makedirs(OUT, exist_ok=True)

# ---------- atlas por tema (posições calculadas uma vez, pelo vermelho)
names = sorted(f for f in os.listdir(os.path.join(SRC, 'vermelho')) if f.endswith('.png') and f not in SKIP and f != 'painel_grade.png')
sizes = {n: Image.open(os.path.join(SRC, 'vermelho', n)).size for n in names}
order = sorted(names, key=lambda n: (-sizes[n][1], -sizes[n][0], n))
W = 1364 + 2 * PAD
x = y = shelf = 0
rects = {}
for n in order:
    w, h = sizes[n]
    if x + w + 2 * PAD > W:
        x, y, shelf = 0, y + shelf, 0
    rects[n[:-4]] = [x + PAD, y + PAD, w, h]
    x += w + 2 * PAD
    shelf = max(shelf, h + 2 * PAD)
H = y + shelf
for tema in man['themes']:
    atlas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for n in names:
        im = Image.open(os.path.join(SRC, tema, n)).convert('RGBA')
        assert im.size == sizes[n], (tema, n, im.size)
        rx, ry, rw, rh = rects[n[:-4]]
        atlas.paste(im, (rx, ry))
    atlas.save(os.path.join(OUT, tema + '.png'), optimize=True)
grid = [Image.open(os.path.join(SRC, t, 'painel_grade.png')).tobytes() for t in man['themes']]
assert all(g == grid[0] for g in grid), 'painel_grade difere entre os temas'
shutil.copyfile(os.path.join(SRC, 'vermelho', 'painel_grade.png'), os.path.join(OUT, 'painel_grade.png'))
print('atlas', W, 'x', H, len(names), 'peças')


# ---------- lutadores lidos do jogo (folha, tamanho do quadro, densidade, quadro de guarda, rosto do HUD)
async def read_fighters():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page()
        await pg.goto('file://' + os.path.join(ROOT, 'index.html'))
        await pg.wait_for_function('window.Game && Game.current && Game.current.app')
        data = await pg.evaluate("""() => Game.characterOrder.map((k) => { const ch = Game.characters[k]; const d = Game.sprites[ch.sprite];
          const fr = (a) => (a ? a.frames.map((f) => (typeof f === 'object' ? f.frame : f)) : null);
          const idle = d.animations[ch.anims.idle || 'idle'];
          return { key: k, file: Game.assets.get(d.image).getAttribute('src'), fw: d.frameWidth, fh: d.frameHeight, density: d.density || 1,
            stance: fr(d.animations[ch.anims.guard] || idle), portrait: ch.portrait }; })""")
        await b.close()
        return data

fighters = asyncio.run(read_fighters())
ret = {}
for c in fighters:
    im = Image.open(os.path.join(ROOT, c['file'])).convert('RGBA')
    d = c['density']
    fw, fh = round(c['fw'] * d), round(c['fh'] * d)
    cols = im.width // fw
    f = c['stance'][0]
    ox, oy = (f % cols) * fw, (f // cols) * fh
    a = np.array(im.crop((ox, oy, ox + fw, oy + fh)))[..., 3] > 0
    ys, xs = np.where(a)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    bust_h = int(round((y1 - y0) * 0.62))                     # cabeça e peito
    bx = np.where(a[y0:y0 + bust_h].any(0))[0]
    x0, x1 = max(0, int(bx.min()) - 1), min(fw, int(bx.max()) + 2)
    bust = [ox + x0, oy + max(0, y0 - 1), x1 - x0, bust_h + 1]
    # rosto da grade: cabeça e ombros do mesmo quadro, na proporção da célula (128×112)
    top = np.where(a[y0:y0 + max(3, int((y1 - y0) * 0.18))].any(0))[0]      # topo da cabeça: centro
    head = np.where(a[y0:y0 + max(3, int((y1 - y0) * 0.3))].any(0))[0]
    cx = (top.min() + top.max() + 1) / 2
    fwid = max(16, min(fw, (head.max() + 1 - head.min()) * 1.75, (y1 - y0) * 0.8))
    if (y1 - y0) > 80:  # lutador grande (estilo novo, Madara): só cabeça e ombros, como a referência
        cap = np.where(a[y0:y0 + int((y1 - y0) * 0.17)].any(0))[0]
        fwid = max(16, min(fwid, (cap.max() + 1 - cap.min()) * 1.9))
    fhei = fwid * 112 / 128
    fx = int(round(min(max(0, cx - fwid / 2), fw - fwid)))
    fy = int(round(max(0, y0 - fhei * 0.12)))
    face = [ox + fx, oy + fy, int(round(fwid)), int(round(fhei))]
    ret[c['key']] = {'bust': bust, 'face': face}
    print(c['key'], 'busto', bust, 'rosto', face)

L = man['layout']
js = ('/* Gerado por dev/art/kuroz_selecao/build_selecao.py (não edite à mão). */\n'
      'window.Game = window.Game || {};\n'
      'Game.KZ_SELECAO = ' + json.dumps({'atlas': rects, 'atlasSize': [W, H], 'layout': L, 'temas': man['themes']}, ensure_ascii=False) + ';\n'
      '/* retângulos (pixels da folha de sprites) do busto e do rosto de cada lutador; "src" opcional troca por arte própria */\n'
      'Game.KZ_RETRATOS = ' + json.dumps(ret, ensure_ascii=False, indent=1) + ';\n')
open(os.path.join(ROOT, 'js', 'kuroz-selecao.js'), 'w', encoding='utf-8').write(js)
print('ok')
