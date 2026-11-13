import os
import asyncio, sys, json
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
JS = """
(args) => {
  const app = Game.current.app;
  app.menu.close();
  app.selection = {char: args.c1, mode: 'arcade', level: args.level};
  app.ladder = [{p2: args.c2, level: args.level, stage: 'campo'}];
  app.stageIndex = 0;
  app.startStage(true);
  const f = app.fight;
  f.p1.controller = new Game.CpuController(args.level); f.p1.controller.reset();
  const states = [{}, {}], plans = [{}, {}], attacks = [{}, {}], landed = [{}, {}];
  const cpus = [f.p1.controller, f.p2.controller];
  let n = 0; let distSum = 0;
  const seen = [new Set(), new Set()];
  while (n < 60 * 120 && app.screen !== 'result') {
    app.frame(1/60); n++;
    [f.p1, f.p2].forEach((p, i) => {
      states[i][p.state] = (states[i][p.state] || 0) + 1;
      plans[i][cpus[i].plan.type] = (plans[i][cpus[i].plan.type] || 0) + 1;
      if (p.attack && !seen[i].has(p.attack)) { seen[i].add(p.attack); attacks[i][p.attack.kind] = (attacks[i][p.attack.kind] || 0) + 1; }
      if (p.attack && p.attack.landed && !p.attack._c) { p.attack._c = 1; landed[i][p.attack.kind] = (landed[i][p.attack.kind] || 0) + 1; }
    });
    distSum += Math.abs(f.p1.cx - f.p2.cx);
  }
  return {n, avgDist: Math.round(distSum / n), states, plans, attacks, landed, wins: f.wins, hp: [f.p1.hp, f.p2.hp]};
}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 960, 'height': 540})
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        for c1, c2 in [('trovao', 'hood'), ('hood', 'trovao'), ('hood', 'kid')]:
            r = await pg.evaluate(JS, {'c1': c1, 'c2': c2, 'level': 'hard'})
            print(c1, 'vs', c2, json.dumps(r))
        await b.close()
asyncio.run(main())
