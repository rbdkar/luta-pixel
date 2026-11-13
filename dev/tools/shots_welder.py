import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'
SETUP = """(a) => { const app = Game.current.app; app.menu.close(); app.selection = {char: a[0], mode: 'arcade', level: 'normal'};
  app.ladder = [{p2: a[1], level: 'normal', stage: a[2]}]; app.stageIndex = 0; app.startStage(true); app.ui.setHint(null);
  window.__idle = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
  app.fight.p2.controller = window.__idle; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        # 1) maçarico
        await pg.evaluate(SETUP, ['welder', 'kid', 'campo'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate("() => { const app = Game.current.app; const f = app.fight; f.p1.placeAt(215, app.scene.floorY); f.p2.placeAt(258, app.scene.floorY); }")
        await pg.keyboard.down('KeyK'); await pg.wait_for_timeout(40); await pg.keyboard.up('KeyK')
        await pg.wait_for_timeout(260)
        await pg.screenshot(path=OUT + 'sold_torch.png')
        # 2) domínio: sinal de mão e o cenário
        await pg.evaluate(SETUP, ['welder', 'trovao', 'dojo'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate("() => { const app = Game.current.app; const f = app.fight; f.p1.meter = 200; f.p1.placeAt(205, app.scene.floorY); f.p2.placeAt(262, app.scene.floorY); }")
        await pg.keyboard.down('KeyI'); await pg.wait_for_timeout(40); await pg.keyboard.up('KeyI')
        await pg.wait_for_timeout(450)
        await pg.screenshot(path=OUT + 'sold_cast.png')
        # espera o primeiro acerto garantido (portão fechando)
        for i in range(60):
            phase = await pg.evaluate("() => { const s = Game.current.app.scene.entities.find(e => e instanceof Game.Strike && e.sure); return s ? s.phase + ':' + s.t.toFixed(2) : ''; }")
            if phase.startswith('strike') and float(phase.split(':')[1]) > 0.1:
                break
            await pg.wait_for_timeout(50)
        await pg.screenshot(path=OUT + 'sold_domain.png')
        # portão duplo (cela) dentro do domínio
        await pg.wait_for_timeout(500)
        await pg.keyboard.down('KeyS'); await pg.wait_for_timeout(30)
        await pg.keyboard.down('KeyK'); await pg.wait_for_timeout(40); await pg.keyboard.up('KeyK'); await pg.keyboard.up('KeyS')
        await pg.wait_for_timeout(520)
        await pg.screenshot(path=OUT + 'sold_cell.png')
        print(errors)
        await b.close()
asyncio.run(main())
