import os
import asyncio, json
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = '/home/claude/work/shots/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'Failed to load' not in m.text else None)
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        await pg.screenshot(path=OUT + 'm_menu.png')
        for mode in ['arcade', 'versus', 'survival', 'training', 'free']:
            await pg.click(f'#row-mode [data-value={mode}]')
            await pg.wait_for_timeout(120)
            await pg.screenshot(path=OUT + f'm_menu_{mode}.png')
            r = await pg.evaluate("""(mode) => {
              const app = Game.current.app;
              const rows = [...document.querySelectorAll('#menu .menu-row')].map(r => r.id + ':' + (r.hidden ? 'h' : 'v'));
              app.menu.start();
              if (!app.vs.root.hidden) app.vs.finish();
              for (let i = 0; i < 600; i++) app.frame(1/60);
              const f = app.fight;
              const out = {mode, rows, screen: app.screen, note: document.getElementById('menu-note').textContent.slice(0, 40)};
              if (f) Object.assign(out, {state: f.state, p1: [f.p1.charKey, f.p1.hp, Math.round(f.p1.meter)], p2: [f.p2.charKey, f.p2.hp], stage: app.scene.level.name, ctl: f.p2.controller.constructor.name});
              return out;
            }""", mode)
            print(r)
            await pg.wait_for_timeout(200)
            await pg.screenshot(path=OUT + f'm_play_{mode}.png')
            await pg.evaluate("() => Game.current.app.showMenu()")
            await pg.wait_for_timeout(150)
        print('errors', errors[:10])
        await b.close()
asyncio.run(main())
