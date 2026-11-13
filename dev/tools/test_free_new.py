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
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        r = await pg.evaluate("""() => {
          const app = Game.current.app; const inp = Game.current.input;
          app.menu.close(); app.selection = {char: 'trovao', mode: 'free'}; app.startFree('trovao');
          const run = (n) => { for (let i = 0; i < n; i++) app.frame(1/60); };
          const tap = (a) => { inp.setVirtual(a, true); run(2); inp.setVirtual(a, false); };
          run(30);
          const pl = () => app.scene.player;
          const log = [];
          for (let k = 0; k < 12; k++) {
            inp.setVirtual('right', true); run(20); inp.setVirtual('right', false);
            tap('special'); run(30);
            log.push([Math.round(pl().x), Math.round(pl().y), pl().state, pl().overlapsSolid(app.scene.map)]);
          }
          // Gélida: mergulho e pico na fase livre
          pl().setCharacter('gelida');
          tap('jump'); run(12); tap('punch'); run(40);
          tap('special'); run(60);
          // domínio na fase livre não faz nada
          tap('domain'); run(10);
          return {log, st: pl().state, dom: !!app.scene.domain, ents: app.scene.entities.length};
        }""")
        print(r, errors)
        # Sombra expandindo o domínio (tinta roxa)
        await pg.evaluate("""() => { const app = Game.current.app; app.menu.close(); app.selection = {char: 'gelida', mode: 'arcade', level: 'normal'};
          app.ladder = [{p2: 'gelida', shadow: true, level: 'hard', stage: 'cidade', theme: 'boss'}]; app.stageIndex = 0; app.startStage(true);
          for (let i = 0; i < 130; i++) app.frame(1/60);
          const f = app.fight; f.p2.meter = 200; f.p2.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(a){ return a === 'domain'; }, update(){} };
          f.p1.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){ return false; }, update(){} };
          for (let i = 0; i < 200; i++) app.frame(1/60); }""")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/shadow_domain.png')
        print(errors)
        await b.close()
asyncio.run(main())
