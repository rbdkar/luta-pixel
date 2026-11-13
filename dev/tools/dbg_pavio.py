import asyncio, json, sys
from playwright.async_api import async_playwright
from tournament import JS, URL
HOOK = """() => { window.EV = []; const t0 = () => Math.round(performance.now());
  const f = () => Game.current.app.fight;
  const name = (x) => x && x.char ? x.char.sprite : (x && x.constructor ? x.constructor.name : '?');
  for (const ev of ['timebombPlant', 'timebombPass', 'timebombBoom', 'bombThrow', 'boom', 'boomBig']) Game.events.on(ev, (d = {}) => {
    const fi = f(); EV.push([ev, fi ? Math.round(fi.time) : 0, name(d.target || d.carrier || d.attacker || d.fighter), fi ? [fi.p1.hp|0, fi.p2.hp|0] : null]); });
  return 'ok'; }"""
async def main():
    opp = sys.argv[1] if len(sys.argv) > 1 else 'kid'
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 640, 'height': 360})
        await pg.goto(URL); await pg.wait_for_timeout(700)
        await pg.evaluate(HOOK)
        for side in (0, 1):
            c1, c2 = ('pavio', opp) if side == 0 else (opp, 'pavio')
            await pg.evaluate("() => { EV.length = 0; }")
            r = await pg.evaluate(JS, {'c1': c1, 'c2': c2, 'level': 'normal', 'stage': 'campo', 'frames': 60 * 200})
            ev = await pg.evaluate("() => EV.slice()")
            print(c1, 'x', c2, r['wins'], r['dealt'], 'frames', r['frames'])
            from collections import Counter
            print('  ', Counter((e[0], e[2]) for e in ev))
            for e in ev[:40]:
                if e[0].startswith('timebomb'): print('    ', e)
        await b.close()
asyncio.run(main())
