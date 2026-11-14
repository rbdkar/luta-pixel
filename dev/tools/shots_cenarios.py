"""Fotos das arenas (1280x720) com dois lutadores e das faíscas em ação.

  python3 shots_cenarios.py arenas [pasta] [arena ...]   uma foto por arena + folha de contato
  python3 shots_cenarios.py fx [pasta]                   faíscas, poeira, K.O., super

Variáveis: LUTA_URL, LUTA_SHOTS (pasta padrão das fotos).
"""
import asyncio
import os
import sys
from playwright.async_api import async_playwright
from PIL import Image
from shots_flow2 import INIT

URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8775/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review/cenarios')
PAIRS = {
    'campo': ('kid', 'glasses'), 'campoTarde': ('brasa', 'hood'), 'campoNoite': ('trovao', 'corvo'),
    'cidade': ('hood', 'kid'), 'dojo': ('glasses', 'brasa'), 'bambuzal': ('corvo', 'gelida'),
    'deserto': ('ampulheta', 'pavio'), 'observatorio': ('orbita', 'welder'),
}

FX = [
    # nome, lutadores/arena, ação
    ('fx_leve', ('kid', 'glasses', 'dojo'), "S.place(200, 224); S.tap('punch'); S.until(() => fx().sparks.length > 0, 60); S.run(2);"),
    ('fx_pesado', ('kid', 'glasses', 'campo'), "S.place(200, 224); S.tap('punch'); S.run(13); S.tap('punch'); S.run(14); S.tap('punch'); S.until(() => fx().sparks.some((s) => s.kind === 'heavy'), 90); S.run(3);"),
    # defesa e especial: avisos dados à mão (o primeiro sem ponto de contato, o segundo com o contrato novo)
    ('fx_defesa', ('hood', 'glasses', 'cidade'), "S.place(200, 224); const f = Game.current.app.fight; Game.events.emit('block', { target: f.p2, attacker: f.p1 }); S.run(3);"),
    ('fx_especial', ('brasa', 'kid', 'bambuzal'), "S.place(200, 226); const f = Game.current.app.fight; Game.events.emit('hit', { target: f.p2, attacker: f.p1, x: f.p2.x, y: f.p2.y + 12, power: 'special' }); S.run(4);"),
    ('fx_super', ('kid', 'hood', 'deserto'), "S.place(190, 226); Game.current.app.fight.p1.meter = 100; S.tap('super'); S.until(() => fx().sparks.length > 0, 240); S.run(3);"),
    ('fx_super_escuro', ('kid', 'hood', 'dojo'), "S.place(170, 250); Game.current.app.fight.p1.meter = 100; S.tap('super'); S.run(14);"),
    ('fx_contra', ('gelida', 'corvo', 'cidade'), "S.place(200, 224); Game.current.app.fight.p2.startAttack('kick'); S.tap('punch'); S.until(() => fx().sparks.length > 0, 40); S.run(3);"),
    ('fx_ko', ('kid', 'glasses', 'observatorio'), "S.place(200, 224); Game.current.app.fight.p2.hp = 1; S.tap('punch'); S.until(() => fx().sparks.length > 0, 60); S.run(4);"),
    ('fx_poeira_pulo', ('kid', 'glasses', 'deserto'), "S.place(170, 260); S.tap('jump'); S.until(() => fx().puffs && fx().puffs.length > 0 && Game.current.app.fight.p1.onGround && Game.current.app.fight.p1.clock > 1, 120); S.run(4);"),
    ('fx_poeira_dash', ('trovao', 'corvo', 'dojo'), "S.place(120, 320); S.tap('right'); S.run(3); S.tap('right'); S.run(6);"),
]


async def open_page(p):
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = await b.new_page(viewport={'width': 1280, 'height': 720})
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'net::ERR' not in m.text else None)
    await pg.goto(URL)
    await pg.wait_for_timeout(1200)
    await pg.evaluate(INIT)
    await pg.evaluate("() => { window.fx = () => Game.current.app.scene.effects; }")
    return b, pg, errors


def sheet(paths, out, cols=2, w=640):
    ims = [Image.open(p).convert('RGB') for p in paths]
    h = ims[0].height * w // ims[0].width
    rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * h))
    for i, im in enumerate(ims):
        S.paste(im.resize((w, h), Image.NEAREST), ((i % cols) * w, (i // cols) * h))
    S.save(out)


async def arenas(out, keys):
    async with async_playwright() as p:
        b, pg, errors = await open_page(p)
        paths = []
        for k in keys:
            a, c = PAIRS.get(k, ('kid', 'glasses'))
            await pg.evaluate("([a, c, k]) => { S.setup(a, c, k); }", [a, c, k])
            await pg.wait_for_timeout(300)
            await pg.evaluate("() => { const m = Game.current.app.scene.map.pixelWidth / 2; S.place(m - 46, m + 34); S.run(40); }")
            path = os.path.join(out, 'arena_%s.png' % k)
            await pg.screenshot(path=path)
            paths.append(path)
            if os.environ.get('CANTO'):
                # canto esquerdo da arena, com um lutador no alto do pulo
                await pg.evaluate("() => { S.place(6, 70); S.run(20); S.tap('jump'); S.run(16); }")
                await pg.screenshot(path=os.path.join(out, 'canto_%s.png' % k))
        if len(paths) > 1:
            sheet(paths, os.path.join(out, 'arenas_folha.png'))
        print('errors:', errors)
        await b.close()


async def fx(out, only):
    async with async_playwright() as p:
        b, pg, errors = await open_page(p)
        paths = []
        for name, (a, c, k), action in FX:
            if only and name not in only:
                continue
            await pg.evaluate("([a, c, k]) => { S.setup(a, c, k); }", [a, c, k])
            await pg.wait_for_timeout(300)
            await pg.evaluate('() => { ' + action + ' }')
            path = os.path.join(out, name + '.png')
            await pg.screenshot(path=path)
            # recorte ao redor do meio da tela para revisar de perto
            paths.append(path)
        if len(paths) > 1:
            sheet(paths, os.path.join(out, 'fx_folha.png'))
        print('errors:', errors)
        await b.close()


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'arenas'
    out = sys.argv[2] if len(sys.argv) > 2 else OUT
    os.makedirs(out, exist_ok=True)
    rest = sys.argv[3:]
    if what == 'fx':
        asyncio.run(fx(out, rest))
    else:
        asyncio.run(arenas(out, rest or list(PAIRS)))
