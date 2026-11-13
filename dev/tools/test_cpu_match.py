import os
import asyncio, sys, json
from playwright.async_api import async_playwright

URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = '/home/claude/work/shots/'
CHAR = sys.argv[1] if len(sys.argv) > 1 else 'hood'
LEVEL = sys.argv[2] if len(sys.argv) > 2 else 'normal'

JS_SETUP = """
(args) => {
  const app = Game.current.app;
  window.__ev = {};
  for (const n of ['hit','block','ko','dizzy','fire','fireBig','throw','dash','jump','knockdown','clash','round','timeup','perfect','explode','bookHit','super','grab','toss','tech','rise','beam']) {
    Game.events.on(n, (d) => {
      const key = n + (d && d.attacker && d.attacker.team ? ':' + d.attacker.team : d && d.target && d.target.team ? ':t' + d.target.team : '');
      window.__ev[key] = (window.__ev[key] || 0) + 1;
    });
  }
  app.menu.sel.char = args.char; app.menu.sel.level = args.level; app.menu.sel.mode = 'arcade';
  app.menu.start();
  app.vs.finish();
  app.fight.p1.controller = new Game.CpuController('normal');
  return app.screen;
}
"""

JS_RUN = """
(maxFrames) => {
  const app = Game.current.app;
  let n = 0;
  const snaps = [];
  while (n < maxFrames && app.screen !== 'result') {
    app.frame(1/60);
    n++;
    if (n % 600 === 0) {
      const f = app.fight;
      snaps.push({n, round: f.round, state: f.state, t: Math.round(f.time), hp: [f.p1.hp, f.p2.hp], x: [Math.round(f.p1.x), Math.round(f.p2.x)], wins: f.wins.slice()});
    }
  }
  const f = app.fight;
  return {frames: n, screen: app.screen, wins: f.wins, round: f.round, snaps, ev: window.__ev};
}
"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('console', lambda m: errors.append(m.type + ': ' + m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        print(await pg.evaluate(JS_SETUP, {'char': CHAR, 'level': LEVEL}))
        r = await pg.evaluate(JS_RUN, 60 * 260)
        print(json.dumps({k: v for k, v in r.items() if k != 'snaps'}, indent=1))
        for s in r['snaps']:
            print(s)
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=OUT + f'result_{CHAR}.png')
        print('errors', errors[:10])
        await b.close()

asyncio.run(main())
