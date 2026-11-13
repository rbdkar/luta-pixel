"""Fotos dos poderes da Marionete e do Pavio num instante exato (laço parado, quadros à mão)."""
import asyncio
from playwright.async_api import async_playwright
from shots_flow2 import INIT, URL, OUT

SCENES = [
    ('g_thread.png', "S.setup('marionete', 'glasses', 'dojo')", "() => { S.place(150, 250); S.tap('special'); S.run(9); }"),
    ('g_string.png', "S.setup('marionete', 'kid', 'campo')", "() => { S.place(150, 250); S.tap('special'); S.run(30); S.ctl.held.left = true; S.run(20); S.ctl.held.left = false; }"),
    ('g_inverted.png', "S.setup('marionete', 'trovao', 'bambuzal')", "() => { S.place(200, 236); S.inp('down', true); S.run(1); S.tap('special'); S.inp('down', false); S.run(40); }"),
    ('g_show.png', "S.setup('marionete', 'hood', 'cidade')", "() => { S.place(170, 250); Game.current.app.fight.p1.meter = 100; S.tap('super'); S.run(90); }"),
    ('g_bomb.png', "S.setup('pavio', 'gelida', 'deserto')", "() => { S.place(140, 330); S.tap('special'); S.run(30); }"),
    ('g_blast.png', "S.setup('pavio', 'gelida', 'deserto')", "() => { S.place(140, 250); S.tap('special'); S.until(() => Game.current.app.scene.entities.some((e) => e instanceof Game.Blast)); S.run(4); }"),
    ('g_timebomb.png', "S.setup('pavio', 'corvo', 'observatorio')", "() => { S.place(200, 222); S.inp('down', true); S.run(1); S.tap('special'); S.inp('down', false); S.run(50); }"),
    ('g_barrel.png', "S.setup('pavio', 'orbita', 'campoTarde')", "() => { S.place(120, 330); Game.current.app.fight.p1.meter = 100; S.tap('super'); S.run(70); }"),
]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(1200)
        await pg.evaluate(INIT)
        for name, setup, action in SCENES:
            await pg.evaluate('() => { ' + setup + '; }')
            await pg.wait_for_timeout(1700)
            await pg.evaluate(action)
            await pg.screenshot(path=OUT + name)
        # domínios
        for c, name in (('marionete', 'g_dom_marionete.png'), ('pavio', 'g_dom_pavio.png')):
            await pg.evaluate("(c) => { S.setup(c, 'kid', 'campo'); }", c)
            await pg.wait_for_timeout(1700)
            await pg.evaluate("() => { S.place(170, 250); Game.current.app.fight.p1.meter = 200; S.tap('domain'); S.run(200); }")
            await pg.wait_for_timeout(1300)
            await pg.screenshot(path=OUT + name)
        print('errors:', errors)
        await b.close()

asyncio.run(main())
