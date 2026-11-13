import os
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html'))
        await pg.wait_for_timeout(900)
        r = await pg.evaluate("""() => { const app = Game.current.app;
          app.menu.sel.mode = 'survival'; app.menu.start(); app.vs.finish();
          for (let i = 0; i < 200; i++) app.frame(1/60);
          const f = app.fight; f.p1.hp = 55; f.p2.hp = 1;
          const before = [f.p1.charKey, f.p2.charKey, f.state, f.p2.state];
          f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(218, app.scene.floorY);
          Game.current.input.setVirtual('punch', true); app.frame(1/60); Game.current.input.setVirtual('punch', false);
          const log = [];
          for (let i = 0; i < 600 && app.screen !== 'result'; i++) { app.frame(1/60); if (i % 60 === 0) log.push([app.screen, f.state, f.p1.state, f.p2.state, f.p2.hp, f.p1.attack && f.p1.attack.kind]); }
          return {before, log, screen: app.screen};
        }""")
        print(r)
        print(errors)
        await b.close()
asyncio.run(main())
