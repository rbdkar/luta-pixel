import os
import time
from playwright.sync_api import sync_playwright
OUT = '/home/claude/work/shots'
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
    m = ctx.new_page(); errs = []
    m.on('pageerror', lambda e: errs.append(str(e)))
    m.goto(os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')); m.wait_for_function('window.Game && Game.current'); time.sleep(0.8)
    cdp = ctx.new_cdp_session(m)
    def center(sel):
        bb = m.locator(sel).bounding_box(); return bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
    sx, sy = center('#pad-special')
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': sx, 'y': sy, 'id': 1}]}); time.sleep(0.65)
    st = m.evaluate("Game.current.scene.player.state"); m.screenshot(path=f'{OUT}/h10_touch_charge.png')
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); time.sleep(0.05)
    balls = m.evaluate("Game.current.scene.entities.filter(e=>e instanceof Game.EnergyBall).map(b=>b.big)")
    print('toque segurado no especial:', st, '→ bola grande?', balls)
    time.sleep(0.6)
    bx, by = center('#badge')
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': bx, 'y': by, 'id': 2}]}); time.sleep(0.05)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); time.sleep(0.2)
    print('toque no selo →', m.evaluate("Game.current.scene.player.charKey"))
    m.screenshot(path=f'{OUT}/h11_touch_kid.png')
    print('erros', errs)
    ctx.close()
    # HUD em janela pequena (parecido com a prévia do chat)
    page = b.new_page(viewport={'width': 760, 'height': 428})
    page.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html'); page.wait_for_function('window.Game && Game.current'); time.sleep(0.8)
    page.screenshot(path=f'{OUT}/h12_small_hud.png')
    hint = page.locator('#hint').bounding_box(); badge = page.locator('#badge').bounding_box()
    print('dica', [round(v) for v in hint.values()], 'selo', [round(v) for v in badge.values()], '| sobrepõem?', hint['x'] + hint['width'] > badge['x'] and hint['y'] < badge['y'] + badge['height'])
    b.close()
