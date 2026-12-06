"""Capturas da transição do submenu LUTAR em instantes fixos (o relógio da transição é congelado)."""
import asyncio
import os
import sys
from playwright.async_api import async_playwright

URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review/lutar')
THEMES = sys.argv[1:] or ['vermelho']


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(1500)
        for theme in THEMES:
            await pg.evaluate("(t) => { Game.Settings.set('uiTheme', t); Game.current.app.showMenu(); }", theme)
            await pg.wait_for_timeout(900)
            # congela: o laço do jogo não avança a transição; nós escolhemos o instante
            await pg.evaluate("""() => { const tm = Game.current.app.title; tm._frame = tm.frame; tm.frame = () => {};
              tm.toLutar(); window.__t0 = tm.tr.t0; }""")
            for ms in ([0, 60, 160, 230, 300, 400, 480, 600] if theme == THEMES[0] else [600]):
                await pg.evaluate("(ms) => { const tm = Game.current.app.title; if (tm.tr) tm.step(window.__t0 + ms); }", ms)
                await pg.wait_for_timeout(60)
                await pg.screenshot(path=f'{OUT}/{theme}_ida_{ms:03d}.png')
            await pg.evaluate("() => { const tm = Game.current.app.title; if (tm.tr) tm.finish(); tm.start('back'); window.__t0 = tm.tr.t0; }")
            for ms in ([120, 250, 380, 520] if theme == THEMES[0] else []):
                await pg.evaluate("(ms) => { const tm = Game.current.app.title; if (tm.tr) tm.step(window.__t0 + ms); }", ms)
                await pg.wait_for_timeout(60)
                await pg.screenshot(path=f'{OUT}/{theme}_volta_{ms:03d}.png')
            await pg.evaluate("() => { const tm = Game.current.app.title; if (tm.tr) tm.finish(); tm.frame = tm._frame; }")
        print('erros', errors)
        await b.close()

asyncio.run(main())
