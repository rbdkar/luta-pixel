import os
import asyncio, json, sys
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
JS = """
(args) => {
  const app = Game.current.app;
  const res = [];
  for (let k = 0; k < args.n; k++) {
    app.menu.close();
    app.selection = {char: args.c1, mode: 'arcade', level: args.level};
    app.ladder = [{p2: args.c2, level: args.level, stage: 'campo'}];
    app.stageIndex = 0;
    app.startStage(true);
    const f = app.fight;
    f.p1.controller = new Game.CpuController(args.level); f.p1.controller.reset();
    let n = 0;
    let dmg = [0, 0];
    while (n < 60 * 240 && app.screen !== 'result') { app.frame(1/60); n++; }
    res.push(f.wins.join('-'));
  }
  return res;
}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 640, 'height': 360})
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        for c1, c2, lvl in [('trovao', 'kid', 'hard'), ('kid', 'trovao', 'hard'), ('trovao', 'hood', 'hard'), ('hood', 'trovao', 'hard'), ('gelida', 'kid', 'hard'), ('kid', 'gelida', 'hard')]:
            r = await pg.evaluate(JS, {'c1': c1, 'c2': c2, 'level': lvl, 'n': 6})
            print(c1, c2, lvl, r)
        await b.close()
asyncio.run(main())
