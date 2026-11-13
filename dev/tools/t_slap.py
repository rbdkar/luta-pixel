import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page()
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        await pg.evaluate("() => T.setup('pavio', 'glasses')")
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; const out = [];
          T.place(200, 222); T.run(2); out.push(['antes', Math.round(f.p2.cx - f.p1.cx)]);
          T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false);
          for (let i = 0; i < 50; i++) { T.run(1); if (i % 5 === 4) out.push([i + 1, Math.round(f.p2.cx - f.p1.cx), f.p2.state, f.p1.state, Math.round(f.p2.vx)]); }
          // comparação: o chute do combo
          T.place(200, 222); T.run(30); const d0 = Math.round(f.p2.cx - f.p1.cx);
          T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(40);
          out.push(['jab: de', d0, 'para', Math.round(f.p2.cx - f.p1.cx)]);
          return out; }""")
        for row in r: print(row)
        await b.close()
asyncio.run(main())
