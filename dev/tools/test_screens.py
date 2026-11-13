import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = '/home/claude/work/shots/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1366, 'height': 768})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'Failed to load' not in m.text else None)
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        # menu: descer para "Modo", ir para Treino, confirmar com J
        await pg.keyboard.press('ArrowRight')   # personagem -> Garoto
        await pg.keyboard.press('ArrowDown')    # linha modo
        await pg.keyboard.press('ArrowRight')   # treino
        await pg.wait_for_timeout(200)
        await pg.screenshot(path=OUT + 'menu_training.png')
        sel = await pg.evaluate("() => Game.current.app.menu.sel")
        print('sel', sel)
        await pg.keyboard.press('j')
        await pg.wait_for_timeout(800)
        print('screen', await pg.evaluate("() => [Game.current.app.screen, Game.current.renderer.view, Game.current.app.scene.player.charKey]"))
        await pg.keyboard.down('d'); await pg.wait_for_timeout(700); await pg.keyboard.up('d')
        for i in range(3):
            await pg.keyboard.press('j'); await pg.wait_for_timeout(150)
        await pg.keyboard.press('q'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=OUT + 'training.png')
        print('char after Q', await pg.evaluate("() => Game.current.app.scene.player.charKey"))
        # pausa
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=OUT + 'pause_training.png')
        print('paused', await pg.evaluate("() => [Game.current.app.paused, document.activeElement && document.activeElement.textContent]"))
        await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(80); await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(80)
        print('focus', await pg.evaluate("() => document.activeElement && document.activeElement.textContent"))
        await pg.keyboard.press('j')   # "Menu principal"
        await pg.wait_for_timeout(500)
        print('after menu btn', await pg.evaluate("() => [Game.current.app.screen, Game.current.renderer.view]"))
        # arcade direto com Enter
        await pg.click('#row-mode [data-value=arcade]'); await pg.wait_for_timeout(80)
        print('menu sel', await pg.evaluate("() => [Game.current.app.menu.sel, Game.current.app.menu.row]"))
        await pg.keyboard.press('Enter')
        await pg.wait_for_timeout(400)
        await pg.keyboard.press('Enter')  # pula VS
        await pg.wait_for_timeout(2200)
        await pg.click('#pause-btn')
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=OUT + 'pause_fight.png')
        print('pause via button', await pg.evaluate("() => Game.current.app.paused"))
        await pg.click('[data-act=music]')
        await pg.click('[data-act=sound]')
        print('toggles', await pg.evaluate("() => [Game.Sound.musicOn, Game.Sound.muted, document.querySelector('[data-act=music]').textContent]"))
        await pg.click('[data-act=sound]')
        await pg.click('[data-act=music]')
        await pg.click('[data-act=restart]')
        await pg.wait_for_timeout(300)
        print('restart', await pg.evaluate("() => [Game.current.app.screen, Game.current.app.paused, Game.current.app.fight.state, Game.current.app.fight.round]"))
        await pg.keyboard.press('p'); await pg.wait_for_timeout(200)
        await pg.keyboard.press('p'); await pg.wait_for_timeout(200)
        print('p toggles', await pg.evaluate("() => Game.current.app.paused"))
        print('errors', errors)
        await b.close()
asyncio.run(main())
