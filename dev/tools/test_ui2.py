import os
import time
from playwright.sync_api import sync_playwright
OUT = '/home/claude/work/shots'
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    page = b.new_page(viewport={'width': 1280, 'height': 720})
    page.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html'); page.wait_for_function('window.Game && Game.current'); time.sleep(0.4)
    page.screenshot(path=f'{OUT}/p05_hint.png')
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
    m = ctx.new_page(); errs = []
    m.on('pageerror', lambda e: errs.append(str(e)))
    m.goto(os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')); m.wait_for_function('window.Game && Game.current'); time.sleep(0.4)
    cdp = ctx.new_cdp_session(m)
    # anda até a caixa e soca pelo botão de toque
    rb = m.locator('#pad-right').bounding_box(); pb = m.locator('#pad-punch').bounding_box()
    rx, ry = rb['x'] + rb['width'] / 2, rb['y'] + rb['height'] / 2
    px, py = pb['x'] + pb['width'] / 2, pb['y'] + pb['height'] / 2
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': rx, 'y': ry, 'id': 1}]}); time.sleep(0.7)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); time.sleep(0.2)
    hp = lambda: m.evaluate('(() => { const s=Game.current.scene; return [s.player.x, s.map.hp[13*s.map.width+6], s.player.state]; })()')
    print('antes', hp())
    for i in range(2):
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': px, 'y': py, 'id': 2}]}); time.sleep(0.06)
        if i == 1: m.screenshot(path=f'{OUT}/p06_mobile_punch.png')
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); time.sleep(0.2)
        print('após toque', i + 1, hp())
    print('erros', errs)
    b.close()
