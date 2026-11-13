import os
import asyncio, json
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = '/home/claude/work/shots/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        # ---------- versus: teclado dividido
        await pg.click('#row-mode [data-value=versus]')
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(1900)
        st = lambda: pg.evaluate("() => { const f = Game.current.app.fight; return {fs: f.state, p1: [Math.round(f.p1.cx), f.p1.state, f.p1.hp], p2: [Math.round(f.p2.cx), f.p2.state, f.p2.hp]}; }")
        s0 = await st()
        await pg.keyboard.down('d'); await pg.keyboard.down('ArrowLeft'); await pg.wait_for_timeout(500)
        await pg.keyboard.up('d'); await pg.keyboard.up('ArrowLeft')
        s1 = await st()
        print('versus walk', s0, '->', s1)
        await pg.keyboard.press('f'); await pg.wait_for_timeout(60); await pg.keyboard.press('k'); await pg.wait_for_timeout(400)
        print('versus punches', await st())
        # pausa com Esc e menu
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        moves = await pg.evaluate("() => document.getElementById('movelist').innerText.split('\\n').slice(0, 3)")
        print('versus movelist', moves)
        await pg.evaluate("() => Game.current.app.showMenu()")
        await pg.wait_for_timeout(200)
        # ---------- sobrevivência: vencer uma luta (forçando) e conferir vida/recorde
        r = await pg.evaluate("""() => { const app = Game.current.app;
          app.menu.sel.mode = 'survival'; app.menu.start(); app.vs.finish();
          for (let i = 0; i < 200; i++) app.frame(1/60);
          const f = app.fight; f.p1.hp = 55; f.p2.hp = 1;
          // P1 acerta um soco no P2
          f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(218, app.scene.floorY);
          Game.current.input.setVirtual('punch', true); app.frame(1/60); Game.current.input.setVirtual('punch', false);
          for (let i = 0; i < 600 && app.screen !== 'result'; i++) app.frame(1/60);
          const res = [app.screen, document.getElementById('result-title').textContent, app.survival.wins, Math.round(app.survival.hp), app.survival.best];
          [...document.querySelectorAll('#result-actions button')][0].click();
          app.vs.finish();
          for (let i = 0; i < 200; i++) app.frame(1/60);
          return {res, next: [app.screen, app.fight.p1.hp, app.fight.roundsToWin, app.survival.wins], record: Game.records.get('survivalBest', 0)};
        }""")
        print('survival', r)
        await pg.screenshot(path=OUT + 'survival2.png')
        await pg.evaluate("() => Game.current.app.showMenu()")
        # ---------- arcade: 4 lutas e a última é a Sombra na cidade
        r = await pg.evaluate("""() => { const app = Game.current.app;
          app.menu.sel.mode = 'arcade'; app.menu.sel.char = 'kid'; app.menu.start();
          const info = document.getElementById('vs-stage').textContent;
          return {ladder: app.ladder.map(l => (l.shadow ? 'SOMBRA' : l.p2) + '@' + l.stage + ':' + l.level), info}; }""")
        print('arcade', r)
        await pg.evaluate("() => Game.current.app.showMenu()")
        # ---------- controle de videogame simulado
        r = await pg.evaluate("""() => { const app = Game.current.app;
          let pressed = {};
          const pad = () => ({ connected: true, axes: [pressed.x || 0, 0], buttons: Array.from({length: 17}, (_, i) => ({ pressed: !!pressed[i] })) });
          navigator.getGamepads = () => [pad()];
          pressed = {0: true}; app.frame(1/60); pressed = {}; app.frame(1/60);  // A confirma no menu
          const afterConfirm = app.screen;
          app.vs.finish();
          for (let i = 0; i < 130; i++) app.frame(1/60);
          const f = app.fight; const x0 = f.p1.cx;
          pressed = {x: 1}; for (let i = 0; i < 30; i++) app.frame(1/60); pressed = {};
          const x1 = f.p1.cx;
          pressed = {9: true}; app.frame(1/60); pressed = {}; app.frame(1/60);
          return {afterConfirm, moved: Math.round(x1 - x0), paused: app.paused}; }""")
        print('gamepad', r)
        print('errors', errors)
        await b.close()
asyncio.run(main())
