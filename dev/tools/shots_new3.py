import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'
SETUP = """(a) => { const app = Game.current.app; app.menu.close(); app.selection = {char: a[0], mode: 'arcade', level: 'normal'};
  app.ladder = [{p2: a[1], level: 'normal', stage: a[2]}]; app.stageIndex = 0; app.startStage(true); app.ui.setHint(null);
  window.__idle = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
  app.fight.p2.controller = window.__idle; }"""
PLACE = "(a) => { const app = Game.current.app; const f = app.fight; f.p1.placeAt(a[0], app.scene.floorY); f.p2.placeAt(a[1], app.scene.floorY); if (a[2] !== undefined) f.p1.meter = a[2]; }"
async def key(pg, k, hold=40):
    await pg.keyboard.down(k); await pg.wait_for_timeout(hold); await pg.keyboard.up(k)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=OUT + 'n_menu.png')
        # Corvo no Bambuzal: kunai
        await pg.evaluate(SETUP, ['corvo', 'glasses', 'bambuzal'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate(PLACE, [190, 300])
        await key(pg, 'KeyK')
        await pg.wait_for_timeout(180)
        await pg.screenshot(path=OUT + 'n_corvo_kunai.png')
        # Leitura contra um soco do Garoto
        await pg.evaluate(SETUP, ['corvo', 'kid', 'bambuzal'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate(PLACE, [200, 224])
        await pg.keyboard.down('KeyS'); await key(pg, 'KeyK'); await pg.keyboard.up('KeyS')
        await pg.wait_for_timeout(60)
        await pg.evaluate("() => { const f = Game.current.app.fight; f.p2.startAttack('jab'); }")
        await pg.wait_for_timeout(130)
        await pg.screenshot(path=OUT + 'n_corvo_counter.png')
        # Ampulheta no Deserto: bolha
        await pg.evaluate(SETUP, ['ampulheta', 'kid', 'deserto'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate(PLACE, [170, 245])
        await key(pg, 'KeyK')
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=OUT + 'n_amp_bubble.png')
        # Parada do Tempo
        await pg.evaluate(PLACE, [200, 226, 100])
        await pg.wait_for_timeout(300)
        await key(pg, 'KeyL')
        await pg.wait_for_timeout(1100)
        await key(pg, 'KeyJ'); await pg.wait_for_timeout(250); await key(pg, 'KeyJ'); await pg.wait_for_timeout(250)
        await pg.screenshot(path=OUT + 'n_amp_timestop.png')
        # Órbita no Observatório: buraco negro
        await pg.evaluate(SETUP, ['orbita', 'trovao', 'observatorio'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate(PLACE, [160, 270])
        await key(pg, 'KeyK')
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=OUT + 'n_orb_hole.png')
        # Antigravidade
        await pg.wait_for_timeout(1600)
        await pg.evaluate(PLACE, [160, 230])
        await pg.keyboard.down('KeyS'); await key(pg, 'KeyK'); await pg.keyboard.up('KeyS')
        await pg.wait_for_timeout(900)
        await pg.screenshot(path=OUT + 'n_orb_float.png')
        # Supernova
        await pg.wait_for_timeout(1500)
        await pg.evaluate(PLACE, [160, 230, 100])
        await key(pg, 'KeyL')
        await pg.wait_for_timeout(1250)
        await pg.screenshot(path=OUT + 'n_orb_nova.png')
        # Revoada
        await pg.evaluate(SETUP, ['corvo', 'gelida', 'bambuzal'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate(PLACE, [150, 250, 100])
        await key(pg, 'KeyL')
        await pg.wait_for_timeout(1000)
        await pg.screenshot(path=OUT + 'n_corvo_revoada.png')
        # domínios
        for c, foe, st in (('corvo', 'hood', 'campo'), ('ampulheta', 'brasa', 'campo'), ('orbita', 'welder', 'campo')):
            await pg.evaluate(SETUP, [c, foe, st])
            await pg.wait_for_timeout(2600)
            await pg.evaluate(PLACE, [200, 262, 200])
            await key(pg, 'KeyI')
            await pg.wait_for_timeout(2700)
            await pg.screenshot(path=OUT + 'n_dom_' + c + '.png')
        print(errors)
        await b.close()
if __name__ == "__main__":
    asyncio.run(main())
