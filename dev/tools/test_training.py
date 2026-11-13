import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = '/home/claude/work/shots/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        r = await pg.evaluate("""() => {
          const app = Game.current.app, inp = Game.current.input;
          const ev = []; for (const n of ['hit','break','crack','knockdown','land','fire','fireBig','explode','jump']) Game.events.on(n, () => ev.push(n));
          app.menu.sel = {char: 'kid', mode: 'training', level: 'normal'}; app.menu.start();
          const run = (n) => { for (let i = 0; i < n; i++) app.frame(1/60); };
          const P = () => app.scene.player;
          run(30);
          const start = [Math.round(P().x), Math.round(P().y)];
          // anda até a caixa e soca duas vezes
          inp.setVirtual('right', true); run(25); inp.setVirtual('right', false); run(10);
          for (let k = 0; k < 4; k++) { inp.setVirtual('punch', true); run(2); inp.setVirtual('punch', false); run(25); }
          const afterCrate = ev.slice();
          // segue até o boneco
          const npc = app.scene.entities.find(e => e instanceof Game.Npc);
          P().x = npc.x - 16; P().savePrev(); P().facing = 1; npc.x += 0; run(5);
          for (let k = 0; k < 5; k++) { inp.setVirtual('punch', true); run(2); inp.setVirtual('punch', false); run(20); }
          run(60);
          return {start, afterCrate, ev, npcState: npc.state, crates: app.scene.map.cells.filter(c => c && c.breakable).length, combo: document.getElementById('combo').hidden, view: Game.current.renderer.view};
        }""")
        print(r)
        await pg.wait_for_timeout(100)
        await pg.screenshot(path=OUT + 'training2.png')
        # bola grande do Encapuzado quebra caixa inteira
        r2 = await pg.evaluate("""() => {
          const app = Game.current.app, inp = Game.current.input;
          app.startTraining('hood');
          const ev = []; const off = Game.events.on('break', () => ev.push('break'));
          const run = (n) => { for (let i = 0; i < n; i++) app.frame(1/60); };
          run(40);
          const before = app.scene.map.cells.filter(c => c && c.breakable).length;
          inp.setVirtual('special', true); run(40); inp.setVirtual('special', false); run(60);
          off();
          return {before, after: app.scene.map.cells.filter(c => c && c.breakable).length, ev};
        }""")
        print('big ball', r2)
        print('errors', errors)
        await b.close()
asyncio.run(main())
