import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(900)
        for trial in range(3):
            r = await pg.evaluate("""() => { const app = Game.current.app;
              app.menu.sel.mode = 'survival'; app.menu.start(); app.vs.finish();
              for (let i = 0; i < 200; i++) app.frame(1/60);
              const f = app.fight; f.p1.hp = 55; f.p2.hp = 1;
              f.p2.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
              f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(218, app.scene.floorY);
              Game.current.input.setVirtual('punch', true); app.frame(1/60); Game.current.input.setVirtual('punch', false);
              for (let i = 0; i < 600 && app.screen !== 'result'; i++) app.frame(1/60);
              const res = [f.p2.charKey, app.screen, document.getElementById('result-title').textContent, app.survival.wins, Math.round(app.survival.hp)];
              const btn = [...document.querySelectorAll('#result-actions button')][0];
              if (btn) btn.click();
              app.vs.finish();
              for (let i = 0; i < 200; i++) app.frame(1/60);
              const out = {res, next: [app.screen, app.fight && app.fight.p1.hp, app.survival.wins]};
              app.showMenu();
              return out; }""")
            print(r)
        # treino: o garoto anda e soca no treino
        r = await pg.evaluate("""() => { const app = Game.current.app;
          app.menu.sel.mode = 'training'; app.menu.sel.char = 'kid'; app.menu.start(); if (app.vs) app.vs.finish();
          for (let i = 0; i < 400 && !(app.fight && app.fight.state === 'fight'); i++) app.frame(1/60);
          const fs = app.fight && app.fight.state;
          const P = app.scene && app.scene.player;
          const pf = app.fight && app.fight.p1;
          const who = P || pf;
          const x0 = who.cx;
          Game.current.input.setVirtual('right', true); for (let i = 0; i < 30; i++) app.frame(1/60); Game.current.input.setVirtual('right', false);
          const kinds = []; Game.current.input.setVirtual('punch', true); app.frame(1/60); Game.current.input.setVirtual('punch', false);
          for (let i = 0; i < 20; i++) { app.frame(1/60); if (who.attack && kinds[kinds.length-1] !== who.attack.kind) kinds.push(who.attack.kind); }
          return {fs, screen: app.screen, mode: app.mode, moved: Math.round(who.cx - x0), kinds, fighterMode: who.mode}; }""")
        print('training', r)
        print('errors', errors)
        await b.close()
asyncio.run(main())
