import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        # P2 (Encapuzado) joga a bola de energia; P1 segura para trás a 150px
        await pg.evaluate("() => T.setup('kid','hood')")
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; T.place(150, 300); T.run(2); T.inp('left', true);
          T.ctl.presses.special = true; const out = [];
          for (let i = 0; i < 70; i++) { T.run(1); if (i % 5 === 0) out.push([i, Math.round(f.p1.cx), f.p1.guarding ? 'G' : '-', f.p1.anim.name]); }
          T.inp('left', false); return [out, T.ev.slice()]; }""")
        for row in r[0]: print(row)
        print(r[1])
        # P2 soca de perto: frame a frame
        await pg.evaluate("() => T.setup('kid','glasses')")
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; T.place(200, 222); T.run(2); T.inp('left', true); T.run(1);
          T.ctl.presses.punch = true; const out = [];
          for (let i = 0; i < 24; i++) { T.run(1); out.push([i, Math.round(f.p1.cx), f.p1.guarding ? 'G' : '-', f.p1.anim.name, f.p1.state]); }
          T.inp('left', false); return [out, T.ev.slice()]; }""")
        for row in r[0]: print(row)
        print(r[1], errors)
        await b.close()
asyncio.run(main())
