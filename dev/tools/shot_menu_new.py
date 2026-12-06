import os
"""Tela de seleção nova: tela grande, celular deitado (toque) e em pé; mais o modo Versus e Equipes."""
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review')
async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for name, vp, touch, js in [
            ('m_pc.png', {'width': 1280, 'height': 720}, False, "m.sel.char = 'pierre'; m.render();"),
            ('m_pc_versus.png', {'width': 1280, 'height': 720}, False, "m.sel.char = 'dama'; m.sel.mode = 'versus'; m.row = 4; m.render();"),
            ('m_pc_team.png', {'width': 1280, 'height': 720}, False, "m.sel.mode = 'team'; m.toggleTeam('hood'); m.toggleTeam('corvo'); m.sel.char = 'corvo'; m.row = 0; m.render();"),
            ('m_cel.png', {'width': 844, 'height': 390}, True, "m.sel.char = 'ademoir'; m.render();"),
            ('m_cel_pe.png', {'width': 390, 'height': 844}, True, "m.sel.char = 'gelida'; m.render();"),
        ]:
            ctx = await b.new_context(viewport=vp, has_touch=touch, is_mobile=touch, device_scale_factor=2 if touch else 1)
            pg = await ctx.new_page()
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
            await pg.goto(URL); await pg.wait_for_timeout(1200)
            await pg.evaluate("() => { const m = Game.current.app.menu; " + js + " }")
            await pg.wait_for_timeout(1500)
            await pg.screenshot(path=OUT + '/' + name, full_page=False)
            print(name, 'erros', errors[:3])
            await ctx.close()
        await b.close()
asyncio.run(main())
