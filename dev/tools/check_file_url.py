import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
        await pg.goto('file:///tmp/luta-pixel/index.html')
        await pg.wait_for_timeout(1200)
        r = await pg.evaluate("""() => { const app = Game.current.app; app.menu.close();
          app.selection = {char: 'welder', mode: 'arcade', level: 'normal'};
          app.ladder = [{p2: 'glasses', level: 'normal', stage: 'campo'}]; app.stageIndex = 0; app.startStage(true);
          return [!!Game.assets.images.welder, !!Game.assets.images.domWelderFar, Game.characterOrder.join(',')]; }""")
        await pg.wait_for_timeout(2500)
        await pg.keyboard.down('KeyK'); await pg.wait_for_timeout(50); await pg.keyboard.up('KeyK')
        await pg.wait_for_timeout(600)
        st = await pg.evaluate("() => { const f = Game.current.app.fight; return [f.p1.char.name, f.p1.state, f.p1.hp, f.p2.hp]; }")
        print(r, st, errs)
        await b.close()
asyncio.run(main())
