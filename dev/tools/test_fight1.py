import os
import asyncio, sys
from playwright.async_api import async_playwright

URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = '/home/claude/work/shots/'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('console', lambda m: errors.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=OUT + 'menu.png')
        st = await pg.evaluate("() => ({screen: Game.current.app.screen, view: Game.current.renderer.view, scale: Game.current.renderer.scale})")
        print('state', st)
        await pg.keyboard.press('Enter')
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=OUT + 'vs.png')
        await pg.wait_for_timeout(1800)
        st = await pg.evaluate("() => ({screen: Game.current.app.screen, fstate: Game.current.app.fight && Game.current.app.fight.state})")
        print('after vs', st)
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=OUT + 'round.png')
        await pg.wait_for_timeout(1500)
        st = await pg.evaluate("""() => { const f = Game.current.app.fight; return {state: f.state, time: f.time, p1: [f.p1.x, f.p1.y, f.p1.state, f.p1.hp], p2: [f.p2.x, f.p2.y, f.p2.state, f.p2.hp]}; }""")
        print('fight', st)
        await pg.screenshot(path=OUT + 'fight1.png')
        # walk right and punch
        await pg.keyboard.down('d')
        await pg.wait_for_timeout(600)
        await pg.keyboard.up('d')
        for i in range(6):
            await pg.keyboard.press('j')
            await pg.wait_for_timeout(120)
        await pg.screenshot(path=OUT + 'fight2.png')
        await pg.wait_for_timeout(2500)
        st = await pg.evaluate("""() => { const f = Game.current.app.fight; return {state: f.state, time: f.time, p1: [f.p1.x|0, f.p1.y|0, f.p1.state, f.p1.hp], p2: [f.p2.x|0, f.p2.y|0, f.p2.state, f.p2.hp], wins: f.wins}; }""")
        print('fight later', st)
        await pg.screenshot(path=OUT + 'fight3.png')
        print('errors', errors[:20])
        await b.close()

asyncio.run(main())
