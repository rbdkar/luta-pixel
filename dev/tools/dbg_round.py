import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        await pg.evaluate("() => T.setup('pavio', 'kid')")
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; const out = [];
          T.place(200, 222); T.run(2);
          T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false);
          for (let i = 0; i < 40; i++) { T.run(10); out.push([i * 10, f.state, f.p1.hp, f.p2.hp, f.p2.state, Math.round(f.time), f.wins.join('-')]); }
          return out; }""")
        for row in r: print(row)
        await b.close()
asyncio.run(main())
