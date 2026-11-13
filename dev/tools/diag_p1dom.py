import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 960, 'height': 540})
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        r = await pg.evaluate("""() => {
          const app = Game.current.app; app.menu.close();
          app.selection = {char: 'gelida', mode: 'arcade', level: 'hard'};
          app.ladder = [{p2: 'kid', level: 'hard', stage: 'campo'}]; app.stageIndex = 0; app.startStage(true);
          const f = app.fight; f.p1.controller = new Game.CpuController('hard'); f.p1.controller.reset();
          for (let i = 0; i < 130; i++) app.frame(1/60);
          f.p1.meter = 200;
          const presses = []; const cpu = f.p1.controller;
          const origPress = cpu.press.bind(cpu);
          cpu.press = (a) => { if (a === 'domain' || a === 'super') presses.push(a + '@' + f.p1.state); origPress(a); };
          const origTry = f.p1.tryDomain.bind(f.p1); const tries = [];
          f.p1.tryDomain = (s) => { const r = origTry(s); tries.push([r, f.p1.state, f.p1.onGround, !!f.p1.attack, s.locked, !!s.cinematic, f.p1.domainReady]); return r; };
          for (let i = 0; i < 400; i++) app.frame(1/60);
          return {presses: presses.slice(0, 10), tries: tries.slice(0, 10), dom: app.scene.domain && app.scene.domain.owner.team, meter: f.p1.meter, ctl: f.p1.controller === cpu, pinp: !!f.p1.lastInput && f.p1.lastInput === cpu};
        }""")
        print(r)
        await b.close()
asyncio.run(main())
