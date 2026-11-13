import os
"""Fotos da Dama no jogo: guarda, golpes, peão marchando e capturando, salto do cavalo, roque, xeque-mate, domínio."""
import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'
HOLD = """() => { const app = Game.current.app; if (!window.__orig) { window.__orig = app.frame.bind(app);
  app.frame = (dt) => { if (!window.__hold) window.__orig(dt); }; } }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        await pg.evaluate(HOLD)
        await pg.evaluate("() => { window.__hold = false; T.setup('dama', 'kid'); }")
        async def snap(name, js, clip={'x': 160, 'y': 150, 'width': 960, 'height': 500}):
            await pg.evaluate("() => { window.__hold = false; " + js + " window.__hold = true; }")
            await pg.wait_for_timeout(600)
            await pg.screenshot(path=OUT + name, clip=clip)
        F = "const f = Game.current.app.fight; const sc = Game.current.app.scene; f.p1.specialCooldown = 0; "
        await snap('d_00_stance.png', "T.run(240); T.place(250, 300); T.run(40);")
        await snap('d_01_jab.png', "T.place(250, 285); T.run(2); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(5);")
        await snap('d_02_cross.png', "T.run(5); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(7);")
        await snap('d_03_kick.png', "T.run(6); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(11);")
        await snap('d_04_pawncast.png', "T.run(150); " + F + " T.place(200, 320); T.run(2); T.inp('special', true); T.run(1); T.inp('special', false); T.run(10);")
        await snap('d_05_pawnwalk.png', "T.run(70);")
        await snap('d_06_pawncapture.png', "for (let i = 0; i < 400; i++) { T.run(1); const pw = sc.entities.find((e) => e instanceof Game.Pawn && !e.dead); if (pw && pw.phase === 'capture' && pw.t > 0.07) break; }".replace('sc.', 'Game.current.app.scene.'))
        await snap('d_07_knight0.png', "T.run(150); " + F + " T.place(200, 262); T.run(2); T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(14);")
        await snap('d_08_knight1.png', "T.run(9);")
        await snap('d_09_knightland.png', "for (let i = 0; i < 60; i++) { T.run(1); if (f => 0, Game.current.app.fight.p1.attack && Game.current.app.fight.p1.attack.knight && Game.current.app.fight.p1.attack.knight.phase === 'land') break; } T.run(2);")
        await snap('d_10_roque.png', "T.run(150); T.place(250, 266); T.run(2); T.inp('right', true); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(27); T.inp('right', false);")
        await snap('d_11_promo.png', "T.run(200); " + F + " T.place(80, 330); T.run(2); T.inp('special', true); T.run(1); T.inp('special', false); for (let i = 0; i < 500; i++) { T.run(1); const pw = Game.current.app.scene.entities.find((e) => e instanceof Game.Pawn && !e.dead); if (pw && pw.phase === 'queen' && pw.t > 0.1) break; }")
        await snap('d_12_super0.png', "T.run(200); " + F + " f.p1.meter = f.p1.maxMeter; T.place(200, 300); T.run(2); T.inp('super', true); T.run(1); T.inp('super', false); for (let i = 0; i < 200; i++) { T.run(1); if (f.p1.superData && f.p1.superData.phase === 'line' && f.p1.superData.t > 0.12) break; }")
        await snap('d_13_super1.png', "const f = Game.current.app.fight; for (let i = 0; i < 300; i++) { T.run(1); if (f.p1.superData && f.p1.superData.phase === 'mate' && f.p1.superData.t > 0.5) break; }")
        await snap('d_14_super2.png', "const f = Game.current.app.fight; for (let i = 0; i < 300; i++) { T.run(1); if (f.p1.superData && f.p1.superData.phase === 'mate' && f.p1.superData.t > 1.3) break; }")
        await snap('d_15_domain.png', "T.run(240); " + F + " f.p1.meter = f.p1.maxMeter; T.place(200, 300); T.run(2); T.inp('domain', true); T.run(1); T.inp('domain', false); T.run(150);", {'x': 0, 'y': 0, 'width': 1280, 'height': 720})
        await snap('d_16_domain2.png', "const f = Game.current.app.fight; f.p1.specialCooldown = 0; T.inp('special', true); T.run(1); T.inp('special', false); T.run(50);", {'x': 0, 'y': 0, 'width': 1280, 'height': 720})
        print('errors', errors[:6])
        await b.close()

asyncio.run(main())
