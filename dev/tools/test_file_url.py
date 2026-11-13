import os
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'fonts.g' not in m.text and 'Failed to load resource' not in m.text else None)
        await pg.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html')
        await pg.wait_for_timeout(900)
        r = await pg.evaluate("""() => {
          const app = Game.current.app;
          app.menu.close();
          app.selection = {char: 'kid', mode: 'arcade', level: 'normal'};
          app.ladder = app.buildLadder(app.selection); app.stageIndex = 2; app.startStage(true);
          app.fight.p1.controller = new Game.CpuController('normal');
          for (let i = 0; i < 1200; i++) app.frame(1/60);
          return [app.screen, app.fight.state, app.fight.p2.displayName, app.fight.p1.hp, app.fight.p2.hp];
        }""")
        print(r, errors)
        await b.close()
asyncio.run(main())
