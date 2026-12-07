import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        # arcade: 3 lutas (o outro lutador, que se repete com 2 no jogo) em cenários diferentes + a Sombra
        lad = await pg.evaluate("""() => { const app = Game.current.app; const out = [];
          for (let i = 0; i < 6; i++) out.push(app.buildLadder({char: 'madara', level: 'normal'}).map(s => s.p2 + '@' + s.stage + (s.shadow ? '*' : '')).join(' '));
          return out; }""")
        for l in lad: print('ladder', l)
        # chefe: a cópia sombria do Madara
        await pg.evaluate("""() => { const app = Game.current.app; app.menu.close(); app.selection = {char: 'madara', mode: 'arcade', level: 'normal'};
          app.ladder = [{p2: 'madara', shadow: true, level: 'hard', stage: 'cidade', theme: 'boss'}]; app.stageIndex = 0; app.startStage(true); }""")
        await pg.wait_for_timeout(3500)
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/n_shadow.png')
        # versus Madara x Sombra: pausa com a lista de golpes
        await pg.evaluate("""() => { const app = Game.current.app; app.showMenu(); app.menu.sel = Object.assign(app.menu.sel, {char: 'madara', p2: 'sombra', mode: 'versus', stage: 'observatorio'}); app.menu.start(); }""")
        await pg.wait_for_timeout(2600)
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/n_pause_vs.png')
        dims = await pg.evaluate("() => { const r = document.querySelector('#pause .panel').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), document.querySelector('#pause .panel').scrollHeight]; }")
        print('pause panel', dims)
        await pg.keyboard.press('Escape')
        # fase livre: troca por todos com Q
        await pg.evaluate("""() => { const app = Game.current.app; app.showMenu(); app.menu.sel = Object.assign(app.menu.sel, {char: 'madara', mode: 'free'}); app.menu.start(); }""")
        await pg.wait_for_timeout(1200)
        seen = []
        for i in range(4):
            await pg.keyboard.press('KeyK')
            await pg.wait_for_timeout(500)
            seen.append(await pg.evaluate("() => Game.current.app.scene.player.charKey"))
            await pg.keyboard.press('KeyQ')
            await pg.wait_for_timeout(550)
        print('free mode chars', seen)
        assert set(seen) == {'madara', 'sombra'}, seen
        for l in lad:
            parts = l.split(' ')
            assert len(parts) == 4 and parts[-1] == 'madara@cidade*' and len({x.split('@')[1] for x in parts[:3]}) == 3, l
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/n_free.png')
        print('errors', errors)
        await b.close()
        raise SystemExit(1 if errors else 0)
asyncio.run(main())
