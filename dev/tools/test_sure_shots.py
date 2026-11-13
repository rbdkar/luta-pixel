import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 960, 'height': 540})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        for c in ['hood', 'kid', 'glasses', 'brasa', 'gelida', 'trovao']:
            for phase in ('warn', 'strike'):
                r = await pg.evaluate("""(a) => { const [c, phase] = a; const app = Game.current.app;
                  app.menu.close(); app.selection = {char: c, mode: 'arcade', level: 'normal'};
                  app.ladder = [{p2: 'glasses', level: 'normal', stage: 'campo'}]; app.stageIndex = 0; app.startStage(true);
                  for (let i = 0; i < 130; i++) app.frame(1/60);
                  const f = app.fight; f.p1.meter = 200;
                  f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(262, app.scene.floorY);
                  const idle = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){ return false; }, update(){} };
                  f.p2.controller = idle;
                  f.p1.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(x){ return x === 'domain'; }, update(){} };
                  app.frame(1/60); f.p1.controller = idle;
                  for (let i = 0; i < 600; i++) {
                    app.frame(1/60);
                    const s = app.scene.entities.find(e => e instanceof Game.Strike && e.sure);
                    if (s && s.phase === phase && (phase === 'strike' ? s.t > 0.03 : s.t > 0.25)) return s.kind + ' ' + i;
                  }
                  return 'none'; }""", [c, phase])
                await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/sure_%s_%s.png' % (c, phase))
                print(c, phase, r)
        print(errors)
        await b.close()
asyncio.run(main())
