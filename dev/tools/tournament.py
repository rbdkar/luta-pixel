import os
"""Torneio CPU x CPU: todos contra todos (os dois lados), melhor de 3.
  python3 tournament.py <saida.json> [nível] [frames por luta]"""
import asyncio, json, sys, itertools, time
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
JS = """
(args) => {
  const app = Game.current.app;
  app.menu.close();
  app.selection = {char: args.c1, mode: 'arcade', level: args.level};
  app.ladder = [{p2: args.c2, level: args.level, stage: args.stage}];
  app.stageIndex = 0;
  app.startStage(true);
  const f = app.fight;
  f.p1.controller = new Game.CpuController(args.level);
  const dealt = [0, 0];
  let last = [f.p1.hp, f.p2.hp];
  let n = 0;
  while (n < args.frames && app.screen !== 'result') {
    app.frame(1/60);
    n++;
    // dano dado por cada lado (vida perdida do outro)
    if (f.p2.hp < last[1]) dealt[0] += last[1] - f.p2.hp;
    if (f.p1.hp < last[0]) dealt[1] += last[0] - f.p1.hp;
    last = [f.p1.hp, f.p2.hp];
    if (f.p1.hp > last[0] || f.p2.hp > last[1]) last = [f.p1.hp, f.p2.hp];
  }
  return { wins: f.wins.slice(), rounds: f.round, frames: n, dealt, screen: app.screen };
}
"""
async def main():
    out = sys.argv[1]
    level = sys.argv[2] if len(sys.argv) > 2 else 'normal'
    frames = int(sys.argv[3]) if len(sys.argv) > 3 else 60 * 200
    chars = ['hood', 'kid', 'glasses', 'welder', 'brasa', 'gelida', 'trovao', 'corvo', 'ampulheta', 'orbita', 'marionete', 'pavio', 'ademoir', 'dama']
    stages = ['campo', 'cidade', 'dojo', 'bambuzal', 'deserto', 'observatorio']
    results = []
    t0 = time.time()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 640, 'height': 360})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        pairs = [(a, b2) for a in chars for b2 in chars if a != b2]
        for i, (c1, c2) in enumerate(pairs):
            r = await pg.evaluate(JS, {'c1': c1, 'c2': c2, 'level': level, 'stage': stages[i % len(stages)], 'frames': frames})
            r.update({'c1': c1, 'c2': c2})
            results.append(r)
            if i % 10 == 9:
                json.dump({'results': results, 'errors': errors}, open(out, 'w'))
        json.dump({'results': results, 'errors': errors, 'secs': round(time.time() - t0)}, open(out, 'w'))
        await b.close()
if __name__ == "__main__":
    asyncio.run(main())
