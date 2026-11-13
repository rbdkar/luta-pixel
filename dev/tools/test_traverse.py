import os
import time
from playwright.sync_api import sync_playwright
OUT = '/home/claude/work/shots'
JS_STATE = """() => { const s=Game.current.scene, p=s.player, r=Game.current.renderer;
  return {x:p.x, y:p.y, g:p.onGround, ov:p.overlapsSolid(s.map), cam:s.camera.x, vw:r.view.w, W:s.map.pixelWidth, H:s.map.pixelHeight}; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    page = b.new_page(viewport={'width': 1280, 'height': 720})
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html')
    page.wait_for_function('window.Game && Game.current'); time.sleep(0.3)
    page.screenshot(path=f'{OUT}/13_start_cliff.png'); page.mouse.click(640, 360)
    # ida: segurando D e pulando periodicamente
    page.keyboard.down('KeyD')
    samples = []; t0 = time.time(); last_jump = 0
    while time.time() - t0 < 24:
        now = time.time() - t0
        if now - last_jump > 0.55:
            page.keyboard.down('Space'); time.sleep(0.3); page.keyboard.up('Space'); last_jump = now
        samples.append(page.evaluate(JS_STATE)); time.sleep(0.04)
        if samples[-1]['x'] >= 98 * 16 - 12 - 0.01 and samples[-1]['g']:
            break
    page.keyboard.up('KeyD'); time.sleep(0.5)
    end = page.evaluate(JS_STATE)
    page.screenshot(path=f'{OUT}/12_end.png')
    feet = sorted(set(round(s['y'] + 26) for s in samples if s['g']))
    print('ida: tempo', round(time.time() - t0, 1), 's; x final', round(end['x'], 2), '(max', end['W'] - 12, ') cam', round(end['cam'], 1), 'esperado', round(end['W'] - end['vw'], 1))
    print('   sobrepôs sólido alguma vez?', any(s['ov'] for s in samples), '| abaixo do mapa?', any(s['y'] + 26 > s['H'] for s in samples))
    print('   alturas de pé onde pisou (px):', feet)
    # volta: A até o começo
    page.keyboard.down('KeyA'); t1 = time.time(); last_jump = 0; back = []
    while time.time() - t1 < 24:
        now = time.time() - t1
        if now - last_jump > 0.55:
            page.keyboard.down('Space'); time.sleep(0.3); page.keyboard.up('Space'); last_jump = now
        back.append(page.evaluate(JS_STATE)); time.sleep(0.04)
        if back[-1]['x'] <= 32.01 and back[-1]['g']:
            break
    page.keyboard.up('KeyA'); time.sleep(0.3)
    st = page.evaluate(JS_STATE)
    print('volta: x final', round(st['x'], 2), 'cam', round(st['cam'], 1), '| sobrepôs sólido?', any(s['ov'] for s in back))
    print('erros', errs)
    b.close()
