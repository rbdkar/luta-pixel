import asyncio
from playwright.async_api import async_playwright
URL = 'file:///tmp/luta-pixel/index.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        out = []
        # menu principal (KUROZ) → modo; Equipes está escondido no menu (2 lutadores), então abre direto pela API
        for mode, item, card in [('chaos', 'CAOS', 1), ('trials', 'DESAFIOS', 1), ('team', None, 1)]:
            await pg.evaluate("() => Game.current.app.showMenu()"); await pg.wait_for_timeout(200)
            if item:
                await pg.click('#title .kz-btn[aria-label="%s"]' % item); await pg.wait_for_timeout(50)
            else:
                await pg.evaluate("() => { const a = Game.current.app; a.title.close(); a.menu.open(['arcade', 'team']); }")
            await pg.wait_for_function("() => !Game.current.app.transit")
            if mode == 'team': await pg.click('#row-mode [data-value=team]')
            if mode == 'trials': await pg.evaluate("() => { Game.current.app.menu.row = 5; }")
            cards = await pg.query_selector_all('#roster .card')
            await cards[card].click()
            await pg.click('#start-btn'); await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")
            r = await pg.evaluate("""() => { const app = Game.current.app; if (app.screen === 'vs') app.vs.finish();
              for (let i = 0; i < 400; i++) app.frame(1/60);
              return [app.screen, app.fight && app.fight.state, app.fight && app.fight.p1.charKey, app.fight && app.fight.p2.charKey]; }""")
            out.append((mode, r))
        for o in out: print(o)
        print('errors', errors)
        await b.close()
asyncio.run(main())
