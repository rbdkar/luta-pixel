import asyncio, json
from playwright.async_api import async_playwright
exec(open('/home/claude/tools/test_mechanics.py').read().split('async def main')[0])
HARNESS2 = HARNESS.replace("['hit','block','ko','dizzy','fire','fireBig','throw','dash','jump','knockdown','clash','timeup','perfect']",
                           "['hit','block','ko','dizzy','fire','fireBig','throw','dash','jump','knockdown','clash','timeup','perfect','super','grab','toss','tech','rise','beam']")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        await pg.evaluate(HARNESS2)
        st = lambda: pg.evaluate("() => T.state()")
        ev = lambda: pg.evaluate("() => T.ev.slice()")
        # agarrão para frente
        await pg.evaluate("() => T.setup('kid','glasses')")
        r = await pg.evaluate("""() => { T.place(200, 216); T.run(2);
          const f = Game.current.app.fight;
          T.inp('right', true); Game.current.input.setVirtual('punch', true); T.run(1);
          const s1 = [f.p1.state, f.p2.state, Math.round(f.p2.cx - f.p1.cx)];
          Game.current.input.setVirtual('punch', false); T.inp('right', false); T.run(40);
          return {s1, ev: T.ev.slice(), st: T.state()}; }""")
        print('grab fwd', r)
        # agarrão para trás
        await pg.evaluate("() => T.setup('kid','glasses')")
        r = await pg.evaluate("""() => { T.place(200, 216); T.run(2);
          T.inp('left', true); Game.current.input.setVirtual('punch', true); T.run(1);
          Game.current.input.setVirtual('punch', false); T.inp('left', false); T.run(40);
          return {ev: T.ev.slice(), st: T.state()}; }""")
        print('grab back', r)
        # escape: P2 aperta soco logo depois de ser agarrado
        await pg.evaluate("() => T.setup('kid','glasses')")
        r = await pg.evaluate("""() => { T.place(200, 216); T.run(2);
          T.inp('right', true); Game.current.input.setVirtual('punch', true); T.run(1);
          Game.current.input.setVirtual('punch', false); T.inp('right', false); T.run(6);
          T.ctl.presses.punch = true; T.run(40);
          return {ev: T.ev.slice(), st: T.state()}; }""")
        print('tech', r)
        # supers: cada lutador com a barra cheia, adversário parado a 60 px
        for c in ['hood', 'kid', 'glasses', 'brasa']:
            await pg.evaluate("(c) => T.setup(c, 'kid')", c)
            r = await pg.evaluate("""(c) => { const f = Game.current.app.fight;
              T.place(200, c === 'kid' ? 260 : c === 'brasa' ? 222 : 270); T.run(2);
              f.p1.meter = 100; Game.current.input.setVirtual('super', true); T.run(1); Game.current.input.setVirtual('super', false);
              const during = [f.p1.state, !!Game.current.app.scene.cinematic, f.p1.meter];
              T.run(150);
              const hits = T.ev.filter(e => e.startsWith('hit')).length;
              return {during, ev: [...new Set(T.ev)], hits, p2hp: f.p2.hp, st: T.state()}; }""", c)
            print('super', c, r)
        # Brasa: gancho ascendente
        await pg.evaluate("() => T.setup('brasa', 'kid')")
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; T.place(200, 222); T.run(2);
          Game.current.input.setVirtual('special', true); T.run(1); Game.current.input.setVirtual('special', false);
          let maxH = 0; for (let i = 0; i < 80; i++) { T.run(1); maxH = Math.max(maxH, Game.current.app.scene.floorY - f.p1.feet); }
          return {ev: T.ev.slice(), maxH: Math.round(maxH), st: T.state()}; }""")
        print('rise', r)
        print('errors', errors)
        await b.close()
asyncio.run(main())
