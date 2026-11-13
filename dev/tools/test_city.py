import asyncio
from playwright.async_api import async_playwright
exec(open('/home/claude/tools/test_mechanics.py').read().split('async def main')[0])
OUT = '/home/claude/work/shots/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        # arcade luta final (cidade, Sombra)
        await pg.evaluate("""() => { const app = Game.current.app; app.menu.close();
          app.selection = {char: 'brasa', mode: 'arcade', level: 'normal'};
          app.ladder = app.buildLadder(app.selection); app.stageIndex = 3; app.startStage(true);
          app.fight.p1.controller = new Game.CpuController('hard'); app.ui.setHint(null); }""")
        await pg.wait_for_timeout(3500)
        await pg.screenshot(path=OUT + 'city_fight.png')
        # treino com zonas de ataque
        await pg.evaluate("""() => { const app = Game.current.app; app.showMenu(); app.menu.close();
          app.selection = {char: 'glasses', mode: 'training', level: 'normal', p2: 'hood', stage: 'cidade'};
          app.startArenaTraining(); app.ui.setHint(null); }""")
        await pg.wait_for_timeout(2200)
        await pg.keyboard.press('b')
        await pg.wait_for_timeout(100)
        await pg.keyboard.down('d'); await pg.wait_for_timeout(500); await pg.keyboard.up('d')
        await pg.keyboard.press('j'); await pg.wait_for_timeout(90)
        await pg.screenshot(path=OUT + 'training_boxes.png')
        await pg.keyboard.press('j'); await pg.wait_for_timeout(200); await pg.keyboard.press('k'); await pg.wait_for_timeout(500)
        info = await pg.evaluate("() => [document.getElementById('train-info').textContent, Game.current.app.scene.showHitboxes, Game.current.app.fight.p2.hp]")
        print(info)
        # pausa no treino: boneco agachado
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(250)
        await pg.screenshot(path=OUT + 'training_pause.png')
        await pg.click('[data-dummy=block]')
        await pg.click('[data-act=resume]')
        await pg.wait_for_timeout(300)
        print('dummy', await pg.evaluate("() => Game.current.app.fight.p2.controller.mode"))
        print('errors', errors)
        await b.close()
asyncio.run(main())
