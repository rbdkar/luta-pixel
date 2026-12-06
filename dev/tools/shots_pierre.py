import os
"""Fotos do Pierre no jogo: guarda, combo, Fio Ceifador, Punhos de Teia, Forma Aracnídea e Catedral de Seda."""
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
            await pg.wait_for_timeout(500)
            await pg.screenshot(path=OUT + name, clip=clip)
        F = "const f = Game.current.app.fight; f.p1.specialCooldown = 0; "
        await snap('p_00_stance.png', "T.run(240); T.place(250, 300); T.run(40);")
        await snap('p_01_jab.png', "T.place(250, 285); T.run(2); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(5);")
        await snap('p_02_cross.png', "T.run(5); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(7);")
        await snap('p_03_kick.png', "T.run(6); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(11);")
        await snap('p_04_fio0.png', "T.run(150); " + F + " T.place(150, 330); T.run(2); T.inp('special', true); T.run(1); T.inp('special', false); T.run(19);")
        await snap('p_05_fio1.png', "T.run(9);")
        await snap('p_06_punhos.png', "T.run(150); " + F + " T.place(200, 300); T.run(2); T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(22);")
        await snap('p_07_punhoscombo.png', "T.place(250, 280); T.run(30); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(15); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(7);")
        await snap('p_08_super0.png', "T.run(200); " + F + " f.p1.webFists = 0; f.p1.meter = f.p1.maxMeter; T.place(200, 300); T.run(2); T.inp('super', true); T.run(1); T.inp('super', false); for (let i = 0; i < 200; i++) { T.run(1); if (f.p1.anim && f.p1.anim.index >= 4) break; }")
        await snap('p_09_super1.png', "const f = Game.current.app.fight; for (let i = 0; i < 200; i++) { T.run(1); if (f.p1.superData && f.p1.superData.phase === 'lash' && f.p1.superData.hits >= 3) break; }")
        await snap('p_10_super2.png', "const f = Game.current.app.fight; for (let i = 0; i < 200; i++) { T.run(1); if (f.p1.superData && f.p1.superData.hits >= 7) break; } T.run(3);")
        await snap('p_11_domain.png', "T.run(240); " + F + " f.p1.meter = f.p1.maxMeter; T.place(200, 300); T.run(2); T.inp('domain', true); T.run(1); T.inp('domain', false); T.run(150);", {'x': 0, 'y': 0, 'width': 1280, 'height': 720})
        await snap('p_12_domfio.png', "const f = Game.current.app.fight; f.p1.specialCooldown = 0; T.inp('special', true); T.run(1); T.inp('special', false); T.run(28);", {'x': 0, 'y': 0, 'width': 1280, 'height': 720})
        await snap('p_13_casulo.png', "const sc = Game.current.app.scene; for (let i = 0; i < 600; i++) { T.run(1); const s = sc.entities.find((e) => e instanceof Game.Strike && e.kind === 'cocoon' && e.phase !== 'warn'); if (s) break; } T.run(4);", {'x': 0, 'y': 0, 'width': 1280, 'height': 720})
        print('errors', errors[:6])
        await b.close()

asyncio.run(main())
