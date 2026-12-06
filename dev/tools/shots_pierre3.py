import os
"""Pierre: Forma Aracnídea como transformação com tempo (transformando, lutando transformado, Sombra transformada)."""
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
        F = "const f = Game.current.app.fight; "
        await snap('r_00_trans0.png', "T.run(240); " + F + "f.p1.meter = f.p1.maxMeter; T.place(220, 330); T.run(3); T.inp('super', true); T.run(1); T.inp('super', false); T.run(40);")
        await snap('r_01_trans1.png', "T.run(22);")
        await snap('r_02_forma.png', F + "for (let i = 0; i < 200 && !(f.p1.spider > 0); i++) T.run(1); T.run(30);", {'x': 0, 'y': 0, 'width': 1280, 'height': 720})
        await snap('r_03_soco.png', "T.place(250, 285); T.run(4); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(15); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(7);")
        await snap('r_04_chute.png', "T.run(6); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(11);")
        await snap('r_05_fios.png', "T.run(60); " + F + "f.p1.specialCooldown = 0; T.place(150, 330); T.run(3); T.inp('special', true); T.run(1); T.inp('special', false); T.run(26);")
        await snap('r_06_pulo.png', "T.run(30); T.place(200, 330); T.run(3); Game.current.input.setVirtual('jump', true); T.run(2); Game.current.input.setVirtual('jump', false); T.run(10);")
        await snap('r_07_andando.png', "T.run(40); T.place(150, 330); T.run(3); T.inp('right', true); T.run(9); T.inp('right', false);")
        print('errors', errors[:6])
        # Sombra do Pierre transformada (desafio final do arcade)
        await pg.evaluate("""() => { window.__hold = false; const app = Game.current.app; app.menu.close();
          app.selection = { char: 'trovao', mode: 'arcade', level: 'normal' };
          app.ladder = [{ p2: 'pierre', shadow: true, level: 'normal', stage: 'cidade', theme: 'boss' }]; app.stageIndex = 0; app.startStage(true);
          for (let i = 0; i < 240; i++) app.frame(1 / 60);
          const f = app.fight; f.p2.controller = { axisX: () => 0, isHeld: () => false, consumePress: () => false, update() {}, reset() {} };
          f.p2.spider = 10; for (let i = 0; i < 30; i++) app.frame(1 / 60); window.__hold = true; }""")
        await pg.wait_for_timeout(350)
        await pg.screenshot(path=OUT + 'r_08_sombra.png', clip={'x': 0, 'y': 0, 'width': 1280, 'height': 720})
        print('errors', errors[:6])
        await b.close()

asyncio.run(main())
