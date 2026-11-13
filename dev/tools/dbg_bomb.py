import asyncio, json, sys
from collections import Counter
from playwright.async_api import async_playwright
from tournament import JS, URL
HOOK = """() => {
  window.ST = { throws: 0, bombHit: 0, bombBlocked: 0, bombDmg: 0, punished: 0, punishDmg: 0, throwDist: [], whiffs: 0 };
  let lastThrow = -9; let now = 0;
  const origFrame = Game.current.app.frame.bind(Game.current.app);
  Game.events.on('bombThrow', (d) => { ST.throws++; lastThrow = performance.now(); const f = Game.current.app.fight; ST.throwDist.push(Math.round(Math.abs(f.p1.cx - f.p2.cx))); });
  const orig = Game.Fighter.prototype.onHit;
  Game.Fighter.prototype.onHit = function (hit, from, scene) {
    const hp = this.hp; const r = orig.apply(this, arguments); const lost = hp - this.hp;
    const owner = from && (from.owner || from);
    if (from instanceof Game.Blast && owner && owner.char && owner.char.special === 'bomb' && !hit.timebomb && !hit.super) {
      if (r === 'blocked' || (r && r !== 'hit' && lost < 3)) ST.bombBlocked++; else if (lost > 0) { ST.bombHit++; ST.bombDmg += lost; }
    }
    if (this.char.special === 'bomb' && lost > 0 && this.attack && this.attack.kind === 'bombThrow') { ST.punished++; ST.punishDmg += lost; }
    return r;
  };
  return 'ok'; }"""
async def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else ''
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 640, 'height': 360})
        await pg.goto(URL); await pg.wait_for_timeout(700)
        if variant: await pg.evaluate('() => { ' + variant + ' }')
        await pg.evaluate(HOOK)
        opps = ['hood', 'kid', 'glasses', 'welder', 'brasa', 'gelida', 'trovao', 'corvo', 'ampulheta', 'orbita', 'marionete']
        for o in opps:
            for side in (0, 1):
                c1, c2 = ('pavio', o) if side == 0 else (o, 'pavio')
                await pg.evaluate(JS, {'c1': c1, 'c2': c2, 'level': 'normal', 'stage': 'campo', 'frames': 60 * 200})
        st = await pg.evaluate("() => ST")
        d = st.pop('throwDist')
        print(st)
        print('dist hist', Counter((x // 40) * 40 for x in d))
        await b.close()
asyncio.run(main())
