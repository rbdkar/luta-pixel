import asyncio, json
from playwright.async_api import async_playwright
exec(open('/home/claude/tools/test_mechanics.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        await pg.evaluate(HARNESS)
        await pg.evaluate("() => T.setup('hood','kid')")
        r = await pg.evaluate("""() => { T.ev.length = 0; T.place(180, 222);
          T.ctl.held.right = true;
          T.inp('right', true); Game.current.input.setVirtual('jump', true); T.run(2); Game.current.input.setVirtual('jump', false); T.inp('right', false);
          T.run(18); Game.current.input.setVirtual('punch', true);
          const log = [];
          const f = Game.current.app.fight;
          for (let i = 0; i < 30; i++) { T.run(1); if (i == 1) Game.current.input.setVirtual('punch', false);
            log.push([i, Math.round(f.p1.cx), Math.round(f.scene ? 0 : f.p1.feet), f.p1.state, f.p1.attack && f.p1.attack.kind, f.p1.anim.name, f.p1.anim.index, Math.round(f.p2.cx), f.p2.state, f.p2.h]); }
          return {log, ev: T.ev}; }""")
        for l in r['log']: print(l)
        print(r['ev'])
        await b.close()
asyncio.run(main())
