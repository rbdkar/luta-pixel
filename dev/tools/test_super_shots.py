import asyncio
from playwright.async_api import async_playwright
exec(open('/home/claude/tools/test_mechanics.py').read().split('async def main')[0])
OUT = '/home/claude/work/shots/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        await pg.evaluate(HARNESS)
        for c, opp, gap, shots in [('hood', 'kid', 90, [10, 60, 95]), ('brasa', 'glasses', 22, [10, 52, 70]), ('kid', 'hood', 60, [10, 64, 84]), ('glasses', 'brasa', 90, [10, 70, 95])]:
            await pg.evaluate("([c, o, g]) => { T.setup(c, o); Game.current.app.ui.setHint(null); T.place(200, 200 + g); T.run(2); Game.current.app.fight.p1.meter = 100; Game.current.app.fight.p2.meter = 60; }", [c, opp, gap])
            await pg.evaluate("() => { Game.current.input.setVirtual('super', true); T.run(1); Game.current.input.setVirtual('super', false); }")
            done = 0
            for k in shots:
                await pg.evaluate(f"() => T.run({k - done})")
                done = k
                await pg.wait_for_timeout(60)
                await pg.screenshot(path=OUT + f'super_{c}_{k}.png')
        await b.close()
asyncio.run(main())
