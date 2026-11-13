import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page()
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        for gap in (3, 4, 5, 6, 8):
            await pg.evaluate("() => T.setup('kid','glasses')")
            r = await pg.evaluate("""(gap) => { const f = Game.current.app.fight; T.place(200, 224); T.run(2);
              const log = []; let presses = 0;
              for (let i = 0; i < 60; i++) {
                if (i % gap === 0 && presses < 3) { Game.current.input.setVirtual('punch', true); presses++; }
                else Game.current.input.setVirtual('punch', false);
                T.run(1);
                const a = f.p1.attack;
                log.push((a ? a.kind[0] + a.kind[1] + f.p1.anim.index : '--') + ':' + f.p1.punchBufferTimer.toFixed(2));
              }
              Game.current.input.setVirtual('punch', false);
              return log.join(' '); }""", gap)
            import re; print(gap, ' '.join(dict.fromkeys(re.findall(r'(ja|cr|ki|sw)[0-9]', r))))
        await b.close()
asyncio.run(main())
