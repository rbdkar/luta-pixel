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
        # 1) Gélida expande o Inverno Absoluto (faixa do sinal de mão)
        await pg.evaluate(SETUP, ['gelida', 'trovao', 'dojo'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate("() => { const app = Game.current.app; const f = app.fight; f.p1.meter = 200; f.p1.placeAt(210, app.scene.floorY); f.p2.placeAt(262, app.scene.floorY); }")
        await pg.keyboard.down('KeyI'); await pg.wait_for_timeout(50); await pg.keyboard.up('KeyI')
        await pg.wait_for_timeout(420)
        await pg.screenshot(path=OUT + 'final_cast.png')
        await pg.wait_for_timeout(2300)
        # pico de gelo dentro do domínio
        await pg.keyboard.down('KeyK'); await pg.wait_for_timeout(50); await pg.keyboard.up('KeyK')
        await pg.wait_for_timeout(560)
        await pg.screenshot(path=OUT + 'final_winter.png')
        # 2) Trovão: Céu da Tempestade + Fúria do Trovão
        await pg.evaluate(SETUP, ['trovao', 'brasa', 'cidade'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate("() => { const app = Game.current.app; const f = app.fight; f.p1.meter = 200; f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(290, app.scene.floorY); }")
        await pg.keyboard.down('KeyI'); await pg.wait_for_timeout(50); await pg.keyboard.up('KeyI')
        await pg.wait_for_timeout(2600)
        await pg.evaluate("() => { Game.current.app.fight.p1.inDomain = true; Game.current.app.fight.p1.meter = 100; }")
        await pg.evaluate("() => { const f = Game.current.app.fight; const m = f.p1.meter; f.p1.inDomain = false; f.p1.meter = 100; f.p1.inDomain = true; }")
        await pg.keyboard.down('KeyL'); await pg.wait_for_timeout(50); await pg.keyboard.up('KeyL')
        await pg.wait_for_timeout(1180)
        await pg.screenshot(path=OUT + 'final_storm.png')
        # 3) Embate de domínios: Encapuzado x Brasa
        await pg.evaluate(SETUP, ['hood', 'brasa', 'campo'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate("() => { const app = Game.current.app; const f = app.fight; f.p1.meter = 200; f.p2.meter = 200; f.p1.placeAt(205, app.scene.floorY); f.p2.placeAt(275, app.scene.floorY); }")
        await pg.keyboard.down('KeyI'); await pg.wait_for_timeout(50); await pg.keyboard.up('KeyI')
        await pg.wait_for_timeout(2200)
        await pg.evaluate("() => { const f = Game.current.app.fight; f.p2.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(a){ return a === 'domain'; }, update(){} }; }")
        await pg.wait_for_timeout(120)
        await pg.evaluate("() => { Game.current.app.fight.p2.controller = window.__idle; }")
        await pg.wait_for_timeout(1500)
        for i in range(6):
            await pg.keyboard.down('KeyJ'); await pg.wait_for_timeout(40); await pg.keyboard.up('KeyJ'); await pg.wait_for_timeout(60)
        await pg.screenshot(path=OUT + 'final_clash.png')
        print(errors)
        await b.close()
asyncio.run(main())
