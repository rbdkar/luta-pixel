import os
import asyncio, sys, json, itertools
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
EVENTS = ['copied','counter','rewind','floatUp','gravSlam','timeStop','timeResume','revoada','supernova','blackHole','timeBubble','kunai','hit','block','ko','dizzy','super','grab','toss','tech','freeze','teleport','torchOn','gateSlam','rooted','cageBoom','domainCast','domainOpen','domainClashStart','domainClash','sureHit','domainBreak']
JS = """
(args) => {
  const app = Game.current.app;
  const ev = {};
  const offs = [];
  for (const n of %s) offs.push(Game.events.on(n, (d) => {
    const who = d && (d.attacker || d.fighter || d.target || d.owner || d.winner);
    const key = n + (who && who.team ? ':' + who.team : '');
    ev[key] = (ev[key] || 0) + 1;
  }));
  app.menu.close();
  app.selection = {char: args.c1, mode: 'arcade', level: args.level};
  app.ladder = [{p2: args.c2, level: args.level, stage: args.stage}];
  app.stageIndex = 0;
  app.startStage(true);
  const f = app.fight;
  f.p1.controller = new Game.CpuController(args.level); if (args.reset) f.p1.controller.reset();
  let n = 0;
  let maxMeter = [0, 0];
  const stuck = {};
  let lastState = null, sameFor = 0;
  while (n < args.frames && app.screen !== 'result') {
    app.frame(1/60);
    n++;
    maxMeter[0] = Math.max(maxMeter[0], f.p1.meter); maxMeter[1] = Math.max(maxMeter[1], f.p2.meter);
    for (const p of [f.p1, f.p2]) {
      if (['super', 'iced', 'throwing', 'grabbed'].includes(p.state) && p.stateTime > 4) stuck[p.charKey + ':' + p.state] = Math.round(p.stateTime);
    }
  }
  for (const o of offs) o();
  return {frames: n, screen: app.screen, wins: f.wins, round: f.round, ev, maxMeter: maxMeter.map(Math.round), stuck};
}
""" % json.dumps(EVENTS)
async def main():
    import random
    random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 5)
    olds = ['hood', 'kid', 'glasses', 'welder', 'brasa', 'gelida', 'trovao']
    news = ['corvo', 'ampulheta', 'orbita']
    pairs = [(a, b) for a in news for b in news] + [(n, random.choice(olds)) for n in news] + [(random.choice(olds), n) for n in news]
    level = sys.argv[1] if len(sys.argv) > 1 else 'normal'
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 960, 'height': 540})
        errors = []
        pg.on('console', lambda m: errors.append(m.type + ': ' + m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        stages = ['bambuzal', 'deserto', 'observatorio', 'campo', 'cidade', 'dojo']
        for i, (c1, c2) in enumerate(pairs):
            r = await pg.evaluate(JS, {'c1': c1, 'c2': c2, 'level': level, 'stage': stages[i % len(stages)], 'frames': 60 * 200, 'reset': len(sys.argv) > 2})
            print(c1, 'vs', c2, r['screen'], r['wins'], 'rounds', r['round'], 'frames', r['frames'], 'meter', r['maxMeter'], 'stuck', r['stuck'])
            print('   ', {k: v for k, v in sorted(r['ev'].items()) if not k.startswith('hit') and not k.startswith('block')}, 'hits', r['ev'].get('hit:1', 0), r['ev'].get('hit:2', 0))
        print('errors', errors[:10])
        await b.close()
asyncio.run(main())
