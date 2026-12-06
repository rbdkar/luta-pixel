import os
"""Pierre: punhos de teia visíveis (guarda, soco, pulo), pulo inteiro e recuo (quadros seguidos)."""
import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'
HOLD = """() => { const app = Game.current.app; if (!window.__orig) { window.__orig = app.frame.bind(app);
  app.frame = (dt) => { if (!window.__hold) window.__orig(dt); }; } }"""

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        await pg.evaluate(HOLD)
        await pg.evaluate("() => { window.__hold = false; T.setup('pierre', 'trovao'); }")
        async def snap(name, js, clip={'x': 160, 'y': 150, 'width': 960, 'height': 500}):
            await pg.evaluate("() => { window.__hold = false; " + js + " window.__hold = true; }")
            await pg.wait_for_timeout(350)
            await pg.screenshot(path=OUT + name, clip=clip)
        await snap('q_00_hud.png', "T.run(240); T.place(250, 330); T.run(40);", {'x': 0, 'y': 0, 'width': 1280, 'height': 720})
        await snap('q_01_punhos_guarda.png', "const f = Game.current.app.fight; f.p1.specialCooldown = 0; T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(50);")
        await snap('q_02_punhos_soco.png', "T.place(250, 300); T.run(10); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(15); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(7);")
        await snap('q_03_punhos_pulo.png', "T.run(40); T.place(200, 330); T.run(5); Game.current.input.setVirtual('jump', true); T.run(2); Game.current.input.setVirtual('jump', false); T.run(10);")
        await snap('q_04_pulo.png', "T.run(60); const f = Game.current.app.fight; f.p1.webFists = 0; T.place(200, 330); T.run(5); Game.current.input.setVirtual('jump', true); T.run(2); Game.current.input.setVirtual('jump', false); T.run(9);")
        await snap('q_05_queda.png', "T.run(16);")
        for k in range(8):
            js = ("T.run(80); T.place(300, 380); T.run(5); T.inp('left', true); T.run(6);" if k == 0 else "T.run(3);")
            await pg.evaluate("() => { window.__hold = false; " + js + " window.__hold = true; }")
            await pg.wait_for_timeout(250)
            box = await pg.evaluate("() => { const f = Game.current.app.fight; const c = document.querySelector('canvas'); const r = c.getBoundingClientRect(); const cam = Game.current.app.scene.camera; const k = r.height / Game.config.view.fightHeight; return { x: r.left + (f.p1.cx - cam.x) * k - 150, y: r.top + (f.p1.feet - cam.y) * k - 250 }; }")
            await pg.screenshot(path=OUT + 'q_back_%d.png' % k, clip={'x': box['x'], 'y': box['y'] + 50, 'width': 300, 'height': 270})
        await pg.evaluate("() => { window.__hold = false; T.inp('left', false); }")
        print('errors', errors[:6])
        await b.close()

asyncio.run(main())
