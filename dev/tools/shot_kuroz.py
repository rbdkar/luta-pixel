import os
"""KUROZ: menu principal nos 5 temas (com o cenário associado), configurações e seleção; PC e celular."""
import asyncio, sys
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review')
THEMES = sys.argv[1:] or ['vermelho', 'verde', 'roxo', 'marrom', 'azul']
async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        ctx = await b.new_context(viewport={'width': 1280, 'height': 720})
        pg = await ctx.new_page()
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        pg.on('requestfailed', lambda r: errors.append('falhou ' + r.url))
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        for t in THEMES:
            await pg.evaluate("(t) => { Game.Settings.set('linkScenery', true); Game.Settings.set('uiTheme', t); }", t)
            await pg.wait_for_timeout(1800)
            await pg.screenshot(path=f'{OUT}/k_{t}.png')
        await pg.evaluate("() => Game.current.app.chooseTitle('configuracoes')")
        await pg.wait_for_timeout(600)
        await pg.screenshot(path=f'{OUT}/k_config.png')
        await pg.evaluate("() => { const a = Game.current.app; a.settingsMenu.back(); a.chooseTitle('torneio'); }")
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=f'{OUT}/k_selecao.png')
        print('erros', errors[:6])
        await ctx.close()
        for name, vp in [('k_cel.png', {'width': 844, 'height': 390}), ('k_cel_pe.png', {'width': 390, 'height': 844})]:
            ctx = await b.new_context(viewport=vp, has_touch=True, is_mobile=True, device_scale_factor=2)
            pg = await ctx.new_page()
            await pg.goto(URL); await pg.wait_for_timeout(2000)
            await pg.screenshot(path=f'{OUT}/{name}')
            await ctx.close()
        await b.close()
asyncio.run(main())
