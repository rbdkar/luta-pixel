import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page()
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        await pg.evaluate("() => { Game.events.on('yank', () => T.ev.push('yank')); }")
        for gap in (110, 200):
            await pg.evaluate("() => T.setup('marionete', 'glasses')")
            r = await pg.evaluate("""(gap) => { const f = Game.current.app.fight; T.place(150, 150 + gap); T.run(2);
              const tap = (a) => { Game.current.input.setVirtual(a, true); T.run(1); Game.current.input.setVirtual(a, false); };
              tap('special'); T.run(40); const x0 = f.p2.cx; tap('special'); const xs = [];
              for (let i = 0; i < 30; i++) { T.run(1); if (i % 5 === 0) xs.push([Math.round(f.p2.cx - f.p1.cx), f.p2.state]); }
              tap('punch'); T.run(13); tap('punch'); T.run(14); tap('punch'); T.run(50);
              return { xs, hp: f.p2.hp, ev: T.ev.slice() }; }""", gap)
            print(gap, r)
        await pg.evaluate("() => T.setup('pavio', 'glasses')")
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; const sc = Game.current.app.scene; T.place(150, 300); T.run(2);
          T.inp('down', true); T.run(1); Game.current.input.setVirtual('special', true); T.run(1); Game.current.input.setVirtual('special', false); T.inp('down', false); T.run(5);
          f.p2.placeAt(f.p1.cx + 22, sc.floorY); for (let i = 0; i < 300; i++) T.run(1); return f.p2.hp; }""")
        print('chão', r, errors)
        await b.close()
asyncio.run(main())
