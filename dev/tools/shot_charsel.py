"""Capturas da seleção de personagem (modo, etapa e tema) para revisão visual."""
import asyncio
import os
import sys
from playwright.async_api import async_playwright

URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review/charsel')
W, H = (int(x) for x in os.environ.get('LUTA_SIZE', '1280x720').split('x'))


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': W, 'height': H})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        await pg.goto(URL)
        await pg.wait_for_timeout(1500)
        theme = sys.argv[1] if len(sys.argv) > 1 else 'vermelho'
        mode = sys.argv[2] if len(sys.argv) > 2 else 'versus_cpu'
        await pg.evaluate("(t) => Game.Settings.set('uiTheme', t)", theme)
        await pg.evaluate("(m) => Game.current.app.chooseTitle(m)", mode)
        await pg.wait_for_timeout(900)
        await pg.screenshot(path=f'{OUT}/{theme}_{mode}_1.png')
        for k in ['Enter', 'ArrowRight', 'ArrowRight']:
            await pg.keyboard.press(k); await pg.wait_for_timeout(300)
        await pg.screenshot(path=f'{OUT}/{theme}_{mode}_2.png')
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(400)
        await pg.screenshot(path=f'{OUT}/{theme}_{mode}_3.png')
        print('erros', errors)
        await b.close()

asyncio.run(main())
