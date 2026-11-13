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
        await pg.evaluate("() => T.setup('pavio', 'glasses')")
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; const sc = Game.current.app.scene; T.place(200, 222); T.run(2);
          T.inp('down', true); T.run(1); Game.current.input.setVirtual('special', true); T.run(1); Game.current.input.setVirtual('special', false); T.inp('down', false); T.run(20);
          const out = [];
          for (let i = 0; i < 300; i++) { T.run(1); const tb = sc.entities.find((e) => e instanceof Game.TimeBomb && !e.dead); const bl = sc.entities.find((e) => e instanceof Game.Blast);
            if (i % 10 === 0 || bl) out.push([i, tb ? +tb.left.toFixed(2) : null, bl ? 'BLAST' : '', f.p2.hp, f.p2.state]); if (bl && out.length > 40) break; }
          return out; }""")
        for row in r[-12:]: print(row)
        print(errors)
        await b.close()
asyncio.run(main())
