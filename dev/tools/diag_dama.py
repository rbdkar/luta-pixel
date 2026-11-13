import os
import asyncio, json, sys
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
JS = """
(args) => {
  const app = Game.current.app;
  app.menu.close();
  app.selection = {char: args.c1, mode: 'arcade', level: 'normal'};
  app.ladder = [{p2: args.c2, level: 'normal', stage: 'campo'}];
  app.stageIndex = 0;
  app.startStage(true);
  const f = app.fight;
  f.p1.controller = new Game.CpuController('normal');
  const S = [{att: {}, hit: 0, blk: 0, st: {}, grab: 0, sp: {}}, {att: {}, hit: 0, blk: 0, st: {}, grab: 0, sp: {}}];
  const idx = (x) => x === f.p1 ? 0 : x === f.p2 ? 1 : -1;
  const offs = [Game.events.on('hit', (d) => { const i = idx(d.owner || d.attacker); if (i >= 0 && d.target instanceof Game.Fighter) S[i].hit++; }),
    Game.events.on('block', (d) => { const i = idx(d.target); if (i >= 0) S[i].blk++; }),
    Game.events.on('toss', (d) => { S[idx(d.attacker)].grab++; }),
    Game.events.on('specialUsed', (d) => { const s = S[idx(d.fighter)].sp; s[d.kind] = (s[d.kind] || 0) + 1; })];
  const lastAtk = [null, null];
  let n = 0;
  while (n < 60 * 200 && app.screen !== 'result') {
    app.frame(1/60); n++;
    [f.p1, f.p2].forEach((p, i) => { const a = p.attack; if (a && a !== lastAtk[i]) { S[i].att[a.kind] = (S[i].att[a.kind] || 0) + 1; } lastAtk[i] = a;
      S[i].st[p.state] = (S[i].st[p.state] || 0) + 1; });
  }
  offs.forEach((o) => o());
  return { wins: f.wins.slice(), S };
}
"""
async def main():
    c1, c2, reps = sys.argv[1], sys.argv[2], int(sys.argv[3])
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 640, 'height': 360})
        await pg.goto(URL); await pg.wait_for_timeout(700)
        if len(sys.argv) > 4: await pg.evaluate('() => { ' + sys.argv[4] + ' }')
        tot = [{}, {}]
        for r in range(reps):
            res = await pg.evaluate(JS, {'c1': c1, 'c2': c2})
            print('wins', res['wins'])
            for i in (0, 1):
                s = res['S'][i]
                for k in ('hit', 'blk', 'grab'): tot[i][k] = tot[i].get(k, 0) + s[k]
                for k, v in s['att'].items(): tot[i]['a_' + k] = tot[i].get('a_' + k, 0) + v
                for k, v in s['sp'].items(): tot[i]['s_' + k] = tot[i].get('s_' + k, 0) + v
                for k, v in s['st'].items(): tot[i]['st_' + k] = tot[i].get('st_' + k, 0) + v
        for i, c in enumerate((c1, c2)):
            print(c, json.dumps(dict(sorted(tot[i].items())), ensure_ascii=False))
        await b.close()
asyncio.run(main())
