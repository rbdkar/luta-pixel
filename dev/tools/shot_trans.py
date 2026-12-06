"""Quadros fixos das transições (relógio do jogo congelado e avançado à mão): LUTAR → seleção, troca de
stage, seleção → luta e volta ao LUTAR. Gera folhas de contato em LUTA_SHOTS/trans_*.png."""
import asyncio
import os
from playwright.async_api import async_playwright
from PIL import Image

URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review/charsel')

SETUP = """() => { const app = Game.current.app; window.__orig = app.frame.bind(app); app.frame = () => {};
  const real = performance.now.bind(performance); window.__now = real(); performance.now = () => window.__now;
  window.__adv = (ms) => { const end = window.__now + ms; while (window.__now < end) { window.__now += 16; window.__orig(0.016); } }; }"""


async def seq(pg, name, start_js, times):
    await pg.evaluate(start_js)
    frames = []
    last = 0
    for ms in times:
        await pg.evaluate('(d) => window.__adv(d)', ms - last)
        last = ms
        path = f'{OUT}/{name}_{ms:04d}.png'
        await pg.screenshot(path=path)
        frames.append((ms, path))
    ims = [Image.open(p).resize((480, 270)) for _, p in frames]
    cols = 4
    sheet = Image.new('RGB', (cols * 484, ((len(ims) + cols - 1) // cols) * 274), (0, 0, 0))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * 484, (i // cols) * 274))
    sheet.save(f'{OUT}/trans_{name}.png')


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(URL)
        await pg.wait_for_timeout(1500)
        await pg.evaluate("() => { Game.Settings.set('uiTheme', 'vermelho'); Game.current.app.title.open(1, 'lutar'); }")
        await pg.wait_for_timeout(300)
        await pg.evaluate(SETUP)
        await seq(pg, 'entrada', "() => Game.current.app.title.activate()", [40, 120, 180, 240, 300, 360, 420, 500, 580, 660, 760, 900])
        await seq(pg, 'stage', "() => { const c = Game.current.app.charsel; c.confirm(); window.__adv(300); c.confirm(); window.__adv(300); c.shiftStage(1); }",
                  [0, 50, 100, 150, 200, 260])
        await seq(pg, 'volta', "() => { const c = Game.current.app.charsel; c.back(); window.__adv(200); c.back(); window.__adv(200); c.back(); }",
                  [40, 100, 160, 220, 280, 340, 420, 520])
        await seq(pg, 'luta', "() => { const a = Game.current.app; window.__adv(600); a.title.activate(); window.__adv(800); const c = a.charsel; for (let i = 0; i < 4; i++) { c.confirm(); window.__adv(260); } }",
                  [0, 120, 240, 360, 480, 600, 720, 840])
        await b.close()

asyncio.run(main())
