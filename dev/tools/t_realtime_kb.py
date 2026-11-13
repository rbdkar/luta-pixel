import os
"""Teclado de verdade, em tempo real: J J J (soco, soco, chute), ↓+J (rasteira), dash + J."""
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
SETUP = """(a) => { const app = Game.current.app; app.menu.close(); app.selection = {char: a[0], mode: 'arcade', level: 'normal'};
  app.ladder = [{p2: a[1], level: 'normal', stage: 'campo'}]; app.stageIndex = 0; app.startStage(true); app.ui.setHint(null);
  window.__idle = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
  app.fight.p2.controller = window.__idle;
  window.K = []; window.EV = [];
  for (const n of ['hit','block','knockdown','counterHit','bounce','dash']) Game.events.on(n, () => EV.push(n));
  const f = app.fight; const orig = f.p1.startAttack.bind(f.p1); f.p1.startAttack = (k) => { K.push(k); return orig(k); }; }"""
PLACE = "(a) => { const app = Game.current.app; const f = app.fight; f.p1.placeAt(a[0], app.scene.floorY); f.p2.placeAt(a[1], app.scene.floorY); EV.length = 0; K.length = 0; }"
async def key(pg, k, hold=45):
    await pg.keyboard.down(k); await pg.wait_for_timeout(hold); await pg.keyboard.up(k)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        await pg.evaluate(SETUP, ['kid', 'glasses'])
        await pg.wait_for_timeout(2600)
        # J J J com ~170 ms entre apertos
        await pg.evaluate(PLACE, [200, 224])
        for _ in range(3):
            await key(pg, 'KeyJ'); await pg.wait_for_timeout(130)
        await pg.wait_for_timeout(900)
        print('J J J:', await pg.evaluate("() => [K.slice(), EV.slice()]"))
        # J J J apertando rápido (cada um um pouco antes do anterior acabar)
        await pg.evaluate(SETUP, ['kid', 'glasses'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate(PLACE, [200, 224])
        for _ in range(3):
            await key(pg, 'KeyJ', 30); await pg.wait_for_timeout(60)
        await pg.wait_for_timeout(1200)
        print('J J J rápido:', await pg.evaluate("() => [K.slice(), EV.slice()]"))
        # ↓ + J: rasteira
        await pg.evaluate(SETUP, ['kid', 'glasses'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate(PLACE, [200, 222])
        await pg.keyboard.down('KeyS'); await pg.wait_for_timeout(60); await key(pg, 'KeyJ'); await pg.wait_for_timeout(200); await pg.keyboard.up('KeyS')
        await pg.wait_for_timeout(900)
        print('↓+J:', await pg.evaluate("() => [K.slice(), EV.slice()]"))
        # dash + J
        await pg.evaluate(SETUP, ['kid', 'glasses'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate(PLACE, [150, 215])
        await key(pg, 'KeyD', 40); await pg.wait_for_timeout(50); await key(pg, 'KeyD', 40); await pg.wait_for_timeout(90); await key(pg, 'KeyJ')
        await pg.wait_for_timeout(900)
        print('dash+J:', await pg.evaluate("() => [K.slice(), EV.slice()]"))
        print('errors', errors)
        await b.close()
asyncio.run(main())
