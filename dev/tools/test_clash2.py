import asyncio
from playwright.async_api import async_playwright
exec(open('/home/claude/tools/test_mechanics.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 960, 'height': 540})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS.replace("'timeup','perfect']", "'timeup','perfect','domainCast','domainOpen','domainClashStart','domainClash','domainBreak','domainEnd']"))
        # desafiante vence (P2 aperta mais)
        r = await pg.evaluate("""() => { T.setup('gelida', 'brasa'); const app = Game.current.app; const f = app.fight;
          T.place(200, 260); f.p1.meter = 200; f.p2.meter = 200; T.run(1);
          Game.current.input.setVirtual('domain', true); T.run(2); Game.current.input.setVirtual('domain', false); T.run(120);
          T.ctl.presses.domain = true; T.run(80);
          const c0 = !!(app.scene.domain && app.scene.domain.clash);
          for (let i = 0; i < 160; i++) { if (i % 5 === 0) T.ctl.presses.punch = true; T.run(1); }
          const d = app.scene.domain;
          return {c0, owner: d && d.owner.charKey, phase: d && d.phase, p1in: f.p1.inDomain, p2in: f.p2.inDomain, sp: [f.p1.speedMult, f.p2.speedMult], ev: T.ev.filter(e => /domain/.test(e))}; }""")
        print('challenger wins', r)
        # empate: ninguém aperta
        r = await pg.evaluate("""() => { T.setup('kid', 'glasses'); const app = Game.current.app; const f = app.fight; T.ev.length = 0;
          T.place(200, 260); f.p1.meter = 200; f.p2.meter = 200; T.run(1);
          Game.current.input.setVirtual('domain', true); T.run(2); Game.current.input.setVirtual('domain', false); T.run(120);
          T.ctl.presses.domain = true; T.run(80);
          T.run(200);
          const d = app.scene.domain;
          return {d: d && d.phase, p1in: f.p1.inDomain, p2in: f.p2.inDomain, sp: [f.p1.speedMult, f.p2.speedMult], ev: T.ev.filter(e => /domain/.test(e))}; }""")
        print('tie', r)
        # CPU difícil responde ao domínio com o dela
        r = await pg.evaluate("""() => { let n = 0; for (let k = 0; k < 6; k++) {
          T.setup('hood', 'trovao'); const app = Game.current.app; const f = app.fight; T.ev.length = 0;
          f.p2.controller = new Game.CpuController('hard'); f.p2.controller.reset();
          T.place(200, 300); f.p1.meter = 200; f.p2.meter = 200; T.run(1);
          Game.current.input.setVirtual('domain', true); T.run(2); Game.current.input.setVirtual('domain', false);
          for (let i = 0; i < 400; i++) { T.run(1); if (app.scene.domain && app.scene.domain.clash) { n++; break; } }
        } return n; }""")
        print('cpu hard clashes out of 6:', r)
        print(errors)
        await b.close()
asyncio.run(main())
